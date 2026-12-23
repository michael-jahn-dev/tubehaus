// The pages on a TV around the player: the rail at the side (it opens with its names while the focus or the pointer is
// in it) with search, settings and who is watching in it, so there is no header; and where the focus goes when a page
// opens. The arrows themselves are in tv.js.
import { $t } from "./i18n.js";
import { $, $$, icon, toast, incognito, ME } from "./util.js";
import { state, navigate } from "./core.js";
import { openWho } from "./people.js";

const rail = () => $("#mguide");
const railItem = () => $("a.act", rail()) || $("a", rail());
export const inRail = () => !!rail()?.contains(document.activeElement);
const open = (on) => document.body.classList.toggle("railopen", on);

let from = null;                // where in the page the focus was before it went into the rail
export function toRail() {
  from = document.activeElement;
  railItem()?.focus({ preventScroll: true });
}
/** back into the page: to where it was, if that can still be seen */
export function fromRail() {
  const r = from && from.isConnected && from.getBoundingClientRect();
  if (r && r.width && r.bottom > 0 && r.top < innerHeight) { from.focus({ preventScroll: true }); return true; }
  return false;
}

// ---------------------------------------------------------------- search: the header's own box, large and alone
export const searchOpen = () => document.body.classList.contains("tvsearch");
export function openSearch() {
  from = null;
  document.body.classList.add("tvsearch");
  $("#q").focus();
}
export function closeSearch() {
  document.body.classList.remove("tvsearch");
  $("#q").blur();
  $(".ri", rail()).focus({ preventScroll: true });
}

// ---------------------------------------------------------------- the rail
export function initTvHome() {
  const r = rail();
  const make = (tag, cls, ic, label) => {
    const b = document.createElement(tag);
    b.className = cls;
    b.innerHTML = `${icon(ic, ic === "gear" ? "duo" : "")}<span>${label}</span>`;
    b.setAttribute("aria-label", label);
    return b;
  };
  const s = make("button", "ri", "search", $t("검색"));
  s.onclick = openSearch;
  r.prepend(s);
  const trends = make("a", "ri", "trending", $t("인기 급상승"));
  trends.href = "/feed/trending";
  trends.dataset.nav = "";
  trends.dataset.r = "trending";
  $('a[data-r="you"]', r).before(trends);
  // the header's bell: its list opens beside the rail, and its number is shown here too
  const bell = make("button", "ri end bell", "bell", $t("알림")), num = $("#bell .badge");
  const count = document.createElement("i");
  bell.append(count);
  const same = () => { count.textContent = num.hidden ? "" : num.textContent; };
  new MutationObserver(same).observe(num, { attributes: true, childList: true, characterData: true, subtree: true });
  same();
  bell.onclick = async () => { await $("#bell").onclick({ currentTarget: bell }); $("#popup .nt")?.focus({ preventScroll: true }); };
  // incognito: named by what it does next, teal while it is on
  const inc = make("button", "ri inc", "incognito", "");
  const state_ = () => { inc.lastChild.textContent = $t(incognito.on ? "시크릿 모드 끄기" : "시크릿 모드 켜기"); inc.setAttribute("aria-label", inc.lastChild.textContent); inc.classList.toggle("on", incognito.on); };
  inc.onclick = () => {
    incognito.set(!incognito.on);
    state_();
    toast(incognito.on ? $t("시크릿 모드: 이 탭을 닫거나 끌 때까지 보고 찾은 것이 기록되지 않아요") : $t("시크릿 모드를 껐어요"));
  };
  state_();
  r.append(bell, inc);
  const set = make("a", "ri", "gear", $t("설정"));
  set.href = "/settings";
  set.dataset.nav = "";
  set.dataset.r = "settings";
  r.append(set);
  // its place is kept until the account is known, so that nothing above it moves
  const me = make("button", "me wait", "account", "");
  me.disabled = true;
  r.append(me);
  r.addEventListener("focusin", () => open(true));
  r.addEventListener("focusout", (e) => { if (!r.contains(e.relatedTarget)) open(false); });
  // chosen: the focus goes on into the page that opens
  r.addEventListener("click", (e) => { if (e.target.closest("a")) { document.activeElement.blur(); open(false); } });

  // Back to a list: the video that was opened from it has the focus again
  const left = new Map();
  let key = history.state?.k || "first";
  document.addEventListener("click", (e) => {
    const c = e.target.closest?.("#page .card");
    if (c) left.set(key, c.dataset.vid || c.dataset.list || "");
  }, true);
  let wait = 0;
  addEventListener("routed", () => {
    key = history.state?.k || "first";
    from = null;
    document.body.classList.remove("tvsearch");
    clearTimeout(wait);
    if (state.route === "watch" || state.route === "shorts") return;
    const vid = left.get(key);
    let n = 0;
    const look = () => {
      const a = document.activeElement;
      if (a && a !== document.body && a.isConnected && !player_(a)) return;      // it has gone somewhere already
      if ($("#modal")?.classList.contains("show") || document.getElementById("who")) return;
      const p = $("#page"), was = vid && $(`.card[data-vid="${CSS.escape(vid)}"] .th, .card[data-list="${CSS.escape(vid)}"] .th`, p);
      const seen = (x) => x.offsetParent && x.getBoundingClientRect().height > 4;
      // a list starts on its first video, the other pages (and an empty list, once it is clear that it is one) at the top
      const page = /^(you|settings|channels|music)$/.test(state.route) || n > 8;
      const first = was || (page ? null : $$(".card .th, .card.chan a", p).find(seen)) || (page ? $$("a[href], button:not([disabled]), select", p).find((x) => seen(x) && !x.matches(".clear, .shreset, .del, .logout")) : null);
      const again = $(".again", p);
      if (again) { again.focus({ preventScroll: true }); return; }           // the page could not be loaded
      if (first && (was || n > 2 || !vid)) {
        first.focus({ preventScroll: true });
        const b = first.getBoundingClientRect();
        if (b.top < 0 || b.bottom > innerHeight) first.scrollIntoView({ block: "center" });
        return;
      }
      if (n > 8 && !first) return toRail();                                  // nothing here to go to
      if (++n < 20) wait = setTimeout(look, 250);     // the list is still on its way
    };
    wait = setTimeout(look, 120);
  });
}
const player_ = (el) => !!el.closest(".ytp");

/** who is watching, at the foot of the rail (people.js calls it once the account is known) */
export function railPerson(faceHtml, name) {
  const me = document.createElement("button");
  me.className = "me";
  me.innerHTML = faceHtml + `<span dir="auto"></span>`;
  me.lastChild.textContent = name;
  me.setAttribute("aria-label", $t("누가 볼까요?") + " " + name);
  me.onclick = () => openWho();
  $(".wait", rail())?.remove();
  rail().append(me);
}
/** no account signed in (a guest, or a server without accounts): the header's account menu from here */
export function railMenu() {
  if (ME) return;
  const b = document.createElement("button");
  b.className = "ri";
  b.innerHTML = `${icon("account")}<span>${$t("계정")}</span>`;
  b.onclick = (e) => { e.stopPropagation(); $("#acct").onclick({ currentTarget: b, stopPropagation() { } }); };
  $(".wait", rail())?.remove();
  rail().append(b);
}
