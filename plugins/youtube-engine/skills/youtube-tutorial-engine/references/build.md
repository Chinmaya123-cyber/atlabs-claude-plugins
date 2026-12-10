# Building the video in HyperFrames

The video is one HyperFrames project (HTML rendered to video). Nothing is edited by hand in the generated HTML: you change the data and the scene functions, and `build.mjs` writes everything again. Load the `hyperframes` skill before editing; it holds the render contract (clips, tracks, seekable timelines) this build follows.

## Contents

1. Project layout
2. The loop
3. `episode.json`
4. Scenes: the API
5. Design system
6. Motion rules
7. Host on camera
8. Film inserts and real UI
9. Check, look, preview, render, share
10. Lint and render gotchas

## 1. Project layout

```
<project>/
  SCRIPT.md            the approved screenplay
  EPISODE.md           the episode log (choices, credits, prompts, notes)
  episode.json         order, on-camera beats, steps, captions, music, trailer   ← you edit
  vo/beats.txt         id|spoken line                                           ← you edit
  build/scenes.mjs     one function per beat (starts with only the end card)     ← you edit
  build/scenes.examples.mjs   patterns to copy from; not used by the build
  build/film.json      data for the film helpers (the page text, step bar, timeline, clip lengths): sample data, replace it   ← you edit
  build/screen.mjs     real product screens with a camera: zoom, cursor, click, swap, outline (ui-capture.md)
  ui/plan.json         capture-browser route only: which screens to capture and their targets   ← you edit
  ui/shots.json        written by the capture: every screen's size and target boxes
  build/beats.json     written by the build: every segment's start and length (the checks and the publish kit read it)
  reference/           the source prompt (page.txt), reference analysis, screenshots
  host/                the host photo, and host.json (voice code, prompt slots) when it came from the team studio
  build/build.mjs      the generator (rarely changed)
  build/lib.mjs, kit.mjs   helpers and the design system
  timing.json          word timings of the voice (vo_prep.py writes it)
  host_timing.json     word timings of the host takes (prep_host_audio.py writes it)
  host/                host photo, H3 takes (h3_<id>.mp4), prompts
  assets/vo|host|film|music|trailer|sfx|img|brand|fonts|ui
  shorts/              vertical clips cut from the finished render (shorts.md)
  index.html, compositions/    generated. Never edit.
  renders/, snaps/, publish/
```

## 2. The loop

```bash
node build/build.mjs                                   # regenerate
npx --yes hyperframes@0.9.93 check                     # 0 errors before anything else
npx --yes hyperframes@0.9.93 snapshot --at 12.4,31,58 --no-end -o snaps/x     # then open the images and look
```

Change one thing, run the loop, look at the frames you changed. A scene that was not looked at is not done.

Stages build on each other: beats only (silent animatic, placeholder scenes, estimated timings) → real voice (real timings) → host takes → designed scenes → hook → sound. The project builds and plays at every stage.

## 3. `episode.json`

```json
{
  "title": "Episode title",
  "host": { "name": "Riley", "tag": "ATLABS AI HOST" },
  "seq": [{ "trailer": true }, "R1", "R2", "b03", { "film": "reveal", "from": 62.0, "to": 71.5 }, "b04", "R3", { "end": 2.6 }],
  "cam": ["R1", "R2", "R3"],
  "face": "960px 320px",
  "camScale": { "R2": 1.12 },
  "punch": { "R1": [["animate", 1.1, -0.2]] },
  "pad": { "b05": 0.4 },
  "dy": {},
  "steps": { "names": ["The page", "Generate", "The edit"], "first": { "b03": 1, "b09": 2, "b14": 3 }, "end": "b20" },
  "chapters": { "intro": "One prompt in, one film out", "names": ["The prompt", "Generate the film", "Fix the ending"], "outro": "What to make with it" },
  "captions": { "beats": ["R1", "R2"], "max": 3 },
  "music": { "src": "assets/music/bed.m4a", "vol": 1, "restart": ["b14"], "stop": { "beat": "b18", "word": "silence", "resume": true } },
  "film": { "video": "assets/film/film.mp4", "audio": "assets/film/film_audio.m4a", "vol": 0.72 },
  "trailer": { "dur": 15.5, "video": "assets/film/trailer.mp4", "audio": "assets/film/trailer_audio.m4a", "audioDur": 17, "still": "assets/host/still_R1.png", "title": ["Film", "Title"], "sub": "The subtitle" },
  "sfx": { "vol": { "pop": 0.16 } }
}
```

| Field | Meaning |
|---|---|
| `seq` | The order. A string is a beat id; `{trailer:true}` plays the trailer; `{film, from, to}` plays that span (seconds) of the film file full frame with its own sound, and its `film` value is only a label; `{end: seconds}` is the silent end card |
| `cam` | Beats where the host is on camera. Each needs `host/h3_<id>.mp4` processed by the host scripts |
| `face` | Where the host's face is, as the zoom origin for punch-ins |
| `camScale` | A fixed zoom for a take, to vary framing between consecutive on-camera beats (1.10 to 1.15) |
| `punch` | Punch-ins: `[word, scale, offset seconds]`. The camera eases to that scale just before the word. One or two per take, on the words that matter |
| `pad` | Extra seconds held after a beat's last word |
| `dy` | Shifts a whole scene down by pixels (rarely needed) |
| `steps` | The progress chip: step names, the beat where each step starts, and the last beat it shows on |
| `chapters` | Optional YouTube chapter names for `publish_kit.py`, which otherwise uses the step names. Chapters should say what the viewer gets |
| `captions` | Dynamic word captions; see the hook guide |
| `music` | The bed under the lesson. It is off under the trailer and film inserts on its own. `restart` starts the track again at a beat; `stop` cuts it on a word (with `resume` it returns on the next beat); `from` sets file offsets per run |
| `film` | The finished film, for inserts |
| `trailer` | The opening; values come from `trailer.py` |
| `sfx` | Optional overrides for effect files, volumes and lengths |

Anything missing is skipped with a warning, so the build never blocks on an asset that is not made yet. A trailer or film insert whose video does not exist yet keeps its place as a dark card of the right length, so the animatic's total stays true.

## 4. Scenes: the API

`build/scenes.mjs` exports `SC`, one function per beat id. Each returns `{ html, js }` (and optionally `css`, `fadeIn: false`, `fadeOut: false`).

```js
SC.b05 = ({ c, fx, id, dur, text, ep }) => {
  const s = c("secret");                      // the second "secret" is spoken, on this scene's clock
  fx(s - 0.1, "pop");                         // a quiet real sound: pop, whoosh, click, select, shimmer, chime, hit
  const h = head(`${id}-h`, "Pro tip", "Tell the model the *secret*", 0.1, { x: 110, y: 150 });   // id, small label, headline, start time
  return {
    html: h.html + sprint(`${id}-p`, IMG("reveal"), { x: 110, y: 380, w: 820, label: "the reveal shot" }) + note(`${id}-n`, "The island is a sleeping turtle", { x: 1080, y: 430, w: 560 }),
    js: h.js + pop(`#${id}-p`, 0.5, { rot: -1.5 }) + pop(`#${id}-n`, s - 0.2, { dy: 24, rot: 2 }),
  };
};
```

- `c(word, nth = 1, fallback)` finds a spoken word. Key **every** entrance to one. Give a fallback time for words that may be transcribed differently (numbers, names).
- Ids must be unique in the whole video: prefix everything with `${id}-`.
- `js` is GSAP timeline calls on `tl`, positioned in seconds from the start of the beat.
- `build/scenes.examples.mjs` shows the common patterns (hook with prints behind the host, name plate and step chips, chapter card, product window with cursor, ring and tick, pro tip with a sticky note, sign-off). Copy the closest one into `scenes.mjs`, then change its id, its cue words and its content; the examples' cue words belong to a sample script.

Helpers (read `build/lib.mjs` and `build/kit.mjs` for the signatures):

| Helper | Draws |
|---|---|
| `words`, `head` | A headline that rises word by word; `*word*` is the accent |
| `pop`, `fadeTo`, `out` | Entrance, opacity change, exit |
| `print` / `sprint` / `vprint` | A photo print of a still or a playing clip, with a handwritten label |
| `note`, `chapter`, `rule` | Sticky note, chapter card, a numbered rule |
| `ring`, `tick`, `hl`, `cursor` | A hand-drawn ring, a tick, a marker highlight, the big cursor |
| `appWin`, `claudeWin`, `userBubble`, `toolRow`, `typed` | A product window, a chat window, a message bubble, a tool-call row, typed text |
| `pageDoc`, `pageFocus` | The one-page prompt as a document, with one section lit at a time (text from `build/film.json`) |
| `timeline`, `wave`, `stepTo` | An editor timeline, a waveform, the product's step bar (data from `build/film.json`) |
| `wipe`, `melts` | A before and after wipe; a row of rating marks |

## 5. Design system

- Canvas 1920×1080, 30 fps. Stage: warm painted paper `#F3EBDD`.
- Colours: ink `#2B2622`, soft `#6B6158`, teal `#1F5E5B`, brick `#A8392B`, mustard `#D9A43A`, slate `#3E5568`, cream `#FBF6EC`. One accent per scene.
- Type: Hanken Grotesk (UI and labels), EB Garamond (headlines), Caveat Brush and Caveat (handwritten notes). Fonts are local files; never load from the web.
- Body text at least 28 px, labels at least 22 px. Text inside a rebuilt UI or document can be smaller only when the scene zooms or lights the part being discussed.
- A new channel look changes the constants at the top of `lib.mjs`, the paper image and the fonts, in one place.

## 6. Motion rules

- **Clarity first.** One subject on screen, one idea per beat, at most one short line of text.
- **Everything arrives on its word,** slightly early (0.1 to 0.2 s) so it has landed when the word ends.
- **Ease everything.** Entrances decelerate (`expo.out`, `power3.out`), exits accelerate and are faster than entrances, moves between positions use `power3.inOut`. No linear moves, no bounces beyond a small overshoot.
- **Transform and opacity only.** No animated width, top, letter-spacing or filters: they render unevenly.
- **No dead frames.** If nothing has changed for three seconds, add a small move (a slow push, a highlight, the next item).
- **Safe areas.** Keep UI at least 120 px above the bottom edge (player controls and captions) and clear of the top-left progress chip.
- **Reuse positions.** The same kind of thing appears in the same place every time.

## 7. Host on camera

On-camera beats have three layers: the take, the scene's graphics, then a cutout of the host on top. So graphics in the side columns appear **behind** the host. Keep them left of x 750 and right of x 1170, and away from the face. Each new on-camera beat changes framing a little (`camScale`) or punches in on a key word, so consecutive takes do not look like one frozen shot. The first and last frames of a take dissolve; never hard-cut into a mouth that is already moving.

## 8. Film inserts and real UI

- Film b-roll: put shot clips in `assets/film/` and show them with `vprint` (a playing print) or full frame with a `{film}` insert when the viewer should watch and listen.
- Product UI: show the real screens. Capture them from the project link (the person's signed-in Chrome with `scripts/ui_page.js` + `ui_chrome.py`, or `scripts/ui_capture.mjs`) and move them with `screen()` from `build/screen.mjs`: zoom to the control being talked about, glide the cursor, click, swap to the next state, outline, spotlight, a handwritten note, each on its spoken word. The whole method is in [ui-capture.md](ui-capture.md). When a capture is not possible, use the person's own screenshots or a screen recording the same way; rebuild a screen in HTML (`appWin` in `kit.mjs`) only for a simplified diagram of it, labels word for word. Never invent a button, a price or a setting. Hide personal details (emails, account names, balances, other projects) in anything captured or recorded.
- Prompts and scripts shown on screen are the real ones, shortened only by cutting whole lines.

## 9. Check, look, preview, render, share

```bash
npx --yes hyperframes@0.9.93 check                               # lint, layout, motion, contrast: 0 errors
npx --yes hyperframes@0.9.93 snapshot --at <times> --no-end -o snaps/<name>
npx --yes hyperframes@0.9.93 preview --background --port 3002      # the Studio timeline in a browser; `preview --stop` when done
npx --yes hyperframes@0.9.93 render --workers 1 -o renders/<name>.mp4
npx --yes hyperframes@0.9.93 publish                              # a share link to the editable project (private to the signed-in account)
```

- Errors from `check` are never expected. Some warnings are, and it helps to know which are yours:
  - On the silent animatic: `dead_stretch` (placeholder scenes hold still), `first_frame_empty`, `film_silent` and anything naming a "not designed yet" or "not made yet" card. They go away as scenes, voice and film arrive.
  - From the template itself, at any stage: `line_unread` on the hook's dynamic captions (short word groups are on screen briefly by design: they follow the voice), and `nested_structure_needs_subcomposition` for the overlay layer `ovL` that carries the step chip and captions.
  - Small text inside a rebuilt document or UI (`text_below_floor`): expected when it shows a real page at its real proportions.
  - Everything else is about a scene you designed: read it.
- The step chip hides during film inserts. The punch-in words in `episode.json` `punch` must be words of that beat: the build warns when one is not.
- Render the whole video, once the animatic, the voice and the snapshots are right. A 5 minute render takes roughly 20 to 40 minutes with one worker.
- Share links stay private unless the person asks for a public one.

## 10. Lint and render gotchas

- Do not tween `letterSpacing`; animate opacity and position instead.
- A `fromTo` on an element that starts hidden must set `opacity: 1` in its "to".
- Every timed element needs a unique id and must be inside its beat's composition.
- Video with transparency (the host cutout) must be VP9 WebM with alpha; `make_host.sh` makes it that way.
- Audio that must start part-way into a file uses the build's `from` (media offset). Do not pre-trim host audio by hand.
- Media paths are relative to the project. Do not hard-link or symlink assets in from elsewhere; copy them (`cp -c` on macOS is instant).
- If the disk is low, render with `--workers 1` and clear old `snaps/` folders first.
