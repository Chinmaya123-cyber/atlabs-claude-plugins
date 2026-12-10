// Patterns to copy into scenes.mjs. This file is not used by the build.
// They belong to a sample script (see the cue words); change the ids, the cue words and the content to your beats.
// One function per beat: (S) => { html, js }.
//   S.c(word, nth, fallback) → the second that word is spoken, on this scene's clock. Key every entrance to a word.
//   S.fx(t, kind)            → a quiet sound effect (pop, whoosh, click, select, shimmer, chime, hit).
//   S.id, S.dur, S.text      → beat id, length in seconds, the spoken line.
// Coordinates are 1920×1080. Move with transform and opacity only. Keep UI at least 120 px above the bottom edge.
import { r3, esc, words, pop, fadeTo, out, note, chapter } from "./lib.mjs";
import { IMG, P16, sprint, vprint, head, ring, ringJs, tick, tickJs, hl, hlJs, cursor, pageDoc, pageFocus, appWin, INK, SOFT, TEAL, BRICK, MUSTARD, CREAM } from "./kit.mjs";

export const SC = {};
const chip = (id, text, { x, y, on = false, size = 28 }) => `<div class="chip${on ? " on" : ""}" id="${id}" style="left:${x}px;top:${y}px;font-size:${size}px;opacity:0">${text}</div>`;
const hand = (id, text, { x, y, w = 440, size = 40, color = INK, rot = -2 }) => `<div class="abs hand" id="${id}" style="left:${x}px;top:${y}px;width:max-content;max-width:${w}px;padding:6px 20px 10px;border-radius:10px;background:${CREAM};box-shadow:0 12px 26px rgba(40,25,15,.25);font-size:${size}px;line-height:1.1;color:${color};transform:rotate(${rot}deg);opacity:0">${text}</div>`;

/* ---- hook: host on camera. Graphics sit in the side columns, behind the host (the cutout layer goes over them). ---- */
SC.R1 = ({ c, fx, id }) => {
  const p = c("page"), a = c("animate");
  fx(0.15, "whoosh"); fx(p - 0.2, "pop");
  return {
    html: sprint(`${id}-p1`, IMG("placeholder"), { x: 70, y: 120, w: 440 }) + sprint(`${id}-p2`, IMG("placeholder"), { x: 170, y: 330, w: 380 }) +
      pageDoc(`${id}-pg`, { x: 1470, y: 110, view: 740, scale: 0.5 }) + hand(`${id}-n`, "0 frames animated by hand", { x: 1436, y: 560 }),
    js: pop(`#${id}-p1`, 0.15, { rot: -4 }) + pop(`#${id}-p2`, 0.4, { rot: 3 }) + pop(`#${id}-pg`, p - 0.25, { dy: 50, rot: 2 }) + pop(`#${id}-n`, a - 0.2, { dy: 12, rot: -2 }),
    fadeIn: false,
  };
};

/* ---- intro: name plate, then the promise as numbered chips ---- */
SC.R2 = ({ c, fx, id, ep }) => {
  const f = c("three"), e = c("edit"), steps = ep.steps?.names || ["One", "Two", "Three"];
  fx(f - 0.1, "pop");
  return {
    html: `<div class="abs" id="${id}-nm" style="left:80px;top:500px;padding:14px 26px 16px;background:${CREAM};border-radius:10px;box-shadow:0 14px 30px rgba(40,25,15,.28);opacity:0"><div class="hand" style="font-size:60px;line-height:1;color:${INK}">${esc(ep.host?.name || "Riley")}</div><div style="font-size:20px;font-weight:700;letter-spacing:.12em;color:${SOFT}">${esc(ep.host?.tag || "ATLABS AI HOST")}</div></div>` +
      steps.map((s, i) => `<div class="chip" id="${id}-s${i}" style="left:1430px;top:${150 + i * 96}px;font-size:30px;opacity:0"><span style="color:${BRICK};font-weight:800">${i + 1}</span>${esc(s)}</div>`).join(""),
    js: pop(`#${id}-nm`, 0.25, { dy: 20 }) + out(`#${id}-nm`, f - 0.6) + steps.map((_, i) => pop(`#${id}-s${i}`, f - 0.1 + i * 0.14, { dy: 14, d: 0.4 })).join("") +
      `tl.to("#${id}-s${steps.length - 1}", { scale: 1.08, duration: 0.35, ease: "back.out(2)" }, ${r3(e - 0.1)});\n`,
  };
};

/* ---- chapter card, then the page with one section lit at a time ---- */
SC.b03 = ({ c, fx, id }) => {
  const ch = chapter(id, "Step 1", "The page", 0, 1.7);
  const keys = [["style", c("style", 1, 2.2)], ["world", c("world", 1, 2.8)], ["cast", c("cast", 1, 3.3)], ["scenes", c("script", 1, 4)]];
  fx(0.1, "whoosh");
  return {
    html: pageDoc(`${id}-pg`, { x: 600, y: 120, view: 800 }) + ch.html,
    js: ch.js + pop(`#${id}-pg`, 1.6, { dy: 40 }) + keys.map(([k, t]) => pageFocus(`${id}-pg`, k, t - 0.1)).join(""),
  };
};

/* ---- the real product UI: window, cursor that glides to the button, a ring and a tick on the click ---- */
SC.b04 = ({ c, fx, id }) => {
  const p = c("paste"), s = c("style"), g = c("generate");
  const body = `<div class="abs" style="left:60px;top:50px;width:900px;height:560px;border-radius:16px;background:#fff;border:1.5px solid #EEE9E0;padding:28px 32px;font-size:22px;line-height:1.5;color:#4A433C" id="${id}-box"><span id="${id}-tx" style="opacity:0">Create a 1:30 animated short film titled …</span></div>
  <div class="abs" style="left:1010px;top:50px;width:530px;height:330px;border-radius:16px;background:#fff;border:1.5px solid #EEE9E0;overflow:hidden" id="${id}-st"><img src="${IMG("placeholder")}" style="width:100%;height:250px;object-fit:cover" /><div style="padding:18px 24px;font-size:24px;font-weight:700">Painted Gouache Film</div></div>
  <div class="abs" id="${id}-btn" style="left:1010px;top:520px;width:530px;height:90px;border-radius:16px;background:#F05605;color:#fff;font-size:32px;font-weight:800;display:flex;align-items:center;justify-content:center">Generate</div>`;
  fx(p, "pop"); fx(g + 0.05, "click");
  return {
    html: appWin(`${id}-w`, body, 0) + cursor(`${id}-cur`, 700, 520) + ring(`${id}-rg`, 1435, 425, 280, 180, TEAL) + tick(`${id}-ok`, 1650, 700),
    js: pop(`#${id}-w`, 0.1, { dy: 40 }) + fadeTo(`#${id}-tx`, p, 1, 0.4) + ringJs(`${id}-rg`, s - 0.1) + fadeTo(`#${id}-cur`, g - 0.9, 1, 0.2) +
      `tl.to("#${id}-cur", { x: 730, y: 290, duration: 0.7, ease: "power3.inOut" }, ${r3(g - 0.8)});\ntl.to("#${id}-btn", { scale: 0.96, duration: 0.1, yoyo: true, repeat: 1, ease: "power2.inOut" }, ${r3(g)});\n` + tickJs(`${id}-ok`, g + 0.15),
  };
};

/* ---- a pro tip (at most two per video): headline, one print, a sticky note, a highlight that sweeps on the key phrase ---- */
SC.b05 = ({ c, fx, id }) => {
  const s = c("secret"), sh = c("shot");
  fx(0.1, "whoosh"); fx(s - 0.1, "shimmer");
  const h = head(`${id}-h`, "Pro tip", "Tell the model the *secret*", 0.1, { x: 110, y: 150 });
  return {
    html: h.html + sprint(`${id}-p`, IMG("placeholder"), { x: 110, y: 380, w: 820, label: "the reveal shot" }) +
      note(`${id}-n`, `The island is ${hl(`${id}-hl`, "a sleeping turtle")}`, { x: 1080, y: 430, w: 560, rot: 2, size: 52 }),
    js: h.js + pop(`#${id}-p`, 0.5, { rot: -1.5 }) + pop(`#${id}-n`, s - 0.2, { dy: 24, rot: 2 }) + hlJs(`${id}-hl`, sh - 0.2),
  };
};

/* ---- sign-off: host on camera, pointer to the description ---- */
SC.R3 = ({ c, fx, id }) => {
  const d = c("description"), g = c("go");
  fx(d - 0.1, "pop");
  return {
    html: hand(`${id}-d`, "the full page ↓ in the description", { x: 90, y: 520, w: 520, size: 44, rot: -2 }) + chip(`${id}-nx`, "Next: episode two", { x: 1440, y: 300, on: true, size: 30 }),
    js: pop(`#${id}-d`, d - 0.2, { dy: 16, rot: -2 }) + pop(`#${id}-nx`, g - 0.4, { dy: 14 }),
    fadeOut: false,
  };
};


// ---- Real product screens with a camera (references/ui-capture.md). Needs: import { screen } from "./screen.mjs";
// The shots and targets are in ui/shots.json with the pictures in assets/ui/, captured from the person's signed-in Chrome
// (scripts/ui_page.js + ui_chrome.py) or by scripts/ui_capture.mjs from ui/plan.json.
// EX.realScreen = ({ c, fx, id }) => {
//   const s = screen(id, "editor", { fx });           // the first captured state
//   s.show(0.1);
//   s.zoom("scene3", c("scene"));                     // ease in on the card being talked about
//   s.box("scene3", c("scene") + 0.5);
//   s.click("editMotion", c("motion"));               // the cursor glides over and clicks
//   s.swap("prompt", c("motion") + 0.12);             // the next captured state
//   s.zoom("promptBox", c("prompt"));
//   s.label("promptBox", "the real prompt", c("prompt") + 0.3, { side: "right" });
//   s.wide(c("then"));
//   return s.done();
// };
