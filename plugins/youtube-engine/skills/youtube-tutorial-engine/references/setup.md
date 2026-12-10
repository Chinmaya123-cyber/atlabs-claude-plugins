# Setup: what a computer and an account need

Run `bash <skill>/scripts/check_setup.sh` first. It prints what is ready and the exact command for what is missing, and installs nothing (its HyperFrames line runs `npx`, which downloads that package into the npm cache the first time). Installing software, downloading the speech model and signing in are the person's steps: show the command, say what it does and how big it is, and wait for them.

## Tell the person first: access and permissions

Say this list in the first message of a first run on any computer or account, before any work, so nothing stops half-way. Leave out the rows the request does not need.

| They will be asked for | When | What it is |
|---|---|---|
| **Atlabs sign-in in Claude** (`/mcp` → atlabs → Authenticate) | Always | Lets Claude read the project and make voice, host takes and music with their credits. Every paid call is quoted first |
| **Access to the project** | A tutorial about an Atlabs project | The project must open in the signed-in account: its owner shares or clones it. A link alone is not access |
| **Claude Code permission prompts** | Always | Claude runs `node`, `python3`, `ffmpeg`, `npx hyperframes` and writes files in the projects folder; each Atlabs generation is also a prompt. They approve these themselves, or allow them for the project in their own Claude settings. Never change their permission settings or approve a prompt for them |
| **Installing tools** | First run | Node, ffmpeg, whisper and its 1.5 GB speech model, Xcode command line tools: the check prints each command; they run them |
| **Chrome with the Claude extension, signed in to Atlabs** | Tutorials that show real product screens | Claude opens the project in a new tab of their own Chrome, where they are already signed in, and captures the screens. If Chrome or Claude asks to allow `app.atlabs.ai`, that is their click. Nothing is installed ([ui-capture.md](ui-capture.md)) |
| **A one-time Atlabs sign-in in the capture browser** | Real screens when the session has no Claude in Chrome | One small install, then a Chrome window opens; they sign in and close it. Kept on their computer only |
| **The team's shared folder** | Using the team studio | Read and write access to the folder (shared drive or git repo) |
| **HeyGen sign-in** | Only for a share link | `npx --yes hyperframes@0.9.93 auth login` |
| **Switching on plugin auto-update** | First run | One switch in `/plugin` → Marketplaces → `atlabs-internal`, so later versions arrive by themselves. It is their setting: tell them where it is, do not change it for them |
| **Their own upload** | Publishing | Claude never posts to YouTube, Instagram or TikTok: they upload the files and switch on the AI-content label |

In an organisation account an admin may have to allow the plugin marketplace and the Atlabs connector first; if `/plugin` or `/mcp` refuses, that is the person to ask.

## What is needed

| Need | For | Get it |
|---|---|---|
| **Atlabs connector, signed in, with credits** | Voice, host takes, music, effects, images, reading the story | Bundled with the plugin: run `/mcp`, pick Atlabs, Authenticate. Without the plugin: Claude app → Settings → Connectors → Add custom connector → name `Atlabs`, URL `https://mcp.atlabs.ai/mcp`. Then `get_account` must return a balance |
| **The Atlabs story in that account** | Reading scenes, shots, cast, the export | The owner shares or clones the story into the account. A story in someone else's account cannot be opened by the connector |
| **Node 20 or newer** | The build and the HyperFrames CLI | `brew install node` |
| **HyperFrames CLI** | Check, snapshot, preview, render, publish | Nothing to install: each project pins `npx --yes hyperframes@0.9.93`. First run downloads its browser (about 200 MB). `npx --yes hyperframes@0.9.93 doctor` checks it |
| **HyperFrames skills** | The render contract and CLI reference Claude reads before editing compositions | One of: the HyperFrames plugin (`/plugin marketplace add heygen-com/hyperframes`, then `/plugin install hyperframes@hyperframes`), or standalone skills (`npx hyperframes skills update`). Not both: two copies load twice. A new session is needed after installing |
| **ffmpeg with libvpx-vp9** | Every audio and video step, the host cutout | `brew install ffmpeg` |
| **whisper.cpp + the medium English model** | Word timings, transcript checks | `brew install whisper-cpp`; the model is a 1.5 GB download (the check script prints the command). Set `WHISPER_MODEL` if it lives elsewhere |
| **Python 3 and a small venv** | The scripts; numpy and OpenCV for the lip-sync check | `bash <skill>/scripts/check_setup.sh --venv` creates `~/.yt-engine-venv`. The check prints which Python has numpy and OpenCV: run `facecheck.py` and `qc_take.py` with that one |
| **Swift (macOS)** | The person matte that lets graphics sit behind the host | `xcode-select --install`. On other systems skip the cutout: graphics then sit beside the host only |
| **Claude in Chrome** (for real screens) | Real product screens with zooms, captured from the person's own signed-in Chrome ([ui-capture.md](ui-capture.md)) | The Claude extension for Chrome, connected to this Claude session, with the person signed in to Atlabs in Chrome. Nothing else to install: the two helper scripts are in the skill and need only ffmpeg |
| **Capture library + Google Chrome** (optional fallback) | Real product screens when Claude in Chrome is not available | `npm install --prefix ~/.youtube-engine playwright-core` (about 10 MB). It drives the installed Chrome with its own profile in `~/.youtube-engine/browser-profile`; the person signs in there once with `node <skill>/scripts/ui_capture.mjs login` |
| **Disk space** | Renders | About 8 GB free for a 5 minute render with one worker; 15 GB with two. Less is fine for scripting, voice and the animatic |
| **HeyGen sign-in** (optional) | A private share link to the editable project; Pro only for reverse-any-video and style-sampling | `npx --yes hyperframes@0.9.93 auth login`, then `auth status` |
| **The team studio** | Shared hosts, the episode board, lessons, the team's sound kit | `python3 <skill>/scripts/studio.py use "<the team's shared folder>"`, or `init` to start one. See the team guide. Not required to make a video |
| **Plugin auto-update** (once) | New versions of this plugin arriving without anyone sending a message | Off by default for a team marketplace. The person switches it on once: `/plugin` → Marketplaces → `atlabs-internal` → enable auto-update. After that Claude Code fetches new versions in the background a few minutes into a session and says "Run /reload-plugins to apply"; a new session also applies them. An admin can set it for everyone in managed settings (`extraKnownMarketplaces` with `"autoUpdate": true`) |
| **YouTube access** (optional) | Uploading; the person does this themselves | Their channel login |

No API keys go in files. Everything paid runs through the signed-in Atlabs connector.

## Check the accounts yourself

- Atlabs: call `get_account`. If the connector stays "pending" or tools are missing, the person restarts the Claude session and authenticates again.
- If a call says a media id was not found: ids belong to one account and can disappear when a library changes. Upload the local file again with `start_upload` and use the new id.

## Known snags

| Symptom | Cause and fix |
|---|---|
| `Could not reach api2.heygen.com: it did not answer in time`, while the site opens in a browser | Node gives up on the connection too early on some networks. Run CLI commands with `NODE_OPTIONS="--network-family-autoselection-attempt-timeout=5000 --dns-result-order=ipv4first"` |
| `hyperframes publish` refuses to update an existing link | Add `--update <project id>` (the id is in `.hyperframes/project.json`) |
| Render fails or the disk fills | Use `--workers 1` (frames stream into the encoder). Check free space first. The extract cache under `$TMPDIR/hyperframes-extract-cache-*` is safe to delete after a render |
| A partial render (`--start/--end`) fails | Render the whole video and cut previews from it with ffmpeg |
| The project link shows a sign-in page in the person's Chrome | They sign in to Atlabs in Chrome themselves, then say so. Never type into the form |
| Claude in Chrome tools do not answer, or say the extension is not connected | Chrome is closed or the extension is off: tell the person, and use the capture browser meanwhile if it is set up |
| The capture browser says "Not signed in" (exit 3) | The person runs `node <skill>/scripts/ui_capture.mjs login`, signs in and closes the window. Being signed in in their normal Chrome does not count: it is a separate profile |
| The capture says the browser is already open (exit 4) | A sign-in window is still open: close it |
| ffmpeg has no `drawtext` | Do lettering in the composition, not in ffmpeg |
| Python refuses to import or complains about its environment | Run scripts as `python3 -I scripts/<name>.py` |
| `pkill -f "hyperframes.*render"` killed your own command | Never put that pattern in the same shell line as other work: it matches its own shell |

## Using a different HyperFrames version

Projects pin 0.9.93 because that is what the template was built and checked against. To move, change the version in the project's `package.json` scripts and in the commands you run, rebuild, and run `check` and a few snapshots before trusting a render.
