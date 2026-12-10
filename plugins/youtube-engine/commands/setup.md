---
description: Check this computer for the YouTube engine and connect the team studio
argument-hint: "[the team's shared studio folder]"
---

Use the `youtube-tutorial-engine` skill, Stage 0.

First give the person the access and permissions list from the top of `references/setup.md` (what they will be asked to sign in to, install or approve, and why), so nothing surprises them later. Then run the setup check (it also reports the screen-capture library and sign-in), read the Atlabs credit balance with `get_account`, and run `studio.py where`. If the check says plugin auto-update is off, include the one-time switch (`/plugin` → Marketplaces → `atlabs-internal` → enable auto-update) so later versions arrive by themselves. Then give the person one short list: what is ready, and for each missing thing the exact command and what it does. Installing software and signing in are their steps.

Studio folder, if they gave one: $ARGUMENTS

If this computer has no team studio yet, join the folder they gave (`studio.py use`), or ask where the team's shared folder is, or offer to start one (`studio.py init`).
