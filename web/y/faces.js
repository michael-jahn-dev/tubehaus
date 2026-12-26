// The picture that stands for an account: two letters of the name, one of the built-in ones, or a photo. The built-in
// ones and their colours are the apps' (People.kt, #655), kept as "b:<index>"; a photo is "f:<when>" and comes from the
// server, which keeps it with the account (server/parts/accounts.py).
import { $t } from "./i18n.js";
import { $, $$, esc, icon, api, toast, ME, FACES } from "./util.js";
import { dialog } from "./core.js";

const BUILT_IN = [
  ["#d6455d", "M480-147q-14 0-28.5-5T426-168l-69-63q-106-97-191.5-192.5T80-634q0-94 63-157t157-63q53 0 100 22.5t80 61.5q33-39 80-61.5T660-854q94 0 157 63t63 157q0 115-85 211T602-230l-68 62q-11 11-25.5 16t-28.5 5Z"],
  ["#8e44ad", "M400-120q-66 0-113-47t-47-113q0-66 47-113t113-47q23 0 42.5 5.5T480-418v-382q0-17 11.5-28.5T520-840h160q17 0 28.5 11.5T720-800v80q0 17-11.5 28.5T680-680H560v400q0 66-47 113t-113 47Z"],
  ["#3f51b5", "M182-200q-51 0-79-35.5T82-322l42-300q9-60 53.5-99T282-760h396q60 0 104.5 39t53.5 99l42 300q7 51-21 86.5T778-200q-21 0-39-7.5T706-230l-90-90H344l-90 90q-15 15-33 22.5t-39 7.5Zm498-240q17 0 28.5-11.5T720-480q0-17-11.5-28.5T680-520q-17 0-28.5 11.5T640-480q0 17 11.5 28.5T680-440Zm-80-120q17 0 28.5-11.5T640-600q0-17-11.5-28.5T600-640q-17 0-28.5 11.5T560-600q0 17 11.5 28.5T600-560Zm-290 50v40q0 13 8.5 21.5T340-440q13 0 21.5-8.5T370-470v-40h40q13 0 21.5-8.5T440-540q0-13-8.5-21.5T410-570h-40v-40q0-13-8.5-21.5T340-640q-13 0-21.5 8.5T310-610v40h-40q-13 0-21.5 8.5T240-540q0 13 8.5 21.5T270-510h40Z"],
  ["#c2410c", "m744-576-30-66-66-30q-12-5-12-18t12-18l66-30 30-66q5-12 18-12t18 12l30 66 66 30q12 5 12 18t-12 18l-66 30-30 66q-5 12-18 12t-18-12Zm0 480-30-66-66-30q-12-5-12-18t12-18l66-30 30-66q5-12 18-12t18 12l30 66 66 30q12 5 12 18t-12 18l-66 30-30 66q-5 12-18 12t-18-12ZM336-216l-62-138-138-62q-12-5-17.5-14T113-450q0-10 5.5-19t17.5-14l138-62 62-138q5-12 14-17.5t19-5.5q10 0 19 5.5t14 17.5l62 138 138 62q12 5 17.5 14t5.5 19q0 10-5.5 19T589-417l-138 62-62 138q-5 12-14 17.5t-19 5.5q-10 0-19-5.5T336-216Z"],
  ["#a16207", "M360-360H236q-24 0-35.5-21.5T203-423l299-430q10-14 26-19.5t33 .5q17 6 25 21t6 32l-32 259h155q26 0 36.5 23t-6.5 43L416-100q-11 13-27 17t-31-3q-15-7-23.5-21.5T328-139l32-221Z"],
  ["#2e7d32", "M280-528v-152h-80v40q0 38 22 68.5t58 43.5Zm400 0q36-13 58-43.5t22-68.5v-40h-80v152ZM440-200v-124q-49-11-87.5-41.5T296-442q-75-9-125.5-65.5T120-640v-40q0-33 23.5-56.5T200-760h80q0-33 23.5-56.5T360-840h240q33 0 56.5 23.5T680-760h80q33 0 56.5 23.5T840-680v40q0 76-50.5 132.5T664-442q-18 46-56.5 76.5T520-324v124h120q17 0 28.5 11.5T680-160q0 17-11.5 28.5T640-120H320q-17 0-28.5-11.5T280-160q0-17 11.5-28.5T320-200h120Z"],
  ["#00838f", "M480-80q-82 0-155-31.5t-127.5-86Q143-252 111.5-325T80-480q0-83 32.5-156t88-127Q256-817 330-848.5T488-880q80 0 151 27.5t124.5 76q53.5 48.5 85 115T880-518q0 115-70 176.5T640-280h-74q-9 0-12.5 5t-3.5 11q0 12 15 34.5t15 51.5q0 50-27.5 74T480-80ZM260-440q26 0 43-17t17-43q0-26-17-43t-43-17q-26 0-43 17t-17 43q0 26 17 43t43 17Zm120-160q26 0 43-17t17-43q0-26-17-43t-43-17q-26 0-43 17t-17 43q0 26 17 43t43 17Zm200 0q26 0 43-17t17-43q0-26-17-43t-43-17q-26 0-43 17t-17 43q0 26 17 43t43 17Zm120 160q26 0 43-17t17-43q0-26-17-43t-43-17q-26 0-43 17t-17 43q0 26 17 43t43 17Z"],
  ["#1565c0", "M480-80q-83 0-156-31.5T197-197q-54-54-85.5-127T80-480q0-83 31.5-156T197-763q54-54 127-85.5T480-880q83 0 156 31.5T763-763q54 54 85.5 127T880-480q0 83-31.5 156T763-197q-54 54-127 85.5T480-80Zm-40-82v-78q-33 0-56.5-23.5T360-320v-40L168-552q-3 18-5.5 36t-2.5 36q0 121 79.5 212T440-162Zm276-102q20-22 36-47.5t26.5-53q10.5-27.5 16-56.5t5.5-59q0-98-54.5-179T600-776v16q0 33-23.5 56.5T520-680h-80v80q0 17-11.5 28.5T400-560h-80v80h240q17 0 28.5 11.5T600-440v120h40q26 0 47 15.5t29 40.5Z"],
  ["#6d4c41", "M840-320v-236L518-381q-18 10-38 10t-38-10L104-565q-11-6-15.5-15T84-600q0-11 4.5-20t15.5-15l338-184q9-5 18.5-7.5T480-829q10 0 19.5 2.5T518-819l381 208q10 5 15.5 14.5T920-576v256q0 17-11.5 28.5T880-280q-17 0-28.5-11.5T840-320ZM442-141 242-249q-20-11-31-30t-11-41v-152l242 131q18 10 38 10t38-10l242-131v152q0 22-11 41t-31 30L518-141q-9 5-18.5 7.5T480-131q-10 0-19.5-2.5T442-141Z"],
  ["#455a64", "m442-380 166-106q18-12 18-34t-18-34L442-660q-20-13-41-2t-21 35v214q0 24 21 35t41-2ZM160-200q-33 0-56.5-23.5T80-280v-480q0-33 23.5-56.5T160-840h640q33 0 56.5 23.5T880-760v480q0 33-23.5 56.5T800-200H640v40q0 17-11.5 28.5T600-120H360q-17 0-28.5-11.5T320-160v-40H160Z"],
];
export const GUEST_ID = "*guest";      // no account name can look like this

const letters = (name) => esc(name.slice(0, 1).toUpperCase() + name.slice(1, 2));
/** the round picture of an account (or the guest) as HTML; as: a choice in the dialog instead of what is set */
export function face(name, cls = "", as = FACES[name] || "") {
  const b = /^b:(\d)$/.exec(as);
  if (name === GUEST_ID) return `<span class="face guest ${cls}" aria-hidden="true">${icon("account")}</span>`;
  if (b) return `<span class="face pic ${cls}" style="background:${BUILT_IN[b[1]][0]}" aria-hidden="true"><svg viewBox="0 -960 960 960"><path d="${BUILT_IN[b[1]][1]}"/></svg></span>`;
  if (as.startsWith("f:")) return `<span class="face pic ${cls}" aria-hidden="true"><img src="/api/p/auth/face?u=${encodeURIComponent(name)}&v=${encodeURIComponent(as.slice(2))}" alt=""></span>`;
  return `<span class="face ${cls}" aria-hidden="true">${letters(name)}</span>`;
}

/** the middle square of a photo, small enough to keep (drawn anew, so where and when it was taken is not sent) */
async function shrink(file, size = 256) {
  const url = URL.createObjectURL(file);
  try {
    const i = new Image();
    i.src = url;
    await i.decode();
    const s = Math.min(i.naturalWidth, i.naturalHeight), c = document.createElement("canvas");
    c.width = c.height = size;
    c.getContext("2d").drawImage(i, (i.naturalWidth - s) / 2, (i.naturalHeight - s) / 2, s, s, 0, 0, size, size);
    return c.toDataURL("image/jpeg", 0.88).split(",")[1];
  } finally { URL.revokeObjectURL(url); }
}

/** choose the picture of the account in use; done() once it changed */
export function faceDialog(done = () => location.reload()) {
  const now = FACES[ME] || "", tv = document.documentElement.classList.contains("tv");
  const one = (as, label) => `<button data-f="${as}" class="${as === now ? "on" : ""}" title="${esc(label)}" aria-label="${esc(label)}">${face(ME, "", as)}</button>`;
  const { box, close } = dialog(`<div class="dh"><b>${esc($t("{0}의 사진", ME))}</b><button data-close>${icon("close")}</button></div>
    <div class="faces">${one("", $t("이름 첫 글자"))}${BUILT_IN.map((_, i) => one("b:" + i, $t("사진 {0}", i + 1))).join("")}</div>
    ${tv ? "" : `<div class="pwbtns"><label class="pill">${icon("upload")} ${$t("파일에서…")}<input type="file" accept="image/*" hidden></label></div>`}`, { cls: "narrow" });
  const save = async (body) => {
    try { await api("/api/p/auth/face", { method: "POST", quiet: true, body }); } catch (e) { return toast(e.message); }
    close();
    done();
  };
  $$("[data-f]", box).forEach((b) => (b.onclick = () => save({ face: b.dataset.f })));
  const f = $("input[type=file]", box);
  if (f) f.onchange = async () => {
    if (!f.files[0]) return;
    let image;
    try { image = await shrink(f.files[0]); } catch { return toast($t("사진을 열 수 없어요")); }
    save({ image });
  };
  setTimeout(() => ($("[data-f].on", box) || $("[data-f]", box))?.focus(), 50);
}
