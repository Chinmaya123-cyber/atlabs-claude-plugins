# Voice: record, cut, replace

The voice is recorded once for the whole script, sped up slightly, and cut into one file per beat with the time of every word. Those word times drive every animation.

## 1. Prepare `vo/beats.txt`

One beat per line, `id|spoken text`, in script order:

```text
R1|That whole film started as one page of text. And I didn't animate a single frame.
R2|Hey, I'm Riley. In the next five minutes you'll see the page, the four steps after it, and the one edit that saved the ending.
b04|Step one is the page.
```

- The text is exactly what will be spoken. No stage directions, no markdown.
- Numbers as words ("thirty-six", "ninety seconds", "sixteen by nine"). The recogniser hears them as digits, so those words are timed by interpolation; that is expected and the text stays yours.
- On-camera beats (`R…`) are recorded in the same take as the rest, so the voice matches across the cut.

## 2. Record

Atlabs `generate_voice`, the host's `voice_code` (Riley: `en-US-elevenlabs-kXsOSDWolD7e9l1Z0sbH`; `list_voices` has no search by code and paging it is costly, so use the code as given), default settings. Send the whole script in one call with `[long pause]` between beats so the cutter finds the gaps. Roughly 2 credits per 100 words: quote it first. Download the result into `vo/raw/`.

One take keeps tone and level even across the video. Recording per beat also works (and makes later line swaps trivial) but costs more calls and can vary in energy; use it for very long scripts.

## 3. Cut and time

```bash
python3 <skill>/scripts/vo_prep.py --project <folder> take vo/raw/take.mp3 --speed 1.15
```

It speeds the take to 1.15× (pitch kept), levels it to −15 LUFS, finds every word with whisper, cuts at the longest silence between beats, times each beat's words again from its own cut clip (in one long take the recogniser bunches the first words after a pause and stretches the last ones), and writes `assets/vo/<id>.wav` and `timing.json`. Allow a few seconds per beat. Read its output:

- "matched N of M script words" should be near 100%. Unmatched words are usually numbers or names the recogniser spells differently; they keep their place and get interpolated times. A beat flagged with many unheard words needs a listen.
- "no pause found after bNN" means two beats ran together: listen to that cut.
- The words-per-second figure is this host's real pace. If it differs from the 3.2 used for planning, the video's length changes with it.

Then listen to five or six beat files, including the first, the last and any flagged one. A clipped first consonant or a cut-off last word is fixed by re-running with a replacement (section 4), not by editing timings by hand.

For beats recorded separately: `vo_prep.py beats vo/raw/` (a folder of `<id>.mp3`).

## 4. Replace one line

Edit the line in `vo/beats.txt`, record just that line with the same voice (well under a credit), then:

```bash
python3 <skill>/scripts/vo_prep.py --project <folder> beat b18 vo/raw/b18.mp3 --speed 1.15
```

It trims the silence, matches the level to the neighbouring beats, and rewrites that beat's entry in `timing.json`. Rebuild. If the replaced beat is on camera, its host take must be generated again from the new clip.

## 5. Rules

- **1.15× and short pauses.** No dead air: tighten gaps, never cut content to save time unless the person asks.
- **Never tighten or stretch the audio of an on-camera beat.** Its picture is locked to it.
- **After any audio edit, transcribe the result and compare it with the script** (`qa.py` does this on a render; `vo_prep.py` does it per file). An old gap-squeezing pass once clipped words in three beats and nobody heard it until the render.
- Keep the raw take. Every later fix starts from it.
