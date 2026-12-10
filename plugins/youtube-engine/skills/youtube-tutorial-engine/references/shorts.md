# Shorts: vertical clips from the finished tutorial

After the long video is approved, cut it into several 1080×1920 clips for Instagram Reels, YouTube Shorts and TikTok. Each clip is one short lesson that stands on its own, opens on its own hook, carries its own caption style, and keeps every word inside the area the three apps leave clear. Everything is cut from the finished render, so it costs no credits.

Make them only when the person asked for shorts or said yes to the offer.

```
moments (what is said, when) → choose 3 to 6 lessons → shorts/plan.json (hook, captions, camera per clip)
      → build → look at snapshots → render → check (words, loudness, safe zones) → kit (titles, captions, tags)
```

All commands: `python3 <skill>/scripts/shorts.py <command> --project <folder>`.

## Contents

1. Choosing the moments
2. The plan
3. Hooks
4. Caption styles
5. Camera views
6. Safe zones
7. Build, look, render, check
8. Posting
9. Clean copy (when the long video has burned-in captions)

## 1. Choosing the moments

`shorts.py moments` lists every spoken beat with its time and length, marks likely openers (a tip, a problem, a rule, a question, a number), and suggests windows. It is a list to choose from, not the choice. A good short:

- teaches **one thing** a viewer can use without having seen the long video (a tip, one mistake and its fix, one before and after)
- **starts on the point**: no "so", "then", "step two", no reference to something said earlier. If the best lesson starts mid-thought, begin one beat later or give it a cold open
- runs **12 to 45 seconds**. Under 10 feels like a fragment; over 60 needs a reason
- ends on a finished sentence, ideally the payoff line

Three to six clips from a five-minute tutorial is normal. Fewer good ones beat many thin ones. Show the person the list of chosen lessons with their hooks before rendering.

## 2. The plan

`shorts/plan.json` (the `moments` command writes a starter):

```json
{
  "video": "renders/my-tutorial_v2.mp4",
  "max": 60,
  "host": "Riley",
  "link": "https://youtu.be/…",
  "cta": { "text": "Full tutorial on YouTube", "sub": "link in the description" },
  "tags": ["#aivideo", "#atlabs"],
  "clips": [
    { "id": "secret", "from": "b10", "to": "b10", "title": "Tell the AI your secret",
      "hook": { "text": "Tell the AI|your *secret*", "style": "card", "tag": "Pro tip" },
      "captions": "pop", "emph": ["secret", "turtle"] },
    { "id": "build", "from": "b20", "to": "b21", "title": "Fix a flat reveal",
      "hook": { "text": "Every bell had|the *same* weight", "style": "slam", "sfx": "hit" },
      "captions": "box",
      "views": [[0, "wide"], ["b20b", ["wide", 900, 620, 1.25]], ["b21", "wide"]] },
    { "id": "yours", "from": "b28", "to": "R4", "open": ["R4", "R4"], "title": "What can you make?",
      "hooks": [ { "text": "What can *you*|make with this?", "style": "ink" }, { "text": "One page.|*Your* story.", "style": "hand" } ],
      "captions": { "style": "hand", "max": 2 } }
  ]
}
```

| Field | Meaning |
|---|---|
| `from`, `to` | Beat ids (from `moments`). Or `start`, `end` in seconds of the long video, or `spans`: several `[from, to]` pieces joined |
| `trim` | `[seconds off the start, seconds off the end]` |
| `open` | A cold open: a span from elsewhere in the video played first (the payoff line, the best picture), then the clip |
| `title` | Two to four words; shows in a small pill with a progress line after the hook leaves |
| `hook` | The words on the first frame and how they look (section 3). `hooks` (a list) renders one version per hook: `id-a`, `id-b`, … for testing which opening holds |
| `captions` | A style name, `"none"`, or `{style, max, size, bottom, accent}` (section 4) |
| `emph` | Words to colour in the captions |
| `views` | The camera: `[when, view]` pairs (section 5). Left out: on-camera beats fill the frame, everything else shows the whole 16:9 picture |
| `cta` | The card over the last seconds; `null` for none. Set once at the top for every clip |
| `backdrop` | `"ink"` (default, dark) or `"paper"` behind a card view |
| `max` | Longest allowed clip in seconds (default 60) |

Clips that leave `hook.style` or `captions` out get a different style each, in rotation, so a batch never looks like one template.

## 3. Hooks

The hook is on screen from frame 0, because the first frame is the cover in the feed and the first second decides the swipe. It is not a repeat of the first spoken line: it says why to stay. Write a different one for every clip.

| Kind | Example |
|---|---|
| The result first | "86 seconds became 96" |
| The mistake | "Every bell had the *same* weight" |
| The rule | "*Never* slow down a talking shot" |
| The question | "What can *you* make with this?" |
| The secret | "Tell the AI your *secret*" |

Two lines of about 12 to 15 characters each read at a glance; `|` forces the line break and `*word*` takes the accent colour. Real numbers and real claims only, the same rule as the long video.

| Style | Look |
|---|---|
| `slam` | Heavy capitals on cream strips, slightly tilted |
| `ink` | Heavy capitals on dark strips with a cream edge |
| `hand` | Large brush lettering with a dark outline |
| `card` | A cream card with a small tag (`"tag": "Pro tip"`) and a serif line |

`hold` sets how long it stays (seconds, or `"@word"` to leave when that word is said); `sfx` plays one sound from `assets/sfx` on the first frame (`"hit"`, `"riser"`). A spoken hook that is not in the long video would need a new voice line and, for the host, a new take: that is a paid step with its own quote. A cold open (`open`) gives a spoken hook for free.

## 4. Caption styles

Captions are built from what is heard in the cut clip (and matched to the script's spelling when the clip follows whole beats), so they stay in time even where the long video's timings drifted.

| Style | Look | Best for |
|---|---|---|
| `pop` | Two or three big outlined capitals, the spoken word turns gold and grows | Fast tips, lists |
| `box` | Outlined capitals, a red box jumps to the spoken word | Step-by-step, technical lines |
| `karaoke` | A full short phrase on a dark pill, words light up as said | Calm explanation, longer sentences |
| `hand` | One or two brush-lettered words, tilting left and right | The host on camera, emotional lines |
| `none` | No captions | A clip whose picture already carries them |

Groups break at punctuation and pauses and each one is removed before the next appears. `max` changes the words per group, `size` the type size.

## 5. Camera views

The long video is 16:9. A view says which part of it shows and how large.

| View | Shows |
|---|---|
| `wide` | The whole 16:9 picture as a card. Nothing is lost; details are small |
| `square` | A square crop, about twice as large as `wide` |
| `host` | A tall crop on the host, sharper than `fill` |
| `fill` | Full frame, cropped to 9:16: the native look for the host on camera |

A view can aim and zoom: `["wide", cx, cy, zoom]`, with `cx, cy` the point of the 1920×1080 frame to centre. `["square", 1400, 420, 1.3]` is a square crop around a control on the right, 1.3× closer.

`views` is a list of `[when, view]`: `when` is a second in the clip, a beat id (when that beat starts) or `"@word"` (when that word is said). The camera eases between them.

Small text and UI are unreadable in `wide` on a phone. So for every clip: `shorts.py frames <clip id>` makes a sheet of frames from that part of the long video with a grid (lines every 480 px across and 270 px down). Look at it, find where the thing being talked about sits, and set views that go to it. A clip that stays `wide` from start to end should be the exception.

## 6. Safe zones

Each app draws its own bars, captions and buttons over the video. Words of ours stay inside the area all three leave clear on a 1080×1920 frame; the picture may run under the rest.

- from **288 px to 1248 px** down
- from **120 px to 888 px** across
- below 840 px down, only to **780 px** across (TikTok's button rail)

These are the limits `hyperframes check` enforces (`outside_safe_zone`), built from each app's own layout. The hook, the title pill, the call to action and the captions are placed inside them by the script; captions sit at the bottom of the band, which is why they are a little left of centre. The apps move their buttons now and then: the plan's `"safe": {"top": …, "bottom": …, "left": …, "right": …, "railY": …, "railRight": …}` overrides the numbers, and the HyperFrames skill's vertical guide has the current ones.

## 7. Build, look, render, check

```bash
python3 <skill>/scripts/shorts.py build --project <folder> --check     # cuts the clips, writes shorts/<id>/, runs the HyperFrames check on each
cd <folder>/shorts/<id> && npx --yes hyperframes@0.9.93 snapshot --at 0,1.5,8 --no-end -o snaps    # look at the cover and a few moments
python3 <skill>/scripts/shorts.py render --project <folder>            # one at a time, then -14 LUFS → shorts/out/<id>.mp4
python3 <skill>/scripts/shorts.py check --project <folder>             # size, length, loudness, black frames, words, and a guides sheet per clip
```

- The build prints how well the heard words matched the script. Under about 90% means the clip cuts across beats or the voice differs: read `shorts/<id>/words.json` and fix the span.
- **Look at the snapshot of second 0 for every clip.** It is the cover: the hook must be fully there and readable.
- `check` writes `shorts/out/<id>_guides.jpg`: five frames with the covered areas in red. Open each one. No word of ours may sit in red.
- The scripts cannot hear. Say which clips you rendered and ask the person to listen to one on a phone.
- `shorts.py clean` removes the working cuts when the clips are approved.

Change a hook, a style or a view in the plan and build again; `--only <id>` limits any command to some clips.

## 8. Posting

`shorts.py kit` writes `shorts/out/kit.md`: per clip a title, a caption line, tags and what is said. Then:

- The host is an AI avatar: the caption says so, and the AI or altered-content label is switched on in each app at upload.
- Uploading is the person's step. Nothing here posts anywhere.
- Send the clips to the person as files, with the kit.
- Add the clips' names to the episode's card (`studio.py sync`) so the team sees which lessons are already clipped.

## 9. Clean copy (when the long video has burned-in captions)

Beats marked `CAP` in the `moments` list carry the long video's own captions in the picture (usually the opening hook), and its step chip sits in the top-left corner. A short cut from them would show two sets of captions. Either choose other beats, set that clip's `"captions": "none"`, or render a clean copy of the long video once:

```bash
cd <folder> && YT_CLEAN=1 node build/build.mjs
nice -n 10 npx --yes hyperframes@0.9.93 render --workers 1 -o renders/<name>_clean.mp4
node build/build.mjs          # put the normal build back
```

Then set the plan's `"video"` to the clean file. A clean copy is a full render: check disk space first, and do it only when the clips need those beats.
