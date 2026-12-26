"""Who asks, and whether they may: accounts, passwords, other sites, limits."""
import base64
import re
import time
import urllib.parse

from ..accounts import oidc
from ..core import base
from ..core.logs_caches import log
from ..captions.ytdlp import jload
from ..library.library import _req
from ..accounts.accounts import (
    ADD_COOKIE, COOKIE, PEOPLE_COOKIE, PEOPLE_MAX, SESSION_DAYS, USERS, auth_lk, basic_fails, people_read, session_user
)
from ..accounts.server_settings import basic_account
from ..core.limits import _only, personal, public_blocked, rate_ok, stat, viewer_admit


class Access:
    """Who asks, and whether they may: accounts, passwords, other sites, limits."""

    def basic_guard(self, p):
        """TUBEHAUS_AUTH=basic: Caddy's basic_auth has no limit on wrong passwords, so Caddy asks here first
        (/api/p/auth/basic-gate, only for requests that carry a password) and tells us each one it refused
        (/api/p/auth/basic-fail, from its handle_errors). 10 wrong in 10 minutes from one address: "too many"
        until the oldest of them is 10 minutes old. True when the request was one of these two and has been answered."""
        if not p.endswith(("/api/p/auth/basic-gate", "/api/p/auth/basic-fail")):
            return False
        ip, now = self.client_ip(), time.time()
        with auth_lk:
            fails = basic_fails[ip] = [t for t in basic_fails.get(ip, []) if now - t < 900]
            if p.endswith("/basic-fail") and self.headers.get("Authorization"):
                fails.append(now)
                if len(fails) == 10:
                    log("auth", "10 wrong passwords from one address: held off for 10 minutes", every=0)
            if not fails:
                basic_fails.pop(ip, None)
            if len(basic_fails) > 20000:
                basic_fails.clear()
            blocked = len([t for t in fails if now - t < 600]) >= 10
        if p.endswith("/basic-gate") and not blocked:
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return True
        body = (b"Too many wrong passwords from your network. Please try again in 10 minutes.\n" if blocked
                else b"Please sign in.\n")
        self.send_response(429 if blocked else 401)
        if blocked:
            self.send_header("Retry-After", "600")
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)
        return True

    def needs_sign_in(self, p):
        """True, with a 401 sent, for a household library call from someone not signed in."""
        if not (base.ACCOUNTS and not base.PUBLIC_MODE) or _req.user or not personal(p) or _only(p, "/api/p/auth/") or _only(p, "/api/p/admin/"):
            return False
        # guests use what a public instance's visitors use (the library itself is in their browser)
        if base.GUESTS and _only(p, "/api/p/yt/") and not public_blocked(self.command, p):
            return False
        Access.ask_sign_in(self)
        return True

    def top_page(self):
        """a page the browser opens itself (an address typed, a link, a redirect), not a fetch or a frame"""
        mode = (self.headers.get("Sec-Fetch-Mode") or "navigate").lower()
        dest = (self.headers.get("Sec-Fetch-Dest") or "document").lower()
        return mode == "navigate" and dest == "document"

    def cross_site(self, p):
        """True, with a 403 sent, when another web site's page asks for a personal part.
        Browsers say where a request comes from (Sec-Fetch-Site, Origin) and pages can't change that."""
        if not personal(p):
            return False
        site = (self.headers.get("Sec-Fetch-Site") or "").lower()
        origin = self.headers.get("Origin")
        bad = site == "cross-site"
        if not bad and origin is not None and site != "same-origin":
            host = (self.headers.get("X-Forwarded-Host") or self.headers.get("Host") or "").split(",")[0].strip().lower()
            bad = urllib.parse.urlsplit(origin).netloc.lower() != host
        if bad:
            log("http", "refused a request from another site to %s (%s)" % (p[:40], (origin or site)[:60]), every=60)
            self.close_connection = True
            self.send(403, {"error": "Not allowed from another web site"})
        return bad

    def over_limit(self, p):
        """429 when one visitor sends too much, 503 when the server is full of viewers."""
        if p.startswith("/companion") or p.endswith("/api/p/health") or re.match(r"/(vi|vi_webp|ggpht|sb)/", p):
            return False
        ip = self.client_ip()
        stat("visitors", ip)
        if not rate_ok(ip):
            self.send(429, {"error": "Too many requests. Please slow down a little"})
            return True
        if ("/api/v1/videos/" in p or "/live/" in p) and not viewer_admit(ip):
            self.send(503, {"error": "This server is busy right now. Please try again in a few minutes"})
            return True
        return False

    def admin_password(self):
        """the settings password the page sends (X-Admin-Password, percent-encoded so any letters pass)"""
        return urllib.parse.unquote(self.headers.get("X-Admin-Password") or "")[:200] or None

    def cookie_value(self, name):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == name:
                return v
        return ""

    _mine = None                 # (user, token) of this browser's session cookie, when it is good

    def cookie_user(self):
        """the account this request is signed in to, or None; self._gen: the session generation it signed in with"""
        self._gen = self._mine = None
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE:
                user = self._session_user(v)
                self._mine = (user, v) if user else None
                return user
        a = self.headers.get("Authorization") or ""
        if a[:7].lower() == "bearer ":          # an app signed in through the browser (app_pair_*)
            return self._session_user(a[7:].strip())
        user = self.basic_user()
        self._gen = self._basic_gen if user else None
        return user

    def people(self):
        """everyone signed in in this browser, [(user, token)]: the one in use too"""
        out = people_read(self.cookie_value(PEOPLE_COOKIE))
        if self._mine and self._mine[0] not in dict(out):
            out.append(self._mine)
        return out

    def session_line(self, name, value, max_age):
        flags = "HttpOnly; Secure; SameSite=Lax" if self.secure() else "HttpOnly; SameSite=Lax"
        value = "".join(c for c in value if c in "abcdefghijklmnopqrstuvwxyz0123456789_.~")
        return f"{name}={value}; Path=/; Max-Age={int(max_age) if value else 0}; {flags}"

    def people_lines(self, people, guest=False):
        """the Set-Cookie line that keeps these people; none when it is one person and always was.
        guest: nobody of them is in use now (HT_GUESTS), so even one has to be kept there"""
        value = "~".join(tok for _, tok in people[-PEOPLE_MAX:]) if len(people) > 1 or (guest and people) else ""
        if not value and not self.cookie_value(PEOPLE_COOKIE):
            return ()
        return (self.session_line(PEOPLE_COOKIE, value, SESSION_DAYS * 86400),)

    def people_sign_in(self, token):
        """the lines for a new sign-in: added to who is here when the page asked for that, else in place of the one in use"""
        user, now = session_user(token), self._mine and self._mine[0]
        add = self.cookie_value(ADD_COOKIE) == "1"
        people = [(u, t) for u, t in self.people() if u != user and (add or u != now)]
        lines = self.people_lines(people + [(user, token)] if user else people)
        return lines + ((f"{ADD_COOKIE}=; Path=/api/p/auth; Max-Age=0",) if add else ())

    def send_signed_out(self, d):
        """the account in use leaves this browser. The others signed in here stay: the answer names one of them, in use
        until the page has asked who it is"""
        left = [(u, t) for u, t in self.people() if not self._mine or u != self._mine[0]]
        if not left:
            return self.send_cookie(200, d, "", 0, also=self.people_lines([]))
        return self.send_cookie(200, {**d, "user": left[0][0]}, left[0][1], SESSION_DAYS * 86400, also=self.people_lines(left))

    def _session_user(self, token):
        user = session_user(token)
        if user:
            self._gen = token.split(".")[2]       # the one session_user has just found current
        return user

    def basic_user(self):
        """The apps sign in with the account's name and password on every request (Authorization: Basic)"""
        a = self.headers.get("Authorization") or ""
        if not (base.ACCOUNTS and not oidc.OIDC_ONLY and a[:6].lower() == "basic "):
            return None
        try:
            user, _, pw = base64.b64decode(a[6:].strip()).decode().partition(":")
        except Exception:
            return None
        if not hasattr(self, "_basic"):           # asked several times a request: one try against the limit
            # the generation read before the password is checked: a change in between makes it old, never new
            self._basic_gen = str((jload(USERS, {}).get(user.strip().lower()) or {}).get("gen", 1))
            got = basic_account(user, pw, self.client_ip())
            self._held_off = got == ""
            self._basic = got or None
        return self._basic

    def ask_sign_in(self):
        """401, or 429 when the app's password wasn't even looked at: "wrong password" would be untrue then"""
        if getattr(self, "_held_off", False):
            return self.send(429, {"error": "Too many attempts. Please wait a few minutes"})
        return self.send(401, {"error": "Please sign in"})
