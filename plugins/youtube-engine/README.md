# YouTube engine

Make a complete YouTube tutorial from one idea, with Claude as the producer: an AI host on camera with exact lip sync, voice-over, real product UI and film b-roll as motion graphics, an opening hook, music and sound, then the thumbnail, titles, description and chapters. A shared team studio keeps everyone's hosts, episodes, credits and lessons in one place.

You approve at four points. Nothing is generated before you approve the script, and nothing is paid for before you approve the credit estimate. Host lip sync uses MiniMax H3 Max at 1080p by default; the estimate names that model and resolution, and Claude asks for your yes to them before the first take.

```
your idea → options (angle, format, hook, host look) → screenplay → credit estimate
          → voice → host takes → motion graphics + hook → sound → checked first cut
          → thumbnails, titles, description, chapters → team board
```

## Commands

| Type | To |
|---|---|
| `/youtube-engine:new` | Make a whole tutorial. Add your idea, a story link, a length: `/youtube-engine:new how Barnacle Bay was made, story <link>, 5 minutes` |
| `/youtube-engine:setup` | Check this computer and connect the team studio |
| `/youtube-engine:script` | Get only the screenplay (brief, options, script, silent animatic). Spends nothing |
| `/youtube-engine:hook` | Three ideas for the first 10 to 15 seconds, shot by shot |
| `/youtube-engine:host` | A lip-synced host take, the MiniMax H3 prompt for one, or a new look or host |
| `/youtube-engine:package` | Thumbnails, titles, description, chapters and captions for a finished video |
| `/youtube-engine:board` | What the team has made, who is making what, which hosts exist, lessons learned |

Or just say it: "make a Riley tutorial about consistent characters", "write a script for a YouTube video on the Cut Room", "thumbnail and titles for this video", "has anyone on the team covered captions?".

For a new tutorial Claude asks for anything missing in one message:

| It asks | Default if you say "defaults" |
|---|---|
| What the video is about, and what viewers should be able to do after | (needed) |
| An Atlabs story link, recordings or notes to work from | (needed for "how this was made") |
| Who is watching | New to AI video, US English |
| A reference video for script style and pacing | None |
| Length | 5 to 6 minutes |
| Host, and any change of setting or outfit | Riley as she is, on camera at the start and end |
| An idea for the first 10 seconds | Claude proposes three |
| Credit cap, deadline, where things are kept | Claude quotes first |

## Setup (once per computer, about 15 minutes)

1. **Install the plugin**, then start a new Claude Code session:

   ```bash
   claude plugin marketplace add Chinmaya123-cyber/atlabs-claude-plugins
   ```

   ```bash
   claude plugin install youtube-engine@atlabs-internal
   ```

2. **Connect Atlabs:** run `/mcp`, pick `atlabs`, Authenticate with the account whose credits you will use ([atlabs.ai](https://atlabs.ai) for an account). A story you want to teach must be in that account (shared or cloned into it).
3. **Add the HyperFrames skills:** `/plugin marketplace add heygen-com/hyperframes`, then `/plugin install hyperframes@hyperframes`, then a new session.
4. **Run `/youtube-engine:setup`.** Claude checks the tools (Node 20+, ffmpeg, whisper.cpp with its speech model, Python, and on macOS the Xcode command line tools), gives you the exact install command for anything missing, and connects the team studio.

Optional: sign in to HeyGen (`npx --yes hyperframes@0.9.93 auth login`) for private share links to the editable project.

## The team studio

One shared folder that the whole team's Claude sessions read and write, so nobody re-makes a host or starts a video someone else is already making.

```
<studio>/
  BOARD.md          every episode: owner, status, length, credits spent against the cap, links; hosts; lessons
  hosts/            each host's voice code and persona, and every approved look (photo + the prompt wording for it)
  episodes/         one folder per episode: its card, approved script, episode log, publishing kit
  kit/              sounds the team reuses, copied into every new project
```

- **Start one** (first person): tell Claude "start a team studio in `<a folder everyone can reach>`". A folder in your shared drive (Google Drive for desktop, Dropbox, OneDrive) or a private git repo both work, because every record is its own small file.
- **Join it** (everyone else): `/youtube-engine:setup <that folder>`.
- **Then it runs by itself.** Claude checks the board for a similar episode before you start, puts your episode on it under your name, moves its status at each approval, logs every credit spent and warns at the cap, takes the host from the library, and at the end copies the script, log and publishing kit across and saves what was learned for the next person.
- **It protects shared work.** A second episode on the same film needs a stated new angle, which shows on the board for the first owner. Another person's card cannot be changed without their agreement. A new host look stays a draft until the owner approved the photo and a test take passed, and an existing look is never overwritten by accident.
- Open `BOARD.md` any time, or ask `/youtube-engine:board`.

The heavy working files (voice, takes, renders) stay on the maker's computer. Working alone needs no studio; everything still works.

## What it costs

A 5 to 6 minute tutorial with about 40 seconds of host on camera is roughly 125 Atlabs credits (budgeted at about 160 with a retake allowance): voice about 17, host takes about 100 (2.5 credits per second), music 4, small extras. A 3 minute video with two short host lines is about 45 to 60. Rendering and all checks are free and local. Claude gives you the exact table before spending. Prices are the last measured ones (December 2026).

## What you get

- The video (1920×1080, 30 fps, −14 LUFS) and an editable HyperFrames project
- `SCRIPT.md` (the approved screenplay) and `EPISODE.md` (choices, credits, prompts, your notes, results after publishing)
- `publish/`: chapters, captions (.srt), transcript; thumbnails, titles and the description once you ask for packaging
- A card on the team board

## Rules built in

- The host is an AI avatar: the description says so and YouTube's altered or synthetic content label goes on.
- A reference video lends its structure only; its creator is never named.
- Only real UI, real prompts and confirmed numbers appear on screen.
- One video per request; Shorts and teasers on request.
- An episode someone else owns is theirs: Claude reads it, and changes it only when you say the owner agreed.

## What is inside

- `skills/youtube-tutorial-engine/SKILL.md`: the stages and approval gates.
- `references/`: thirteen guides: setup, intake, scriptwriting, hook and trailer, host, MiniMax H3 lip sync, voice, build, sound, checks, packaging, costs, team studio.
- `scripts/`: project scaffold, length estimate, voice cutting and levelling, host take processing, lip-sync check, trailer builder, reference analysis, final loudness, QA, publish kit, the team studio.
- `assets/`: the HyperFrames project template, Riley's host photo, fonts and a few sounds made for it.
- `evals/`: the test cases the skill is checked against.

Bundled third-party files: the fonts (Caveat, Caveat Brush, EB Garamond, Hanken Grotesk) are under the SIL Open Font License; GSAP is under its standard no-charge licence. Interface sounds are not bundled: new projects take them from your team kit or from the HyperFrames sound library on your computer.

## Updating and improving

```bash
claude plugin marketplace update atlabs-internal
```

When a video teaches a lesson worth keeping, Claude saves it on the team board. A lesson that should reach everyone goes into the matching guide in `references/` with a version bump in `.claude-plugin/plugin.json`, so every user's next video starts with it.

## Privacy

The scripts run on your computer and send nothing anywhere. Voice, host takes, music and images are made through the Atlabs connector under your own Atlabs account, so the lines, photos and audio you generate go to Atlabs for that purpose. Rendering uses the HyperFrames CLI locally; a share link is made only when you ask for one. The team studio is a folder you choose: it holds episode cards, scripts and host photos, and is shared only as far as you share that folder.
