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

// Add one function per beat here. Patterns to copy: build/scenes.examples.mjs (hook, intro, chapter card, product UI, pro tip, sign-off).
// A beat with no scene shows its line as a placeholder, so the animatic always builds.

/* ---- end card: music only ---- */
SC.END = ({ id }) => ({
  html: `<div class="abs" style="left:0;right:0;top:400px;text-align:center"><img id="${id}-lg" src="assets/brand/atlabs-logo.png" style="height:120px;opacity:0" /><div class="hand" id="${id}-t" style="font-size:64px;color:${BRICK};margin-top:30px;opacity:0">Go make something move.</div></div>`,
  js: pop(`#${id}-lg`, 0.1, { dy: 20 }) + pop(`#${id}-t`, 0.45, { dy: 16 }),
  fadeOut: false,
});
