# The first 15 seconds: hooks, trailers, dynamic captions

Most viewers decide in the first few seconds. The opening has one job: show that the promise in the title is real, fast enough that leaving feels like a loss. Always offer two or three of these and recommend one.

## Contents

1. Hook types
2. What every hook needs
3. Dynamic captions
4. The film trailer: what works and what was rejected
5. Building a trailer (`trailer_plan.json`)
6. Hooks without a trailer
7. The hand-off into the host
8. Checks

## 1. Hook types

| Hook | What it is | Use when |
|---|---|---|
| **Film trailer** | A 12 to 15 second cut of the finished film on a build-up cue, title cards, the title, then a dissolve into the host | The video teaches how a film was made. The result is the hook |
| **Result first** | The finished thing plays for 3 to 5 seconds, then a wipe to the plain input it came from, with the host's claim over it | Feature walkthroughs and technique lessons |
| **Cold claim** | The host on camera from frame one with one bold, specific sentence, large captions on every word, the proof flashing behind them | A strong number or constraint ("one page", "four minutes", "twelve credits") |
| **The fail** | The worst version first ("this is what I got"), a beat of silence, then "here is the fix" | The lesson is a fix for a common mistake |
| **Question and montage** | One question on screen, five or six fast shots answering it without words | Comparisons and experiments |

## 2. What every hook needs

- The result on screen inside the first 3 seconds. No logo, no intro card, no greeting.
- One idea. If it needs two sentences to explain, it is two hooks.
- Sound that starts on frame one and builds. Silence at the start reads as a broken video.
- Words on screen for anything spoken (many people start muted).
- A reason to stay that is paid off later: say what is coming at the end.
- A hand-off with no seam (section 7).

## 3. Dynamic captions

`episode.json` `captions` adds word-group captions that pop in on the voice with the spoken word lit:

```json
"captions": { "beats": ["R1", "R2"], "max": 3, "size": 62, "y": 838, "accent": "#F6C945" }
```

- Use them on the hook and opening beats, where muted viewers decide. `"beats": "all"` captions the whole video; do that only if the person asks, because the lesson's own graphics already carry the words and full captions compete with them. YouTube's caption track comes from `publish_kit.py` either way.
- Two or three words at a time (`max`), bottom centre, at least 120 px above the bottom edge, never over the host's mouth.
- They are timed from the word timings, so they need no extra work; a caption that is late means the timings are wrong, not the caption.

## 4. The film trailer: what works and what was rejected

These rules come from three rounds of owner feedback on a real episode (its title cards and shot order are quoted below as an example: write your own for your film). The first cut was called "not catchy"; the second, "too much", "too shaky" and "very disconnected". What was approved:

**Do**

- **Story order.** Bottle, map, the run, the bell, the reveal, the title. A cold open that starts with the ending felt disconnected.
- **One unbroken music cue**, cuts on its beat grid, with the track's own last hit landing on the title. Never stop the music dead for a line and restart it.
- **Title cards like an animated feature trailer:** a small line and one big word ("ONE OLD / MAP", "ONE RUSTY / BELL", "ONE GIANT / SECRET"), over the same shot thrown out of focus, three at most, each on a strong beat.
- **A slow forward drift on every shot**, continuous across cuts, so the whole thing reads as one move.
- **One signature sound moment** (the bell) with its lettering, once.
- **Two or three of the film's own lines** in the gaps of the music, short ones, with the music ducked under them.
- **A grade:** a touch more contrast and saturation and a light vignette, the same on every shot.
- **A smooth ending:** the title holds, then dissolves into the host over about a second while the letterbox bars open and the last chord rings under their first words.

**Do not**

- No camera shake. It read as cheap.
- No repeated gag lettering (three "DONG!"s was "too much dong").
- No dead stop before the hit, no hard cut from the trailer to the host.
- No shots out of story order for the sake of a twist.

Length: 30 to 34 beats of a 130 to 140 BPM cue is 13 to 15 seconds. Longer and the lesson starts too late.

## 5. Building a trailer (`trailer_plan.json`)

Needs: the film's shots as separate clips in one folder, a build-up music cue (see the sound guide; ask for the tempo in the prompt and confirm it by measuring), a boom, a riser, a whoosh, and any signature sound. A new project already has a riser, a bell, a hit and (from the team kit or the HyperFrames library) soft whooshes in `assets/sfx/`; it has no boom, so generate one (a few seconds, well under a credit) and add it to the studio kit so the next trailer has it.

`build/trailer_plan.json`:

```json
{
  "bpm": 136, "fps": 30, "shots": "assets/film/sh", "lufs": -14, "tail": 2.0,
  "grade": "eq=contrast=1.07:saturation=1.16:gamma=0.98,unsharp=5:5:0.5,vignette=PI/6",
  "music": { "file": "assets/trailer/music.mp3", "from": 40.27, "len": 13.5, "peak": -1.0,
             "duck": [[0, 0.62], [1.55, 0.62], [1.75, 1.0], ["b8-0.08", 1.0], ["b8", 0.6], ["b12+0.1", 0.6], ["b12+0.3", 1.0]] },
  "cuts": [
    { "in": 0,  "out": 2,  "shot": "s03", "src": 0.25, "tag": "open" },
    { "in": 2,  "out": 5,  "shot": "s05", "src": 1.0 },
    { "in": 5,  "out": 8,  "shot": "s05", "src": 1.66, "tag": "card", "card": ["ONE OLD", "MAP"] },
    { "in": 19, "out": 21, "shot": "s11", "src": 1.4,  "tag": "hit", "text": "DONG!" },
    { "in": 27, "out": 30, "shot": "s16", "src": 0.0,  "tag": "rise" },
    { "in": 30, "out": 34, "shot": "s17", "src": 0.0,  "tag": "title" }
  ],
  "sounds": [
    { "file": "assets/trailer/boom.mp3",  "at": 0,         "len": 2.6, "peak": -4,  "fx": "afade=t=out:st=1.4:d=1.2" },
    { "file": "assets/film/line_03.mp3",  "at": 0.03,      "len": 1.55, "peak": -3 },
    { "file": "assets/trailer/riser.mp3", "at": "b27-3.0", "len": 3.0, "peak": -10, "fx": "afade=t=in:d=1.4" },
    { "file": "assets/trailer/boom.mp3",  "at": "b30",     "len": 4.0, "peak": -2.5, "fx": "afade=t=out:st=2.4:d=1.6" }
  ],
  "cardSound": { "whoosh": "assets/trailer/whoosh.mp3", "boom": "assets/trailer/boom.mp3" }
}
```

- `in` and `out` are **beats**, so every cut sits on the grid. `src` is where in the shot to start, in seconds.
- Times elsewhere are seconds or beat expressions: `"b19"`, `"b19-0.3"`, `"b27+0.1"`.
- Tags: `card` (out-of-focus shot with a two-line title card; put it on the same shot as the cut before it), `hit` (the one big sound moment; optional `text` lettering), `rise` (the reveal; gets a flash), `title` (last shot; the film title lands here). Untagged cuts are plain shots.
- `music.from` chooses the part of the track so that its biggest hit lands on the `title` beat: find the hit's time in the file, subtract the title's time in the trailer. `duck` lowers the music under spoken lines.
- `peak` is the level each sound is brought to before mixing; the whole mix is then set to −14 LUFS.

```bash
python3 <skill>/scripts/trailer.py --project <folder>          # writes the video, the audio and build/trailer.json
```

It prints the `trailer.dur` and `trailer.audioDur` to put in `episode.json`, where you also set the title words and subtitle and add `{ "trailer": true }` as the first item of `seq`:

```json
"trailer": { "dur": 15.5, "video": "assets/film/trailer.mp4", "audio": "assets/film/trailer_audio.m4a", "audioDur": 17,
             "still": "assets/host/still_R1.png", "title": ["Barnacle", "Bay"], "sub": "The Map in the Bottle" }
```

`build.mjs` adds the letterbox, the drift, the cards, the lettering, the title and the dissolve from `build/trailer.json`.

## 6. Hooks without a trailer

- **Result first:** make the first item of `seq` a film insert, `{ "film": "result", "from": 12.0, "to": 16.0 }` (the name is only a label; `from` and `to` are seconds in the film file set in `episode.json` `film`). It plays full frame with its own sound from 0:00. Follow it with a voice-over beat whose scene shows the plain input, entering with a wipe, so the viewer sees result then cause. Before the film file exists the build holds the insert's time with a dark card.
- **Cold claim:** the first `seq` item is the on-camera beat itself, with `captions` on for it and one print or number entering behind the host on the claim's key word.
- **The fail:** a film insert or print of the bad version first, a half-second hold with no music (`music.stop` on that beat), then the fix.
- **Question and montage:** a voice-over beat whose scene is five or six `vprint` clips entering on the beat of the line.

## 7. The hand-off into the host

- `trailer.still` is the first frame of the host's first take (`make_host.sh` writes `still_<id>.png`). It sits under the dissolve so the title fades into the host, not into paper.
- The host's first word comes about half a second after the last hit, while the chord is still ringing. The trailer audio is longer than the trailer for that reason.
- For non-trailer hooks the same idea holds: the last hook frame and the first lesson frame share something (the same image, the same colour, the same motion direction).

## 8. Checks

- Snapshot at each card, the hit, the title and the middle of the dissolve, and look: lettering inside the letterbox bars, nothing clipped, the host visible under the fade.
- The trailer's audio reads about −14 LUFS with peaks under −1 dB (`trailer.py` prints it).
- You cannot hear it. Say that, and ask the person to judge the music and the hits by ear before the full render.
