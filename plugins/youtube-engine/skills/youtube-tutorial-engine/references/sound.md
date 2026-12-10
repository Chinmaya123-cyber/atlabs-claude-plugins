# Sound: music, effects, levels

The voice is the product. Everything else sits far enough under it that a viewer on phone speakers never strains to hear a word.

## Levels

| Element | Target |
|---|---|
| Whole video | −14 LUFS integrated, true peak under −1 dB. `master.py <render>` sets this after the render |
| Voice | The loudest thing, always. `vo_prep.py` levels it to −15 LUFS when it cuts the take (a generated voice arrives near −19) |
| Music under voice | About 20 dB below the voice (a bed at roughly −34 to −36 LUFS under a −15 voice). If the person says the music is loud, go lower, not shorter |
| Sound effects | Quiet accents: `S.fx` plays them at 0.2 to 0.35 volume. If you notice them, they are too loud |
| Film inserts | The film's own mix at about 0.7 |
| Trailer | Its own mix at −14 LUFS; this is the one place music leads |

`qa.py` measures the finished file. You cannot hear the mix: tell the person so and ask them to judge it by ear.

## Music

Generate with Atlabs `generate_music`, model `lyria_3_5` (about 2 credits a cue). The model has no instrumental switch, so write it into the prompt: begin with "Instrumental only, no vocals, no choir."

**The bed** (under the lesson): calm, steady, no melody that fights speech, no big drops.

> Instrumental only, no vocals, no choir. A warm, light underscore for a friendly tutorial: soft felt piano and plucked nylon guitar over a gentle brushed shuffle, 96 BPM, major key, steady and unhurried, no big build, no drops, no lead melody. Leaves room for a speaking voice.

Measure the cue (it has come back near −12 LUFS), lower it to about −35 (`ffmpeg -i cue.mp3 -af "volume=<−35 minus the measured figure>dB" …`, with a short fade in and out if you cut it), and put it in `assets/music/bed.m4a`. If the video is longer than the cue, the build restarts it between sections (`music.restart`), or generate a second cue for the second half.

**The trailer cue** (only for a trailer hook): a build with one clear final hit.

> Instrumental only, no vocals. An animated-adventure trailer cue at exactly 136 BPM in 4/4: playful pizzicato strings and light percussion for 8 bars, growing with brass and snare rolls, a rising build into one huge final orchestral hit with a ringing chord, then a short tail.

Then measure it rather than trust the prompt: find the tempo and the time of the biggest hit in the file, and set `bpm` and `music.from` in `trailer_plan.json` so the hit lands on the title (see the hook guide).

Never stop the music dead for a line and restart it. Duck it under the line instead.

## Sound effects

- **Only real sounds.** `S.fx` plays quiet accents by name: `pop`, `whoosh`, `click`, `select`, `shimmer`, `chime`, `hit`. For anything else, generate it (Atlabs `generate_sound_effect`, about 0.1 credit per second) or use a real recording. Never synthesise an effect in code: it sounds like a test tone.
- **Where the files come from**, in this order when a project is created: (1) the template's own sounds, made for it (shimmer, hit-chime, hit, riser, bell, cork, paper-wrap); (2) the team studio's `kit/sfx/`, which holds the team's chosen interface sounds and wins over everything else with the same name; (3) for interface sounds still missing (`pop-option`, `click-dull`, `select-bubbly`, `whoosh-soft`, `whoosh-air`), the sound library inside the HyperFrames plugin on that computer. `new_project.py` prints what it used. A name with no file is silent, never an error.
- **Licensed library sounds stay out of anything public.** A sound from a paid library may be used in the team's videos, and so it lives in the studio kit (a private shared folder), not in a public repo or a published template.
- **Few of them.** A pop when a key object lands, a click on a click, a soft whoosh on a chapter card. Not on every entrance.
- **Signature sounds from the film** (a bell, a splash) are worth one moment each.
- Add a new effect by putting the file in `assets/sfx/` and mapping a name to it in `episode.json` `sfx.files` (and its length in `sfx.len`).

## Voices in the mix

- The lesson voice and the host's on-camera audio come from different sources (the voice file, and the H3 takes' own audio). `prep_host_audio.py` matches their loudness so the cut between them is not heard.
- Lines from the film used in the trailer are placed in gaps of the music with the music ducked to about 60% for their length.
