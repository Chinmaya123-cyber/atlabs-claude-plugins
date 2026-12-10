---
name: youtube-tutorial-engine
description: Produce a complete long-form YouTube tutorial for Atlabs from one idea, an Atlabs project link or a reference video, then cut it into vertical shorts. An AI host (Riley by default) on camera with exact lip sync from MiniMax H3, voice-over, the real Atlabs project screens captured from the shared project link and animated with zooms, cursor, clicks and highlights, film b-roll as HyperFrames motion graphics keyed to the spoken word, an opening hook or trailer with dynamic captions, music and sound, then thumbnails, titles, description and chapters, and 9:16 clips for Reels, Shorts and TikTok with platform safe zones, a different hook and caption style per clip. Runs as a guided production with approval gates (brief and options, screenplay, credit budget, first cut). Use it whenever someone wants a YouTube tutorial, explainer, "how this was made" breakdown, feature walkthrough or channel episode with a host, says "make a video like the Barnacle Bay or Last Ember tutorial", "a Riley video", "script for a YouTube video", "a hook for the first 10 seconds", "lip-sync the host", "MiniMax H3 prompt for the avatar", "thumbnail, title and description for my tutorial", "show the real Atlabs UI with zooms", "capture the project screens", "turn the tutorial into shorts", "clip this video for Reels and TikTok", "9:16 cut with captions", or wants to change the host's look or add a new host persona, even if they do not name this skill.
---

# YouTube tutorial engine

Turns one idea into a finished long-form YouTube tutorial: an AI host on camera at the key moments, their voice over real UI, the film and motion graphics in between, a hook that earns the first 15 seconds, and the title, thumbnail and description that get it clicked.

You are the producer. The person is the channel owner who approves at four gates. Do everything between the gates yourself.

```
intake → research + options ───────────────▶ GATE 1 brief
       → project + screenplay + silent animatic ▶ GATE 2 script     (nothing is generated before this)
       → budget ───────────────────────────▶ GATE 3 credits    (nothing is paid for before this)
       → voice → host takes → scenes + hook → sound → render + checks ▶ GATE 4 first cut
       → thumbnails, titles, description, chapters → episode log
       → on a yes: vertical shorts (one lesson each, own hook and captions, safe zones)
```

## Rules that hold all the way through

- **Script before sound, quote before spend.** No voice, image, video or music call until the screenplay is approved and the person has said yes to a credit estimate. Generations cannot be refunded, and a changed line after the voice is recorded costs a re-record plus a new host take.
- **Say what you will need before you start.** In the first message of a first run, list the access and permissions this request needs (Atlabs sign-in, access to the project, tool installs, Claude's permission prompts, Chrome with the Claude extension for real screens, the team folder): the table is at the top of [references/setup.md](references/setup.md). Signing in, installing and approving prompts are the person's steps; never do them for the person or loosen their settings.
- **Only real things on screen.** Show the real product UI, captured from the project itself ([references/ui-capture.md](references/ui-capture.md)), the real prompt, the real film and real numbers. Confirm a number or claim (credits spent, shot count, "one page") before the script promises it; a promise that turns out false means cutting a recorded line later. The examples in these guides come from past episodes: borrow their shape, never their facts.
- **The host is an AI avatar and says so.** The description carries "Riley is the Atlabs AI host." and YouTube's altered or synthetic content label is switched on. The host never claims a job, client, award or physical act an avatar cannot have.
- **A reference video lends structure, never content.** Measure its pacing, borrow the shape, write everything new. Never name the reference creator in a script, file name, description or thumbnail.
- **The person's material stays private.** Do not put names, emails or story links into outside services beyond the calls this pipeline needs.
- **One version.** Deliver the main video in 16:9. Offer Shorts, teasers or other cuts, and make them only on a yes (Stage 12).
- **Verify, then say.** Every claim in the hand-over ("lip sync is within a frame", "all lines present") comes from a check you ran. You cannot hear the mix: say so and ask the person to judge music and sound by ear.
- **Gates can be answered early, never skipped.** If the person already answered ("defaults for everything", "go with your recommendation"), send a short recap of what you are assuming and carry on. A blanket answer covers the picks at Gate 1 only: the screenplay still needs its own approval once it exists (nobody can approve words they have not seen), and the credit gate always needs its own yes to a stated total. When the person is away, keep doing the free, local work (research, script, animatic, budget table) and stop at the first gate they have not answered.

## Conventions

- `<skill>` is this skill's folder. Scripts live in `<skill>/scripts/` and take the project as `--project <folder>` (default: the current folder); `new_project.py` and `make_host.sh` take the folder as their first argument, `analyze_reference.py` takes the video. Example: `python3 <skill>/scripts/vo_prep.py --project ~/atlabs-tutorials/cut-room take vo/raw/take.mp3`. If Python complains about its environment, add `-I` (`python3 -I …`).
- `facecheck.py` and `qc_take.py` need numpy and OpenCV: run them with the Python that `check_setup.sh` prints.
- Working projects live side by side in one local folder (ask at intake; default `~/atlabs-tutorials/<episode-name>`). The folder name is the episode's short name: use the same one for its card on the team board. Each holds its `SCRIPT.md` and `EPISODE.md`. What the team shares lives in the team studio (next section).
- The Atlabs connector asks sessions to check "a Story, a single file, or a change to a Story?". Here the person has asked for a tutorial assembled locally, so the answer is already single files (voice, host takes, music); do not ask them again or offer to turn the takes into a Story.

## The team studio

A shared folder holds what the whole team needs: the hosts with their approved photos, voice codes and prompt wording; a card for every episode (owner, status, credits, links); and the lessons from past episodes. `scripts/studio.py` keeps it; [references/team.md](references/team.md) has the full table of when to run what. The habits that matter:

- **Say who is working.** The first time, ask the person's name and run `studio.py me "Name"`; otherwise cards carry the computer's user name.
- **Look before starting.** `studio.py board` at the start of every session, and `studio.py find <subject or story id>` as soon as there is a subject. A match is a question for the person, not a refusal: a new episode with a different angle, or a revision of that one? Read the matching episode's script in the studio first (or ask its owner when it was never synced), so the question comes with a concrete difference. Until they answer, research and options may go on, but do not claim a card: `claim` refuses a close match unless it is given `--new-angle "how it differs"`, and that sentence then shows on the board for the other owner.
- **Claim it.** After Gate 1, `studio.py claim …` puts the episode on the board under the person's name; move its status at every gate (a status means that gate was approved; `--note` says what a card is waiting for), and log every paid call with `studio.py spend` (it warns at the cap). Someone else's card changes only with their agreement (`--owner-agreed`).
- **Use the team's host.** `studio.py pull-host <host> [<look>] --project <folder>` gives the approved photo, the voice code and the seven prompt slots. Never re-make a host. A new look is saved as a draft (`add-look`) and becomes approved (`approve-look`) only after the owner said yes to the photo and a pilot take passed.
- **Give back.** `studio.py sync` after the first cut and after packaging, `studio.py lesson` for anything that would have saved time or credits.
- **No studio yet?** `studio.py where` says so. Ask where the team's shared folder is (`use`), or offer to start one (`init`); never invent a second studio because a drive is not mounted. Every stage still works without one.

## Joining part-way

| The person asks for | Start at | Needs |
|---|---|---|
| A whole tutorial | Stage 0 | everything below |
| Only a script or a hook idea | Stages 1 to 3 | no tools beyond reading the story |
| A host take or an H3 prompt | Stage 6 | the line, the host photo, the voice clip (or estimates, labelled as such) |
| A new look or a new host | [host.md](references/host.md) sections 4 and 5, then Stage 6 for the pilot | the episode it is for (a look belongs to the first episode that uses it), the owner's yes to the photo |
| Fixes to a cut | Stages 7 to 9 | the project folder; load the `hyperframes` skill |
| Real product screens in a video ("show the Atlabs UI", "zoom into the editor") | [ui-capture.md](references/ui-capture.md), then Stage 7 | the project link, and the person signed in to Atlabs in Chrome with Claude in Chrome connected (or, without it, the capture browser: one small install and one sign-in by the person) |
| Shorts, Reels, TikToks from a finished video | Stage 12 | the project folder (or just the video file) and the approved render; no credits |
| Thumbnails, titles, description, captions | Stage 10, then 11 | the project folder and the approved render (ask which file it is); the connector only to read the film's prompt or screenplay, or when art is generated; the team studio for the board |
| "What is the team making?", "who has the Cut Room video?", "which hosts do we have?" | The team studio | `studio.py board`, `find`, `hosts` |

## Stage 0 · Setup (once per computer)

Start by telling the person what this work will ask of them: the access and permissions table at the top of [references/setup.md](references/setup.md), trimmed to what their request needs. Then run `bash <skill>/scripts/check_setup.sh`. It lists what is ready and the exact fix for what is not; it installs nothing. If its "plugin auto-update" line says OFF, tell the person the one-time switch it names (`/plugin` → Marketplaces → `atlabs-internal` → enable auto-update), so later versions of this plugin reach them without anyone sending a message; it is their setting to change. Then call the Atlabs connector's `get_account`: it must answer with a credit balance. If the account's name is not the person you are working with, say so before any quote: the budget is that account's credits. Then `python3 <skill>/scripts/studio.py where`: join or start the team studio now and set the person's name (`studio.py me "Name"`), so the episode is on the board from the first day. Read [references/setup.md](references/setup.md) when anything is missing (Atlabs connector, HyperFrames CLI and skills, ffmpeg, whisper, the Python venv, disk space, HeyGen sign-in for share links). Installing software and signing in are the person's steps: give them the command and wait. Low disk space does not block scripting or the animatic; say so and carry on.

Before designing scenes or changing the build (Stage 7 on), load the `hyperframes` skill (`/hyperframes`, or `hyperframes:hyperframes` when it is installed as a plugin). It holds the render contract this build relies on. The silent animatic does not need it.

## Stage 1 · Intake (one round of questions)

Start by asking what they want to make. Ask everything in one message (use the question tool when there is one), offer a default for each, and skip what they already told you. The message, and what to do with partial briefs: [references/intake.md](references/intake.md).

1. **The idea.** What should the viewer be able to do after watching? Or: which Atlabs story or feature is this about?
2. **Source material.** The Atlabs project link (the link icon beside the project's title) or story id; the project must be in their account, or shared or cloned into it. The link is also where the real screens are captured from. Then the finished film file, screen recordings, a draft script, notes.
3. **Viewer and channel.** Who watches, what they already know, which channel.
4. **Reference video** for script style and pacing (optional). A file is best. Structure only.
5. **Length and format.** Default 5 to 6 minutes.
6. **Host.** Riley as she is, Riley with a new setting or outfit, or a new host. On camera at the start and end only (default), or more.
7. **Hook.** Any preference for the first 10 to 15 seconds, or let you propose.
8. **Credit cap, deadline, and where things are kept**: the local projects folder, and the team's shared studio folder if this computer has not joined one.

## Stage 2 · Research, then options (Gate 1)

Do the reading yourself, then come back with choices, not questions. Start with `studio.py find <subject or story id>` and the board's lessons list.

- **The story.** Read it through the Atlabs connector (`get_story`, `get_screenplay`, `get_story_assets`, the cast, location and product lists; look at stills with `view_media`). Save the original prompt and count its words (it goes to `reference/page.txt` in the project; when Gate 1 is still open, create the project early, it is free: Stage 3's first command). Note the strongest shots and the surprising decision. Three things the connector cannot tell you, so ask for them on the options page: what went wrong and how it was fixed, what the film cost, and where the finished film file is (a story often has no export, and the finished cut may differ from the story).
- **The real screens.** Open the project link where the person is already signed in and look around before writing a line about the product: what each screen is called, what is on it, the real click path. That is their own Chrome through Claude in Chrome when the session has it (nothing to install, no new sign-in), otherwise the capture browser (`ui_capture.mjs probe`, which needs their one-time sign-in, so ask for it now). Note which screens the script will show; they are captured at Stage 7: [references/ui-capture.md](references/ui-capture.md).
- **A product feature.** The connector reads stories, not product screens. Get the real click path the same way, or as [references/intake.md](references/intake.md) says.
- **The reference.** `python3 <skill>/scripts/analyze_reference.py <file> --out <folder>` gives cut rhythm, speech rate, the transcript by phrase and three frame sheets. Look at the sheets; do not guess from memory. A link needs the person's file or their OK to download it.
- **Then present, with one recommendation each:**
  - two or three **angles**: working title, the promise in one sentence, the thumbnail idea
  - **format and length**, with the step structure
  - two or three **hooks** for the first 10 to 15 seconds ([references/hook-trailer.md](references/hook-trailer.md))
  - the **host plan**: how many on-camera seconds the cap allows, and a recommended setting and outfit for this topic ([references/host.md](references/host.md)); a new look or host is decided now, before any take
  - a first **credit range** ([references/costs.md](references/costs.md))
  - **needed from you**: the facts only they have

Wait for their picks, then put the episode on the board: `studio.py claim <slug> "Title" --subject "…" --source <full story id> --host <host> --cap <n>` (plus `--new-angle "…"` when the board already has an episode on the same film and the person chose a new one).

## Stage 3 · Project, screenplay, silent animatic (Gate 2)

```bash
python3 <skill>/scripts/new_project.py <projects folder>/<episode-name> "Episode title"
```

This is free and local, so do it first: the project is where the script lives. It arrives with the team's shared sounds and default host when a studio is connected, and with a sample script and sample `episode.json` values to replace. Then:

1. Write the full screenplay in the project's `SCRIPT.md`, following [references/scriptwriting.md](references/scriptwriting.md): the brief, packaging (title, thumbnail, promise), a retention plan, the hook shot by shot, then every beat with its spoken line and what is on screen.
2. Put the beats in `vo/beats.txt` (`id|spoken line`, numbers written as words), set the order and the on-camera beats in `episode.json`, then:

```bash
python3 <skill>/scripts/beats_to_timing.py --project <folder>     # prints the word count, the voice length and the finished length
cd <folder> && node build/build.mjs                                # a silent animatic: placeholder scenes, estimated timings
```

Once `episode.json` lists this script's beats, `beats_to_timing.py` adds up the real order (voice, trailer, film inserts, end card) and the build prints the same total: that is the number to compare with the target length. The planning rule (154 spoken words per minute of finished video) is for before an order exists. If the total misses the target by more than about ten seconds, fix the script now. Share the screenplay with the length and wait for approval or edits. Start `EPISODE.md` now (the picks from Gate 1) and add to it at each gate. Layout, `episode.json` fields and the scene API: [references/build.md](references/build.md).

## Stage 4 · Budget (Gate 3)

Fill the budget table from [references/costs.md](references/costs.md) for this script (voice, host seconds estimated from the lines, music, effects, any new art), read the balance with `get_account`, state the total and what it buys, and get a clear yes. The agreed total is the cap; ask again before going past it.

The quote names the lip-sync settings in words, because they are most of the bill and the person should know what they are approving: **MiniMax H3 Max at 1080p** is the default for every host take. For example: "Host takes: MiniMax H3 Max, 1080p, four takes, 31 seconds, about 78 credits." Their yes covers that model and that resolution. Write both into `EPISODE.md` with the budget.

## Stage 5 · Voice

One `generate_voice` call for the whole script, sped to 1.15×, levelled, and cut into beats with word timings by `vo_prep.py`. Voice codes, the pause tags, line replacements and the listen-back check: [references/voice.md](references/voice.md). Rebuild: every scene now lands on the real words. Measure the real length against the plan before going on.

## Stage 6 · Host takes with MiniMax H3

Take the host from the team studio (`studio.py pull-host`): its photo, voice code and prompt slots are the approved ones. Each on-camera beat is one `generate_video` call on the default lip-sync model, MiniMax H3 Max (`minimax_h3_max_reference_to_video`), at the default resolution, 1080p: the host photo as the first frame, that beat's real voice clip as the audio reference, and a full-reference prompt with timed speech. The template, the duration arithmetic, which audio to pass, the pilot-first rule and the checks are in [references/h3-lipsync.md](references/h3-lipsync.md). Read it before writing a prompt.

No take is generated until the person has said yes to a message that named the model, the resolution, the seconds and the credits. The budget gate normally gave that yes; if its quote did not name the model and resolution, or the take is outside an episode's budget, ask now. Another model or another resolution is the person's choice, never a quiet switch: say what would change and wait.

Two things decide whether the lips match in the final video:

1. **The beat plays the take's own audio.** H3 re-times the voice it is given, so the separate voice file drifts by up to two seconds. `prep_host_audio.py` extracts the take's audio and its word timings; `make_host.sh` makes the picture and the cutout that lets graphics sit behind the host.
2. **Check the build, not the take.** `facecheck.py` compares the rendered frames with the raw take and must report within about one frame.

## Stage 7 · Scenes and the hook

Capture the product screens the script shows first, each state as a sharp picture with named targets: from the person's signed-in Chrome (`scripts/ui_page.js` in the page, then `ui_chrome.py add`), or with a `ui/plan.json` and `ui_capture.mjs shoot` in the capture browser. Look at every picture ([references/ui-capture.md](references/ui-capture.md)). Then design one scene per beat in `build/scenes.mjs` (patterns to copy are in `build/scenes.examples.mjs`), every entrance keyed to a spoken word. Product beats use `screen()` from `build/screen.mjs`: the real screen in a browser window with a camera that zooms to the control being talked about, a cursor that glides and clicks, the next captured state swapping in, outlines, a spotlight and handwritten notes. All of it follows the picture column of the screenplay and the motion rules in [references/build.md](references/build.md). Replace the sample data in `build/film.json` with this episode's. Build the opening from the hook the person chose ([references/hook-trailer.md](references/hook-trailer.md)); a film trailer is cut by `trailer.py` from a beat-grid plan. After every change: `node build/build.mjs`, then `hyperframes check`, then snapshot the moments you touched and look at them.

## Stage 8 · Sound

Music from Atlabs (`lyria_3_5`, instrumental written into the prompt), kept about 20 dB under the voice; a separate build-up cue for a trailer; sound effects only from real recordings or a generator, never synthesised in code. Levels and recipes: [references/sound.md](references/sound.md).

## Stage 9 · Render, check, deliver (Gate 4)

Check free disk space again (a render needs about 8 GB). Render once, set the delivery loudness with `master.py`, run the checks in [references/qa.md](references/qa.md) (`qa.py`, `facecheck.py`, a look at snapshot sheets), fix what they find, then send the file itself, the local Studio timeline and, if asked, a private share link. Report what was verified and what was not. Expect notes on the hook first: its music, pace and hand-off into the host are what people react to.

## Stage 10 · Packaging

Once the cut is approved, find out which file is the approved render, then offer the publishing kit and make what they pick: thumbnail concepts, title options, the description with chapters and the AI-host line, tags, a pinned comment, the captions file, upload settings. Write from what is spoken in the final cut (`publish/transcript.txt`), not from an older script. Everything is in [references/packaging.md](references/packaging.md); `publish_kit.py` writes the chapters, captions and transcript from the build, and with `--listen <render>` hears the film's own lines for the captions.

## Stage 11 · Episode log

Finish with the team: `studio.py sync <slug> --project <folder>`, the final status and links (`published` waits for the live YouTube link), and a `studio.py lesson` for each thing worth keeping. Before the last sync, bring `SCRIPT.md` in line with the cut: note at its top what changed after recording, so the studio's copy is not mistaken for what was said. Fill `EPISODE.md` in the project as you go and finish it here (a project without one: copy `<skill>/assets/template/EPISODE.md`, fill it from the card, the script, the build files and the story, write "not recorded" where nothing exists, and never invent a gate choice or a prompt): what the video is, the choices made at each gate, credits spent against the cap, every generation prompt that worked, what failed and the fix, and the person's notes on the cut in their own words. The next episode starts by reading the last log, so the same note is never given twice.

## Stage 12 · Shorts (only on a yes)

When the long video is approved, offer vertical clips for Reels, YouTube Shorts and TikTok; make them when the person asks or says yes. They are cut from the finished render, so they cost nothing. `shorts.py moments` lists what is said and when; choose three to six moments that each teach one thing on their own; write `shorts/plan.json` with a different hook, caption style and camera views for each; then `build --check`, look at the first frame of every clip, `render`, `check`, and `kit`. Words stay inside the area all three apps leave clear (288 to 1248 px down, 120 to 888 px across, 780 px below the 840 px line), which the build and the HyperFrames check both enforce. Show the chosen lessons and hooks before rendering, send the clips as files with the posting kit, and leave uploading to the person. Everything is in [references/shorts.md](references/shorts.md).

## Reference files

| Read | When |
|---|---|
| [setup.md](references/setup.md) | A tool, connector or sign-in is missing; first run on a computer |
| [intake.md](references/intake.md) | Wording the intake, partial briefs, story links, product features, the options page |
| [scriptwriting.md](references/scriptwriting.md) | Formats, retention structure, pacing numbers, the screenplay template |
| [hook-trailer.md](references/hook-trailer.md) | Choosing and building the first 15 seconds; trailer plan format; dynamic captions |
| [host.md](references/host.md) | Riley's persona and voice rules; changing setting or outfit; adding a host |
| [h3-lipsync.md](references/h3-lipsync.md) | Writing the MiniMax H3 prompt, durations, audio reference, sync checks |
| [voice.md](references/voice.md) | Recording, cutting and replacing voice lines |
| [ui-capture.md](references/ui-capture.md) | Showing the real Atlabs project screens: capturing them from the person's signed-in Chrome (or the capture browser), what the person must do, `screen()` camera moves, what capture never clicks |
| [build.md](references/build.md) | Project layout, `episode.json`, scene API, design system, motion rules, render, preview, publish |
| [sound.md](references/sound.md) | Music, effects, levels |
| [qa.md](references/qa.md) | The checks before any cut is sent |
| [packaging.md](references/packaging.md) | Thumbnails, titles, description, chapters, captions, upload checklist |
| [shorts.md](references/shorts.md) | Vertical clips from the finished video: choosing moments, the plan, hook and caption styles, camera views, safe zones, checks, posting |
| [costs.md](references/costs.md) | Credit prices, estimating before the voice exists, fitting a small cap |
| [team.md](references/team.md) | The shared studio: hosts and looks library, episode cards and the board, duplicate checks, lessons, what to sync |
