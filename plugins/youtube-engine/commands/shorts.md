---
description: Turn a finished tutorial into vertical 9:16 clips for Reels, YouTube Shorts and TikTok, each with its own hook and caption style, inside the platform safe zones
argument-hint: "<project folder or video file> [how many clips] [which moments]"
---

Use the `youtube-tutorial-engine` skill, Stage 12. Read `references/shorts.md` first.

$ARGUMENTS

Find the approved render (ask which file if unsure). Run `shorts.py moments`, choose the moments that each teach one thing on their own (three to six unless the person gave a number), and show the person the list with a different hook for each before rendering. Then write `shorts/plan.json` (a different hook style and caption style per clip, camera views that go to what is being talked about), `build --check`, look at the first frame of every clip, `render`, `check` and open each guides sheet, then `kit`.

Send the clips as files with the posting kit. Say what was checked and that you cannot hear them. Cutting costs no credits; a new spoken hook would, so quote it first. Uploading is the person's step.
