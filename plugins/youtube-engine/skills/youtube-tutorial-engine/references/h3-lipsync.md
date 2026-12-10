# Host takes with MiniMax H3: prompt, duration, audio, checks

Each on-camera beat is ONE generation: the host's photo becomes the first frame, the beat's real voice clip is reused as the speech, and the model animates the face and hands to it. It costs about a third of the older route (a talking take, then a separate lip-sync pass) and came out word-exact on every take so far.

## Contents

1. The call
2. Which audio to pass
3. Duration arithmetic
4. The prompt template
5. Filling the per-take slots
6. Pilot first, then the batch
7. Checking a take
8. Into the build: the take's own audio
9. When a take is wrong

## 1. The call

Atlabs connector, `generate_video`:

| Setting | Value |
|---|---|
| model | `minimax_h3_max_reference_to_video` (MiniMax H3 Max, the default) |
| aspect_ratio | 16:9 |
| resolution | 1080p (the default) |
| reference_image_ids | the host photo (uploaded once with `start_upload`; ids belong to one account, so upload again in yours) |
| reference_audio_ids | this beat's voice clip (section 2) |
| duration | whole seconds, 4 to 15 (section 3; the model accepts shorter, but a take under 4 seconds leaves no room for the closing hold) |

**The defaults, and the yes.** MiniMax H3 Max at 1080p is the default for every lip-synced take. It is the model this guide's prompt template, sync results and prices were measured on, and 1080p is what a 1920×1080 build needs: a lower resolution is scaled up in the frame and the host looks soft beside sharp graphics. Before the first paid take, the person approves these settings in so many words. Send one message that names the model, the resolution, how many takes, their seconds and the credits, and wait for a yes:

> Host takes: MiniMax H3 Max, 1080p, four takes, 31 seconds, about 78 credits (2.5 a second, last measured 2026-12-10). Go ahead?

The budget gate's yes counts when its quote named the model and the resolution. It does not count if it only gave a total, and it does not cover a take outside that budget (a retake past the allowance, a pilot for a new look, a single take from `/youtube-engine:host`): ask again for those. If the person wants another model or resolution, or the default is unavailable in their account, do not switch quietly: say what changes (the prompt template and the sync figures here are for H3 Max, and other settings have no measured price), quote it as unmeasured, and wait for their yes.

Load the tool's schema before the first call and use its parameter names as they are today; names drift between versions. Things that surprise people: the photo goes in as a reference image (this model has no start-frame parameter; the prompt's `<Picture 1>` line is what makes it the first frame), 1080p must be set because the default is lower, and the reference audio must be between 2 and 15 seconds long. About 2.5 credits per second at 1080p. Poll with `get_result`, download the take, save it as `host/h3_<beat id>.mp4`.

## 2. Which audio to pass

Pass the **finished voice clip for exactly this beat**: `assets/vo/<id>.wav`, the file `vo_prep.py` cut, already at 1.15× speed. Not the raw slow take, not a neighbour beat, not a clip with music under it.

- One speaker, clean, no music or effects. The model copies what it hears, including a music bed.
- The clip starts within about 0.2 s of the first word and ends within about 0.4 s of the last. Long leading silence becomes a host who stares before speaking.
- Upload it with `start_upload` (wav or mp3) and use the returned media id.
- Keep one line per take. If a line is longer than about 11 seconds of speech (roughly 35 words for Riley), split the beat at a sentence end into two beats before recording the voice; the model's limit is 15 seconds and its sync is best under 12.
- A clip under 2 seconds is refused. Join a very short line ("Go make something move.") to the sentence before it.

## 3. Duration arithmetic

```
voice_len   = length of assets/vo/<id>.wav in seconds        (ffprobe)
duration    = ceil(voice_len + 1.0), minimum 4, maximum 15
SPEECH_END  = voice_len rounded to 0.1                       (goes in the prompt)
CLIP_END    = duration                                       (goes in the prompt)
```

The spare second at the end is the closed-mouth hold: it gives the edit a clean frame to dissolve from. Every time in the prompt must agree with `duration`; a prompt that describes 12 seconds of action in a 10 second clip gets rushed or cut speech.

| Voice clip | duration | SPEECH_END | CLIP_END |
|---|---|---|---|
| 5.5 s | 7 | 5.5 | 7 |
| 9.0 s | 10 | 9.0 | 10 |
| 12.4 s | 14 | 12.4 | 14 |
| 14.3 s | 15 (tight: split the line instead) | | |

## 4. The prompt template

This is the H3 full-reference format: six sections in this order, labels identical everywhere. Written in English; the spoken line stays in its own language inside `<d>…</d>`. Slots in `{CAPITALS}` are filled per take (section 5); slots in `{lower_case}` describe the host photo and stay the same for every take of one look (the values for Riley's current photo are below the template). Everything a look slot says must be visible in the photo: a description of something that is not there is what makes the face or outfit drift.

```text
subject_definitions:
<Picture 1> is the first frame of [Shot 1], showing {photo}.
<Subject 1> is the woman in <Picture 1>, {person}, wearing {outfit}.
<Subject 2> is the set in <Picture 1>, with {set}.
<Audio 1> is the complete speech recording of <Subject 1> (S1), her real voice saying the full line, to be reused exactly and lip-synced.

summary:
[keyframe completion + audio reuse] The video begins from <Picture 1> as one continuous locked-off shot where <Subject 1> speaks <Audio 1> straight to the camera in <Subject 2> with exact lip sync and small natural hand gestures, then closes her mouth and holds {SMILE}.

retention_analysis:
<Picture 1> ([Shot 1] first frame): fully_preserved - framing, lens, {light}, colour, film grain and every object position are held for the whole shot.
<Subject 1> (appears in [Shot 1]): fully_preserved - the same face, skin, eye colour, hair, {outfit} and body proportions from the first frame to the last, as photorealistic live-action skin and hair.
<Subject 2> (appears in [Shot 1]): fully_preserved - {fixed_objects} stay exactly where they are; nothing appears or disappears.
<Audio 1>: fully_copy - the complete recording is reused 1:1 as the only dialogue track, with the same voice, the same words, the same pace and the same pauses, starting at the start of the video. No word is added, removed, repeated or changed, and the voice is not re-performed or re-voiced.

detailed_description:
The target video is photorealistic live-action footage of a YouTube creator talking to camera, filmed on a full-frame camera with a 35mm lens on a locked tripod, shallow depth of field, {light}, natural skin texture and real-time motion.
[Shot 1] The shot begins from <Picture 1>, a medium shot of <Subject 1> in <Subject 2>, facing the lens with {start_pose}. From 0.0 to {SPEECH_END} seconds, in the voice and delivery of <Audio 1>, {TONE}, <Subject 1> (S1) says, <d>[English] {LINE}</d> Her lips, jaw and cheeks sync precisely to every syllable of <Audio 1>, and her mouth closes briefly in each pause of the recording. {GESTURES} She keeps eye contact with the lens the whole time, with natural blinks and relaxed shoulders. Her hands stay below her chin and never cover her mouth, and her mouth is never hidden by the microphone. From {SPEECH_END} to {CLIP_END} seconds, after the last word, her lips close and she holds {SMILE}, still looking into the lens, while her hands settle to rest above the desk. The camera stays completely locked off for the whole shot, with no zoom, no push-in, no pan and no cut. {fixed_objects} stay still.

overall_soundscape:
Only the clean, close, dry speech of <Audio 1> in a quiet room, with very faint room tone underneath. No other sounds.

non_diegetic_music:
N/A. No music. No extra dialogue, voices, breaths or vocal sounds beyond <Audio 1>.
```

When the host came from the team studio (`studio.py pull-host`), the project's `host/host.json` holds these seven slots for the chosen look, together with the voice code: use them as written when `look_status` is `approved`. A draft look's slots are a starting point to check against its photo.

How each slot must be worded, because it is dropped into more than one sentence:

| Slot | Shape |
|---|---|
| `{photo}` | one clause describing the whole frame, starting with "a" or "an", no full stop |
| `{person}` | starts with "in her …" or "in his …": age, skin, eyes, hair; no full stop |
| `{outfit}` | a noun phrase with its article ("a heather-blue cardigan and a white t-shirt") |
| `{set}` | a list of what is where, left to right, each item with its article |
| `{light}` | a noun phrase with **no** article ("soft golden window light") |
| `{fixed_objects}` | a list starting with a capital "The" (it opens a sentence), no full stop |
| `{start_pose}` | hands and posture only, no article needed ("both hands open in front of her") |

Read the filled prompt once before sending it: a slot in the wrong shape shows up as a sentence that does not parse.

Look slots for Riley's current photo (`riley_cardigan.jpg`):

| Slot | Value |
|---|---|
| `{photo}` | a young woman with curly copper-red hair seated at a wooden desk behind a black podcast microphone on a boom arm, in a warm sunlit apartment, both hands open in mid-gesture, looking straight into the lens |
| `{person}` | in her late twenties, with fair freckled skin, blue-grey eyes and shoulder-length curly copper-red hair |
| `{outfit}` | a heather-blue chunky knit cardigan and a white t-shirt |
| `{set}` | a brick wall and a glowing floor lamp on the left, a silver laptop lid and a glass of water in the left foreground, the black microphone on its boom arm coming in from the right, plants, a bookshelf and a bright window on the right |
| `{light}` | soft golden window light |
| `{fixed_objects}` | The microphone, boom arm, laptop, glass, lamp, plants, bookshelf and window |
| `{start_pose}` | both hands open in front of her |

A new look or host means writing all seven again from the new photo, and nothing else changes. For a man, change "woman", "her" and "she" throughout.

Why each part is there:

- `[keyframe completion + audio reuse]` and `<Audio 1>: fully_copy` are what make the model reuse the recording instead of inventing a new performance.
- `fully_preserved` on the picture, the person and the set stops drift in face, outfit and props across a 14 second take.
- The locked camera matters for the edit: the build adds its own punch-ins and puts graphics behind the host, and both break if the model moves the frame.
- "Hands below the chin, mouth never hidden" protects the lip sync you are paying for.
- The closing hold gives a still, closed-mouth frame for the dissolve out.

The filled prompt is about 4,300 characters; the model's limit is 7,000, so there is no reason to add to it.

## 5. Filling the per-take slots

| Slot | What to write | Example (from a past episode) |
|---|---|---|
| `{LINE}` | The beat's line, word for word as recorded. Contractions as spoken. | That whole film started as one prompt. Four characters, five voices, lips that match the words. And nobody animated a single frame. |
| `{TONE}` | Three plain adjectives for the delivery. | friendly, quick and confident |
| `{GESTURES}` | One small gesture for every two to three seconds of speech, four at most (a 5 second line gets two), each tied to quoted words from the line, in order. One sentence each. | On "one prompt" she lifts her right index finger for a moment. On "Four characters, five voices" her open hands make two small beats. On "a single frame" she gives a small head shake with a half smile. |
| `{SPEECH_END}`, `{CLIP_END}` | From section 3. | 9.0 and 10 |
| `{SMILE}` | The closing expression. | a warm closed-mouth smile |

Gesture rules: small and natural (a finger lift, open-hand beats, a head tilt, a nod, a few centimetres of lean). No pointing at things that the edit will add, no standing, no big arm moves that cross the face. Tie each to the words so it lands on them.

**If someone wants the prompt before the voice exists** (people ask), give it with estimated times and say so: speech length ≈ words ÷ 3.2 + 0.3 s for each sentence break after the first, `duration = ceil(speech + 1.3)` (the measured formula's spare second plus 0.3 of safety, because an estimate that runs short cuts the last word). Write the estimated speech length as `{SPEECH_END}` and mark it and `{CLIP_END}` as estimates that the measured clip replaces. The same estimate prices the take for the budget. The 3.2 is the pace while speaking; `host.json` also carries a slower figure with pauses included (3.05 for Riley), which is for whole-script lengths, not for a single take.

## 6. Pilot first, then the batch

Generate the shortest take alone and check it (section 7) before paying for the rest. For a new look, this pilot is also what approves the look (`studio.py approve-look`). If the pilot holds the face and the words, send the others together. State the price first: seconds × 2.5 credits for each take.

## 7. Checking a take

1. **Watch it once** with sound: same person, same outfit, nothing appears or vanishes, the mouth is never covered, the camera never moves.
2. **Words:** `prep_host_audio.py` reports how much of the script it heard exactly. Under 95% means a word changed: listen and compare.
3. **Reuse (optional):** `qc_take.py host/h3_<id>.mp4 assets/vo/<id>.wav` shows how closely the recording was reused and how far it lags.

The take can come back a little longer than the duration you asked for (6.6 s for a 6 s request, at 24 fps); it is charged on the requested seconds and the build uses the measured length. Expect the take's speech to run later than the clip you passed, and more so toward the end (0.3 to 1.9 seconds on 7 to 14 second takes). That is normal and is the reason for section 8. It is not a failed take.

## 8. Into the build: the take's own audio

The model re-creates and re-times the voice, stretching pauses. So the lips match the audio **inside the take**, not the wav you passed in. A fixed offset cannot repair a drift that grows.

```bash
python3 <skill>/scripts/prep_host_audio.py --project <folder>     # assets/host/aud_<id>.wav + host_timing.json (word cues on the take's clock)
zsh <skill>/scripts/make_host.sh <folder>                          # cam_<id>.mp4 (30 fps + camera texture), cut_<id>.webm (cutout), still_<id>.png; about 4 minutes per 10 s of take
node build/build.mjs
```

`build.mjs` then plays `aud_<id>.wav` for that beat, starts picture and sound at the same point of the take (`from`), and keys the beat's graphics to the take's word timings. Never lay `assets/vo/<id>.wav` under a host take, and never time-stretch or tighten a host beat's audio: its picture is locked to it.

After the build, prove it on the result:

```bash
<venv python> <skill>/scripts/facecheck.py --project <folder> renders/<file>.mp4      # the Python that check_setup.sh printed
```

Pass is every reliable reading within about one frame (±45 ms). A reading taken during a punch-in zoom scores low and is ignored.

## 9. When a take is wrong

| What you see | Fix |
|---|---|
| A word is changed, added or dropped | Regenerate that take. Check the clip you passed is the right beat and has no music. |
| Speech is cut off at the end | `duration` was too short for the clip: redo the arithmetic, or split the line. |
| The host waits, then speaks | Leading silence in the clip. Trim it to 0.2 s and regenerate. |
| Face or outfit drifts | Make every look slot match the photo exactly; remove anything not visible in it. |
| The camera pushes in or the set changes | Keep the locked-camera sentence and the `{fixed_objects}` list; regenerate. |
| A hand or the microphone covers the mouth | Reduce the gestures; keep the "below her chin" sentence. If the photo itself has the microphone over the mouth, fix the photo first. |
| Lips look late in the finished video, though the take is fine | The edit is using the wrong audio. Run `prep_host_audio.py`, rebuild, run `facecheck.py`. |
| Atlabs says the media id was not found | Ids do not carry between accounts or after a library change: upload the file again. |

Stop after three paid attempts on one take and ask the person; a line that keeps failing usually wants rewording or splitting, not another roll.
