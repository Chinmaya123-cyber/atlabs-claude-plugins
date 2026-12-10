---
description: Capture the real Atlabs project screens from a project link and use them in the tutorial with zooms, cursor, clicks and highlights
argument-hint: "<Atlabs project link> [project folder] [which screens]"
---

Use the `youtube-tutorial-engine` skill. Read `references/ui-capture.md` first.

$ARGUMENTS

Before anything else, tell the person in one message what this needs from them: the project must open in their Atlabs account, one small install (`npm install --prefix ~/.youtube-engine playwright-core`), and one sign-in that they do themselves in the capture window (`ui_capture.mjs login`). Check with `ui_capture.mjs status`.

Then: look around with `probe`, write `ui/plan.json` for the screens the script talks about, run `shoot`, and look at every picture (nothing personal showing, the right screen). Show the person the set. Build the product beats with `screen()` from `build/screen.mjs`, each camera move, click and highlight on its spoken word, then build, check and look at snapshots.

Never sign in for the person, and never click anything that generates, exports, deletes or changes the project unless they agreed to that exact click.
