#!/usr/bin/env node
// Real product screens for the tutorial: opens the Atlabs project (or any web page) in a browser profile kept on this computer,
// takes sharp screenshots of the states the script talks about, and writes down where things are, so scenes can zoom to them.
//
//   node ui_capture.mjs status                                   is the capture browser installed, and is it signed in?
//   node ui_capture.mjs login  [url]                             a visible window: THE PERSON signs in, then closes it
//   node ui_capture.mjs probe  <url> --project <dir> [--name x] [--do '<json steps>'] [--viewport 1440x810]
//                                                                a look-around: one screenshot + every control and label with its box
//   node ui_capture.mjs shoot  --project <dir> [--only a,b]      runs <dir>/ui/plan.json → assets/ui/*.jpg + ui/shots.json
//
// It only looks. Clicks are for opening tabs, panels and menus; anything that could spend credits or change the project
// (generate, export, delete, add, toggles, typing) is refused unless that step carries "ok": true, which is only for a click
// the person agreed to in so many words.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";

const HOME = os.homedir();
const TOOLS = process.env.YT_ENGINE_TOOLS || path.join(HOME, ".youtube-engine");
const PROFILE = process.env.YT_ENGINE_PROFILE || path.join(TOOLS, "browser-profile");
const INSTALL = `npm install --prefix "${TOOLS}" playwright-core`;
const args = process.argv.slice(2), cmd = args[0];
const opt = (k, d) => { const i = args.indexOf(k); return i > 0 ? args[i + 1] : d; };
const die = (m, code = 1) => { console.error(m); process.exit(code); };
const ME = path.resolve(process.argv[1]);

function playwright(project) {
  const roots = [project && path.join(project, "package.json"), path.join(TOOLS, "package.json"), process.env.YT_ENGINE_NODE_MODULES && path.join(process.env.YT_ENGINE_NODE_MODULES, "..", "package.json"), ME].filter(Boolean);
  for (const r of roots) for (const n of ["playwright-core", "playwright"]) { try { return createRequire(r)(n).chromium; } catch {} }
  return null;
}
const CHROME = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"].find((p) => fs.existsSync(p));

async function open(chromium, { headless, viewport = [1440, 810], scale = 2 }) {
  fs.mkdirSync(PROFILE, { recursive: true });
  const o = { headless, viewport: { width: viewport[0], height: viewport[1] }, deviceScaleFactor: scale,
    // without the automation flags, so Google and other sign-in providers accept the window
    ignoreDefaultArgs: ["--enable-automation"], args: ["--disable-blink-features=AutomationControlled"] };
  try { return await chromium.launchPersistentContext(PROFILE, { ...o, ...(CHROME ? { channel: "chrome" } : {}) }); }
  catch (e) {
    if (/ProcessSingleton|profile.*in use|SingletonLock/i.test(String(e))) die("The capture browser is already open (a sign-in window?). Close it and run this again.", 4);
    if (!CHROME) die(`No browser to capture with. Install Google Chrome, or run: npx --yes playwright install chromium\n${String(e).split("\n")[0]}`, 2);
    throw e;
  }
}

// What never belongs in a public video: the support bubble, the credit balance, the account button, staff-only tools.
const HIDE_DEFAULT = ["#atlabs-crisp-launcher", ".crisp-client", "text=/^[\\d,]+(\\.\\d+)?$/", "text=/^[A-Z]$/", "text=/^US$/"];
const QUIET_CSS = `*, *::before, *::after { caret-color: transparent !important; scroll-behavior: auto !important; }`;
const RISKY = /\b(generate|regenerate|export|delete|remove|buy|upgrade|subscribe|publish|pay|purchase|confirm|apply|save|create|add|duplicate|animate|upscale|retry|restore|clone|start|continue|submit|send|upload|approve|accept|invite|rename|merge|split|trim|replace|reset|try for free|log ?out|sign ?out)\b/i;

async function hideThings(page, hide) {
  const css = hide.filter((h) => !h.startsWith("text=")).map((s) => `${s} { visibility: hidden !important; }`).join("\n");
  await page.addStyleTag({ content: QUIET_CSS + "\n" + css }).catch(() => {});
  const res = hide.filter((h) => h.startsWith("text=")).map((h) => h.slice(6, h.lastIndexOf("/")));
  if (res.length) await page.evaluate((res) => {
    const rx = res.map((r) => new RegExp(r));
    for (const e of document.querySelectorAll("button, a, [role=button]")) {
      const t = (e.innerText || "").trim();
      if (t && rx.some((r) => r.test(t))) e.style.setProperty("visibility", "hidden", "important");
    }
  }, res);
}
async function settle(page, wait = 1200) {
  await page.waitForLoadState("domcontentloaded").catch(() => {});
  await page.waitForLoadState("networkidle", { timeout: 8000 }).catch(() => {});
  await page.evaluate(async () => {
    try { await document.fonts.ready; } catch {}
    const imgs = [...document.images].filter((i) => { const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 8; });
    await Promise.race([Promise.all(imgs.map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })))), new Promise((r) => setTimeout(r, 8000))]);
  }).catch(() => {});
  await page.waitForTimeout(wait);
}
async function signedOut(page) {
  if (/\/(login|signin|sign-in|auth)\b/i.test(new URL(page.url()).pathname)) return true;
  return page.evaluate(() => !!document.querySelector("input[type=password]") || /sign in with google|continue with email/i.test(document.body.innerText.slice(0, 3000))).catch(() => false);
}
async function act(page, steps = [], allowEdits = false) {
  for (const s of steps) {
    const sel = s.click || s.hover;
    if (sel) {
      const loc = page.locator(sel).first();
      await loc.waitFor({ state: "visible", timeout: s.timeout ?? 6000 }).catch(() => {});   // the app may still be drawing
      if (!(await loc.count())) die(`step ${JSON.stringify(s)}: nothing on the page matches. Run probe to see what is there.`, 5);
      if (s.click && !s.ok) {
        const info = await loc.evaluate((e) => ({ t: (e.innerText || e.getAttribute("aria-label") || e.title || "").trim().slice(0, 60), sw: e.matches("[role=switch], input[type=checkbox], input[type=radio]") || !!e.querySelector("[role=switch], input[type=checkbox]") }));
        if (info.sw) die(`refused: "${sel}" is a switch or checkbox, and flipping it would change the project. Capture it as it is.`, 6);
        if (RISKY.test(info.t)) die(`refused: clicking "${info.t}" could spend credits or change the project. Ask the person first; if they agree to this exact click, add "ok": true to the step.`, 6);
      }
      if (s.click) await loc.click({ timeout: 8000 }); else await loc.hover({ timeout: 8000 });
    }
    if (s.fill) { if (!allowEdits) die(`refused: typing into the product can save a change to the project. Capture the screen as it is, or get the person's yes and set "allowEdits": true in the plan.`, 6); await page.fill(s.fill[0], s.fill[1]); }
    if (s.press) await page.keyboard.press(s.press);
    if (s.scroll) { const [sl, dy] = s.scroll; if (sl) await page.locator(sl).first().evaluate((e, dy) => e.scrollBy(0, dy), dy); else await page.mouse.wheel(0, dy); }
    if (s.goto) await page.goto(s.goto, { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(s.wait ?? 700);
  }
}
const cleanUrl = (u) => { const x = new URL(u); return (x.host + x.pathname).replace(/[0-9a-f]{8}-[0-9a-f-]{20,}/gi, "…").replace(/\/$/, ""); };
const vp = (s, d) => (s ? String(s).split(/[x,]/).map(Number) : d);

if (cmd === "status") {
  const pw = playwright(opt("--project"));
  console.log(pw ? "  ok       capture library   playwright" : `  MISSING  capture library   ${INSTALL}`);
  console.log(CHROME ? "  ok       browser           Google Chrome" : "  -        browser           Google Chrome not found: the capture uses Playwright's own Chromium (npx --yes playwright install chromium)");
  console.log(fs.existsSync(path.join(PROFILE, "Default")) ? `  ok       capture profile   ${PROFILE} (sign-in is checked when a page is opened)` : `  -        capture profile   none yet: the person runs "node ${ME} login" once and signs in`);
  process.exit(pw ? 0 : 2);
}
if (!["login", "probe", "shoot"].includes(cmd)) die("usage: ui_capture.mjs status | login [url] | probe <url> --project <dir> | shoot --project <dir>   (see the top of this file)");

const project = opt("--project") ? path.resolve(opt("--project").replace(/^~/, HOME)) : null;
const chromium = playwright(project);
if (!chromium) die(`The capture library is not installed. The person runs (once, about 10 MB, no browser download):\n  ${INSTALL}`, 2);

if (cmd === "login") {
  const url = args[1] && !args[1].startsWith("--") ? args[1] : "https://app.atlabs.ai/projects";
  const ctx = await open(chromium, { headless: false, viewport: [1440, 900], scale: 1 });
  const p = ctx.pages()[0] || (await ctx.newPage());
  await p.goto(url).catch(() => {}); await p.bringToFront();
  console.log(`A browser window is open at ${cleanUrl(url)}. Sign in there, then close the window. Nothing you type is read or saved by Claude; the sign-in stays in ${PROFILE} on this computer.`);
  await new Promise((r) => ctx.on("close", r));
  console.log("Window closed. The capture browser keeps that sign-in.");
  process.exit(0);
}

if (!project) die("pass --project <tutorial project folder>");
const UI = path.join(project, "ui"), OUT = path.join(project, "assets", "ui");
fs.mkdirSync(UI, { recursive: true });

if (cmd === "probe") {
  const url = args[1]; if (!url || url.startsWith("--")) die("usage: ui_capture.mjs probe <url> --project <dir> [--name x] [--do '<json steps>']");
  const name = opt("--name", "probe"), view = vp(opt("--viewport"), [1440, 810]);
  const ctx = await open(chromium, { headless: true, viewport: view, scale: 1 });
  const page = ctx.pages()[0] || (await ctx.newPage());
  await page.goto(url, { waitUntil: "domcontentloaded" }); await settle(page, 1800);
  if (await signedOut(page)) { await ctx.close(); die(`Not signed in: ${cleanUrl(page.url())} shows a sign-in page. The person runs:  node ${ME} login`, 3); }
  await act(page, JSON.parse(opt("--do", "[]"))); await settle(page, 600); await hideThings(page, HIDE_DEFAULT);
  const items = await page.evaluate(() => {
    const vis = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 4 && r.height > 4 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth && s.visibility !== "hidden" && s.opacity !== "0"; };
    const sel = (e) => {
      const t = (e.innerText || "").trim().replace(/\s+/g, " ");
      if (e.id && !/^radix-|^:r|\d{4,}/.test(e.id)) return "#" + CSS.escape(e.id);
      const tid = e.getAttribute("data-testid"); if (tid) return `[data-testid="${tid}"]`;
      const al = e.getAttribute("aria-label"); if (al) return `[aria-label="${al}"]`;
      if (t && t.length <= 40) return `text=/^${t.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&").replace(/ /g, "\\s+")}$/i`;   // the page may upper-case text with CSS: match without case
      return e.tagName.toLowerCase();
    };
    const out = [], seen = new Set();
    const add = (e, kind) => { if (!vis(e) || seen.has(e)) return; seen.add(e); const r = e.getBoundingClientRect(); out.push({ kind, sel: sel(e), text: (e.innerText || e.value || e.getAttribute("placeholder") || e.getAttribute("aria-label") || e.title || "").trim().replace(/\s+/g, " ").slice(0, 60), box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] }); };
    document.querySelectorAll("button, a[href], input, select, textarea, [role=button], [role=tab], [role=menuitem], [role=switch]").forEach((e) => add(e, "control"));
    document.querySelectorAll("h1, h2, h3, h4, [class*=title i], [class*=heading i], label").forEach((e) => add(e, "label"));
    document.querySelectorAll("img, video, canvas").forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 120 && r.height > 80) add(e, "picture"); });
    return out;
  });
  const png = path.join(UI, "probe", `${name}.png`); fs.mkdirSync(path.dirname(png), { recursive: true });
  await page.screenshot({ path: png });
  fs.writeFileSync(png.replace(/\.png$/, ".json"), JSON.stringify({ url: cleanUrl(page.url()), viewport: view, items }, null, 1));
  console.log(`${cleanUrl(page.url())} · ${view.join("×")} · ${items.length} things\nscreenshot: ${png}   ← open it and look\n`);
  console.log("kind     selector".padEnd(54) + "text".padEnd(44) + "box x,y,w,h");
  for (const i of items.slice(0, 260)) console.log(i.kind.padEnd(9) + i.sel.slice(0, 43).padEnd(45) + i.text.slice(0, 42).padEnd(44) + i.box.join(","));
  await ctx.close(); process.exit(0);
}

// shoot
const planFile = path.join(UI, "plan.json");
if (!fs.existsSync(planFile)) die(`no ${planFile}. Write it first (the format is in references/ui-capture.md).`);
const plan = JSON.parse(fs.readFileSync(planFile, "utf8"));
const only = opt("--only") ? new Set(opt("--only").split(",")) : null;
const view = plan.viewport || [1440, 810], scale = plan.scale || 2;
const hide = [...HIDE_DEFAULT.filter((h) => !(plan.show || []).includes(h)), ...(plan.hide || [])];
const manFile = path.join(UI, "shots.json");
const man = fs.existsSync(manFile) ? JSON.parse(fs.readFileSync(manFile, "utf8")) : { shots: {} };
man.viewport = view; man.scale = scale;
fs.mkdirSync(OUT, { recursive: true });
const ctx = await open(chromium, { headless: true, viewport: view, scale });
const page = ctx.pages()[0] || (await ctx.newPage());
let here = null, warned = 0;
const names = (plan.shots || []).map((s) => s.name), lastWanted = only ? Math.max(...names.map((n, i) => (only.has(n) ? i : -1))) : names.length - 1;
if (only) for (const n of only) if (!names.includes(n)) die(`--only ${n}: the plan has no shot with that name (it has: ${names.join(", ")})`);
for (const [si, sh] of (plan.shots || []).entries()) {
  if (si > lastWanted) break;
  // steps still run for skipped shots, so a later shot starts from the same state as in a full run
  const url = sh.url || (here ? null : plan.url);
  if (url) { await page.setViewportSize({ width: view[0], height: view[1] }); await page.goto(url, { waitUntil: "domcontentloaded" }); await settle(page, sh.wait ?? 1500); here = url; }
  if (await signedOut(page)) { await ctx.close(); die(`Not signed in: ${cleanUrl(page.url())} shows a sign-in page. The person runs:  node ${ME} login`, 3); }
  const v = sh.viewport || view;
  await page.setViewportSize({ width: v[0], height: v[1] });
  if (sh.waitFor) await page.locator(sh.waitFor).first().waitFor({ state: "visible", timeout: 15000 }).catch(() => { console.warn(`  ! ${sh.name}: waited 15 s for ${sh.waitFor} and it never showed. Is this the screen you expected? (the app remembers things between visits, e.g. a welcome page shows once)`); warned++; });
  await act(page, sh.do, plan.allowEdits === true);
  if (only && !only.has(sh.name)) continue;
  await settle(page, sh.settle ?? 600); await hideThings(page, [...hide, ...(sh.hide || [])]);
  for (const m of sh.blur || []) await page.locator(m).evaluateAll((els) => els.forEach((e) => e.style.setProperty("filter", "blur(14px)", "important"))).catch(() => {});
  const targets = {};
  for (const [k, t] of Object.entries(sh.targets || {})) {
    if (Array.isArray(t)) { targets[k] = t; continue; }
    const o = typeof t === "string" ? { sel: t } : t;
    let loc = page.locator(o.sel).nth(o.nth || 0);
    if (!(await loc.count())) { console.warn(`  ! ${sh.name}: target "${k}" (${o.sel}) is not on the page`); warned++; continue; }
    // a text selector lands on the words: take the button or tab around them, unless "exact" is set; "up": n climbs n more parents (a whole card)
    const b = await loc.evaluate((e, [up, exact]) => {
      if (!exact) { const c = e.closest("button, a, [role=button], [role=tab], [role=menuitem]"); if (c) { const a = e.getBoundingClientRect(), z = c.getBoundingClientRect(); if (z.width * z.height <= 8 * Math.max(1, a.width * a.height)) e = c; } }
      for (let i = 0; i < up && e.parentElement; i++) e = e.parentElement;
      const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height];
    }, [o.up || 0, !!o.exact]);
    const pad = o.pad || 0;
    targets[k] = [Math.round(b[0] - pad), Math.round(b[1] - pad), Math.round(b[2] + 2 * pad), Math.round(b[3] + 2 * pad)];
    if (b[2] < 2 || b[1] > v[1] || b[1] + b[3] < 0) { console.warn(`  ! ${sh.name}: target "${k}" is outside the picture (box ${targets[k].join(",")}): scroll to it or use a taller viewport`); warned++; }
  }
  const file = `assets/ui/${sh.name}.jpg`;
  await page.screenshot({ path: path.join(project, file), type: "jpeg", quality: 92 });
  man.shots[sh.name] = { file, w: v[0], h: v[1], url: cleanUrl(page.url()), targets };
  fs.writeFileSync(manFile, JSON.stringify(man, null, 1));          // after every shot: a later step that fails keeps what was captured
  console.log(`  ${sh.name.padEnd(18)} ${v[0] * scale}×${v[1] * scale}  ${Object.keys(targets).length} targets  ${file}`);
}
await ctx.close();
console.log(`\n${Object.keys(man.shots).length} screens in ${path.relative(project, manFile)}${warned ? `, ${warned} warning(s) above` : ""}.\nLook at every picture before it goes in a video: no email, name, balance, other project or unreleased work may show.`);
process.exit(0);
