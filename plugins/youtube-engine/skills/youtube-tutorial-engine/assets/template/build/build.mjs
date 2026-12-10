// node build/build.mjs → writes index.html + compositions/*.html
// Episode-specific things live in episode.json (order, host beats, steps, music, captions, trailer) and build/scenes.mjs (one function per beat).
// A beat with no scene gets a placeholder (its line as a headline) and a beat with no audio stays silent, so a script alone already builds an animatic.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { W, H, INK, SOFT, BRICK, CREAM, r3, esc, sceneFile, makeCue, words } from "./lib.mjs";
import { SC } from "./scenes.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const has = (p) => !!p && fs.existsSync(path.join(ROOT, p));
const rd = (p, d) => (has(p) ? JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8")) : d);
const EP = rd("episode.json");
if (!EP) throw new Error("episode.json is missing");
const T = rd("timing.json", {});          // voice-over beats: word timings on each wav's clock
const HT = rd("host_timing.json", {});    // on-camera beats: word timings on the H3 take's own audio (scripts/prep_host_audio.py)
fs.mkdirSync(path.join(ROOT, "compositions"), { recursive: true });

const CAM = new Set(EP.cam || []), CAM_SCALE = EP.camScale || {}, PUNCH = EP.punch || {}, PAD = EP.pad || {}, DY = EP.dy || {};
const FACE = EP.face || "960px 320px", XF = 0.12;
const norm = (w) => w.toLowerCase().replace(/[^a-z0-9']/g, "");

/* ---------------- sequence ---------------- */
const placeholder = (S) => {
  const w = words(`${S.id}-ph`, S.text || S.id, 0.2, { stagger: 0.05 });
  return { html: `<div class="abs eyebrow" style="left:140px;top:300px">${esc(S.id)} · ${CAM.has(S.id) ? `host on camera · ${Math.round(S.dur)} s · graphics` : "scene"} not designed yet</div><div class="abs serif" style="left:140px;top:350px;width:1500px;font-size:64px;line-height:1.15">${w.html}</div>`, js: w.js };
};
const hosts = [], audio = [], sfx = [];
let t = 0;
// media that is not made yet keeps its place in the timeline, so the animatic's length stays true
const hold = (id, label, dur) => {
  fs.writeFileSync(path.join(ROOT, "compositions", `${id}.html`), sceneFile(id, dur, `<div class="abs" style="left:0;top:0;width:${W}px;height:${H}px;background:#1d1a17"></div><div class="abs eyebrow" style="left:140px;top:440px;color:#b9ad9c">not made yet</div><div class="abs serif" style="left:140px;top:490px;width:1500px;font-size:64px;color:#f3ebdd">${esc(label)}</div>`, ""));
  hosts.push({ id, start: t, dur, cam: false, tm: { dur, words: [], text: "" }, hold: true, filmHold: id.startsWith("film-") });
  t = r3(t + dur);
};
for (const s of EP.seq) {
  if (s.trailer) {
    const tr = EP.trailer || {};
    if (!has(tr.video)) { console.warn("  ! no trailer video yet (scripts/trailer.py): holding its time"); if (tr.dur) hold("trailer-hold", `Trailer · ${tr.dur} s`, tr.dur); continue; }
    hosts.push({ trailer: true, start: 0, dur: tr.dur });
    if (has(tr.audio)) audio.push({ id: "a-trailer", src: tr.audio, start: 0, dur: tr.audioDur ?? tr.dur + 1.5, vol: 1, lane: 11 });
    t = tr.dur; continue;
  }
  if (s.film) {
    const f = EP.film || {};
    if (!has(f.video)) { console.warn(`  ! film insert "${s.film}": no film video yet, holding its time`); hold(`film-${s.film}`, `Film insert · ${s.film} · ${r3(s.to - s.from)} s`, r3(s.to - s.from)); continue; }
    const dur = r3(s.to - s.from);
    hosts.push({ film: s.film, start: t, dur, from: s.from });
    if (has(f.audio)) audio.push({ id: `fa-${s.film}`, src: f.audio, start: t, dur, vol: f.vol ?? 0.72, lane: 11, fadeIn: 0.12, fadeOut: 0.3, from: s.from });
    t = r3(t + dur); continue;
  }
  const id = s.end ? "END" : s;
  const tm = s.end ? { dur: s.end, words: [], text: "" } : HT[id] || T[id];
  if (!tm) throw new Error(`no timing for beat "${id}": add it to vo/beats.txt, then run vo_prep.py (real voice) or beats_to_timing.py (estimate)`);
  const dur = r3(tm.dur + (PAD[id] || 0));
  const cue0 = makeCue(tm, 0), at = t;
  const S = {
    dur, id, text: tm.text, ep: EP,
    c: (w, n = 1, fb) => { try { return cue0(w, n); } catch (e) { if (fb === undefined) console.warn(`  ! ${id}: no cue "${w}" (${n}) → ${r3(dur / 2)}`); return fb ?? dur / 2; } },
    fx: (tt, kind) => sfx.push({ t: at + tt, kind }),
  };
  if (!SC[id] && !s.end) console.warn(`  ! ${id}: no scene in build/scenes.mjs → placeholder`);
  const sc = (SC[id] || placeholder)(S);
  if (DY[id]) sc.html = `<div class="abs" style="left:0;top:${DY[id]}px;width:${W}px;height:${H}px">${sc.html}</div>`;
  fs.writeFileSync(path.join(ROOT, "compositions", `${id}.html`), sceneFile(id, dur, sc.html, sc.js, { fadeIn: sc.fadeIn !== false, fadeOut: sc.fadeOut !== false }));
  hosts.push({ id, start: t, dur, cam: CAM.has(id), tm });
  // an on-camera beat plays the take's own audio (its lips match that); every other beat plays its voice wav
  const hostAud = `assets/host/aud_${id}.wav`, voAud = `assets/vo/${id}.wav`;
  if (HT[id] && has(hostAud)) audio.push({ id: `vo-${id}`, src: hostAud, start: t, dur: tm.dur, vol: 1, lane: 10, from: HT[id].from, fadeIn: 0.03, fadeOut: 0.05 });
  else if (!s.end && has(voAud)) audio.push({ id: `vo-${id}`, src: voAud, start: t, dur: tm.dur, vol: 1, lane: 10 });
  t = r3(t + dur);
}
const TOTAL = r3(t);
const B = Object.fromEntries(hosts.filter((h) => h.id).map((h) => [h.id, h]));
const cueAbs = (id, w, n = 1, fb = 0.5) => { try { return B[id].start + makeCue(B[id].tm)(w, n); } catch { return B[id].start + fb; } };

/* ---------------- sound effects (real recordings, quiet; scenes ask for them with S.fx(t, kind)) ---------------- */
const SFX = { pop: ["pop-option"], whoosh: ["whoosh-soft", "whoosh-air"], click: ["click-dull"], select: ["select-bubbly"], shimmer: ["shimmer"], chime: ["hit-chime"], hit: ["hit"], ...(EP.sfx?.files || {}) };
const VOL = { pop: 0.2, whoosh: 0.26, click: 0.3, select: 0.28, shimmer: 0.22, chime: 0.26, hit: 0.34, ...(EP.sfx?.vol || {}) };
const FXLEN = { "click-dull": 0.36, "hit-chime": 2.5, hit: 1.5, "pop-option": 0.29, "select-bubbly": 0.24, shimmer: 2.0, "whoosh-air": 0.57, "whoosh-soft": 0.93, ...(EP.sfx?.len || {}) };
const rot = {};
sfx.sort((a, b) => a.t - b.t);
let lastT = -1;
sfx.forEach((s, i) => {
  if (!SFX[s.kind] || s.t - lastT < 0.15) return;
  lastT = s.t; rot[s.kind] = rot[s.kind] || 0;
  const f = SFX[s.kind][rot[s.kind]++ % SFX[s.kind].length];
  if (!has(`assets/sfx/${f}.mp3`)) return;
  audio.push({ id: `fx${i}`, src: `assets/sfx/${f}.mp3`, start: Math.max(0, s.t - 0.03), dur: FXLEN[f] || 1.2, vol: VOL[s.kind] ?? 0.25, lane: 14 + (i % 5) });
});

/* ---------------- music bed: under the lesson, off under the trailer and film inserts ---------------- */
// episode.json "music": { src, vol, from: [file offset per run], restart: ["b11"], stop: { beat, word } }
const M = EP.music;
if (M && has(M.src)) {
  const runs = [];
  let cur = null;
  for (const h of hosts) {
    if (!h.id) { cur = null; continue; }
    if (cur?.dead) continue;
    if (!cur || (M.restart || []).includes(h.id)) { cur = { start: h.start, end: h.start + h.dur }; runs.push(cur); } else cur.end = h.start + h.dur;
    if (M.stop?.beat === h.id) { cur.end = cueAbs(h.id, M.stop.word) - 0.08; cur.cut = true; cur = M.stop.resume ? null : { dead: true }; }
  }
  let pos = 0;
  runs.forEach((r, i) => {
    const dur = r3(r.end - r.start), from = M.from?.[i] ?? (M.len && pos + dur > M.len ? 0 : pos);
    audio.push({ id: `bed${i}`, src: M.src, start: r3(r.start), dur, vol: M.vol ?? 1, lane: 13, fadeIn: i === 0 ? 1.2 : 0.6, fadeOut: r.cut ? 0.1 : 0.7, from });
    pos = from + dur;
  });
}

/* ---------------- root timeline ---------------- */
const tw = [];
let body = "";
for (const h of hosts) {
  if (h.trailer) continue;
  if (h.film) {
    body += `    <div id="fw-${h.film}" style="position:absolute;inset:0;z-index:6;background:#000;opacity:0">
      <video id="v-${h.film}" class="clip" src="${EP.film.video}" muted playsinline data-start="${r3(h.start)}" data-duration="${r3(h.dur + 0.35)}" data-media-start="${r3(h.from)}" data-track-index="2" style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;object-fit:cover"></video>
    </div>\n`;
    tw.push(`tl.fromTo("#fw-${h.film}", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, ${r3(Math.max(0, h.start - 0.05))});`);
    tw.push(`tl.to("#fw-${h.film}", { opacity: 0, duration: 0.35, ease: "power2.in" }, ${r3(h.start + h.dur - 0.05)});`);
    continue;
  }
  body += `    <div id="${h.id}" data-composition-id="${h.id}" data-composition-src="compositions/${h.id}.html" data-start="${r3(h.start)}" data-duration="${r3(h.dur)}" data-track-index="1" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index:3"></div>\n`;
}
for (const a of audio) body += `    <audio id="${a.id}" class="clip" src="${a.src}" data-start="${r3(a.start)}" data-duration="${r3(a.dur)}" data-volume="${a.vol}" data-track-index="${a.lane}"${a.fadeIn ? ` data-fade-in="${a.fadeIn}"` : ""}${a.fadeOut ? ` data-fade-out="${a.fadeOut}"` : ""}${a.from !== undefined ? ` data-media-start="${r3(a.from)}"` : ""}></audio>\n`;

/* ---------------- opening trailer: the cut from scripts/trailer.py + title cards, one hit, letterbox bars, the title, and a dissolve into the host ---------------- */
let trailer = "";
if (hosts[0]?.trailer) {
  const TR = EP.trailer, TRAILER = TR.dur, TRJ = rd("build/trailer.json", { cuts: [] });
  const titleWords = TR.title || [], BAR = 104, TR_OUT = 0.1, FADE_AT = TRAILER - 0.85, FADE = 0.95;   // the title dissolves into the host from FADE_AT, done just as they start to speak
  const cardCuts = TRJ.cuts.filter((c) => c.tag === "card"), hitCut = TRJ.cuts.find((c) => c.tag === "hit"), riseCut = TRJ.cuts.find((c) => c.tag === "rise"), titleCut = TRJ.cuts.find((c) => c.tag === "title");
  const TITLE_AT = r3(titleCut ? titleCut.t : TRAILER - 3.5);
  trailer = `    <div id="fw-trailer" style="position:absolute;inset:0;z-index:6;background:#000;overflow:hidden">
      <div id="tr-sh" style="position:absolute;left:-40px;top:-22.5px;width:2000px;height:1125px">
        <video id="v-trailer" class="clip" src="${TR.video}" muted playsinline data-start="0" data-duration="${r3(TRAILER + TR_OUT)}" data-media-start="0" data-track-index="2" style="position:absolute;left:0;top:0;width:2000px;height:1125px;object-fit:cover"></video>
      </div>
      <div id="tr-dk" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(9,20,42,.5) 0%,rgba(6,12,28,.78) 100%);opacity:0"></div>
${cardCuts.map((c, i) => `      <div id="tc${i}" style="position:absolute;left:0;right:0;top:300px;text-align:center;opacity:0">
        <div id="tc${i}a" style="font-family:'EB Garamond',Georgia,serif;font-size:88px;letter-spacing:.24em;margin-right:-.24em;color:#F4CF7A;text-shadow:0 4px 24px rgba(5,10,24,.8);opacity:0">${esc(c.card[0])}</div>
        <div id="tc${i}b" style="font-family:'Caveat Brush',cursive;font-size:${c.card[1].length > 7 ? 250 : 330}px;line-height:.92;color:#FBF6EC;text-shadow:0 9px 0 rgba(20,30,50,.5),0 22px 60px rgba(5,10,24,.6);opacity:0">${esc(c.card[1])}</div>
      </div>`).join("\n")}
      ${hitCut?.text ? `<div id="hit0" style="position:absolute;left:1090px;top:160px;font-family:'Caveat Brush',cursive;font-size:290px;line-height:1;color:#FBF6EC;-webkit-text-stroke:12px #263B5E;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,30,50,.35);opacity:0;white-space:nowrap">${esc(hitCut.text)}</div>` : ""}
      <div id="tr-scrim" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 52%,rgba(8,18,36,.62) 0%,rgba(8,18,36,.22) 55%,rgba(8,18,36,0) 78%);opacity:0"></div>
      <div id="tr-ttl" style="position:absolute;left:0;right:0;top:318px;text-align:center;color:#FBF6EC">
        <div style="font-family:'Caveat Brush',cursive;font-size:${titleWords.join(" ").length > 16 ? 190 : 270}px;line-height:.95;text-shadow:0 9px 0 rgba(20,30,50,.5),0 22px 56px rgba(8,16,34,.55)">${titleWords.map((w, i) => `<span id="trw${i}" style="display:inline-block;opacity:0;margin:0 22px">${esc(w)}</span>`).join("")}</div>
        <div id="tr-sub" style="font-family:'EB Garamond',Georgia,serif;font-style:italic;font-size:84px;margin-top:2px;text-shadow:0 4px 20px rgba(8,16,34,.75);opacity:0">${esc(TR.sub || "")}</div>
      </div>
      <div id="tr-fl" style="position:absolute;inset:0;background:#FFF8E8;opacity:0"></div>
    </div>
${has(TR.still) ? `    <div id="tr-still" class="clip" data-start="${r3(FADE_AT - 0.05)}" data-duration="${r3(TRAILER - FADE_AT + 0.05)}" data-track-index="7" data-track-kind="graphics" style="position:absolute;inset:0;z-index:5;pointer-events:none"><img src="${TR.still}" style="position:absolute;left:0;top:0;width:1920px;height:1080px" alt=""></div>\n` : ""}    <div id="tr-bars" class="clip" data-start="0" data-duration="${r3(TRAILER + 0.8)}" data-track-index="6" data-track-kind="graphics" style="position:absolute;inset:0;z-index:7;pointer-events:none">
      <div id="tr-bt" style="position:absolute;left:0;right:0;top:0;height:${BAR}px;background:#000"></div>
      <div id="tr-bb" style="position:absolute;left:0;right:0;bottom:0;height:${BAR}px;background:#000"></div>
    </div>\n`;
  const flash = (at, a, d) => tw.push(`tl.fromTo("#tr-fl", { opacity: ${a} }, { opacity: 0, duration: ${d}, ease: "power2.out", immediateRender: false }, ${r3(at)});`);
  // every shot keeps one slow forward drift, so the cuts read as one continuous move; no camera shake
  TRJ.cuts.forEach((c, k) => {
    const d = c.tag === "title" ? TRAILER + TR_OUT - c.t : c.dur, cont = c.tag === "card" && TRJ.cuts[k - 1]?.shot === c.shot;
    if (cont) return;                                                  // a card over the same shot: the drift below already covers it
    const span = TRJ.cuts[k + 1]?.tag === "card" && TRJ.cuts[k + 1].shot === c.shot ? d + TRJ.cuts[k + 1].dur : d;
    const from = c.tag === "hit" ? 1.1 : c.tag === "title" ? 1.12 : 1, to = c.tag === "hit" ? 1.03 : c.tag === "title" ? 1.0 : r3(1 + Math.min(0.09, 0.028 * span + 0.02));
    tw.push(`tl.fromTo("#tr-sh", { scale: ${from} }, { scale: ${to}, duration: ${r3(span)}, ease: "${c.tag === "hit" || c.tag === "title" ? "power3.out" : "none"}", immediateRender: false }, ${r3(c.t)});`);
  });
  cardCuts.forEach((c, i) => {
    const a = c.t, out = c.t + c.dur;
    tw.push(`tl.fromTo("#tr-dk", { opacity: 0 }, { opacity: 1, duration: 0.22, ease: "power2.out", immediateRender: false }, ${r3(a)});`, `tl.to("#tr-dk", { opacity: 0, duration: 0.12, ease: "power1.in" }, ${r3(out - 0.12)});`);
    tw.push(`tl.set("#tc${i}", { opacity: 1 }, ${r3(a)});`);
    tw.push(`tl.fromTo("#tc${i}", { scale: 0.96 }, { scale: 1.05, duration: ${r3(c.dur)}, ease: "none" }, ${r3(a)});`);
    tw.push(`tl.fromTo("#tc${i}a", { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, ${r3(a + 0.03)});`);
    tw.push(`tl.fromTo("#tc${i}b", { opacity: 0, scale: 1.35, filter: "blur(10px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.32, ease: "power3.out" }, ${r3(a + 0.14)});`);
    tw.push(`tl.to("#tc${i}", { opacity: 0, duration: 0.12, ease: "power1.in" }, ${r3(out - 0.12)});`);
  });
  if (hitCut) {
    if (hitCut.text) {
      tw.push(`tl.fromTo("#hit0", { opacity: 0, scale: 0.5, rotation: 12 }, { opacity: 1, scale: 1, rotation: 5, duration: 0.2, ease: "back.out(2.4)" }, ${r3(hitCut.t)});`);
      tw.push(`tl.to("#hit0", { scale: 1.06, duration: 0.5, ease: "none" }, ${r3(hitCut.t + 0.2)});`);
      tw.push(`tl.to("#hit0", { opacity: 0, scale: 1.18, duration: 0.14, ease: "power2.in" }, ${r3(hitCut.t + 0.7)});`);
    }
    flash(hitCut.t, 0.4, 0.25);
  }
  if (riseCut) flash(riseCut.t, 0.5, 0.35);
  flash(TITLE_AT, 0.45, 0.35);
  tw.push(`tl.to("#tr-scrim", { opacity: 1, duration: 0.3, ease: "power2.out" }, ${TITLE_AT});`);
  titleWords.forEach((_, i) => tw.push(`tl.fromTo("#trw${i}", { opacity: 0, scale: 1.5, y: 20, filter: "blur(10px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.42, ease: "power3.out" }, ${r3(TITLE_AT + 0.05 + i * 0.16)});`));
  tw.push(`tl.fromTo("#tr-sub", { opacity: 0, y: 26, scaleX: 1.14 }, { opacity: 1, y: 0, scaleX: 1, duration: 0.55, ease: "power3.out" }, ${r3(TITLE_AT + 0.45)});`);
  tw.push(`tl.to("#tr-ttl", { scale: 1.04, duration: ${r3(TRAILER + TR_OUT - TITLE_AT - 0.5)}, ease: "none" }, ${r3(TITLE_AT + 0.5)});`);
  // the title dissolves into the host while the letterbox opens and the last chord rings on under their first words
  tw.push(`tl.to("#fw-trailer", { opacity: 0, duration: ${FADE}, ease: "sine.inOut" }, ${r3(FADE_AT)});`);
  tw.push(`tl.to("#tr-bt", { y: ${-BAR}, duration: ${FADE}, ease: "sine.inOut" }, ${r3(FADE_AT)});`, `tl.to("#tr-bb", { y: ${BAR}, duration: ${FADE}, ease: "sine.inOut" }, ${r3(FADE_AT)});`);
}

/* ---------------- host on camera: the room take (z2, under the graphics) + the cutout (z4, over them) ---------------- */
let camLayers = "";
hosts.forEach((h, k) => {
  if (!h.cam || !has(`assets/host/cam_${h.id}.mp4`)) return;
  const hasCut = has(`assets/host/cut_${h.id}.webm`), from = r3(HT[h.id]?.from || 0), sc0 = CAM_SCALE[h.id] || 1;
  const prevCam = !!hosts[k - 1]?.cam, nextCam = !!hosts[k + 1]?.cam, afterTrailer = !!hosts[k - 1]?.trailer;
  const vid = (kind, file, z, lane) => `    <div id="${kind}w-${h.id}" ${kind === "cut" ? "data-layout-allow-occlusion " : ""}style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;z-index:${z};transform-origin:${FACE};opacity:0;pointer-events:none"><video id="${kind}-${h.id}" class="clip" src="assets/host/${file}" muted playsinline data-start="${r3(h.start)}" data-duration="${r3(h.dur + XF)}" data-media-start="${from}" data-track-index="${lane}" style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;object-fit:cover"></video></div>\n`;
  camLayers += vid("cam", `cam_${h.id}.mp4`, 2, 3) + (hasCut ? vid("cut", `cut_${h.id}.webm`, 4, 6) : "");
  const sel = hasCut ? `"#camw-${h.id}, #cutw-${h.id}"` : `"#camw-${h.id}"`;
  if (sc0 !== 1) tw.push(`tl.set(${sel}, { scale: ${sc0} }, 0);`);
  if (afterTrailer) tw.push(`tl.set(${sel}, { opacity: 1 }, ${r3(h.start)});`);
  else tw.push(`tl.to(${sel}, { opacity: 1, duration: ${prevCam ? 0.1 : 0.3}, ease: "power2.out" }, ${r3(h.start)});`);
  for (const [w] of PUNCH[h.id] || []) { try { makeCue(B[h.id].tm)(w, 1); } catch { console.warn(`  ! ${h.id}: punch word "${w}" (episode.json "punch") is not in this beat → it fires 1 s in. Fix or remove it.`); } }
  for (const [w, sc, off] of PUNCH[h.id] || []) tw.push(`tl.to(${sel}, { scale: ${sc}, duration: 0.5, ease: "power3.inOut" }, ${r3(cueAbs(h.id, w, 1, 1) + off)});`);
  if (nextCam) tw.push(`tl.set(${sel}, { opacity: 0 }, ${r3(h.start + h.dur + 0.1)});`);
  else tw.push(`tl.to(${sel}, { opacity: 0, duration: 0.3, ease: "power2.inOut" }, ${r3(h.start + h.dur - 0.2)});`);
});

/* ---------------- progress chip: which step we are in (episode.json "steps": { names, first: { beat: n }, end }) ---------------- */
let chips = "";
if (EP.steps?.first) {
  const firsts = Object.keys(EP.steps.first).filter((id) => B[id]), N = EP.steps.names.length, endB = B[EP.steps.end] || hosts.filter((h) => h.id).at(-1);
  firsts.forEach((id, i) => {
    const a = B[id].start + 2.0, b = (i < firsts.length - 1 ? B[firsts[i + 1]].start : endB.start + endB.dur) - 0.25;
    chips += `      <div id="pc${i}" style="position:absolute;left:56px;top:38px;display:flex;align-items:center;gap:16px;padding:12px 26px 12px 18px;border-radius:999px;background:${CREAM};box-shadow:0 10px 24px rgba(40,25,15,.2);font-family:'Hanken Grotesk',sans-serif;font-size:28px;font-weight:800;color:${INK};opacity:0"><span style="display:flex;gap:7px">${Array.from({ length: N }, (_, k) => `<i style="width:${k === i ? 30 : 14}px;height:14px;border-radius:7px;background:${k <= i ? BRICK : "#D9CFBF"}"></i>`).join("")}</span><span style="letter-spacing:.12em;color:${SOFT}">STEP ${i + 1} / ${N}</span><span>${esc(EP.steps.names[i])}</span></div>\n`;
    tw.push(`tl.to("#pc${i}", { opacity: 1, duration: 0.3 }, ${r3(a)});`);
    for (const f of hosts.filter((h) => (h.film || h.filmHold) && h.start > a && h.start < b)) { tw.push(`tl.to("#pc${i}", { opacity: 0, duration: 0.2 }, ${r3(f.start - 0.15)});`); tw.push(`tl.to("#pc${i}", { opacity: 1, duration: 0.3 }, ${r3(f.start + f.dur + 0.15)});`); }
    tw.push(`tl.to("#pc${i}", { opacity: 0, duration: 0.25 }, ${r3(b)});`);
  });
}

/* ---------------- dynamic captions: short word groups that pop in on the voice, the spoken word lit ---------------- */
// episode.json "captions": { beats: ["R1", "R2"] | "all", max: 3, size: 62, y: 838, accent: "#F6C945" }  (hook beats by default; "all" for a fully captioned cut)
let caps = "";
const CLEAN = process.env.YT_CLEAN === "1";   // a copy with no burned-in captions and no step chip, to cut shorts from (references/shorts.md)
const CAPC = CLEAN ? null : EP.captions;
if (CAPC) {
  const ids = CAPC.beats === "all" ? hosts.filter((h) => h.id && h.id !== "END").map((h) => h.id) : CAPC.beats || [];
  const size = CAPC.size ?? 62, y = CAPC.y ?? 838, maxN = CAPC.max ?? 3, accent = CAPC.accent ?? "#F6C945";
  let n = 0;
  for (const id of ids) {
    const h = B[id];
    if (!h || !h.tm.words.length) continue;
    const ws = h.tm.words, toks = h.tm.text.split(/\s+/).filter((x) => norm(x)), show = toks.length === ws.length ? toks : ws.map((w) => w[0]);
    const groups = [];
    let g = [];
    ws.forEach((w, k) => {
      g.push(k);
      const gap = k < ws.length - 1 ? ws[k + 1][1] - w[2] : 9;
      // a full group of quick words ("This is a") would flash by: let it take up to two more words until it has been up for 0.45 s
      const held = (k < ws.length - 1 ? ws[k + 1][1] : w[2]) - ws[g[0]][1];
      if ((g.length >= maxN && (held >= 0.45 || g.length >= maxN + 2)) || /[.,!?;:]["')]?$/.test(show[k]) || gap > 0.35) { groups.push(g); g = []; }
    });
    if (g.length) groups.push(g);
    groups.forEach((gr, gi) => {
      const t0 = r3(h.start + Math.max(0, ws[gr[0]][1] - 0.04)), nxt = groups[gi + 1];
      const t1 = r3(Math.min(h.start + h.dur - 0.02, nxt ? h.start + Math.max(0, ws[nxt[0]][1] - 0.04) : h.start + ws[gr.at(-1)][2] + 0.3));
      caps += `      <div id="cp${n}" style="position:absolute;left:0;right:0;top:${y}px;text-align:center;opacity:0"><span style="display:inline-block;padding:6px 28px 10px;border-radius:18px;background:rgba(24,18,14,.78);font-family:'Hanken Grotesk',sans-serif;font-weight:800;font-size:${size}px;line-height:1.15;color:#fff;white-space:nowrap">${gr.map((k, j) => `<span id="cp${n}w${j}">${esc(show[k])}</span>`).join(" ")}</span></div>\n`;
      tw.push(`tl.fromTo("#cp${n}", { opacity: 0, scale: 0.92, y: 10 }, { opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "back.out(2)" }, ${t0});`, `tl.set("#cp${n}", { opacity: 0 }, ${t1});`);
      gr.forEach((k, j) => {
        tw.push(`tl.set("#cp${n}w${j}", { color: "${accent}" }, ${r3(h.start + ws[k][1])});`);
        if (j < gr.length - 1) tw.push(`tl.set("#cp${n}w${j}", { color: "#fff" }, ${r3(h.start + ws[gr[j + 1]][1])});`);
      });
      n++;
    });
  }
}

const index = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #F3EBDD; }
      #root { position: relative; width: 100%; height: 100%; }
      @font-face { font-family: "Hanken Grotesk"; src: url("assets/fonts/hanken-var.woff2") format("woff2"); font-weight: 400 800; }
      @font-face { font-family: "Caveat Brush"; src: url("assets/fonts/caveat-brush.woff2") format("woff2"); font-weight: 400; }
      @font-face { font-family: "EB Garamond"; src: url("assets/fonts/ebgaramond-italic.ttf") format("truetype"); font-weight: 400 800; font-style: italic; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${TOTAL}" data-width="${W}" data-height="${H}">
    <div id="stage" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="0" style="position:absolute;inset:0;z-index:0;background:#F3EBDD url(assets/img/paper.jpg) center/cover"></div>
${trailer}${camLayers}    <div id="ovL" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="5" data-track-kind="graphics" style="position:absolute;inset:0;z-index:8;pointer-events:none">
${CLEAN ? "" : chips}${caps}    </div>
${body}    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      ${tw.join("\n      ")}
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`;
fs.writeFileSync(path.join(ROOT, "index.html"), index);
fs.writeFileSync(path.join(ROOT, "build", "beats.json"), JSON.stringify(hosts.map((h) => ({ id: h.id || h.film || "trailer", start: r3(h.start), dur: r3(h.dur), cam: !!h.cam })), null, 1));
const silent = hosts.filter((h) => h.id && h.id !== "END" && !audio.some((a) => a.id === `vo-${h.id}`)).map((h) => h.id);
console.log(`built ${hosts.length} segments, ${audio.length} audio clips, total ${TOTAL}s (${Math.floor(TOTAL / 60)}:${String(Math.floor(TOTAL % 60)).padStart(2, "0")})${silent.length ? `\n  silent beats (no voice file yet): ${silent.join(" ")}` : ""}`);
