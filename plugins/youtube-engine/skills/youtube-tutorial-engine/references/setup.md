# Setup: what a computer and an account need

Run `bash <skill>/scripts/check_setup.sh` first. It prints what is ready and the exact command for what is missing, and installs nothing (its HyperFrames line runs `npx`, which downloads that package into the npm cache the first time). Installing software, downloading the speech model and signing in are the person's steps: show the command, say what it does and how big it is, and wait for them.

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
| **Disk space** | Renders | About 8 GB free for a 5 minute render with one worker; 15 GB with two. Less is fine for scripting, voice and the animatic |
| **HeyGen sign-in** (optional) | A private share link to the editable project; Pro only for reverse-any-video and style-sampling | `npx --yes hyperframes@0.9.93 auth login`, then `auth status` |
| **The team studio** | Shared hosts, the episode board, lessons, the team's sound kit | `python3 <skill>/scripts/studio.py use "<the team's shared folder>"`, or `init` to start one. See the team guide. Not required to make a video |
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
| ffmpeg has no `drawtext` | Do lettering in the composition, not in ffmpeg |
| Python refuses to import or complains about its environment | Run scripts as `python3 -I scripts/<name>.py` |
| `pkill -f "hyperframes.*render"` killed your own command | Never put that pattern in the same shell line as other work: it matches its own shell |

## Using a different HyperFrames version

Projects pin 0.9.93 because that is what the template was built and checked against. To move, change the version in the project's `package.json` scripts and in the commands you run, rebuild, and run `check` and a few snapshots before trusting a render.
