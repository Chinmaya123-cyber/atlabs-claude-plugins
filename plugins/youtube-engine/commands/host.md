---
description: Host work: a lip-synced take with MiniMax H3, the prompt for one, or a new look or host
argument-hint: "<the line to say, or: new look …, or: new host …> [project folder]"
---

Use the `youtube-tutorial-engine` skill, Stage 6. Read `references/h3-lipsync.md` and `references/host.md` first, and take the host from the team studio (`studio.py hosts`, `studio.py pull-host`).

$ARGUMENTS

For a take: fill the full H3 prompt for the line, set the duration from the voice clip (or a labelled estimate if there is no clip yet), then state the model and resolution (MiniMax H3 Max at 1080p unless the person asked for something else), the seconds and the credits, and generate only on a yes to that message. For a new look or host: ask which episode it is for, recommend, quote, make one image, get the owner's yes, save it to the team studio as a draft (`studio.py add-look`), run a pilot take, and approve it (`studio.py approve-look`) only when the pilot passed.
