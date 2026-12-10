# Real screens: the Atlabs project on screen, with a camera

A tutorial about an Atlabs project shows that project's own screens: the story editor with its scene cards, the cast, the Edit Motion panel, the player. They are captured as sharp pictures from the shared project link and moved like a tutorial camera: zoom to the control being talked about, glide the cursor, click, swap to the next state, outline, dim the rest, add a handwritten note. Nothing is rebuilt by hand and nothing is invented.

```
project link → open it where the person is already signed in → hide private bits → capture each screen state
            → assets/ui/*.jpg + ui/shots.json → screen() scenes in build/scenes.mjs, keyed to the voice
```

There are two ways to capture. Both write the same files, so the scenes do not care which was used.

| Route | Use it when | The person does |
|---|---|---|
| **A. Their own Chrome** (Claude in Chrome) | The session has the `mcp__claude-in-chrome__*` tools and the person is signed in to Atlabs in Chrome. **Try this first** | Nothing new: allows `app.atlabs.ai` if Chrome asks |
| **B. The capture browser** (`ui_capture.mjs`) | No Claude in Chrome in the session (a terminal-only run, a remote machine), or a capture that must be repeated unattended | One small install and one sign-in in a capture window |

## Contents

1. What the person does (tell them before starting)
2. Route A: capture from their own Chrome
3. Route B: the capture browser
4. Look at every picture
5. Scenes: `screen()`
6. What capture never does
7. When capture is not possible

## 1. What the person does (tell them before starting)

Say this in one message before the first capture, so nothing surprises them half-way:

- **The project link.** In Atlabs, open the project and use the link icon beside its title (Copy project URL). The link opens only for an account that can open that project: the owner's, or one it was shared with or cloned into. If it lands on a sign-in page or an empty page, the owner shares or clones the project into the account being used.
- **Route A:** Chrome is running with the Claude extension connected and they are signed in to Atlabs there. A new tab opens in their Chrome; if Chrome or Claude asks to allow `app.atlabs.ai`, that is their click. Nothing is installed and nobody signs in again.
- **Route B:** one small install and one sign-in (section 3).
- **What is captured**: only the screens the script talks about. The credit balance, the account button and the support bubble are hidden before every capture. They see every picture before it goes into a video.
- **What is never done**: no click that generates, exports, deletes, saves or changes the project, unless they agree to that exact click. Claude never signs in, signs out or touches account settings.

## 2. Route A: capture from their own Chrome

The person's Chrome already has the sign-in, so the real editor opens at once. Everything below is done with the Claude in Chrome tools; batch the steps (`browser_batch`) so a screen takes one or two round trips.

**Open and size the page.** Open the project link in a new tab (never one of the person's own tabs) and wait a few seconds for the thumbnails. Ask for a 1440 × 940 window (`resize_window`); a laptop screen may give less height, for example a 1440 × 749 page. That is fine: every size works, a wide page just zooms better. If the page shows a sign-in form, stop and tell the person to sign in to Atlabs in Chrome; do not type anything into it.

**Load the page helper.** Run the whole of `scripts/ui_page.js` once with the JavaScript tool; it answers `ready` and adds three calls. It only measures the layout and changes how things are drawn in that tab; it reads no cookies, storage or passwords, and a reload undoes it.

```js
__yt.hide()                                            // credit balance, account button, staff pill, support bubble → hidden. Returns how many
__yt.hide([{ text: "Edit your scenes seamlessly", up: 1 }], ["text:someone@example.com"])   // also hide these; blur those
__yt.tiles()                                           // { size: "1440x749", regions: [[0,0,720,375], [720,0,1440,375], [0,375,720,749], [720,375,1440,749]] }
__yt.boxes({ scene3: { text: "Scene 3", up: 3 }, editMotion3: { text: "Edit motion", nth: 2 }, characters: "text:Characters", player: "video" })
                                                       // { scene3: [557,137,252,332], … }  null = not on the page
```

A target is a CSS selector, `"text:<the words>"` (capitals ignored, because the app upper-cases labels with styling), or `{ text | sel, nth, up, pad, exact }`: `nth` picks the n-th match, `up` climbs n parents (the words → the whole card), `pad` adds margin; words take the button around them unless `exact` is true. Call `boxes` with a few `up` values to find the one that gives the card you mean.

**Capture the state as tiles.** A plain screenshot from the browser tool is one pixel per page pixel, too soft to zoom into. The tool's **zoom** on a region is saved at the display's real sharpness (2× on a Mac laptop), so capture the page as the four regions `__yt.tiles()` printed:

```
computer { action: "hover", coordinate: [1439, 748] }                               ← park the pointer in the bottom-right corner first
computer { action: "zoom", region: [0, 0, 720, 375], save_to_disk: true }          ← one per region, in reading order
```

Leave `scale` out (it shrinks the saved file too). Each result names the saved file. For close-ups past about 2.5×, ask `__yt.tiles(3, 2)` for six regions instead.

**Join the tiles and record the targets.** One command per screen state; it writes `assets/ui/<name>.jpg` and adds the screen to `ui/shots.json`:

```bash
python3 <skill>/scripts/ui_chrome.py add --project <folder> --name editor --size 1440x749 \
  --tiles <tile 1> <tile 2> <tile 3> <tile 4> \
  --targets '{"scene3": [557,137,252,332], "editMotion3": [569,433,110,24], "characters": [341,16,144,32]}'
python3 <skill>/scripts/ui_chrome.py list --project <folder>
```

`--size` is the `size` that `__yt.tiles()` printed; `--targets` is what `__yt.boxes()` printed (or `--targets-file`). A target partly off the page is trimmed; one fully off the page is left out with a warning, so scroll it into view and capture that as its own state.

**The next state.** Click the control that opens it, wait, run `__yt.hide()` again (a new panel can show new private bits), measure, capture, add. In the Atlabs editor these clicks only open something and change nothing: **Characters**, **Objects**, **Locations**, a scene's **Edit Motion** (and **Back** to return), the grid and list toggle, **Shot History**, the tabs inside a panel. `Escape` closes a dialog. Name each state by what the script calls it: `editor`, `characters`, `motion`.

**Finish.** Close the tab you opened. Then section 4.

What to know:

- The person may be using the same computer. If a mouse arrow shows in a tile, park the pointer and take that tile again.
- The app remembers things between visits (a welcome page shows once, a panel stays open). Look at the first screenshot before measuring anything.
- A panel taller than the page: scroll inside it and capture the lower part as another state (`motion-settings`), or capture six tiles of a taller window if the screen allows.
- If the browser tool in this session cannot save a capture to disk, use Route B, or section 7.

## 3. Route B: the capture browser

A separate Chrome window with its own profile, driven by a script. It needs:

- **One small install**, once per computer (about 10 MB, no browser download; it drives the Google Chrome already installed):
  ```bash
  npm install --prefix ~/.youtube-engine playwright-core
  ```
- **One sign-in**, once per computer. Run the command below; a Chrome window opens on the Atlabs sign-in page. They sign in themselves and close the window. Claude never types, reads or stores a password; the sign-in is kept in `~/.youtube-engine/browser-profile` on their computer and is used only for these captures. Signing in to Atlabs in their normal Chrome does not sign this window in: it is a different profile.
  ```bash
  node <skill>/scripts/ui_capture.mjs login
  ```

`node <skill>/scripts/ui_capture.mjs status` says whether the library, the browser and a sign-in profile are there.

### Look around: `probe`

```bash
node <skill>/scripts/ui_capture.mjs probe "<project link>" --project <folder> --name editor
node <skill>/scripts/ui_capture.mjs probe "<project link>" --project <folder> --name cast --do '[{"click":"text=/^characters$/i"}]'
```

`probe` opens the page, optionally does a few steps, and writes `ui/probe/<name>.png` plus a table of every control, label and picture with a selector and its box. Open the picture and read it: this is how you learn what the screen is really called and where things are, before writing a line about it. Selectors it suggests match text without caring about capitals, because the app upper-cases some labels with styling.

The app remembers things between visits (a welcome page shows once, a panel stays open). If a later capture shows a different screen than the probe did, probe again.

### The capture plan: `ui/plan.json`

One entry per screen state the script talks about, in the order a person would reach them. Steps carry over: a shot starts from where the previous one ended, unless it has its own `url`.

```json
{
  "url": "https://app.atlabs.ai/story/<id>",
  "viewport": [1440, 810],
  "scale": 2,
  "hide": [".some-banner"],
  "shots": [
    { "name": "editor", "waitFor": "text=/^edit video$/i",
      "targets": { "scene3": { "sel": "text=/^scene 3/i", "up": 3 }, "editMotion": { "sel": "text=/^edit motion$/i", "nth": 2 }, "player": "video" } },
    { "name": "cast", "do": [{ "click": "text=/^characters$/i", "wait": 1200 }],
      "targets": { "coral": { "sel": "text=/^coral$/i", "up": 2, "pad": 8 } } },
    { "name": "prompt", "url": "https://app.atlabs.ai/story/<id>", "do": [{ "click": "text=/^scene 3/i" }], "viewport": [1440, 1400],
      "blur": ["text=/@/"], "targets": { "promptBox": "textarea" } }
  ]
}
```

| Field | Meaning |
|---|---|
| `viewport`, `scale` | 1440×810 at 2× gives a 2880×1620 picture: sharp at 2× zoom in a 1080p video. Keep 16:9 unless a shot needs a taller page (`"viewport": [1440, 1400]` on that shot, then `pan()` down it) |
| `waitFor` | A selector that must be visible before the shot: proof this is the screen you meant |
| `do` | Steps before the shot: `click`, `hover`, `press` (a key), `scroll` (`[selector or null, pixels]`), `goto`; each with `wait` in ms |
| `targets` | Named places the camera, cursor and highlights will use. A selector, or `{sel, nth, up, pad, exact}`: `nth` picks the n-th match, `up` climbs n parents (words → the whole card), `pad` adds margin. A text selector takes the button around the words unless `exact` is true. `[x, y, w, h]` gives a box by hand |
| `hide`, `show` | Extra things to hide; `show` lists defaults to keep visible |
| `blur` | Selectors blurred in the picture (a name, an email in a panel) |
| `allowEdits` | Only with the person's yes: lets `fill` steps type into the product |

Name targets by what they are in the script ("editMotion", "promptBox"), not by position.

### Capture: `shoot`

```bash
node <skill>/scripts/ui_capture.mjs shoot --project <folder>            # every shot
node <skill>/scripts/ui_capture.mjs shoot --project <folder> --only cast,prompt
```

It writes `assets/ui/<name>.jpg` and `ui/shots.json` (each shot's size and target boxes), saving after every shot. A missing target is a warning; a missing click target stops the run (exit 5) so a wrong screen is never captured silently.

Exit codes: 2 library or browser missing · 3 not signed in · 4 the capture browser is already open · 5 a selector was not found · 6 a click was refused.

## 4. Look at every picture

**Open every picture before using it**, whichever route made it. Check: it is the screen the line talks about; nothing personal shows (email, account name, balance, other projects, unreleased work, a teammate's name); no mouse arrow; no half-loaded thumbnail; the tiles meet without a seam. Hide or blur what should not be there and capture again. Show the person the set and get their OK for anything that is theirs to judge (other projects in a list, unreleased work).

## 5. Scenes: `screen()`

`build/screen.mjs` turns the captures into a browser window with a camera. Times are seconds within the beat; use `c("word")` so every move lands on its spoken word.

```js
import { screen } from "./screen.mjs";

SC.b07 = ({ c, fx, id }) => {
  const s = screen(id, "editor", { fx });           // the first shot's name
  s.show(0.1);                                      // the window rises in
  s.zoom("scene3", c("scene"));                     // ease in on the card being talked about
  s.box("scene3", c("scene") + 0.5);                // draw an outline around it
  s.cursor("editMotion", c("motion") - 0.7);        // the cursor glides over …
  s.click("editMotion", c("motion"));               // … and clicks: ripple + a soft click sound
  s.swap("prompt", c("motion") + 0.12);             // the next captured state takes over
  s.zoom("promptBox", c("prompt"));
  s.label("promptBox", "the real prompt", c("prompt") + 0.3, { side: "right" });
  s.wide(c("then"));                                // back out to the whole screen
  return s.done();
};
```

| Call | Does |
|---|---|
| `screen(id, shot, {fx, full, w, y, maxZoom, url, accent})` | A browser window showing that shot. `full: true` fills the frame with no window chrome. `url` is the text in the address pill (default `app.atlabs.ai`; never the real link) |
| `show(t)`, `hide(t)` | The window arrives and leaves |
| `zoom(target, t, {pad, d, max})` | The camera eases to the target (never past `maxZoom` 2.6, where a 2× capture stays sharp). On a card that fills the height the zoom is small; zoom to a part of it instead |
| `wide(t)` | Back to the whole screen |
| `pan(t, frac)` | Scrolls a tall capture: 0 top, 1 bottom |
| `cursor(target, t)`, `click(target, t)` | The cursor glides, then clicks. `click` glides first when the cursor is elsewhere |
| `swap(shot, t, {wipe: target})` | The next state. With `wipe`, it is revealed left to right inside that target (text being typed, a bar filling) |
| `box(target, t)`, `spot(target, t)` | A drawn outline; a spotlight that dims everything else |
| `label(target, text, t, {side})` | A handwritten note beside the target, constant size at any zoom |
| `clear(t)` | Removes outlines, spotlights and notes now (they also clear on the next camera move or swap; `{keep: true}` holds one) |
| `at(target)` | The target's box on the 1920×1080 stage with the camera as it is, for your own graphics |

Camera rules, the same as the rest of the build: one move per sentence, each on a word; zoom in to read, come back out to place; never drift during a hold; cursor arrives about 0.7 s before the click, the next state about 0.12 s after it. A click and a swap together read as "the product did this", so only pair them where the real product does exactly that.

A shot that is not captured yet shows as a grey placeholder with a build warning, so the animatic can be timed before the captures exist.

## 6. What capture never does

- **It never signs in, and never signs out.** In the person's Chrome, a sign-in form means stop and tell them. In the capture browser, exit 3 means the person runs `login`.
- **It never clicks what could spend credits or change the project**: any control that says generate, export, delete, save, add, apply, upgrade and the like, every switch and checkbox (the Music and Captions switches in the top bar included), and no typing into the product. The capture script refuses these by itself; in the person's Chrome nothing refuses for you, so read the control's label before every click. To capture what happens after such a click, find a state that already shows it, or ask the person in so many words ("click Export on this project so I can capture the export panel? It does not start the export until …") and do that one click after their yes (in a capture plan: `"ok": true` on that step, or `allowEdits` for typing).
- **It stays in the tab it opened.** It does not look at the person's other tabs, history, cookies or saved passwords, does not change account or browser settings, and avoids anything that raises a browser dialog.
- **It does not copy the sign-in anywhere.** The capture browser's profile stays in `~/.youtube-engine`; never read, move or upload it.
- **The real project link stays out of the video and out of shared files.** The address pill shows `app.atlabs.ai`; `ui/shots.json` keeps no link from Route A.

## 7. When capture is not possible

- Neither route works, or the project cannot be shared into the account: ask the person for screenshots or a screen recording of the screens the script names, save them in `assets/ui/` with a hand-written `ui/shots.json` (targets as `[x, y, w, h]` boxes read from the picture), and `screen()` works the same.
- A screen that needs an action the person will not approve: say what is missing and show the nearest existing state instead of inventing one.
- A product other than Atlabs: the same tool works on any web page; Route A works on any page the person is signed in to (pass your own hide list); for Route B pass its link to `login`, `probe` and the plan.
