# Real screens: the Atlabs project on screen, with a camera

A tutorial about an Atlabs project shows that project's own screens: the storyboard, the cast, the motion prompt, the editor. They are captured as sharp screenshots from the shared project link and moved like a tutorial camera: zoom to the control being talked about, glide the cursor, click, swap to the next state, outline, dim the rest, add a handwritten note. Nothing is rebuilt by hand and nothing is invented.

```
project link → the person signs in once → probe (look around) → ui/plan.json (which screens, which targets)
            → shoot → assets/ui/*.jpg + ui/shots.json → screen() scenes in build/scenes.mjs, keyed to the voice
```

## Contents

1. What the person does (tell them before starting)
2. Look around: `probe`
3. The capture plan: `ui/plan.json`
4. Capture: `shoot`, then look at every picture
5. Scenes: `screen()`
6. What it will not do
7. When capture is not possible

## 1. What the person does (tell them before starting)

Say all of this in one message before the first capture, so nothing surprises them half-way:

- **The project link.** In Atlabs, open the project and use the link icon beside its title (Copy project URL). The link opens only for an account that can open that project: the owner's, or one it was shared with or cloned into. If the capture lands on a sign-in page or an empty page, the link's owner shares or clones the project into the account being used.
- **One small install**, once per computer (about 10 MB, no browser download; it drives the Google Chrome already installed):
  ```bash
  npm install --prefix ~/.youtube-engine playwright-core
  ```
- **One sign-in**, once per computer. Run the command below; a Chrome window opens on the Atlabs sign-in page. They sign in themselves and close the window. Claude never types, reads or stores a password; the sign-in is kept in `~/.youtube-engine/browser-profile` on their computer and is used only for these captures.
  ```bash
  node <skill>/scripts/ui_capture.mjs login
  ```
- **What is captured**: only the screens named in the plan. The support bubble, the credit balance and the account button are hidden automatically. They see every picture before it goes into a video.
- **What is never done**: no click that generates, exports, deletes, saves or changes the project, unless they agree to that exact click.

`node <skill>/scripts/ui_capture.mjs status` says whether the library, the browser and a sign-in profile are there.

## 2. Look around: `probe`

```bash
node <skill>/scripts/ui_capture.mjs probe "<project link>" --project <folder> --name editor
node <skill>/scripts/ui_capture.mjs probe "<project link>" --project <folder> --name cast --do '[{"click":"text=/^characters$/i"}]'
```

`probe` opens the page, optionally does a few steps, and writes `ui/probe/<name>.png` plus a table of every control, label and picture with a selector and its box. Open the picture and read it: this is how you learn what the screen is really called and where things are, before writing a line about it. Selectors it suggests match text without caring about capitals, because the app upper-cases some labels with styling.

The app remembers things between visits (a welcome page shows once, a panel stays open). If a later capture shows a different screen than the probe did, probe again.

## 3. The capture plan: `ui/plan.json`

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

## 4. Capture: `shoot`, then look at every picture

```bash
node <skill>/scripts/ui_capture.mjs shoot --project <folder>            # every shot
node <skill>/scripts/ui_capture.mjs shoot --project <folder> --only cast,prompt
```

It writes `assets/ui/<name>.jpg` and `ui/shots.json` (each shot's size and target boxes), saving after every shot. A missing target is a warning; a missing click target stops the run (exit 5) so a wrong screen is never captured silently.

**Open every picture before using it.** Check: it is the screen the line talks about; nothing personal shows (email, account name, balance, other projects, unreleased work, a teammate's name); no half-loaded thumbnail. Hide or blur what should not be there and shoot again. Show the person the set and get their OK for anything that is theirs to judge (other projects in a list, unreleased work).

Exit codes: 2 library or browser missing · 3 not signed in · 4 the capture browser is already open · 5 a selector was not found · 6 a click was refused.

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
| `zoom(target, t, {pad, d, max})` | The camera eases to the target (never past `maxZoom` 2.6, where a 2× capture stays sharp) |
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

## 6. What it will not do

- **It never signs in.** Exit 3 means the person runs `login`.
- **It refuses clicks that could spend credits or change the project**: any control whose text says generate, export, delete, save, add, apply, upgrade and the like, and every switch or checkbox. To capture what happens after such a click, either find a state that already shows it, or ask the person in so many words ("click Export on Barnacle Bay so I can capture the export panel? It does not start the export until …") and add `"ok": true` to that one step after their yes.
- **It refuses typing** unless the plan says `allowEdits`, which needs the same explicit yes.
- **It does not copy the sign-in anywhere.** The profile stays in `~/.youtube-engine`; never read, move or upload it.

## 7. When capture is not possible

- No sign-in available, or the project cannot be shared into the account: ask the person for screenshots or a screen recording of the screens the script names, save them in `assets/ui/` with a hand-written `ui/shots.json` (targets as `[x, y, w, h]` boxes read from the picture), and `screen()` works the same.
- A screen that needs an action the person will not approve: say what is missing and show the nearest existing state instead of inventing one.
- A product other than Atlabs: the same tool works on any web page; pass its link to `login`, `probe` and the plan.
