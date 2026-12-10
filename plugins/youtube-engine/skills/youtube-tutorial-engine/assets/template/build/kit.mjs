// Reusable scene pieces: prints that play film shots, a text page, the Atlabs app window, an edit timeline, rings, ticks, highlights.
// Film-specific data (shot lengths, the page text, the cut list) lives in build/film.json, so this file never changes between episodes.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { INK, SOFT, TEAL, BRICK, MUSTARD, SLATE, CREAM, LINE, esc, r3, words, pop } from "./lib.mjs";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const FILM_FILE = path.join(ROOT, "build", "film.json");
// film.json: { clips: {"01": seconds}, page: [[key, heading|null, text, lines]], cut: [[shot, in, out]], vo: [[speaker, at, len, added?]], text: [[at, len]], total: seconds, steps: [...] }
export const FILM = { clips: {}, page: [], cut: [], vo: [], text: [], total: 60, steps: ["Script", "Screenplay", "Style", "Cast", "Generate"], ...(fs.existsSync(FILM_FILE) ? JSON.parse(fs.readFileSync(FILM_FILE, "utf8")) : {}) };

export const IMG = (n) => `assets/img/${n}.jpg`;
export const SH = (n) => `assets/img/sh/s${n}.jpg`;
export const SHF = (n) => `assets/img/sh/s${n}_first.jpg`;
export const SHL = (n) => `assets/img/sh/s${n}_last.jpg`;
export const SHV = (n) => `assets/film/sh/s${n}.mp4`;
export const ORANGE = "#F05605", NAVY = "#263B5E";
export const CLIPDUR = FILM.clips;
export const P16 = (w) => Math.round(((w - 24) * 9) / 16 + 24);
const cover = "position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover";
let lane = 20;

// a mounted print that plays one film shot. Under the video sits the shot's last frame, so the picture holds when the clip ends.
// still:true keeps the first frame on top until the video starts (a still that starts to move).
export const vprint = (id, n, { x, y, w, h = P16(w), start, from = 0, dur, label = "", op = 0, still = false, src, clipDur }) => {
  const d = r3(Math.min(dur ?? 99, (clipDur ?? CLIPDUR[n] ?? 5) - from - 0.08));
  return {
    html: `<div class="print" data-layout-allow-overflow id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:${op}"><div class="abs" style="left:12px;top:12px;right:12px;bottom:12px;overflow:hidden;border-radius:2px">
  <img src="${SHL(n)}" style="${cover}" />${still ? `<img id="${id}-st" src="${SHF(n)}" style="${cover}" />` : ""}
  <video id="${id}-v" class="clip" src="${src ?? SHV(n)}" muted playsinline data-start="${r3(start)}" data-duration="${d}" data-media-start="${r3(from)}" data-track-index="${lane++}" style="${cover}"></video></div>${label ? `<div class="label" id="${id}-lb">${label}</div>` : ""}</div>`,
    js: still ? `tl.set("#${id}-st", { opacity: 0 }, ${r3(start + 0.15)});\n` : "",
  };
};
export const sprint = (id, src, { x, y, w, h = P16(w), label = "", op = 0 }) =>
  `<div class="print" data-layout-allow-overflow id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:${op}"><img src="${src}" />${label ? `<div class="label" id="${id}-lb">${label}</div>` : ""}</div>`;

// eyebrow + serif headline that rises word by word
export const head = (id, eyebrow, text, t0, { x = 110, y = 140, size = 76, w = 1200, align = "left" } = {}) => {
  const wd = text ? words(id, text, t0 + (eyebrow ? 0.15 : 0), { stagger: 0.07 }) : { html: "", js: "" };
  return {
    html: `<div class="abs" style="left:${x}px;top:${y}px;width:${w}px;text-align:${align}">${eyebrow ? `<div class="eyebrow" id="${id}-eb" style="opacity:0">${eyebrow}</div>` : ""}<div class="serif" style="font-size:${size}px;line-height:1.05;margin-top:6px;font-weight:500">${wd.html}</div></div>`,
    js: (eyebrow ? pop(`#${id}-eb`, t0, { dy: 10, d: 0.4 }) : "") + wd.js,
  };
};

// hand-drawn ring that draws on
export const ring = (id, cx, cy, rx, ry, color = BRICK, sw = 8) =>
  `<svg class="abs" style="left:${cx - rx - 12}px;top:${cy - ry - 12}px;overflow:visible;pointer-events:none" width="${2 * rx + 24}" height="${2 * ry + 24}"><ellipse id="${id}" cx="${rx + 12}" cy="${ry + 12}" rx="${rx}" ry="${ry}" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="100" transform="rotate(-10 ${rx + 12} ${ry + 12})"/></svg>`;
export const ringJs = (id, t, d = 0.45) => `tl.to("#${id}", { strokeDashoffset: 0, duration: ${d}, ease: "power2.inOut" }, ${r3(t)});\n`;

export const tick = (id, x, y, size = 46) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${size}px;height:${size}px;border-radius:50%;background:${TEAL};color:#fff;font-weight:800;font-size:${Math.round(size * 0.6)}px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(20,60,55,.35);opacity:0">✓</div>`;
export const tickJs = (id, t) => `tl.fromTo("#${id}", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)" }, ${r3(t)});\n`;

// small voice chip: bars that move while the voice is "speaking"
export const wave = (id, { x, y, n = 7, color = TEAL, w = 70, h = 44, bw = 5, gap = 4, op = 0, bg = CREAM }) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:12px;background:${bg};${bg === "transparent" ? "" : "box-shadow:0 8px 18px rgba(40,25,15,.2);"}display:flex;align-items:center;justify-content:center;gap:${gap}px;opacity:${op}">${Array.from({ length: n }, (_, k) => `<span id="${id}-b${k}" style="width:${bw}px;height:${Math.round(h * (0.28 + ((k * 7 + 3) % 5) * 0.1))}px;border-radius:3px;background:${color}"></span>`).join("")}</div>`;
export const waveJs = (id, t, n = 7, dur = 1.6, speed = 0.17) =>
  Array.from({ length: n }, (_, k) => `tl.fromTo("#${id}-b${k}", { scaleY: 0.45 }, { scaleY: 1.3, duration: ${r3(speed + (k % 3) * 0.04)}, repeat: ${Math.max(1, Math.round(dur / speed / 2) * 2 - 1)}, yoyo: true, ease: "sine.inOut" }, ${r3(t + k * 0.03)});\n`).join("");

// highlight that sweeps across a phrase
export const hl = (id, text, color = "rgba(217,164,58,.55)") => `<span id="${id}" style="background:linear-gradient(${color},${color}) no-repeat 0 0 / 0% 100%;border-radius:4px;padding:1px 2px">${text}</span>`;
export const hlJs = (id, t, d = 0.5) => `tl.to("#${id}", { backgroundSize: "100% 100%", duration: ${d}, ease: "power2.out" }, ${r3(t)});\n`;

export const cursor = (id, x, y) => `<svg class="abs" id="${id}" style="left:${x}px;top:${y}px;opacity:0;filter:drop-shadow(0 4px 6px rgba(0,0,0,.3));z-index:9" width="38" height="46" viewBox="0 0 38 46"><path d="M4 3 L4 36 L13 28 L19 42 L25 39 L19 26 L31 26 Z" fill="#fff" stroke="#2B2622" stroke-width="2.5" stroke-linejoin="round"/></svg>`;

/* ---------------- the page (the real text the film was made from, shortened; sections come from film.json) ---------------- */
export const PAGE = FILM.page;
const LH = 27, HD = 32, GAP = 16;
export const PAGE_Y = (() => { let y = 40; const o = {}; for (const [k, hd, , n] of PAGE) { o[k] = y; y += (hd ? HD : 0) + n * LH + GAP; } o.end = y + 24; return o; })();
// full page: 720 wide. `view` = visible height (the rest scrolls).
export const pageDoc = (id, { x, y, view = 800, op = 0, scale = 1 }) =>
  `<div class="abs" id="${id}" style="left:${x}px;top:${y}px;width:${720 * scale}px;height:${view * scale}px;overflow:hidden;background:${CREAM};border-radius:6px;box-shadow:0 2px 0 rgba(80,60,40,.06),0 22px 50px rgba(70,50,30,.26);opacity:${op}">
  <div id="${id}-in" style="position:absolute;left:0;top:0;width:720px;transform-origin:0 0;transform:scale(${scale});padding:40px 44px 0;font-size:19px;line-height:${LH}px;color:#4A433C">
${PAGE.map(([k, hd, tx, n]) => `    <div id="${id}-${k}" style="height:${(hd ? HD : 0) + n * LH}px;margin-bottom:${GAP}px;overflow:hidden">${hd ? `<div style="height:${HD}px;font-weight:800;font-size:17px;letter-spacing:.16em;color:${BRICK}">${hd}</div>` : ""}${esc(tx)}</div>`).join("\n")}
  </div></div>`;
// light one section, dim the rest
export const pageFocus = (id, key, t) => PAGE.map(([k]) => `tl.to("#${id}-${k}", { opacity: ${k === key || key === null ? 1 : 0.28}, duration: 0.35, ease: "power2.inOut" }, ${r3(t)});\n`).join("");

/* ---------------- Atlabs app window ---------------- */
const STEPS = FILM.steps;
export const AW = { x: 160, y: 150, w: 1600, h: 800 };
export const appWin = (id, body, active) =>
  `<div class="abs" id="${id}" style="left:${AW.x}px;top:${AW.y}px;width:${AW.w}px;height:${AW.h}px;border-radius:22px;background:#FBFAF8;border:1.5px solid #E6E1D8;box-shadow:0 34px 80px rgba(40,25,15,.28);overflow:hidden;opacity:0">
  <div class="abs" style="left:0;right:0;top:0;height:70px;background:#fff;border-bottom:1.5px solid #EEE9E0;display:flex;align-items:center;padding:0 26px;gap:12px">
    <img src="assets/brand/atlabs-mark.png" style="width:36px;height:36px;border-radius:9px" /><b style="font-size:26px;width:150px">Atlabs</b>
    <div style="margin:0 auto;display:flex;gap:10px;align-items:center;font-size:22px;font-weight:600">${STEPS.map((s, i) => `<span id="${id}-st${i}" style="padding:7px 18px;border-radius:999px;background:${i === active ? ORANGE : "rgba(240,86,5,0)"};color:${i === active ? "#fff" : i < active ? "#3A3530" : "#A39C92"}">${s}</span>${i < 4 ? `<span style="color:#CFC8BC">›</span>` : ""}`).join("")}</div>
    <div style="width:186px"></div>
  </div>
  <div class="abs" id="${id}-body" style="left:0;top:70px;width:${AW.w}px;height:${AW.h - 70}px;overflow:hidden">${body}</div>
</div>`;
export const stepTo = (id, from, to, t) => `tl.to("#${id}-st${from}", { backgroundColor: "rgba(240,86,5,0)", color: "#3A3530", duration: 0.3 }, ${r3(t)});\ntl.to("#${id}-st${to}", { backgroundColor: "${ORANGE}", color: "#fff", duration: 0.3 }, ${r3(t)});\n`;

/* ---------------- the edit timeline (real cut times of the finished film, from film.json) ---------------- */
export const CUT = FILM.cut;
export const VO = FILM.vo;
const VCOL = Object.fromEntries([...new Set(VO.map((v) => v[0]))].map((s, i) => [s, s === "n" ? SLATE : ["#C9982B", BRICK, NAVY, TEAL, "#7A5C8E", MUSTARD][i % 6]]));
export const TL = { x: 110, w: 1700, pad: 150, total: FILM.total };
export const tx = (s) => TL.pad + (s / TL.total) * (TL.w - TL.pad - 24);
// opts.hide: ids start hidden (opacity 0) so a scene can land them; every block has an id: `${id}-c${shot}`, `${id}-v${i}`, `${id}-mu`, `${id}-cp${i}`
export const timeline = (id, { y, op = 0, hideAdded = false, hideMusic = false, hideText = false, extra = "" }) => {
  const row = (label, top, h, inner) => `<div class="abs" style="left:0;top:${top}px;width:${TL.w}px;height:${h}px"><div class="abs" style="left:22px;top:0;height:${h}px;display:flex;align-items:center;font-size:17px;font-weight:800;letter-spacing:.14em;color:#8A8177">${label}</div>${inner}</div>`;
  const clips = CUT.map(([n, a, b]) => `<div class="abs" id="${id}-c${n}" style="left:${r3(tx(a))}px;top:0;width:${r3(tx(b) - tx(a) - 3)}px;height:84px;border-radius:7px;background:#ddd url(${SH(n)}) center/cover;box-shadow:inset 0 0 0 1.5px rgba(43,38,34,.25)"></div>`).join("");
  const vo = VO.map(([sp, at, len, added], i) => `<div class="abs" id="${id}-v${i}" style="left:${r3(tx(at))}px;top:4px;width:${r3(Math.max(10, tx(at + len) - tx(at)))}px;height:36px;border-radius:6px;background:${added ? MUSTARD : VCOL[sp]};opacity:${added && hideAdded ? 0 : added ? 1 : 0.85}"></div>`).join("");
  const caps = VO.map(([, at, len], i) => `<div class="abs" id="${id}-cp${i}" style="left:${r3(tx(at))}px;top:4px;width:${r3(Math.max(8, tx(at + len) - tx(at) - 2))}px;height:26px;border-radius:5px;background:#B7AFA3;opacity:${hideText ? 0 : 1}"></div>`).join("") +
    FILM.text.map(([at, len], i) => `<div class="abs" id="${id}-tx${i}" style="left:${r3(tx(at))}px;top:-2px;width:${r3(tx(at + len) - tx(at))}px;height:38px;border-radius:6px;background:${BRICK};opacity:${hideText ? 0 : 1}"></div>`).join("");
  const mu = `<div class="abs" id="${id}-mu" style="left:${TL.pad}px;top:4px;width:${TL.w - TL.pad - 24}px;height:36px;border-radius:6px;background:repeating-linear-gradient(90deg,#5E8F8B 0 3px,#3F7773 3px 7px);transform-origin:0 50%;opacity:${hideMusic ? 0 : 1}"></div>`;
  return `<div class="panel" id="${id}" style="left:${TL.x}px;top:${y}px;width:${TL.w}px;height:292px;opacity:${op};background:#FBF6EC">
  ${row("VIDEO", 22, 84, clips)}${row("VOICE", 122, 44, vo)}${row("MUSIC", 174, 44, mu)}${row("TEXT", 228, 40, caps)}${extra}
</div>`;
};
export { INK, SOFT, TEAL, BRICK, MUSTARD, SLATE, CREAM, LINE };
