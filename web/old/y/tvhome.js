import { $t } from "./i18n.js";
import { $, $$, icon, toast, incognito, ME } from "./util.js";
import { state, navigate, dialog } from "./core.js";
import { openWho } from "./people.js";
import { bellDialog } from "./bell.js";
const rail = () => $("#mguide");
const railItem = () => $("a.act", rail()) || $("a", rail());
const inRail = () => {
  var _a;
  return !!((_a = rail()) == null ? void 0 : _a.contains(document.activeElement));
};
const open = (on) => document.body.classList.toggle("railopen", on);
let from = null;
function toRail() {
  var _a;
  from = document.activeElement;
  (_a = railItem()) == null ? void 0 : _a.focus({ preventScroll: true });
}
function fromRail() {
  const r = from && from.isConnected && from.getBoundingClientRect();
  if (r && r.width && r.bottom > 0 && r.top < innerHeight) {
    from.focus({ preventScroll: true });
    return true;
  }
  return false;
}
const searchOpen = () => document.body.classList.contains("tvsearch");
let opener = null;
function openSearch(at) {
  from = null;
  opener = at instanceof Element ? at : null;
  const q = $("#q");
  document.body.classList.add("tvsearch");
  q.focus();
  q.setSelectionRange(q.value.length, q.value.length);
}
function closeSearch() {
  document.body.classList.remove("tvsearch");
  $("#q").blur();
  $("#q").value = new URLSearchParams(location.search).get("search_query") || "";
  ((opener == null ? void 0 : opener.isConnected) ? opener : $(".ri", rail())).focus({ preventScroll: true });
}
const NOT_HERE = ["360", "vr180", "3d", "location", "purchased"];
function filterDialog(groups, f, views, rules, go) {
  let now = f;
  const G = [...Object.entries(groups).map(([k, [t, o]]) => [k, t, k === "features" ? o.filter(([v]) => !NOT_HERE.includes(v) || f.features.includes(v)) : o]), ["min_views", ...views]];
  const on = (k, v) => k === "features" ? now.features.includes(v) : String(now[k]) === v;
  const { box, close } = dialog(
    `<div class="dlg-h"><b>${$t("{0} 필터{1}", "", "").trim()}</b><button class="x" data-close aria-label="${$t("닫기")}">${icon("close")}</button></div>
    <div class="tf">${G.map(([k, t, o]) => `<div class="tf-r"><h4>${t}</h4><div class="tf-c">${o.map(([v, l]) => `<button class="chip" data-k="${k}" data-v="${v}">${l}</button>`).join("")}</div></div>`).join("")}</div>
    <div class="tf-b"><button class="pill go">${$t("적용")}</button><button class="pill ghost reset">${$t("처음대로")}</button></div>`,
    { cls: "tvwide", onClose: () => {
      var _a;
      return (_a = $(".filt")) == null ? void 0 : _a.focus({ preventScroll: true });
    } }
  );
  const paint = () => $$(".chip", box).forEach((b) => {
    const x = on(b.dataset.k, b.dataset.v);
    b.classList.toggle("on", x);
    b.setAttribute("aria-pressed", x);
  });
  $$(".chip", box).forEach((b) => b.onclick = () => {
    now = rules(now, b.dataset.k, b.dataset.v);
    paint();
  });
  $(".go", box).onclick = () => {
    close();
    go(now);
  };
  $(".reset", box).onclick = () => {
    now = { date: "", type: "all", duration: "", features: [], sort: "relevance", min_views: "", max_views: "" };
    paint();
  };
  paint();
  ($(".chip.on", box) || $(".chip", box)).focus({ preventScroll: true });
}
function initTvHome() {
  var _a;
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
  const bell = make("button", "ri end bell", "bell", $t("알림")), num = $("#bell .badge");
  const count = document.createElement("i");
  bell.append(count);
  const same = () => {
    count.textContent = num.hidden ? "" : num.textContent;
  };
  new MutationObserver(same).observe(num, { attributes: true, childList: true, characterData: true, subtree: true });
  same();
  bell.onclick = bellDialog;
  const inc = make("button", "ri inc", "incognito", "");
  const state_ = () => {
    inc.lastChild.textContent = $t(incognito.on ? "시크릿 모드 끄기" : "시크릿 모드 켜기");
    inc.setAttribute("aria-label", inc.lastChild.textContent);
    inc.classList.toggle("on", incognito.on);
  };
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
  const me = make("button", "me wait", "account", "");
  me.disabled = true;
  r.append(me);
  r.addEventListener("focusin", () => open(true));
  r.addEventListener("focusout", (e) => {
    if (!r.contains(e.relatedTarget)) open(false);
  });
  r.addEventListener("click", (e) => {
    if (e.target.closest("a")) {
      document.activeElement.blur();
      open(false);
    }
  });
  const left = /* @__PURE__ */ new Map();
  let key = ((_a = history.state) == null ? void 0 : _a.k) || "first";
  document.addEventListener("click", (e) => {
    var _a2, _b;
    const c = (_b = (_a2 = e.target).closest) == null ? void 0 : _b.call(_a2, "#page .card");
    if (c) left.set(key, c.dataset.vid || c.dataset.list || "");
  }, true);
  let wait = 0;
  addEventListener("routed", () => {
    var _a2;
    key = ((_a2 = history.state) == null ? void 0 : _a2.k) || "first";
    from = null;
    document.body.classList.remove("tvsearch");
    clearTimeout(wait);
    if (state.route === "watch" || state.route === "shorts") return;
    const vid = left.get(key);
    let n = 0;
    const look = () => {
      var _a3;
      const a = document.activeElement;
      if (a && a !== document.body && a.isConnected && !player_(a)) return;
      if (((_a3 = $("#modal")) == null ? void 0 : _a3.classList.contains("show")) || document.getElementById("who")) return;
      const p = $("#page"), was = vid && $(`.card[data-vid="${CSS.escape(vid)}"] .th, .card[data-list="${CSS.escape(vid)}"] .th`, p);
      const seen = (x) => x.offsetParent && x.getBoundingClientRect().height > 4;
      const page = /^(you|settings|channels|music)$/.test(state.route) || n > 8;
      const first = was || (page ? null : $$(".card .th, .card.chan a", p).find(seen)) || (page ? $$("a[href], button:not([disabled]), select", p).find((x) => seen(x) && !x.matches(".clear, .shreset, .del, .logout")) : null);
      const again = $(".again", p);
      if (again) {
        again.focus({ preventScroll: true });
        return;
      }
      if (first && (was || n > 2 || !vid)) {
        first.focus({ preventScroll: true });
        const b = first.getBoundingClientRect();
        if (b.top < 0 || b.bottom > innerHeight) first.scrollIntoView({ block: "center" });
        return;
      }
      if (n > 8 && !first) return toRail();
      if (++n < 20) wait = setTimeout(look, 250);
    };
    wait = setTimeout(look, 120);
  });
}
const player_ = (el) => !!el.closest(".ytp");
function railPerson(faceHtml, name) {
  var _a;
  const me = document.createElement("button");
  me.className = "me";
  me.innerHTML = faceHtml + `<span dir="auto"></span>`;
  me.lastChild.textContent = name;
  me.setAttribute("aria-label", $t("누가 볼까요?") + " " + name);
  me.onclick = () => openWho();
  (_a = $(".wait", rail())) == null ? void 0 : _a.remove();
  rail().append(me);
}
function railMenu() {
  var _a;
  if (ME) return;
  const b = document.createElement("button");
  b.className = "ri";
  b.innerHTML = `${icon("account")}<span>${$t("계정")}</span>`;
  b.onclick = (e) => {
    e.stopPropagation();
    $("#acct").onclick({ currentTarget: b, stopPropagation() {
    } });
  };
  (_a = $(".wait", rail())) == null ? void 0 : _a.remove();
  rail().append(b);
}
export {
  closeSearch,
  filterDialog,
  fromRail,
  inRail,
  initTvHome,
  openSearch,
  railMenu,
  railPerson,
  searchOpen,
  toRail
};
