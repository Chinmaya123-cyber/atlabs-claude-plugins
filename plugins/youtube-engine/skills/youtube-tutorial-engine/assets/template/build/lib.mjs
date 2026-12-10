// Shared pieces for every tutorial (HyperFrames). Painted-paper stage. Change the colours and fonts here to restyle a channel.
// Each helper returns { html, js } — markup for a scene and GSAP lines for its paused timeline `tl`.
export const W = 1920, H = 1080;
export const INK = "#2B2622", SOFT = "#6B6158", TEAL = "#1F5E5B", BRICK = "#A8392B", MUSTARD = "#D9A43A", SLATE = "#3E5568", CREAM = "#FBF6EC", LINE = "#E4D9C6";
export const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
export const r3 = (x) => Math.round(x * 1000) / 1000;

export const BASE_CSS = `
@font-face { font-family: "Caveat Brush"; src: url("assets/fonts/caveat-brush.woff2") format("woff2"); }
@font-face { font-family: "Caveat"; src: url("assets/fonts/caveat-600.woff2") format("woff2"); font-weight: 600; }
@font-face { font-family: "EB Garamond"; src: url("assets/fonts/ebgaramond.ttf") format("truetype"); font-weight: 400 800; font-style: normal; }
@font-face { font-family: "EB Garamond"; src: url("assets/fonts/ebgaramond-italic.ttf") format("truetype"); font-weight: 400 800; font-style: italic; }
@font-face { font-family: "Hanken Grotesk"; src: url("assets/fonts/hanken-var.woff2") format("woff2"); font-weight: 400 800; }
#root { position: absolute; inset: 0; font-family: "Hanken Grotesk", Inter, sans-serif; color: ${INK}; overflow: hidden; }
.abs { position: absolute; }
.serif { font-family: "EB Garamond", Georgia, serif; }
.hand { font-family: "Caveat Brush", cursive; }
.w { display: inline-block; }
.k { color: ${BRICK}; font-style: italic; }
.print { position: absolute; background: ${CREAM}; padding: 12px; border-radius: 4px; box-shadow: 0 2px 0 rgba(80,60,40,0.06), 0 18px 40px rgba(70,50,30,0.22); }
.print img, .print video { display: block; width: 100%; height: 100%; object-fit: cover; border-radius: 2px; }
.label { position: absolute; left: 0; right: 0; bottom: -54px; text-align: center; font-family: "Caveat Brush", cursive; font-size: 34px; color: ${INK}; white-space: nowrap; }
.chip { position: absolute; display: inline-flex; align-items: center; gap: 12px; padding: 12px 24px; border-radius: 999px; background: ${CREAM}; border: 2px solid ${INK}; font-weight: 700; font-size: 28px; color: ${INK}; white-space: nowrap; box-shadow: 0 10px 22px rgba(70,50,30,0.14); }
.chip.on { background: ${BRICK}; border-color: ${BRICK}; color: #fff; }
.eyebrow { font-weight: 800; font-size: 28px; letter-spacing: 0.18em; text-transform: uppercase; color: ${BRICK}; }
.panel { position: absolute; background: rgba(251,246,236,0.94); border-radius: 18px; box-shadow: 0 24px 60px rgba(40,25,15,0.28); }
`;

export const sceneFile = (id, dur, html, js, { css = "", fadeIn = true, fadeOut = true } = {}) => `<template>
  <style>
${BASE_CSS}
${css}
  </style>
  <div id="root" data-composition-id="${id}" data-width="${W}" data-height="${H}">
    <div id="${id}-wrap" class="abs" style="inset:0">
${html}
    </div>
  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
${fadeIn ? `      tl.fromTo("#${id}-wrap", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0);` : ""}
${js}
${fadeOut ? `      tl.to("#${id}-wrap", { opacity: 0, duration: 0.25, ease: "power2.in" }, ${r3(Math.max(0.4, dur - 0.27))});` : ""}
      window.__timelines["${id}"] = tl;
    })();
  </script>
</template>
`;

// cue(word, nth) → seconds on the scene clock
export const makeCue = (timing, at = 0) => (word, nth = 1) => {
  const w = word.toLowerCase().replace(/[^a-z0-9']/g, "");
  let k = 0;
  for (const [x, t] of timing.words) if (x === w && ++k === nth) return at + t;
  throw new Error(`cue not found: ${word} (${nth}) in "${timing.text}"`);
};

// words rise in one by one (blur → sharp). text: "Most quality is *decided* here" (*x* = brick italic)
let wid = 0;
export const words = (id, text, t0, { stagger = 0.08, d = 0.45, dy = 18 } = {}) => {
  const parts = text.split(/(\s+)/);
  let html = "", js = "", i = 0, inAcc = false;
  for (const p of parts) {
    if (!p.trim()) { html += " "; continue; }
    if (p === "|") { html += "<br/>"; continue; }
    if (p.startsWith("*")) inAcc = true;
    const acc = inAcc;
    if (/\*[.,!?:]?$/.test(p)) inAcc = false;
    const clean = p.replace(/\*/g, "");
    const sid = `${id}-w${i}`;
    html += `<span class="w${acc ? " k" : ""}" id="${sid}">${esc(clean)}</span>`;
    js += `tl.fromTo("#${sid}", { opacity: 0, y: ${dy}, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: ${d}, ease: "power3.out" }, ${r3(t0 + i * stagger)});\n`;
    i++;
  }
  return { html, js, n: i };
};

export const pop = (sel, t, { dy = 30, d = 0.55, scale = 0.94, ease = "expo.out", rot } = {}) =>
  `tl.fromTo("${sel}", { opacity: 0, y: ${dy}, scale: ${scale}${rot !== undefined ? `, rotation: ${rot * 2.5}` : ""} }, { opacity: 1, y: 0, scale: 1${rot !== undefined ? `, rotation: ${rot}` : ""}, duration: ${d}, ease: "${ease}" }, ${r3(Math.max(0, t))});\n`;
export const fadeTo = (sel, t, o, d = 0.3) => `tl.to("${sel}", { opacity: ${o}, duration: ${d}, ease: "power2.inOut" }, ${r3(Math.max(0, t))});\n`;
export const out = (sel, t, { dy = -20, d = 0.3 } = {}) => `tl.to("${sel}", { opacity: 0, y: ${dy}, duration: ${d}, ease: "power2.in" }, ${r3(Math.max(0, t))});\n`;

// a mounted painted print
export const print = (id, src, { x, y, w, h, label = "", video = null, op = 0 }) =>
  `<div class="print" data-layout-allow-overflow id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:${op}">${
    video
      ? `<video id="${id}-v" class="clip" src="${video.src}" muted playsinline data-start="${r3(video.start)}" data-duration="${r3(video.dur)}" data-media-start="${r3(video.from)}" data-track-index="${video.lane ?? 2}"></video>`
      : `<img src="${src}" />`
  }${label ? `<div class="label" id="${id}-lb">${label}</div>` : ""}</div>`;

// a handwritten sticky / note
export const note = (id, html, { x, y, w = 420, rot = -2, bg = "#F2D27A", size = 38 }) =>
  `<div class="abs hand" id="${id}" style="left:${x}px;top:${y}px;width:${w}px;padding:26px 30px;background:${bg};font-size:${size}px;line-height:1.15;color:${INK};box-shadow:0 16px 34px rgba(70,50,30,0.25);opacity:0">${html}</div>`;

// chapter card: "Step 1" + title, full paper, brush underline
export const chapter = (id, step, titleTxt, t0 = 0, len = 1.9) => {
  const w = words(`${id}-ttl`, titleTxt, t0 + 0.35, { stagger: 0.09, d: 0.5, dy: 26 });
  const html = `<div class="abs" id="${id}-card" style="inset:0;background:url(assets/img/paper.jpg) center/cover;z-index:20">
  <div class="abs hand" id="${id}-step" style="left:0;right:0;top:330px;text-align:center;font-size:72px;color:${BRICK};opacity:0">${esc(step)}</div>
  <div class="abs serif" style="left:0;right:0;top:420px;text-align:center;font-size:140px;font-weight:500;color:${INK};line-height:1">${w.html}</div>
  <svg class="abs" style="left:560px;top:600px" width="800" height="60" viewBox="0 0 800 60"><path id="${id}-ul" d="M10 38 C 180 18, 420 52, 790 26" stroke="${BRICK}" stroke-width="14" stroke-linecap="round" fill="none" stroke-dasharray="820" stroke-dashoffset="820" opacity="0.85"/></svg>
</div>`;
  const js = `tl.fromTo("#${id}-step", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, ${r3(t0 + 0.1)});\n` + w.js +
    `tl.to("#${id}-ul", { strokeDashoffset: 0, duration: 0.6, ease: "power2.inOut" }, ${r3(t0 + 0.7)});\n` +
    `tl.to("#${id}-card", { opacity: 0, scale: 1.04, duration: 0.45, ease: "power2.inOut" }, ${r3(t0 + len)});\n`;
  return { html, js };
};

// Claude desktop window frame. Content goes inside #id-body (absolute coords in the window).
export const CW = { x: 110, y: 150, w: 1360, h: 860 };
export const claudeWin = (id, body, { x = CW.x, y = CW.y, w = CW.w, h = CW.h, op = 0, title = "" } = {}) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:22px;background:#FAF9F5;border:1.5px solid #E2DCD0;box-shadow:0 34px 80px rgba(40,25,15,0.30);overflow:hidden;opacity:${op}">
  <div class="abs" style="left:0;right:0;top:0;height:58px;border-bottom:1.5px solid #ECE6DA;display:flex;align-items:center;gap:12px;padding-left:22px;font-size:24px;color:#5E5850">
    <span style="width:13px;height:13px;border-radius:7px;background:#E5675B"></span><span style="width:13px;height:13px;border-radius:7px;background:#E8B54B"></span><span style="width:13px;height:13px;border-radius:7px;background:#64B55B"></span>
    <span style="margin-left:22px;color:#D97757;font-size:24px">✻</span><span style="font-weight:600;color:#3A3530">Claude</span><span style="color:#9A938A">· ${esc(title)}</span>
  </div>
  <div class="abs" id="${id}-body" style="left:0;top:58px;width:${w}px;height:${h - 58}px">${body}</div>
</div>`;

export const userBubble = (id, text, { x, y, w = 760, size = 28 }) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${w}px;padding:18px 24px;border-radius:20px;background:#EFEBE3;font-size:${size}px;line-height:1.45;color:#2F2B27;opacity:0">${text}</div>`;

export const toolRow = (id, tool, txt, { x, y }) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;display:flex;align-items:center;gap:12px;font-size:28px;color:#3A3530;opacity:0;white-space:nowrap"><img src="assets/brand/atlabs-mark.png" style="width:34px;height:34px;border-radius:6px" /><b>Atlabs</b><span>${txt}</span><span style="font-family:'IBM Plex Mono',monospace;font-size:24px;color:#8A847C;background:#F1EDE5;padding:3px 9px;border-radius:6px">${tool}</span><span id="${id}-ok" style="color:#3E8E5E;font-weight:800;opacity:0">✓</span></div>`;
export const toolRowJs = (id, t, tOk) => pop(`#${id}`, t, { dy: 12, d: 0.4 }) + `tl.to("#${id}-ok", { opacity: 1, duration: 0.2 }, ${r3(tOk)});\n`;

// typed text: reveal word by word between t0 and t1
export const typed = (id, text, t0, t1) => {
  const ws = text.split(" ");
  const per = Math.max(0.02, (t1 - t0) / ws.length);
  const html = ws.map((w, i) => `<span id="${id}-t${i}" style="opacity:0">${esc(w)}</span>`).join(" ");
  const js = ws.map((_, i) => `tl.set("#${id}-t${i}", { opacity: 1 }, ${r3(t0 + i * per)});\n`).join("");
  return { html, js };
};

// a "melt" drip icon row for the Melt-o-Meter
export const melts = (id, n, { x, y }) => {
  const drip = (i) => `<svg id="${id}-m${i}" class="abs" style="left:${i * 64}px;top:0;opacity:0" width="52" height="70" viewBox="0 0 52 70"><path d="M26 4 C 40 26, 48 38, 48 48 A 22 22 0 0 1 4 48 C 4 38, 12 26, 26 4 Z" fill="${BRICK}"/><path d="M18 46 a 8 8 0 0 0 8 8" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.6"/></svg>`;
  return `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${5 * 64}px;height:74px">${[0, 1, 2, 3, 4].map(drip).join("")}
  <div class="abs eyebrow" style="left:0;top:-36px;color:${INK}">Melt-o-meter</div></div>`;
};
export const meltsJs = (id, n, t) => [0, 1, 2, 3, 4].map((i) => i < n
  ? `tl.fromTo("#${id}-m${i}", { opacity: 0, y: -26, scale: 0.6 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(2)" }, ${r3(t + i * 0.18)});\n`
  : `tl.fromTo("#${id}-m${i}", { opacity: 0 }, { opacity: 0.18, duration: 0.3 }, ${r3(t)});\n`).join("");

// Riley's Rule card
export const rule = (id, num, text, t0) => {
  const w = words(`${id}-r`, text, t0 + 0.45, { stagger: 0.1, d: 0.5 });
  return {
    html: `<div class="abs" id="${id}" style="left:310px;top:230px;width:1200px;height:560px;background:${CREAM};border-radius:10px;box-shadow:0 30px 70px rgba(70,50,30,0.28);opacity:0">
  <div class="abs" style="left:0;right:0;top:70px;text-align:center" ><span class="eyebrow">${typeof num === "string" ? num : `Riley's Rule #${num}`}</span></div>
  <div class="abs hand" style="left:90px;right:90px;top:170px;text-align:center;font-size:92px;line-height:1.1;color:${INK}">${w.html}</div>
  <svg class="abs" style="left:420px;top:470px" width="360" height="40" viewBox="0 0 360 40"><path id="${id}-ul" d="M6 24 C 100 8, 240 34, 354 14" stroke="${BRICK}" stroke-width="10" stroke-linecap="round" fill="none" stroke-dasharray="380" stroke-dashoffset="380"/></svg>
</div>`,
    js: pop(`#${id}`, t0, { dy: 40, rot: -1.2 }) + w.js + `tl.to("#${id}-ul", { strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }, ${r3(t0 + 0.45 + w.n * 0.1 + 0.2)});\n`,
  };
};

// wipe from one image to another inside a print (clip-path reveal left → right)
export const wipe = (id, a, b, { x, y, w, h, label = "" }) =>
  `<div class="print" data-layout-allow-overflow id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:0"><div class="abs" style="left:12px;top:12px;right:12px;bottom:12px;overflow:hidden;border-radius:2px">
  <img src="${a}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover" />
  <img id="${id}-b" src="${b}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;clip-path:inset(0 100% 0 0)" />
  <div id="${id}-bar" class="abs" style="top:0;bottom:0;left:0;width:5px;background:#fff;box-shadow:0 0 12px rgba(0,0,0,0.4);opacity:0"></div></div>${label ? `<div class="label" id="${id}-lb">${label}</div>` : ""}</div>`;
export const wipeJs = (id, t, wpx, d = 0.8) =>
  `tl.to("#${id}-b", { clipPath: "inset(0 0% 0 0)", duration: ${d}, ease: "power2.inOut" }, ${r3(t)});\n` +
  `tl.fromTo("#${id}-bar", { opacity: 1, x: 0 }, { opacity: 1, x: ${wpx - 29}, duration: ${d}, ease: "power2.inOut" }, ${r3(t)});\n` +
  `tl.to("#${id}-bar", { opacity: 0, duration: 0.2 }, ${r3(t + d)});\n`;
