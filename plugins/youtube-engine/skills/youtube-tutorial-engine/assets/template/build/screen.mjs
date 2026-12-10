// Real product screens with a camera: a browser window that shows captured screenshots (ui/shots.json, made by scripts/ui_chrome.py from the person's own Chrome, or by scripts/ui_capture.mjs)
// and zooms, pans, points, clicks and swaps to the next state, each move on a spoken word.
//
//   const s = screen(id, "storyboard", { fx });       // the first shot's name
//   s.show(0.1);                                      // the window rises in
//   s.zoom("scene3", c("scene"));                     // the camera eases to that target
//   s.cursor("editMotion", c("motion") - 0.7);        // the cursor glides there …
//   s.click("editMotion", c("motion"));               // … and clicks (ripple + a quiet click sound)
//   s.swap("motion-panel", c("motion") + 0.12);       // the next captured state takes over
//   s.box("prompt", c("prompt"));                     // a drawn outline;  s.spot(...) dims everything else
//   s.label("prompt", "the real prompt", c("prompt") + 0.2, { side: "right" });
//   s.wide(c("then"));                                // back out to the whole screen
//   return s.done();                                  // { html, js }
//
// Targets are names from the shot's "targets", or a literal [x, y, w, h] in the screenshot's own CSS pixels.
// Overlays (box, spot, label) clear themselves when the camera moves or the shot changes; pass { keep: true } to hold one.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { r3, esc, INK, CREAM, BRICK } from "./lib.mjs";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MF = path.join(ROOT, "ui", "shots.json");
export const UI = fs.existsSync(MF) ? JSON.parse(fs.readFileSync(MF, "utf8")) : { shots: {}, viewport: [1440, 810] };

export const screen = (id, first, opts = {}) => {
  const VP = UI.viewport || [1440, 810];
  const full = !!opts.full;
  const w = opts.w ?? (full ? 1920 : 1440), bar = full ? 0 : opts.bar ?? 40;
  const vh = Math.round((w * VP[1]) / VP[0]);
  const x = opts.x ?? (full ? 0 : Math.round((1920 - w) / 2)), y = opts.y ?? (full ? 0 : 110);
  const maxZoom = opts.maxZoom ?? 2.6, accent = opts.accent ?? BRICK, fx = opts.fx || (() => {});
  const W = `${id}-scr`, CAM = `${id}-cam`;
  let html = "", over = "", js = "", n = 0;
  const warn = (m) => console.warn(`  ! ${id}: ${m}`);

  // shots
  const used = [];
  const shotOf = (name) => {
    let s = used.find((u) => u.name === name);
    if (s) return s;
    const m = UI.shots[name];
    if (!m) warn(`screen "${name}" is not captured yet (ui/shots.json) → grey placeholder`);
    s = { name, i: used.length, k: w / (m?.w || VP[0]), h: (m?.h || VP[1]) * (w / (m?.w || VP[0])), targets: m?.targets || {}, file: m?.file, missing: !m };
    used.push(s);
    return s;
  };
  let cur = shotOf(first);
  let cam = { z: 1, px: 0, py: 0 };
  const live = [];                                   // overlays to clear on the next move
  const boxOf = (t) => {
    if (Array.isArray(t)) return t.map((v) => v * cur.k);
    const b = cur.targets[t];
    if (!b) { if (!cur.missing) warn(`no target "${t}" in screen "${cur.name}" → centre`); return [w * 0.35, Math.min(cur.h, vh) * 0.35, w * 0.3, Math.min(cur.h, vh) * 0.3]; }
    return b.map((v) => v * cur.k);
  };
  const clearLive = (t) => { for (const l of live.splice(0)) js += `tl.to("${l}", { opacity: 0, duration: 0.2, ease: "power2.in" }, ${r3(Math.max(0, t - 0.05))});\n`; };
  const camTo = (z, px, py, t, d) => {
    z = Math.max(1, z);
    px = Math.min(0, Math.max(w - w * z, px));
    py = cur.h * z <= vh ? 0 : Math.min(0, Math.max(vh - cur.h * z, py));
    clearLive(t);
    js += `tl.to("#${CAM}", { x: ${r3(px)}, y: ${r3(py)}, scale: ${r3(z)}, duration: ${d}, ease: "power3.inOut" }, ${r3(t)});\n`;
    js += `tl.to("#${id}-cur-in, #${id}-rip", { scale: ${r3(1 / z)}, duration: ${d}, ease: "power3.inOut" }, ${r3(t)});\n`;   // the cursor keeps its size on screen
    cam = { z, px, py };
  };
  // where a point of the shot sits on the stage with the camera as it is now
  const onStage = ([bx, by, bw, bh]) => [x + cam.px + bx * cam.z, y + bar + cam.py + by * cam.z, bw * cam.z, bh * cam.z];

  let curPos = null;
  const api = {
    x, y, w, h: vh + bar,
    show(t = 0.1, { dy = 40, d = 0.6 } = {}) { js += `tl.fromTo("#${W}", { opacity: 0, y: ${dy}, scale: 0.97 }, { opacity: 1, y: 0, scale: 1, duration: ${d}, ease: "expo.out" }, ${r3(Math.max(0, t))});\n`; return api; },
    hide(t, { d = 0.3 } = {}) { clearLive(t); js += `tl.to("#${W}", { opacity: 0, y: -16, duration: ${d}, ease: "power2.in" }, ${r3(t)});\n`; return api; },
    zoom(target, t, { pad = 44, d = 0.9, max } = {}) {
      const [bx, by, bw, bh] = boxOf(target);
      const z = Math.min(w / (bw + 2 * pad), vh / (bh + 2 * pad), max ?? maxZoom);
      camTo(z, w / 2 - (bx + bw / 2) * Math.max(1, z), vh / 2 - (by + bh / 2) * Math.max(1, z), t, d);
      return api;
    },
    wide(t, { d = 0.8 } = {}) { camTo(1, 0, cam.py / cam.z, t, d); return api; },
    // pan a tall capture: frac 0 = top, 1 = bottom
    pan(t, frac = 1, { d = 1.2, z = cam.z } = {}) { camTo(z, cam.px, -(cur.h * z - vh) * frac, t, d); return api; },
    cursor(target, t, { d = 0.7, at = [0.5, 0.55] } = {}) {
      const [bx, by, bw, bh] = boxOf(target), tx = bx + bw * at[0], ty = by + bh * at[1];
      if (!curPos) { curPos = [Math.min(w - 60, tx + 260 / cam.z), Math.min(cur.h - 40, ty + 190 / cam.z)]; js += `tl.set("#${id}-cur", { x: ${r3(curPos[0])}, y: ${r3(curPos[1])} }, 0);\ntl.to("#${id}-cur", { opacity: 1, duration: 0.2 }, ${r3(Math.max(0, t - 0.1))});\n`; }
      js += `tl.to("#${id}-cur", { x: ${r3(tx)}, y: ${r3(ty)}, duration: ${d}, ease: "power3.inOut" }, ${r3(t)});\n`;
      curPos = [tx, ty];
      return api;
    },
    click(target, t, { sound = "click" } = {}) {
      if (target) { const [bx, by, bw, bh] = boxOf(target); if (!curPos || Math.hypot(curPos[0] - bx - bw * 0.5, curPos[1] - by - bh * 0.55) > 2) api.cursor(target, t - 0.75); }   // not there yet: glide in first
      if (!curPos) { warn("click() needs a target the first time"); return api; }
      js += `tl.to("#${id}-cur-in", { scale: ${r3(0.82 / cam.z)}, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut" }, ${r3(t - 0.04)});\n`;
      js += `tl.set("#${id}-rip", { x: ${r3(curPos[0])}, y: ${r3(curPos[1])} }, ${r3(t - 0.01)});\ntl.fromTo("#${id}-rip-in", { opacity: 0.55, scale: 0.2 }, { opacity: 0, scale: 1, duration: 0.5, ease: "power2.out" }, ${r3(t)});\n`;
      if (sound) fx(t, sound);
      return api;
    },
    // the next captured state. { wipe: target } reveals it left to right inside that target first (text being typed, a bar filling)
    swap(name, t, { d = 0.22, wipe, wd = 0.9 } = {}) {
      const prev = cur, nx = shotOf(name);
      clearLive(t);
      if (wipe) {
        cur = nx;
        const [bx, by, bw, bh] = boxOf(wipe);
        const ins = (right) => `inset(${r3(by)}px ${r3(right)}px ${r3(Math.max(0, nx.h - by - bh))}px ${r3(bx)}px)`;
        js += `tl.set("#${id}-i${nx.i}", { opacity: 1, clipPath: "${ins(w - bx)}" }, ${r3(t)});\ntl.to("#${id}-i${nx.i}", { clipPath: "${ins(w - bx - bw)}", duration: ${wd}, ease: "none" }, ${r3(t)});\ntl.set("#${id}-i${nx.i}", { clipPath: "inset(0px 0px 0px 0px)" }, ${r3(t + wd + 0.02)});\n`;
      } else js += `tl.to("#${id}-i${nx.i}", { opacity: 1, duration: ${d}, ease: "power2.out" }, ${r3(t)});\n`;
      if (prev !== nx) js += `tl.set("#${id}-i${prev.i}", { opacity: 0 }, ${r3(t + (wipe ? wd : d) + 0.05)});\n`;
      cur = nx;
      return api;
    },
    box(target, t, { pad = 6, color = accent, keep = false, r = 10 } = {}) {
      const [bx, by, bw, bh] = boxOf(target), k = `${id}-bx${n++}`, sw = r3(5 / cam.z);
      html += `<svg class="abs" id="${k}" style="left:${r3(bx - pad)}px;top:${r3(by - pad)}px;overflow:visible;pointer-events:none;opacity:0" width="${r3(bw + 2 * pad)}" height="${r3(bh + 2 * pad)}"><rect id="${k}-r" x="0" y="0" width="${r3(bw + 2 * pad)}" height="${r3(bh + 2 * pad)}" rx="${r3(r / cam.z)}" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="100"/></svg>`;
      js += `tl.set("#${k}", { opacity: 1 }, ${r3(t)});\ntl.to("#${k}-r", { strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }, ${r3(t)});\n`;
      if (!keep) live.push(`#${k}`);
      return api;
    },
    spot(target, t, { pad = 10, dim = 0.5, keep = false, r = 12 } = {}) {
      const [bx, by, bw, bh] = boxOf(target), k = `${id}-sp${n++}`;
      html += `<div class="abs" id="${k}" style="left:${r3(bx - pad)}px;top:${r3(by - pad)}px;width:${r3(bw + 2 * pad)}px;height:${r3(bh + 2 * pad)}px;border-radius:${r3(r / cam.z)}px;box-shadow:0 0 0 6000px rgba(24,18,14,${dim});opacity:0;pointer-events:none"></div>`;
      js += `tl.to("#${k}", { opacity: 1, duration: 0.35, ease: "power2.out" }, ${r3(t)});\n`;
      if (!keep) live.push(`#${k}`);
      return api;
    },
    // a handwritten note beside the target, in stage pixels so it keeps its size at any zoom
    label(target, text, t, { side = "right", size = 40, w: lw = 420, rot = -2, keep = false } = {}) {
      const [sx, sy, sw2, sh2] = onStage(boxOf(target)), k = `${id}-lb${n++}`, g = 26;
      let lx = side === "left" ? sx - lw - g : side === "right" ? sx + sw2 + g : sx + sw2 / 2 - lw / 2;
      let ly = side === "top" ? sy - size * 1.6 - g : side === "bottom" ? sy + sh2 + g : sy + sh2 / 2 - size * 0.8;
      lx = Math.max(40, Math.min(1920 - lw - 40, lx)); ly = Math.max(40, Math.min(940 - size * 1.6, ly));
      over += `<div class="abs hand" id="${k}" style="left:${r3(lx)}px;top:${r3(ly)}px;width:max-content;max-width:${lw}px;padding:8px 22px 12px;border-radius:10px;background:${CREAM};box-shadow:0 12px 26px rgba(40,25,15,.28);font-size:${size}px;line-height:1.1;color:${INK};opacity:0;z-index:12">${text}</div>`;
      js += `tl.fromTo("#${k}", { opacity: 0, y: 14, scale: 0.94, rotation: ${rot * 2.5} }, { opacity: 1, y: 0, scale: 1, rotation: ${rot}, duration: 0.45, ease: "expo.out" }, ${r3(t)});\n`;
      if (!keep) live.push(`#${k}`);
      return api;
    },
    clear(t) { clearLive(t); return api; },
    // the target's box on the 1920×1080 stage with the camera as it is now: for your own graphics
    at(target) { return onStage(boxOf(target)); },
    done() {
      const imgs = used.map((s) => s.missing
        ? `<div class="abs" id="${id}-i${s.i}" style="left:0;top:0;width:${w}px;height:${vh}px;background:#E9E3D8;display:flex;align-items:center;justify-content:center;font-size:34px;color:#8A8177;opacity:${s.i ? 0 : 1}">screen not captured yet: ${esc(s.name)}</div>`
        : `<img id="${id}-i${s.i}" src="${s.file}" alt="" style="position:absolute;left:0;top:0;width:${w}px;height:${r3(s.h)}px;opacity:${s.i ? 0 : 1}" />`).join("\n    ");
      const chrome = bar ? `<div class="abs" style="left:0;right:0;top:0;height:${bar}px;background:#F4F1EC;border-bottom:1.5px solid #E2DCD0;display:flex;align-items:center;gap:9px;padding-left:18px">
    <span style="width:12px;height:12px;border-radius:6px;background:#E5675B"></span><span style="width:12px;height:12px;border-radius:6px;background:#E8B54B"></span><span style="width:12px;height:12px;border-radius:6px;background:#64B55B"></span>
    <span style="margin:0 auto;transform:translateX(-30px);padding:3px 26px;border-radius:8px;background:#fff;border:1px solid #E6E1D8;font-size:17px;color:#6B6158">${esc(opts.url ?? "app.atlabs.ai")}</span></div>` : "";
      const win = `<div class="abs" id="${W}" data-layout-allow-overflow style="left:${x}px;top:${y}px;width:${w}px;height:${vh + bar}px;border-radius:${full ? 0 : 16}px;background:#fff;${full ? "" : "border:1.5px solid #E2DCD0;box-shadow:0 34px 80px rgba(40,25,15,.3);"}overflow:hidden;opacity:0">
  ${chrome}
  <div class="abs" style="left:0;top:${bar}px;width:${w}px;height:${vh}px;overflow:hidden">
   <div class="abs" id="${CAM}" style="left:0;top:0;width:${w}px;height:${vh}px;transform-origin:0 0">
    ${imgs}
    ${html}
    <div class="abs" id="${id}-rip" style="left:0;top:0;width:0;height:0"><div id="${id}-rip-in" style="position:absolute;left:-46px;top:-46px;width:92px;height:92px;border-radius:50%;border:5px solid ${accent};opacity:0"></div></div>
    <div class="abs" id="${id}-cur" style="left:0;top:0;width:0;height:0;opacity:0"><svg id="${id}-cur-in" style="position:absolute;left:-5px;top:-4px;overflow:visible;transform-origin:5px 4px" width="46" height="56" viewBox="0 0 38 46"><path d="M4 3 L4 36 L13 28 L19 42 L25 39 L19 26 L31 26 Z" fill="#fff" stroke="#2B2622" stroke-width="2.5" stroke-linejoin="round"/></svg></div>
   </div>
  </div>
</div>`;
      return { html: win + over, js };
    },
  };
  return api;
};
