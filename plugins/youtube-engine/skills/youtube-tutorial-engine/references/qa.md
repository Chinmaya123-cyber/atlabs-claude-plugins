# Checks before a cut is sent

A cut goes to the person only after these pass, and the hand-over says which were run. Anything not checked is stated as not checked.

## 1. Before rendering

| Check | How | Pass |
|---|---|---|
| Lint, layout, motion, contrast | `npx --yes hyperframes@0.9.93 check` | 0 errors. Read the warnings once; small text inside a rebuilt document or UI is expected |
| Every beat looked at | Snapshot two or three moments per beat, tile them into sheets, open them | Nothing clipped, overlapping, off-brand or covering the host's face; every beat has a designed scene (no "scene not designed yet") |
| Cues land | For a few beats, snapshot at the cue word's time | The thing named is on screen when it is named |
| Hook | Snapshots at each title card, the hit, the title, mid-dissolve | See the hook guide |
| Voice | Listen to five or six beat files; read `vo_prep.py`'s report | No clipped starts or ends, no joined beats |

Snapshot sheets: `ffmpeg -pattern_type glob -i 'snaps/x/frame-*.png' -vf "scale=640:-2,tile=4x3" -frames:v 1 sheet.jpg`.

## 2. After rendering

```bash
python3 <skill>/scripts/master.py renders/<file>.mp4                          # −14 LUFS, peak under −1 dB; the picture is copied untouched
python3 <skill>/scripts/qa.py --project <folder> renders/<file>.mp4
<venv python> <skill>/scripts/facecheck.py --project <folder> renders/<file>.mp4       # the Python that check_setup.sh printed
```

| Check | Pass |
|---|---|
| Format | 1920×1080, 30 fps, H.264 with AAC audio, the expected length |
| Loudness | −14 LUFS ±1, true peak under −1 dB. `master.py` sets it; a render that has not been through it usually measures a few dB off |
| Every scripted line is spoken | The transcript of the render matches the script. Differences that are only number spellings ("eighty six" heard as "86") are fine, and a compound heard as one word or two ("voice-over") is not counted; a missing or changed phrase is not. Words from the trailer and film inserts appear as extra heard words |
| No dead air | No silent stretch over 1.2 s outside deliberate pauses |
| No black frames | None |
| Lip sync | `facecheck.py` reports every reliable reading within about one frame, and PASS |

Then watch three places yourself in frames pulled from the render: the hand-off from the hook into the host, one mid-video step, and the last ten seconds.

## 3. What only the person can judge

Say this plainly in the hand-over: you cannot hear. The music's feel, whether the hits land, whether the voice sounds natural, and whether the host looks right in motion need their eyes and ears. Ask about the hook first.

## 4. Before publishing

These are the checks you run yourself. The list the person ticks at upload is the one in the packaging guide (section 7); it repeats the lines below that need their eyes.

- [ ] The description has "<Host> is the Atlabs AI host." and YouTube's altered or synthetic content label is on
- [ ] No reference creator is named anywhere
- [ ] No personal details visible in any recorded UI
- [ ] Every number in the script matches its source
- [ ] Chapters start at 0:00, there are at least three, each at least 10 seconds long
- [ ] Captions: `publish_kit.py` ran after the final build, every span it listed as uncaptioned (trailer, film inserts) is filled or has no speech, and the whole file was read through once
- [ ] Everything the host promises on camera ("linked in the description", "next episode") is really there
- [ ] Thumbnail is 1280×720, under 2 MB, and its words are readable at 168 px wide

## 5. When the person gives notes

Write each note into `EPISODE.md` in their words, fix the cause, and check whether the same fault exists elsewhere in the video before sending the next cut. A second cut that fixes one instance and leaves two others costs a third round.
