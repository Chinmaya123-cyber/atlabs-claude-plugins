---
description: Capture the real Atlabs project screens from a project link and use them in the tutorial with zooms, cursor, clicks and highlights
argument-hint: "<Atlabs project link> [project folder] [which screens]"
---

Use the `youtube-tutorial-engine` skill. Read `references/ui-capture.md` first.

$ARGUMENTS

Before anything else, tell the person in one message what this needs from them: the project must open in their Atlabs account, and Chrome must be running with the Claude extension connected and signed in to Atlabs (they allow `app.atlabs.ai` if asked). Only when the session has no Claude in Chrome: one small install (`npm install --prefix ~/.youtube-engine playwright-core`) and one sign-in that they do themselves in the capture window (`ui_capture.mjs login`; check with `ui_capture.mjs status`).

Then, in their Chrome (Route A): open the link in a new tab, run `scripts/ui_page.js` in the page, hide the private bits, and for each screen the script talks about (the editor, Characters, a scene's Edit Motion panel) measure the targets, capture the page as zoomed tiles saved to disk, and add it with `ui_chrome.py add`. Close the tab when done. With the capture browser (Route B): `probe`, write `ui/plan.json`, run `shoot`.

Look at every picture (the right screen, nothing personal showing, no mouse arrow) and show the person the set. Build the product beats with `screen()` from `build/screen.mjs`, each camera move, click and highlight on its spoken word, then build, check and look at snapshots.

Never sign in or out for the person, and never click anything that generates, exports, deletes or changes the project (switches included) unless they agreed to that exact click.
