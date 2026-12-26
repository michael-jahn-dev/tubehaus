import { $t } from "./i18n.js";
import { $, $$, esc, icon, toast, modeReady, leaving, ME, PEOPLE, GUEST, GUESTS_OK } from "./util.js";
import { face, GUEST_ID } from "./faces.js";
const AWAY = 2 * 36e5;
const ASKED = "yt.whoAsked", MUST = "yt.whoMust";
const ASK = "yt.whoAsk", WHO = "yt.who", OF = "yt.of:";
const MINE = [
  "sh",
  "srHideSugg",
  "blockedCh",
  "blockedUp",
  "hidden",
  "hiddenUp",
  "bellSeen",
  "bellRead",
  "subsGroup",
  "party.name",
  "music.queue",
  "music.at",
  "music.tab",
  "music.recent",
  "music.likes",
  "music.opened",
  "music.searches"
].map((k) => "yt." + k);
const session = {
  get: (k) => {
    try {
      return sessionStorage.getItem(k);
    } catch (e) {
      return null;
    }
  },
  set: (k, v) => {
    try {
      if (v == null) sessionStorage.removeItem(k);
      else sessionStorage.setItem(k, v);
    } catch (e) {
    }
  }
};
const kept = {
  get: (k) => {
    try {
      return localStorage.getItem(k);
    } catch (e) {
      return null;
    }
  },
  set: (k, v) => {
    try {
      if (v == null) localStorage.removeItem(k);
      else localStorage.setItem(k, v);
      return true;
    } catch (e) {
      return false;
    }
  }
};
const onTV = () => document.documentElement.classList.contains("tv");
let stopAll = () => {
}, pauseAll = () => {
};
const me = () => ME || (GUEST && PEOPLE.length ? GUEST_ID : "");
const everyone = () => [...PEOPLE.length ? PEOPLE : [ME], ...GUESTS_OK ? [GUEST_ID] : []];
const nameOf = (p) => p === GUEST_ID ? $t("손님") : p;
const plus = `<span class="face plus" aria-hidden="true">${icon("add")}</span>`;
function handOver(to) {
  const from = kept.get(WHO);
  if (from === to) return false;
  if (!kept.set(WHO, to)) return false;
  if (!from) return false;
  const old = {};
  for (const k of MINE) {
    const v = kept.get(k);
    if (v != null) old[k] = v;
  }
  let mine = {};
  try {
    mine = JSON.parse(kept.get(OF + to) || "{}") || {};
  } catch (e) {
  }
  if (Object.keys(old).length && !kept.set(OF + from, JSON.stringify(old))) return false;
  for (const k of MINE) kept.set(k, typeof mine[k] === "string" ? mine[k] : null);
  kept.set(OF + to, null);
  return Object.keys(old).length + Object.keys(mine).length > 0;
}
function leave(to) {
  leaving.on = true;
  location.replace(to);
}
let busy = false;
async function switchTo(user) {
  if (user === me()) return closeWho();
  if (busy) return;
  busy = true;
  stopAll();
  let st = 0;
  try {
    st = (await fetch("/api/p/auth/switch", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(user === GUEST_ID ? { guest: true } : { user })
    })).status;
  } catch (e) {
  }
  busy = false;
  if (st === 404 && user !== GUEST_ID) return addAccount();
  if (st !== 200) return toast($t("연결이 끊겼어요. 다시 연결하는 중…"));
  leaving.on = true;
  handOver(user);
  try {
    sessionStorage.clear();
  } catch (e) {
  }
  session.set(ASKED, "1");
  leave("/");
}
function addAccount() {
  stopAll();
  document.cookie = "th_add=1; Path=/api/p/auth; Max-Age=900; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");
  location.href = "/login?add=1&r=%2F" + (who ? "&who=" + (canClose ? 2 : 1) : "");
}
function signedOut(d, to = "/login") {
  if (d && d.user) {
    session.set(MUST, "1");
    to = "/";
  }
  leave(to);
}
let who = null, canClose = false, before = null;
const whoOpen = () => !!who;
function whoBack() {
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
function openWho({ cancel = true } = {}) {
  if (who) return;
  canClose = cancel;
  before = document.activeElement === document.body ? null : document.activeElement;
  who = document.createElement("div");
  who.id = "who";
  who.setAttribute("role", "dialog");
  who.setAttribute("aria-modal", "true");
  who.setAttribute("aria-labelledby", "whoT");
  who.innerHTML = `<h1 id="whoT">${$t("누가 볼까요?")}</h1><div class="who-row">${everyone().map((p) => `<button data-u="${esc(p)}">${face(p)}<span class="nm" dir="auto">${esc(nameOf(p))}</span></button>`).join("")}<button data-add>${plus}<span class="nm">${$t("계정 추가")}</span></button></div>`;
  $$("[data-u]", who).forEach((b) => b.onclick = () => switchTo(b.dataset.u));
  $("[data-add]", who).onclick = addAccount;
  who.addEventListener("mousedown", (e) => {
    if (!e.target.closest("button")) e.preventDefault();
  });
  document.body.append(who);
  document.body.classList.add("who-open");
  document.documentElement.classList.remove("who-wait");
  ($$("[data-u]", who).find((b) => b.dataset.u === me()) || $("button", who)).focus();
}
addEventListener("keydown", (e) => {
  var _a;
  if (!who) return;
  e.stopImmediatePropagation();
  const bs = $$("button", who), i = bs.indexOf(document.activeElement);
  const go = (n) => {
    e.preventDefault();
    bs[Math.max(0, Math.min(bs.length - 1, n))].focus();
  };
  const rtl = document.documentElement.dir === "rtl" ? -1 : 1;
  if (e.key === "ArrowRight") go(i + rtl);
  else if (e.key === "ArrowLeft") go(i - rtl);
  else if (e.key === "ArrowUp" || e.key === "ArrowDown") {
    const c = (b) => {
      const r = b.getBoundingClientRect();
      return [r.left + r.width / 2, r.top];
    };
    const [x, y] = c(bs[Math.max(0, i)]), down = e.key === "ArrowDown";
    const next = bs.filter((b) => down ? c(b)[1] > y + 8 : c(b)[1] < y - 8).sort((a, b) => Math.abs(c(a)[1] - y) - Math.abs(c(b)[1] - y) || Math.abs(c(a)[0] - x) - Math.abs(c(b)[0] - x))[0];
    go(next ? bs.indexOf(next) : i);
  } else if (e.key === "Tab") {
    e.preventDefault();
    bs[(i + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus();
  } else if (e.key === "Escape") {
    e.preventDefault();
    if (canClose) closeWho();
  } else if (e.repeat) e.preventDefault();
  else if (e.key === "Accept" || e.key === "Select") {
    e.preventDefault();
    (_a = bs[i]) == null ? void 0 : _a.click();
  }
}, true);
const peopleMenu = () => !me() ? "" : everyone().map((p) => `<div class="mi" data-a="${p === me() ? "you" : "who:" + esc(p)}"${p === me() ? ' aria-current="true"' : ""}>${face(p, p === me() ? "on" : "")}<span dir="auto">${esc(nameOf(p))}</span>${p === me() ? icon("check", "chk") : ""}</div>`).join("") + `<div class="mi" data-a="who-add">${plus}<span>${$t("계정 추가")}</span></div><hr>`;
function initPeople({ stop, pause }) {
  stopAll = stop;
  pauseAll = pause;
  modeReady.then(() => {
    const now = me(), many = PEOPLE.length > 1 || now === GUEST_ID;
    if (!now) {
      if (onTV()) import("./tvhome.js").then((m) => m.railMenu());
      return closeWho();
    }
    if (handOver(now)) {
      leaving.on = true;
      return location.reload();
    }
    addEventListener("storage", (e) => {
      if (e.key === WHO && e.newValue && e.newValue !== now) {
        leaving.on = true;
        location.reload();
      }
    });
    const a = $("#acct span");
    if (a) a.outerHTML = face(now);
    else $("#acct").innerHTML = face(now);
    $("#acct").setAttribute("aria-label", $t("계정") + ": " + nameOf(now));
    kept.set(ASK, many && onTV() ? "1" : null);
    const must = session.get(MUST);
    session.set(MUST, null);
    const asked = session.get(ASKED);
    session.set(ASKED, "1");
    if (must || many && onTV() && !asked && location.pathname !== "/watch") openWho({ cancel: must === "2" });
    else closeWho();
    if (!onTV()) return;
    import("./tvhome.js").then((m) => m.railPerson(face(now), nameOf(now)));
    if (!many) return;
    let beat = Date.now(), hidden = 0;
    const back = () => {
      const now2 = Date.now(), away = now2 - (hidden || beat);
      beat = now2;
      if (document.hidden) return;
      hidden = 0;
      if (away < AWAY) return;
      pauseAll();
      if (who) canClose = false;
      else openWho({ cancel: false });
    };
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) hidden = Date.now();
      else back();
    });
    setInterval(back, 3e4);
  }).catch(() => closeWho());
}
export {
  addAccount,
  initPeople,
  openWho,
  peopleMenu,
  signedOut,
  switchTo,
  whoBack,
  whoOpen
};
