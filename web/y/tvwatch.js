// The watch page on a TV: the player's own bar for a remote (large buttons with their names, the timeline to seek on),
// and the details beside the playing video: channel, subscribe, like, save, and description, comments, chapters and
// related videos to go through. Only the arrows, OK and Back are needed. tv.js hands every key on the watch page here.
import { $t, LOCALE } from "./i18n.js";
import { $, $$, esc, icon, settings, fmtTime, fmtViews, fmtCount, ago, epoch, pickThumb, safeHtml, linkify, parseT } from "./util.js";
import { NO_SPEED } from "./player.js";
import { player, avatar, subBtn, saveDialog, fillProgress } from "./core.js";
import { W, vote, fillOwner, renderComments, relatedCards } from "./watch.js";

const STAY = 5000;             // how long the bar stays after the last key
const root = () => player.root;
let bar = null, prog = null, lastKey = 0, menuFrom = null;

// ---------------------------------------------------------------- the bar
const btn = (id, ic, label = "", title = label) => `<button data-b="${id}" title="${title}" aria-label="${title}">${icon(ic)}${label ? `<span>${label}</span>` : ""}</button>`;
const buttons = () => $$("button", bar).filter((b) => b.offsetParent);
const by = (id) => bar.querySelector(`[data-b="${id}"]`);
export const inTvBar = () => !!bar && (bar.contains(document.activeElement) || document.activeElement === prog);

function buildBar() {
  const bottom = player.q(".ytp-bottom");
  prog = player.q(".ytp-prog");
  prog.tabIndex = -1;
  const head = document.createElement("div");
  head.className = "tvb-h";
  head.innerHTML = `<div class="tvb-t" dir="auto"></div><div class="tvb-by" dir="auto"></div>`;
  prog.before(head);
  const tm = document.createElement("div");
  tm.className = "tvb-tm";
  tm.append(player.q(".t-cur"), player.q(".t-dur"));
  bar = document.createElement("div");
  bar.className = "tvb";
  bar.innerHTML = btn("prev", "prev", "", $t("이전 (Shift+P)")) + btn("play", "play", "", $t("재생")) + btn("next", "next", "", $t("다음 영상")) + `<i class="gap"></i>` +
    btn("cc", "cc", $t("자막")) + btn("quality", "tune", $t("화질")) + btn("speed", "speed", $t("속도")) + btn("like", "like", $t("좋아요")) +
    btn("more", "moreh", "", $t("더 보기")) + btn("details", "chat", $t("자세히"));
  bar.querySelector('[data-b="next"]').after(player.q(".ytp-livebadge"));
  const hint = document.createElement("div");
  hint.className = "tvb-hint";
  hint.innerHTML = `${icon("down")}<span>${$t("설명 · 댓글 · 채널")}</span>`;
  prog.after(tm, bar, hint);
  bar.addEventListener("click", (e) => {
    e.stopPropagation();
    const b = e.target.closest("[data-b]");
    if (b) press(b.dataset.b);
  });
  hint.addEventListener("click", (e) => { e.stopPropagation(); openDetails(); });
}
function press(id) {
  if (id === "prev") player.on.prev?.();
  if (id === "next") player.on.next?.();
  if (id === "play") player.toggle();
  if (id === "like") player.on.vote?.("likes");
  if (id === "details") openDetails();
  if (id === "cc" || id === "quality" || id === "speed" || id === "more") { menuFrom = id; player.openMenu(id === "more" ? "main" : id); }
}
/** the button an open menu came from gets the focus back */
function menuClosed() {
  const b = bar && menuFrom && by(menuFrom);
  menuFrom = null;
  lastKey = Date.now();
  if (b && b.offsetParent) b.focus({ preventScroll: true }); else root().focus({ preventScroll: true });
}
// what the buttons show, whenever the player draws its own. Only what changed is touched
function paint() {
  if (!bar) return;
  const v = player.video, i = player.info;
  const set = (el, html) => { if (el.dataset.h !== html) { el.dataset.h = html; el.innerHTML = html; } };
  const show = (id, on) => by(id).classList.toggle("off", !on);
  const held = document.activeElement;
  set(by("play"), icon(player.ended ? "replay" : v.paused ? "play" : "pause"));
  show("prev", player.hasPrev);
  show("next", player.next);
  show("cc", i && player.captionList().length);
  show("quality", i && !player.native && player.tracks().length);
  show("speed", !player.live && !NO_SPEED);
  const voted = root().classList.contains("vote");
  show("like", voted);
  by("like").classList.toggle("on", W.vote === "likes");
  by("cc").classList.toggle("on", !!player.capTrack);
  if (bar.contains(held) && !held.offsetParent) by("play").focus({ preventScroll: true });
  if (i) {
    set(root().querySelector(".tvb-t"), titleHtml(i));
    set(root().querySelector(".tvb-by"), [esc(i.author || ""), i.liveNow ? "" : fmtViews(i.viewCount), epoch(i.published) && !i.liveNow ? esc(ago(i.published)) : ""].filter(Boolean).join(" · "));
  }
  if (D) $$("[data-vote]", D.el).forEach((b) => { b.classList.toggle("on", b.dataset.vote === W.vote); b.setAttribute("aria-pressed", b.dataset.vote === W.vote); });
}
function showBar(focus = "play") {
  lastKey = Date.now();
  paint();
  player.showCtl();
  if (focus) by(focus).focus({ preventScroll: true });
}
export function hideBar() {
  scrubEnd(false);
  root().focus({ preventScroll: true });
  clearTimeout(player.hideT);
  root().classList.remove("ctl");
}

// ---------------------------------------------------------------- seeking on the timeline
// each press moves the mark (faster while held); the video jumps there once it rests, not at every step
let scrubTimer = 0, steps = 0;
function scrubBy(dir, repeat) {
  const [lo, hi] = player.range();
  if (!(hi > lo)) return;
  steps = repeat ? steps + 1 : 0;
  const by_ = steps > 20 ? 60 : steps > 6 ? 30 : 10;
  const t = Math.max(lo, Math.min(hi - 1, (player.scrubT ?? player.video.currentTime) + dir * by_));
  player.scrubbing = true;
  root().classList.add("scrubbing");
  player.scrubT = t;
  const r = prog.getBoundingClientRect();
  prog.dispatchEvent(new PointerEvent("pointermove", { clientX: r.left + ((t - lo) / (hi - lo)) * r.width }));   // the preview picture and the time above it
  const cur = root().querySelector(".t-cur");
  if (!player.live) cur.textContent = fmtTime(t);
  clearTimeout(scrubTimer);
  scrubTimer = setTimeout(() => scrubEnd(true), 700);
}
/** true: there was something to end */
export function scrubEnd(jump) {
  clearTimeout(scrubTimer);
  if (!player.scrubbing) return false;
  const t = player.scrubT;
  player.scrubbing = false;
  player.scrubT = null;
  player.hoverT = null;
  root().classList.remove("scrubbing");
  player.q(".ytp-scrubimg").style.display = "none";     // the large preview: shown by its own style, over the video
  player.q(".ytp-tip").classList.remove("show");
  if (jump && t != null) player.seek(t);
  return true;
}

// ---------------------------------------------------------------- the details
let D = null;                  // { el, tab, id, side }: side is where the focus last was on the left
export const detailsOpen = () => !!D;

/** a new element for every title: DeArrow and "Translate titles" (Settings) look at those, as at the ordinary page's heading */
const titleHtml = (i) => `<span data-da-vid="${esc(i.videoId || W.id || "")}">${esc(i.title || "")}</span>`;
const left = () => {
  const i = W.info, v = W.v, av = pickThumb(i.authorThumbnails, 176);
  // "92.8K subscribers", or already in the app's language ("92.800 Abonnenten")
  const n = i.subCountText && i.subCountText !== "-" ? i.subCountText.trim() : "", word = $t("구독자 {0}명", "").trim();
  const subs = !n || n.includes(word) ? n : $t("구독자 {0}명", n.replace(/subscribers?/i, "").trim());
  return `<h1 dir="auto">${titleHtml(i)}</h1>
    <div class="m">${[i.liveNow ? $t("{0}명 시청 중", fmtCount(i.viewCount)) : fmtViews(i.viewCount), epoch(i.published) ? esc(ago(i.published)) : ""].filter(Boolean).join(" · ")}</div>
    <div class="w-owner"><a href="/channel/${esc(i.authorId)}" data-nav class="ch" data-l>${avatar(av, "md")}<span class="w-ch"><b dir="auto">${esc(i.author)}</b><span class="s">${esc(subs)}</span></span></a>
      ${subBtn(i.authorId, i.author, av)}
      <button class="b" data-vote="likes" title="${$t("좋아요")}">${icon("like")}<span>${i.likeCount ? fmtCount(i.likeCount) : ""}</span></button>
      <button class="b" data-vote="dislikes" title="${$t("싫어요")}">${icon("dislike")}</button>
      <button class="b" data-save title="${$t("저장")}">${icon("save")}</button></div>`;
};
const tabList = () => [["info", $t("정보")],
  !settings.hideComments && !W.info.liveNow && ["comments", $t("댓글")],
  player.chapters.length && ["chapters", $t("챕터")],
  !settings.calm && (W.related.length || W.lists.length) && ["related", $t("관련 콘텐츠")]].filter(Boolean);

function paintLeft() {
  const el = $(".tvd-l", D.el), at = $$("a, button", el).indexOf(document.activeElement);
  el.innerHTML = left();
  if (at >= 0) $$("a, button", el)[at]?.focus({ preventScroll: true });
  if (!pickThumb(W.info.authorThumbnails, 88) || !W.info.subCountText || W.info.subCountText === "-") fillOwner(el, W.info);
  paint();
}
function paintTabs() {
  const el = $(".tvd-tabs", D.el), focused = el.contains(document.activeElement);
  el.innerHTML = tabList().map(([k, l]) => `<button data-tab="${k}"${k === D.tab ? ' class="on"' : ""}>${l}</button>`).join("");
  if (focused) tabBtn()?.focus({ preventScroll: true });
}
const tabBtn = () => $(`.tvd-tabs [data-tab="${D.tab}"]`, D.el) || $(".tvd-tabs button", D.el);
const pane = () => $(`.tvd-p[data-p="${D.tab}"]`, D.el);

export function openDetails() {
  if (D || !W.info || !W.v || W.id !== player.info?.videoId) return;
  scrubEnd(false);
  const el = document.createElement("section");
  el.id = "tvd";
  el.innerHTML = `<div class="tvd-l"></div><div class="tvd-r"><div class="tvd-tabs"></div><div class="tvd-ps"></div></div>`;
  document.body.append(el);
  D = { el, tab: "info", id: W.id, side: null };
  document.body.classList.add("tvdet");
  player.closeMenu();
  player.showCtl(true);                       // keeps the thin line under the picture moving
  paintLeft();
  paintTabs();
  showTab("info");
  tabBtn().focus({ preventScroll: true });
  el.addEventListener("click", (e) => {
    const t = e.target.closest("[data-tab]");
    if (t) { showTab(t.dataset.tab); return; }
    const s = e.target.closest("[data-seek]");
    if (s) { player.seek(+s.dataset.seek); return; }
    const a = e.target.closest("a[href]");
    if (a) {                                    // a time in the description: there, in this video
      const u = new URL(a.href, location.origin);
      if (u.origin === location.origin && u.searchParams.get("v") === W.id && u.searchParams.get("t")) {
        e.preventDefault(); e.stopPropagation();
        player.seek(parseT(u.searchParams.get("t").replace(/s$/, "")));
      }
      return;
    }
    const v = e.target.closest("[data-vote]");
    if (v) { vote(W.v, v.dataset.vote); return; }
    if (e.target.closest("[data-save]")) { saveDialog(W.v); return; }
    const c = e.target.closest(".cm");             // the pointer of an LG remote
    if (c && !e.target.closest("button")) openComment(c);
  });
}
export function closeDetails() {
  if (!D) return;
  clearTimeout(tabTimer);
  D.el.remove();
  D = null;
  document.body.classList.remove("tvdet");
  hideBar();
}
function showTab(k) {
  D.tab = k;
  $$(".tvd-tabs button", D.el).forEach((b) => b.classList.toggle("on", b.dataset.tab === k));
  let p = pane();
  if (!p) {
    p = document.createElement("div");
    p.className = "tvd-p";
    p.dataset.p = k;
    $(".tvd-ps", D.el).append(p);
    fill(p, k);
  }
  $$(".tvd-p", D.el).forEach((x) => { x.hidden = x !== p; });
}
function fill(p, k) {
  const i = W.info;
  if (k === "info") {
    const pub = epoch(i.published) ? new Date(epoch(i.published) * 1000).toLocaleDateString(LOCALE) : "";
    const text = i.descriptionHtml ? safeHtml(i.descriptionHtml.replace(/\n/g, "<br>")) : linkify(i.description || "");
    p.innerHTML = `<div class="txt" data-i tabindex="-1">${pub ? `<p class="dt">${esc(pub)}</p>` : ""}${text.trim() || esc($t("설명이 없어요"))}</div>`;
  }
  if (k === "comments") renderComments(null, i, "top", p);
  if (k === "chapters") p.innerHTML = player.chapters.map((c) => `<button data-i data-seek="${c.start}"><i>${fmtTime(c.start)}</i><span dir="auto">${esc(c.title)}</span></button>`).join("");
  if (k === "related") { p.innerHTML = relatedCards(W.related, W.lists); fillProgress(p); }
}
// the full answer about the video came after the quick one (watch.js)
addEventListener("watchinfo", () => {
  if (!D || D.id !== W.id) return;
  paintLeft();
  paintTabs();
  for (const k of ["info", "related"]) {
    const p = $(`.tvd-p[data-p="${k}"]`, D.el);
    if (p && !p.contains(document.activeElement)) fill(p, k);
  }
});

const items = () => $$({ comments: ".cm", related: ".card .th" }[D.tab] || "[data-i]", pane()).filter((x) => x.offsetParent);
function go(el) {
  if (!el) return;
  if (!el.matches("a, button")) el.tabIndex = -1;
  el.focus({ preventScroll: true });
  if (el.closest(".tvd-p")) (el.closest(".card") || el).scrollIntoView({ block: "nearest" });
}
let tabTimer = 0;
function detailsKey(dir, ok, repeat) {
  const cur = document.activeElement, L = $$(".tvd-l a[data-l], .tvd-l button", D.el).filter((b) => b.offsetParent), T = $$(".tvd-tabs button", D.el);
  const onVideo = cur === root();
  if (ok) {
    if (repeat) return;
    if (onVideo) player.toggle();
    else if (cur.matches(".cm")) openComment(cur);
    else if (D.el.contains(cur) && !cur.matches(".txt")) cur.click();
    return;
  }
  if (onVideo) {
    if (dir === "down") go(D.side && L.includes(D.side) ? D.side : L[1] || L[0]);
    if (dir === "right") go(tabBtn());
    return;
  }
  const li = L.indexOf(cur);
  if (li >= 0) {
    D.side = cur;
    if (dir === "left") go(L[li - 1]);
    if (dir === "right") go(L[li + 1] || tabBtn());
    if (dir === "up") root().focus({ preventScroll: true });
    return;
  }
  const toLeft = () => go(D.side && L.includes(D.side) ? D.side : L[L.length - 1]);
  const ti = T.indexOf(cur);
  if (ti >= 0) {
    if (dir === "down") { clearTimeout(tabTimer); if (cur.dataset.tab !== D.tab) showTab(cur.dataset.tab); go(items()[0]); return; }
    if (dir === "left" && !ti) return toLeft();
    const n = dir === "left" ? T[ti - 1] : dir === "right" ? T[ti + 1] : null;
    if (!n) return;
    go(n);
    clearTimeout(tabTimer);                       // passing over the comments does not load them
    tabTimer = setTimeout(() => { if (D && document.activeElement === n) showTab(n.dataset.tab); }, 180);
    return;
  }
  const p = pane(), I = p ? items() : [], ii = I.indexOf(cur);
  if (ii < 0) return go(tabBtn());                  // the focus got lost (a dialog closed, a list was drawn again)
  if (dir === "left") return toLeft();
  if (dir === "right") return;
  // a text longer than the panel is read by scrolling, before the focus moves on
  const r = cur.getBoundingClientRect(), box = p.getBoundingClientRect(), page = box.height * 0.6;
  if (dir === "down" && r.bottom > box.bottom + 4) return p.scrollBy({ top: Math.min(page, r.bottom - box.bottom + 24) });
  if (dir === "up" && r.top < box.top - 4) return p.scrollBy({ top: -Math.min(page, box.top - r.top + 24) });
  if (dir === "down") { if (I[ii + 1]) go(I[ii + 1]); else p.scrollTo({ top: p.scrollHeight }); return; }   // the end: the next page loads there
  if (I[ii - 1]) go(I[ii - 1]); else { p.scrollTo({ top: 0 }); go(tabBtn()); }
}
// OK on a comment: all of it, then its replies, then folded again
function openComment(c) {
  const b = c.querySelector(".cm-b"), text = b.querySelector(".cm-text"), rep = [...b.children].find((x) => x.matches(".rep-btn"));
  if (text.classList.contains("clamp") && text.scrollHeight > text.clientHeight + 4) { text.classList.remove("clamp"); return; }
  if (rep) { rep.click(); return; }
  text.classList.add("clamp");
}

// ---------------------------------------------------------------- keys
const DIR = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };
/** a key on the watch page (not Back, not with a menu or a dialog open): true when it was for here */
export function watchKey(e) {
  const k = e.key, dir = DIR[k], ok = k === "Enter" || k === "Accept" || k === "Select" || k === " ";
  if (!bar || !(dir || ok) || !player.info || player.mode === "shorts") return false;
  const end = root().querySelector(".ytp-end.show");
  if (end && !D) {                                       // the next video is about to start: now, or not at all
    const bs = [...end.querySelectorAll(".nx-b button")], i = bs.indexOf(document.activeElement);
    if (ok) { if (!e.repeat) (bs[i] || end.querySelector(".go")).click(); }
    else if (dir === "left" || dir === "right") bs[Math.max(0, Math.min(bs.length - 1, i + (dir === "right" ? 1 : -1)))]?.focus({ preventScroll: true });
    else end.querySelector(".go").focus({ preventScroll: true });
    return true;
  }
  if (D) { detailsKey(dir, ok, e.repeat); return true; }
  const cur = document.activeElement;
  lastKey = Date.now();
  if (cur === prog) {
    if (dir === "left" || dir === "right") { player.showCtl(); scrubBy(dir === "left" ? -1 : 1, e.repeat); }
    else if (ok) { if (!e.repeat && !scrubEnd(true)) player.toggle(); }
    else if (dir === "down") { scrubEnd(true); showBar(); }
    else hideBar();
    return true;
  }
  if (bar.contains(cur) && root().classList.contains("ctl")) {
    const bs = buttons(), i = bs.indexOf(cur);
    player.showCtl();
    if (ok) { if (!e.repeat) cur.click(); }
    else if (dir === "left" || dir === "right") bs[Math.max(0, Math.min(bs.length - 1, i + (dir === "right" ? 1 : -1)))]?.focus({ preventScroll: true });
    else if (dir === "up") prog.focus({ preventScroll: true });
    else if (!e.repeat) openDetails();
    return true;
  }
  // only the video
  if (cur !== root()) root().focus({ preventScroll: true });
  if (ok) {
    if (e.repeat) return true;
    const err = root().querySelector(".ytp-err.show button");
    if (err) err.click();
    else if (player.autoMuted) player.unmute();
    else { player.toggle(); showBar(); }
  } else if (dir === "left" || dir === "right") {
    const n = dir === "left" ? -10 : 10;
    player.seek(n, true);
    player.seekFx(Math.sign(n), 10);
  } else if (!e.repeat) showBar();
  return true;
}

/** Back while the next video is announced: not that one */
export function endBack() {
  const c = root().querySelector(".ytp-end.show .cancel");
  if (!c || D) return false;
  c.click();
  return true;
}

export function initTvWatch() {
  buildBar();
  const showEnd = player.showEnd.bind(player);
  player.showEnd = (next, s, onGo, onCancel) => {
    showEnd(next, s, onGo, () => { onCancel?.(); root().focus({ preventScroll: true }); showBar(); });
    const pic = root().querySelector(".ytp-end .nx-card img");
    if (pic && next) {
      pic.onerror = () => { pic.onerror = null; pic.src = `/vi/${next.id}/hqdefault.jpg`; };
      pic.src = `/vi/${next.id}/hq720.jpg`;
    }
    if (!D) root().querySelector(".ytp-end.show .go")?.focus({ preventScroll: true });
  };
  // the bar goes away a while after the last key, wherever the focus is in it; the video has the keys again
  player.hideCtl = () => {
    if (player.menuOpen || player.scrubbing || D) return;
    if (inTvBar() && Date.now() - lastKey < STAY - 100) return player.autoHide();
    root().classList.remove("ctl");
    if (inTvBar()) root().focus({ preventScroll: true });
  };
  for (const f of ["setIcons", "setVote"]) {
    const own = player[f].bind(player);
    player[f] = (...a) => { own(...a); paint(); };
  }
  // a menu closes by a choice, too: the button it came from has the focus again
  const close = player.closeMenu.bind(player);
  player.closeMenu = () => { const was = player.menuOpen; close(); if (was && player.mode !== "shorts") menuClosed(); };
  addEventListener("routed", () => { closeDetails(); paint(); });
}
