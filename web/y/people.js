// Several people signed in in one browser, a shared TV above all: "Who's watching?" when the TV app starts, and
// switching from the account menu. The sessions are HttpOnly cookies (server/parts/accounts.py, PEOPLE_COOKIE), so
// this page only knows the names. When it asks (the way the apps do, #671): on a TV as it opens, and after it was
// away for more than two hours; never while it stays open, never with one person, never by itself on a computer.
import { $t } from "./i18n.js";
import { $, $$, esc, icon, toast, modeReady, leaving, ME, PEOPLE, GUEST, GUESTS_OK } from "./util.js";
import { face, GUEST_ID } from "./faces.js";

const AWAY = 2 * 3600e3;
const ASKED = "yt.whoAsked", MUST = "yt.whoMust";        // sessionStorage: already asked in this run / signed out, so ask
const ASK = "yt.whoAsk", WHO = "yt.who", OF = "yt.of:";  // localStorage: ask at the next start / whose things these are / put by
// what this browser keeps for a person (the settings are the device's and stay)
const MINE = ["sh", "srHideSugg", "blockedCh", "blockedUp", "hidden", "hiddenUp", "bellSeen", "bellRead", "subsGroup", "party.name",
  "music.queue", "music.at", "music.tab", "music.recent", "music.likes", "music.opened", "music.searches"].map((k) => "yt." + k);

const session = {
  get: (k) => { try { return sessionStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { if (v == null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch { } },
};
const kept = {
  get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); return true; } catch { return false; } },
};
const onTV = () => document.documentElement.classList.contains("tv");
let stopAll = () => { }, pauseAll = () => { };           // stops what plays and saves where it was / only pauses it (main.js)

/** who is using this browser: an account, the guest beside the accounts here, or "" (no accounts, or only guests) */
const me = () => ME || (GUEST && PEOPLE.length ? GUEST_ID : "");
const everyone = () => [...(PEOPLE.length ? PEOPLE : [ME]), ...(GUESTS_OK ? [GUEST_ID] : [])];
const nameOf = (p) => (p === GUEST_ID ? $t("손님") : p);
const plus = `<span class="face plus" aria-hidden="true">${icon("add")}</span>`;

// ---------------------------------------------------------------- switching
// this browser's own things (searches, hidden videos, the music queue) go with the person: put by for whoever they
// belong to, and the ones of who is signed in now taken out. True: something changed, so the page has to load again
function handOver(to) {
  const from = kept.get(WHO);
  if (from === to) return false;
  if (!kept.set(WHO, to)) return false;                  // nothing can be kept here: leave it all as it is
  if (!from) return false;                               // the first time: what is here is theirs
  const old = {};
  for (const k of MINE) { const v = kept.get(k); if (v != null) old[k] = v; }
  let mine = {};
  try { mine = JSON.parse(kept.get(OF + to) || "{}") || {}; } catch { }
  if (Object.keys(old).length && !kept.set(OF + from, JSON.stringify(old))) return false;
  for (const k of MINE) kept.set(k, typeof mine[k] === "string" ? mine[k] : null);
  kept.set(OF + to, null);
  return Object.keys(old).length + Object.keys(mine).length > 0;
}
// from here on this page saves nothing more: the cookie is already the other person's
function leave(to) {
  leaving.on = true;
  location.replace(to);
}
let busy = false;
export async function switchTo(user) {
  if (user === me()) return closeWho();
  if (busy) return;
  busy = true;
  stopAll();
  let st = 0;
  try {
    st = (await fetch("/api/p/auth/switch", { method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify(user === GUEST_ID ? { guest: true } : { user }) })).status;
  } catch { }
  busy = false;
  if (st === 404 && user !== GUEST_ID) return addAccount();                   // signed out meanwhile: sign in again
  if (st !== 200) return toast($t("연결이 끊겼어요. 다시 연결하는 중…"));
  leaving.on = true;
  handOver(user);
  try { sessionStorage.clear(); } catch { }              // the queue, the scroll positions, incognito
  session.set(ASKED, "1");
  leave("/");
}
export function addAccount() {
  stopAll();
  // the server adds the next sign-in to who is here instead of replacing them (auth.html takes this back on Cancel)
  document.cookie = "th_add=1; Path=/api/p/auth; Max-Age=900; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");
  // from "Who's watching?" Cancel leads back to it, not on as whoever was last (1: it has to be answered, 2: it can be closed)
  location.href = "/login?add=1&r=%2F" + (who ? "&who=" + (canClose ? 2 : 1) : "");
}
/** after signing out: the server's answer names who is still signed in here, if anyone */
export function signedOut(d, to = "/login") {
  if (d && d.user) { session.set(MUST, "1"); to = "/"; }
  leave(to);
}

// ---------------------------------------------------------------- who's watching?
let who = null, canClose = false, before = null;
export const whoOpen = () => !!who;
/** Back on the remote: "exit" when there is nothing behind the question */
export function whoBack() {
  if (!canClose) return "exit";
  closeWho();
  return "ok";
}
function closeWho() {
  document.documentElement.classList.remove("who-wait");
  if (!who) return;
  who.remove();
  who = null;
  document.body.classList.remove("who-open");
  if (before && document.contains(before)) before.focus({ preventScroll: true });
  before = null;
}
export function openWho({ cancel = true } = {}) {
  if (who) return;
  canClose = cancel;
  before = document.activeElement === document.body ? null : document.activeElement;
  who = document.createElement("div");
  who.id = "who";
  who.setAttribute("role", "dialog");
  who.setAttribute("aria-modal", "true");
  who.setAttribute("aria-labelledby", "whoT");
  who.innerHTML = `<h1 id="whoT">${$t("누가 볼까요?")}</h1><div class="who-row">${everyone().map((p) =>
    `<button data-u="${esc(p)}">${face(p)}<span class="nm" dir="auto">${esc(nameOf(p))}</span></button>`).join("")}<button data-add>${plus}<span class="nm">${$t("계정 추가")}</span></button></div>`;
  $$("[data-u]", who).forEach((b) => (b.onclick = () => switchTo(b.dataset.u)));
  $("[data-add]", who).onclick = addAccount;
  who.addEventListener("mousedown", (e) => { if (!e.target.closest("button")) e.preventDefault(); });   // the focus stays on a person
  document.body.append(who);
  document.body.classList.add("who-open");
  document.documentElement.classList.remove("who-wait");
  ($$("[data-u]", who).find((b) => b.dataset.u === me()) || $("button", who)).focus();
}
// while it is open the keys are its own. On a TV, tv.js has already seen to Back
addEventListener("keydown", (e) => {
  if (!who) return;
  e.stopImmediatePropagation();
  const bs = $$("button", who), i = bs.indexOf(document.activeElement);
  const go = (n) => { e.preventDefault(); bs[Math.max(0, Math.min(bs.length - 1, n))].focus(); };
  const rtl = document.documentElement.dir === "rtl" ? -1 : 1;
  if (e.key === "ArrowRight") go(i + rtl);
  else if (e.key === "ArrowLeft") go(i - rtl);
  else if (e.key === "ArrowUp" || e.key === "ArrowDown") {      // many people stand in more than one row
    const c = (b) => { const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top]; };
    const [x, y] = c(bs[Math.max(0, i)]), down = e.key === "ArrowDown";
    const next = bs.filter((b) => (down ? c(b)[1] > y + 8 : c(b)[1] < y - 8))
      .sort((a, b) => Math.abs(c(a)[1] - y) - Math.abs(c(b)[1] - y) || Math.abs(c(a)[0] - x) - Math.abs(c(b)[0] - x))[0];
    go(next ? bs.indexOf(next) : i);
  } else if (e.key === "Tab") { e.preventDefault(); bs[(i + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus(); }
  else if (e.key === "Escape") { e.preventDefault(); if (canClose) closeWho(); }
  else if (e.repeat) e.preventDefault();                 // OK still held from the press that opened it
  else if (e.key === "Accept" || e.key === "Select") { e.preventDefault(); bs[i]?.click(); }
}, true);

// ---------------------------------------------------------------- start
/** the account menu's upper part: who is signed in here, and one more ("" without accounts) */
export const peopleMenu = () => !me() ? "" : everyone().map((p) =>
  `<div class="mi" data-a="${p === me() ? "you" : "who:" + esc(p)}"${p === me() ? ' aria-current="true"' : ""}>${face(p, p === me() ? "on" : "")}<span dir="auto">${esc(nameOf(p))}</span>${p === me() ? icon("check", "chk") : ""}</div>`).join("") +
  `<div class="mi" data-a="who-add">${plus}<span>${$t("계정 추가")}</span></div><hr>`;

export function initPeople({ stop, pause }) {
  stopAll = stop;
  pauseAll = pause;
  modeReady.then(() => {
    const now = me(), many = PEOPLE.length > 1 || now === GUEST_ID;    // after a guest it is asked, with one account too
    if (!now) { if (onTV()) import("./tvhome.js").then((m) => m.railMenu()); return closeWho(); }
    if (handOver(now)) { leaving.on = true; return location.reload(); }   // someone else signed in: their searches, queue and so on
    addEventListener("storage", (e) => { if (e.key === WHO && e.newValue && e.newValue !== now) { leaving.on = true; location.reload(); } });
    const a = $("#acct span");
    if (a) a.outerHTML = face(now); else $("#acct").innerHTML = face(now);
    $("#acct").setAttribute("aria-label", $t("계정") + ": " + nameOf(now));
    kept.set(ASK, many && onTV() ? "1" : null);
    const must = session.get(MUST);
    session.set(MUST, null);
    const asked = session.get(ASKED);
    session.set(ASKED, "1");
    if (must || (many && onTV() && !asked && location.pathname !== "/watch")) openWho({ cancel: must === "2" });
    else closeWho();
    if (!onTV()) return;
    import("./tvhome.js").then((m) => m.railPerson(face(now), nameOf(now)));
    if (!many) return;
    // away for long: hidden (another app, the home screen), or the whole TV asleep (no beat came through)
    let beat = Date.now(), hidden = 0;
    const back = () => {
      const now = Date.now(), away = now - (hidden || beat);
      beat = now;
      if (document.hidden) return;
      hidden = 0;
      if (away < AWAY) return;
      pauseAll();
      if (who) canClose = false; else openWho({ cancel: false });
    };
    document.addEventListener("visibilitychange", () => { if (document.hidden) hidden = Date.now(); else back(); });
    setInterval(back, 30000);
  }).catch(() => closeWho());
}
