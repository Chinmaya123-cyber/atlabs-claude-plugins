# The team studio: shared hosts, shared episodes, one board

One person can make a tutorial with this skill. A team makes a channel, and a channel needs three things nobody should have to ask a colleague for: **which hosts exist and how they look**, **what has already been made or is being made**, and **what the last episodes taught us**. The studio is one shared folder that holds all three. `scripts/studio.py` reads and writes it; you run those commands for the person, they never have to.

## Contents

1. What is in the folder
2. Setting it up, and joining it
3. When to touch it during a production
4. Hosts and looks
5. The board and duplicate checks
6. Lessons
7. What stays local
8. Working alone

## 1. What is in the folder

```
<studio>/
  BOARD.md                    every episode, owner, status, length, credits, links; hosts; lessons   (written by the script)
  hosts/<host>/host.json      name, on-screen tag, voice code, voice speed, opener, sign-off
  hosts/<host>/persona.md     the full persona brief (optional)
  hosts/<host>/looks/<look>/  photo.jpg + look.json: status (draft or approved) and the seven H3 prompt slots for that photo
  episodes/<slug>/card.json   title, subject, source, owner, host and look, status, history, credits log, links, lessons
  episodes/<slug>/…           SCRIPT.md, EPISODE.md, episode.json, vo/beats.txt, publish/ (copied in by `sync`)
  kit/sfx, kit/music          sounds the team reuses; copied into every new project
```

Every record is its own file. Two people working on different episodes never write the same file, so a shared drive or a git repo both work without conflicts. `BOARD.md` is rebuilt from the cards on every change; never edit it by hand.

## 2. Setting it up, and joining it

The first person:

```bash
python3 <skill>/scripts/studio.py init "<a folder everyone on the team can reach>" --name "Atlabs"
```

Good places: a folder inside the team's shared drive as it appears on the computer (Google Drive for desktop, Dropbox, OneDrive), or a private git repo cloned on each computer (then pull before a session and commit after). Ask the person where; do not invent a location. `init` seeds Riley with her approved look.

Everyone else, once per computer:

```bash
python3 <skill>/scripts/studio.py use "<that folder>"
python3 <skill>/scripts/studio.py me "Their Name"
```

Ask the person their name the first time; without `me`, cards are signed with the computer's user name, which matches nobody on the board.

`studio.py where` shows which studio this computer uses. If it says the saved folder is not there, the shared drive is not mounted: say so and ask, do not start a second studio.

To try commands without touching the team's studio, copy it and point one command at the copy: `YT_STUDIO=<copy> python3 <skill>/scripts/studio.py …`. `YT_ENGINE_CONFIG=<file>` moves the per-computer settings file (default `~/.config/youtube-engine/config.json`).

## 3. When to touch it during a production

| Moment | Command | Why |
|---|---|---|
| Before intake questions | `studio.py board` | See what exists, who is on what, and the lessons list |
| The person names a subject | `studio.py find <subject words or story id>` | A similar episode changes the question to "new episode or revision?" (section 5) |
| Brief approved (Gate 1) | `studio.py claim <slug> "Title" --subject "…" --source <full story id> --host riley --cap <n>` then `status <slug> brief` | Everyone can see it is taken. `<slug>` is the project folder's name |
| Script drafted, not yet approved | `status <slug> brief --note "script drafted, waiting for approval"` | The note shows on the board until the next status change |
| Script approved (Gate 2) | `status <slug> script` | |
| Budget approved (Gate 3) | `set <slug> cap=<n>`, `status <slug> budget` | The cap is on the card |
| Every paid call | `spend <slug> <credits> "what"` | It warns when the cap is passed: stop and ask |
| Production starts | `status <slug> production`; `pull-host <host> [<look>] --project <folder>` | The approved photo and its prompt slots, not a re-made one |
| A new look or host | `add-look …`, later `approve-look …` / `add-host …` (section 4) | The next person reuses it |
| First cut sent (Gate 4) | `status <slug> first-cut`, `sync <slug> --project <folder>` | Script and log are readable by the team |
| Cut approved, packaging done | `status <slug> approved`, `sync` again, `set <slug> video=<link> title="the published title"` | The card says what went out |
| Published | `set <slug> youtube=<link>`, then `status <slug> published` | `published` waits for the live link; until then the card stays `approved` |
| Anything learned | `lesson <slug> "…" --guide <guide file name>` | Shows on the board for the next episode |
| Work paused | `status <slug> parked --note "why"` | The note tells the team the subject is free |
| Claimed by mistake, nothing spent | `drop <slug>` | Takes your own idea or brief card off the board |

Statuses: `idea`, `brief`, `script`, `budget`, `production`, `first-cut`, `approved`, `published`, `parked`. A status says that gate was **approved**: `idea` is a claimed subject with nothing approved yet, `brief` means the Gate 1 picks are agreed, `script` means the screenplay is approved, and so on. Work that is drafted but waiting keeps the earlier status and says so in `--note`.

`sync` may run early, as soon as there is a draft script worth showing a colleague; it only copies. It lists what it copied, warns when `EPISODE.md` or `SCRIPT.md` is missing, and refuses to copy a project into a different episode's folder than last time (`--force` when the project really was renamed).

Credits have one ledger: the card (`spend`). `EPISODE.md` carries the same lines for the reader; when they disagree, the card is right, and a lump sum entered after the fact should say so in its text.

Tell the person in one line when you claim or change a card ("I've put this on the team board as yours, status: script"). An episode someone else owns is theirs: read it freely. `status`, `set`, `spend`, `sync` and `drop` refuse on another owner's card; pass `--owner-agreed` only when the person tells you the owner agreed. `lesson` is open to everyone.

## 4. Hosts and looks

- `studio.py hosts` lists every host with their looks; `studio.py host riley` prints the voice code and each look's seven prompt slots (photo, person, outfit, set, light, fixed objects, start pose) ready to drop into the H3 template.
- `pull-host` copies the photo into the project's `host/` and writes `host/host.json` with the voice code and slots, and sets the host name and tag in `episode.json`. Use that photo and those slots for every take.
- **A look is `draft` until two things are true:** the owner has seen the photo and said yes, and one pilot take from it passed the checks in the H3 guide. They happen at different times, so there are two commands:

```bash
# once the real photo exists (run from the project folder, or give full paths)
python3 <skill>/scripts/studio.py add-look riley night-desk host/riley_night.jpg --slots host/night_slots.json --note "desk at night, monitor glow; for editing topics"
# after the owner's yes and a passed pilot take
python3 <skill>/scripts/studio.py approve-look riley night-desk --by "Owner's name" --pilot "cut-room-captions R1, facecheck 30 ms"
```

  `--slots` is a JSON file with the seven slots written from the new photo (keys `photo`, `person`, `outfit`, `set`, `light`, `fixed_objects`, `start_pose`). `add-look` checks the photo (16:9, at least 1920×1080, converted to JPEG), never overwrites an existing look unless told `--replace` (which sends it back to draft), and `approve-look` refuses while a slot is empty. Save a draft only when the real photo exists: a stand-in photo under the look's name would be pulled into projects by mistake. `pull-host` warns when the look is a draft, and a card that names a missing or draft look gets a warning too.
- **A look belongs to an episode.** The image edit, the pilot take and their credits are part of the first episode that uses the look: they are quoted in its budget, logged on its card, and the pilot is that episode's first on-camera beat (so the voice exists and the script is approved). Asked for a look with no episode in sight, do the free part (the edit prompt, the draft slots, the cost) and ask which episode it is for.
- A new host: `add-host <id> --name "Name" --voice-code <code> --tag "ATLABS AI HOST" --persona persona.md`, then `add-look`. The persona brief and the voice test are in the host guide.
- Never re-generate a host's photo because the file is not at hand. If the studio is unreachable, ask.

## 5. The board and duplicate checks

`studio.py board` prints the episodes in order of progress and rewrites `BOARD.md`. Use it to answer "what is the team working on", "has anyone covered X", "how much did the last one cost", "which episodes used the night look".

`find` and `claim` compare a subject against every card (shared words in title, subject and short name, or the same story id). `find` is a word match, not a search engine: when it says "no close match", still read the board's list. A match on the card you are finishing is expected.

A match on someone else's episode is a question for the person, not a refusal: a second episode on the same film with a different angle is fine when it is a decision. What to do, in order:

1. Read that episode's script (`find` prints where it is in the studio, or says to ask the owner when it was never synced). Without it you cannot say how a new episode would differ.
2. Ask the person: a new episode with a different angle, or a revision of that one? Offer the concrete difference you found.
3. While the question is open, free work may continue (research, the options page). Do not claim a card and do not mark anything approved.
4. On "new episode": `claim … --new-angle "how it differs"`. The sentence is stored on the card and shown on the board, so the other owner sees why there are two. On "revision": the work belongs to the existing card and its owner.

## 6. Lessons

A lesson is one sentence that would have saved time or credits: an owner note, a failure and its fix, a number that was wrong. Save it on the episode's card with the guide it belongs to (`--guide` takes a guide's file name without `.md`: `packaging`, `h3-lipsync`, `costs`, …). Before writing a script, read the board's lessons list and apply the ones that fit.

Keep a lesson under about 25 words and check it against the ones already there (an exact repeat is refused). Lessons you write go on a shared board under the person's name: list them in your hand-over message so they can strike any. A wrong one comes off with `lesson <slug> --remove <number>` (the numbers are listed when you pass a wrong one), and the corrected sentence is saved again.

Lessons on the board reach this team. A lesson that should reach everyone who uses the plugin goes into the matching guide in `references/` with a version bump of the plugin; say so to the person when a lesson looks general.

## 7. What stays local

The working project (voice files, host takes, renders, caches: several gigabytes) stays on the maker's computer, outside the studio folder. Rendering inside a synced folder is slow and fills the drive with temporary frames. `sync` copies only the small, readable files. The finished video goes where the team keeps videos; put its link on the card, or pass `--video <file>` to `sync` to store a copy in the episode folder when the team wants it there.

The card names the owner, so a colleague who needs the full project knows whom to ask.

## 8. Working alone

No studio is needed to make a video: every stage works without one, with Riley's bundled photo and the project's own `EPISODE.md`. Offer once to start a studio (`init` in a local folder is enough; it can be moved into a shared drive later and re-joined with `use`), because the board and lessons help even one person across episodes.
