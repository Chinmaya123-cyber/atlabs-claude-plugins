# YouTube engine

Make a complete YouTube tutorial from one idea, with Claude as the producer: an AI host on camera with exact lip sync, voice-over, the real Atlabs project screens with zooms and a cursor, film b-roll as motion graphics, an opening hook, music and sound, then the thumbnail, titles, description and chapters. When the long video is done, it can be cut into vertical shorts for Reels, YouTube Shorts and TikTok. A shared team studio keeps everyone's hosts, episodes, credits and lessons in one place.

You approve at four points. Nothing is generated before you approve the script, and nothing is paid for before you approve the credit estimate. Host lip sync uses MiniMax H3 Max at 1080p by default; the estimate names that model and resolution, and Claude asks for your yes to them before the first take.

```
your idea → options (angle, format, hook, host look) → screenplay → credit estimate
          → voice → host takes → motion graphics + hook → sound → checked first cut
          → thumbnails, titles, description, chapters → team board
          → if you want them: vertical shorts, one lesson each
```

## Commands

| Type | To |
|---|---|
| `/youtube-engine:new` | Make a whole tutorial. Add your idea, a story link, a length: `/youtube-engine:new how Barnacle Bay was made, story <link>, 5 minutes` |
| `/youtube-engine:setup` | Check this computer and connect the team studio |
| `/youtube-engine:script` | Get only the screenplay (brief, options, script, silent animatic). Spends nothing |
| `/youtube-engine:hook` | Three ideas for the first 10 to 15 seconds, shot by shot |
| `/youtube-engine:host` | A lip-synced host take, the MiniMax H3 prompt for one, or a new look or host |
| `/youtube-engine:screens` | Capture the real screens of an Atlabs project from its link and animate them: zoom, cursor, click, highlight |
| `/youtube-engine:shorts` | Turn a finished tutorial into 9:16 clips for Reels, Shorts and TikTok, each with its own hook and captions |
| `/youtube-engine:package` | Thumbnails, titles, description, chapters and captions for a finished video |
| `/youtube-engine:board` | What the team has made, who is making what, which hosts exist, lessons learned |

Or just say it: "make a Riley tutorial about consistent characters", "write a script for a YouTube video on the Cut Room", "thumbnail and titles for this video", "has anyone on the team covered captions?".

For a new tutorial Claude asks for anything missing in one message:

| It asks | Default if you say "defaults" |
|---|---|
| What the video is about, and what viewers should be able to do after | (needed) |
| The Atlabs project link, recordings or notes to work from | (needed for "how this was made"; the link is also where the real screens come from) |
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
4. **Switch on auto-update** (once), so new versions arrive by themselves: type `/plugin`, open **Marketplaces**, pick `atlabs-internal`, enable auto-update.
5. **Run `/youtube-engine:setup`.** Claude checks the tools (Node 20+, ffmpeg, whisper.cpp with its speech model, Python, and on macOS the Xcode command line tools), gives you the exact install command for anything missing, and connects the team studio.

6. **Only for tutorials that show the product's real screens:** have Chrome open with the Claude extension connected, signed in to Atlabs. Claude opens your project in a new tab there and captures the real story editor; nothing to install. Without Claude in Chrome there is a fallback: one small install, then one sign-in in a capture window that opens on your computer (you sign in yourself; Claude never sees the password).

   ```bash
   npm install --prefix ~/.youtube-engine playwright-core
   ```

Optional: sign in to HeyGen (`npx --yes hyperframes@0.9.93 auth login`) for private share links to the editable project.

## What Claude will ask you for

Claude lists these in its first message, so nothing stops half-way. They are the same on every team member's Claude account.

| You will be asked to | Why |
|---|---|
| Sign in to Atlabs in Claude (`/mcp` → atlabs) | Reading the project; voice, host takes and music with your credits. Every paid call is quoted first |
| Have the project in that account | A project link alone is not access: its owner shares or clones it to you |
| Approve Claude's permission prompts | It runs `node`, `python3`, `ffmpeg` and `npx hyperframes` and writes files in your projects folder. You can allow these for the project in your own Claude settings; Claude does not change your settings |
| Install the tools the check lists | Node, ffmpeg, whisper and its speech model, Xcode command line tools |
| Keep Chrome open with the Claude extension, signed in to Atlabs | Only for real product screens: Claude opens your project in a new tab and captures it. Allow `app.atlabs.ai` if asked |
| Sign in once in the capture window | Only if you do not use Claude in Chrome. The sign-in stays in `~/.youtube-engine` on your computer |
| Have access to the team's shared folder | Only for the team studio |
| Upload the videos yourself | Claude never posts to YouTube, Instagram or TikTok |

In an organisation account, an admin may need to allow this plugin marketplace and the Atlabs connector first.

## Real screens and shorts

- **Real screens.** Give Claude the project link (the link icon beside the project's title). It opens the link in your own Chrome, where you are already signed in, and captures the real story editor (the scene cards, Characters, a scene's Edit Motion panel, the player) as sharp pictures, hides the credit balance, account button and support bubble, and shows you every picture first. In the video they move like a tutorial camera: zoom to the control, the cursor glides and clicks, the next screen swaps in, an outline or a note points at what matters. It will not click anything that generates, exports, deletes or changes your project unless you agree to that exact click.
- **Shorts.** After the long video is approved, `/youtube-engine:shorts` lists the moments that teach one thing on their own, proposes a different hook for each, and cuts them as 1080×1920 clips with four caption styles and four hook styles, a camera that follows what is being talked about, and every word inside the area Reels, Shorts and TikTok all leave clear. It costs no credits. You get the clips, a safe-zone sheet for each, and titles, captions and tags.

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

A 5 to 6 minute tutorial with about 40 seconds of host on camera is roughly 125 Atlabs credits (budgeted at about 160 with a retake allowance): voice about 17, host takes about 100 (2.5 credits per second), music 4, small extras. A 3 minute video with two short host lines is about 45 to 60. Capturing real screens and cutting shorts are free. Rendering and all checks are free and local. Claude gives you the exact table before spending. Prices are the last measured ones (December 2026).

## What you get

- The video (1920×1080, 30 fps, −14 LUFS) and an editable HyperFrames project
- `SCRIPT.md` (the approved screenplay) and `EPISODE.md` (choices, credits, prompts, your notes, results after publishing)
- `publish/`: chapters, captions (.srt), transcript; thumbnails, titles and the description once you ask for packaging
- If you asked for shorts: `shorts/out/` with the vertical clips (1080×1920, −14 LUFS), a safe-zone sheet for each and `kit.md` (titles, captions, tags)
- A card on the team board

## Rules built in

- The host is an AI avatar: the description says so and YouTube's altered or synthetic content label goes on.
- A reference video lends its structure only; its creator is never named.
- Only real UI, real prompts and confirmed numbers appear on screen.
- One video per request; Shorts and teasers on request.
- Screen capture only looks: no click that spends credits or changes a project without your yes, and nothing personal (email, name, balance, other projects) in a captured picture.
- An episode someone else owns is theirs: Claude reads it, and changes it only when you say the owner agreed.

## What is inside

- `skills/youtube-tutorial-engine/SKILL.md`: the stages and approval gates.
- `references/`: fifteen guides: setup, intake, scriptwriting, hook and trailer, host, MiniMax H3 lip sync, voice, real screens, build, sound, checks, packaging, shorts, costs, team studio.
- `scripts/`: project scaffold, length estimate, voice cutting and levelling, host take processing, lip-sync check, trailer builder, reference analysis, final loudness, QA, publish kit, the team studio, the screen capture, the shorts clipper.
- `assets/`: the HyperFrames project template, Riley's host photo, fonts and a few sounds made for it.
- `evals/`: the test cases the skill is checked against.

Bundled third-party files: the fonts (Caveat, Caveat Brush, EB Garamond, Hanken Grotesk) are under the SIL Open Font License; GSAP is under its standard no-charge licence. Interface sounds are not bundled: new projects take them from your team kit or from the HyperFrames sound library on your computer.

## Updating and improving

With auto-update switched on (setup step 4), nothing needs doing: a few minutes into a session Claude Code fetches the new version in the background and says "Run /reload-plugins to apply"; a new session applies it too. Claude Code turns auto-update off by default for team marketplaces, which is why the switch is a setup step. An admin can set it for a whole organisation in managed settings:

```json
{ "extraKnownMarketplaces": { "atlabs-internal": { "source": { "source": "github", "repo": "Chinmaya123-cyber/atlabs-claude-plugins" }, "autoUpdate": true } },
  "enabledPlugins": { "youtube-engine@atlabs-internal": true } }
```

To update by hand:

```bash
claude plugin marketplace update atlabs-internal
```

```bash
claude plugin update youtube-engine@atlabs-internal
```

Maintainers: a change reaches people only when `version` in `.claude-plugin/plugin.json` goes up.

When a video teaches a lesson worth keeping, Claude saves it on the team board. A lesson that should reach everyone goes into the matching guide in `references/` with a version bump in `.claude-plugin/plugin.json`, so every user's next video starts with it.

## Privacy

The scripts run on your computer and send nothing anywhere. Voice, host takes, music and images are made through the Atlabs connector under your own Atlabs account, so the lines, photos and audio you generate go to Atlabs for that purpose. Screen capture runs a browser on your computer with its own profile in `~/.youtube-engine`; your Atlabs sign-in there is typed by you and never leaves that folder. Rendering uses the HyperFrames CLI locally; a share link is made only when you ask for one. The team studio is a folder you choose: it holds episode cards, scripts and host photos, and is shared only as far as you share that folder.
