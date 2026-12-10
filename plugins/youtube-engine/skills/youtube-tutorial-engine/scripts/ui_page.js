// Page helper for capturing real screens from the person's own signed-in browser (references/ui-capture.md, route A).
// Run this whole file once in the page with the browser's JavaScript tool; it answers "ready". Then call:
//   __yt.hide()                         hides what never belongs in a public video (credit balance, account button, support bubble)
//   __yt.hide([".banner", { text: "Edit your scenes seamlessly", up: 1 }], ["text:Jo"])   also hides these, and blurs those
//   __yt.tiles()                        the page size and the regions to capture (2 × 2 by default), in page pixels
//   __yt.boxes({ editMotion: "text:Edit motion", card3: { text: "Scene 3", up: 3 }, player: "video" })
//                                       where each named target is: [x, y, w, h] in page pixels, or null when it is not on the page
// It only reads the layout and changes how things are drawn in this tab. It reads no cookies, storage or passwords, and a reload undoes it.
(() => {
  const PRIVATE = [/^[\d,]+(\.\d+)?$/, /^[A-Z]$/, /^US$/];                   // a bare number (credits), one capital (account), a staff pill
  const vis = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 2 && r.height > 2 && s.visibility !== "hidden" && s.display !== "none"; };
  const norm = (t) => (t || "").trim().replace(/\s+/g, " ").toLowerCase();
  const control = (e) => e.closest("button, a, [role=button], [role=tab], [role=menuitem]");
  // "text:Edit motion" = the smallest visible element whose whole text is that (capitals ignored); anything else is a CSS selector
  const all = (q) => {
    if (!q.startsWith("text:")) return [...document.querySelectorAll(q)].filter(vis);
    const want = norm(q.slice(5));
    const hits = [...document.querySelectorAll("body *")].filter((e) => vis(e) && norm(e.innerText) === want);
    return hits.filter((e) => !hits.some((o) => o !== e && e.contains(o)));
  };
  // a target is a selector string, or { sel | text, nth, up, pad, exact }: words take the button around them unless exact, up climbs n parents
  const find = (t) => {
    const o = typeof t === "string" ? { sel: t } : t, q = o.sel || (o.text ? "text:" + o.text : "");
    return all(q).map((e) => {
      if (!o.exact) { const c = control(e); if (c) { const a = e.getBoundingClientRect(), z = c.getBoundingClientRect(); if (z.width * z.height <= 8 * Math.max(1, a.width * a.height)) e = c; } }
      for (let i = 0; i < (o.up || 0) && e.parentElement; i++) e = e.parentElement;
      return e;
    });
  };
  const hideEl = (e) => { e.dataset.ytHid = "1"; e.style.setProperty("visibility", "hidden", "important"); };
  const hide = (extra = [], blur = []) => {
    let n = 0;
    for (const e of document.querySelectorAll("button, a, [role=button], span, div, p")) {
      if (e.dataset.ytHid || e.children.length > 3) continue;
      const t = (e.innerText || "").trim();
      if (t && PRIVATE.some((r) => r.test(t))) { hideEl(control(e) || e); n++; }
    }
    for (const q of ["#atlabs-crisp-launcher", ".crisp-client", ...extra]) for (const e of find(q)) { hideEl(e); n++; }
    for (const q of blur) for (const e of find(q)) { e.style.setProperty("filter", "blur(14px)", "important"); n++; }
    return n;
  };
  const boxes = (map) => {
    const out = {};
    for (const [k, t] of Object.entries(map)) {
      const o = typeof t === "string" ? {} : t, e = find(t)[o.nth || 0];
      if (!e) { out[k] = null; continue; }
      const r = e.getBoundingClientRect(), p = o.pad || 0;
      out[k] = [Math.round(r.x - p), Math.round(r.y - p), Math.round(r.width + 2 * p), Math.round(r.height + 2 * p)];
    }
    return out;
  };
  const tiles = (cols = 2, rows = 2) => {
    const w = innerWidth, h = innerHeight, xs = [...Array(cols + 1)].map((_, i) => Math.round((i * w) / cols)), ys = [...Array(rows + 1)].map((_, j) => Math.round((j * h) / rows)), regions = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) regions.push([xs[i], ys[j], xs[i + 1], ys[j + 1]]);
    return { size: `${w}x${h}`, dpr: devicePixelRatio, cols, rows, regions, page: location.host + location.pathname.replace(/[0-9a-f]{8}-[0-9a-f-]{20,}/gi, "…") };
  };
  window.__yt = { hide, boxes, tiles };
  return "ready";
})()
