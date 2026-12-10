#!/bin/bash
# Is this computer ready to make a tutorial? Prints what is there and the exact fix for what is not. Installs nothing by itself.
# usage: check_setup.sh [--venv]     --venv creates ~/.yt-engine-venv with numpy + opencv (needed only for the lip-sync and take checks)
ok=0; bad=0
say() { if [ "$1" = ok ]; then ok=$((ok+1)); printf "  ok       %-22s %s\n" "$2" "$3"; else bad=$((bad+1)); printf "  MISSING  %-22s %s\n" "$2" "$3"; fi; }
have() { command -v "$1" >/dev/null 2>&1; }
echo "Tools"
if have node; then v=$(node -v); m=${v#v}; m=${m%%.*}; if [ "$m" -ge 20 ]; then say ok node "$v"; else say no node "$v is too old: install Node 20 or newer (https://nodejs.org or: brew install node)"; fi; else say no node "brew install node"; fi
if have ffmpeg && have ffprobe; then say ok ffmpeg "$(ffmpeg -version | head -1 | cut -d' ' -f3)"; else say no ffmpeg "brew install ffmpeg"; fi
if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libvpx-vp9; then say ok "ffmpeg vp9 alpha" "host cutouts"; else say no "ffmpeg vp9 alpha" "this ffmpeg has no libvpx-vp9: brew install ffmpeg"; fi
if have whisper-cli || have whisper-cpp || [ -x "$HOME/.local/share/whisper.cpp/main" ]; then say ok whisper.cpp "word timings"; else say no whisper.cpp "brew install whisper-cpp"; fi
M="${WHISPER_MODEL:-$HOME/.local/share/whisper.cpp/ggml-medium.en.bin}"
if [ -f "$M" ]; then say ok "whisper model" "$M"; else say no "whisper model" "mkdir -p \"$(dirname "$M")\" && curl -L -o \"$M\" https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium.en.bin   (1.5 GB; ask before downloading)"; fi
if have python3; then say ok python3 "$(python3 -V 2>&1)"; else say no python3 "brew install python"; fi
if have swift; then say ok swift "person matte (graphics behind the host)"; else say no swift "macOS: xcode-select --install. Other systems: skip the cutout, graphics sit beside the host"; fi
if [ "$1" = "--venv" ] && [ ! -x "$HOME/.yt-engine-venv/bin/python" ]; then python3 -m venv "$HOME/.yt-engine-venv" && "$HOME/.yt-engine-venv/bin/pip" -q install numpy opencv-python-headless; fi
PY="$HOME/.yt-engine-venv/bin/python"; [ -x "$PY" ] || PY="$HOME/.claude/video-env/bin/python"
if [ -x "$PY" ] && "$PY" -c "import cv2, numpy" 2>/dev/null; then say ok "python venv" "$PY   ← run facecheck.py and qc_take.py with this Python"; else say no "python venv" "bash check_setup.sh --venv   (numpy + opencv, for the lip-sync check)"; fi
echo "HyperFrames"
if have npx; then hv=$(npx --yes hyperframes@0.9.93 --version 2>/dev/null | tail -1); if [ -n "$hv" ]; then say ok "hyperframes CLI" "$hv (pinned in each project)"; else say no "hyperframes CLI" "npx --yes hyperframes@0.9.93 --version failed: check the network, then run: npx --yes hyperframes@0.9.93 doctor"; fi; else say no npx "comes with node"; fi
if ls "$HOME"/.claude/plugins/cache/hyperframes >/dev/null 2>&1 || [ -d "$HOME/.claude/skills/hyperframes" ]; then say ok "hyperframes skills" "load /hyperframes before editing compositions"; else say no "hyperframes skills" "the person runs: npx hyperframes skills update   (or installs the HyperFrames plugin), then starts a new session"; fi
echo "Real screens (only for tutorials that show the product: references/ui-capture.md)"
printf "  -        %-22s %s\n" "the person's Chrome" "first choice, nothing to install: Claude in Chrome connected and Atlabs signed in there. The rows below are the fallback"
if [ -d "$HOME/.youtube-engine/node_modules/playwright-core" ] || [ -d "$HOME/.youtube-engine/node_modules/playwright" ]; then say ok "capture library" "playwright"; else printf "  -        %-22s %s\n" "capture library" "the person runs: npm install --prefix ~/.youtube-engine playwright-core   (about 10 MB, no browser download)"; fi
if [ -d "/Applications/Google Chrome.app" ] || have google-chrome; then say ok "Google Chrome" "the capture drives it with its own profile"; else printf "  -        %-22s %s\n" "Google Chrome" "install Chrome, or: npx --yes playwright install chromium"; fi
if [ -d "$HOME/.youtube-engine/browser-profile/Default" ]; then say ok "capture sign-in" "a profile exists (the sign-in is checked when a page opens)"; else printf "  -        %-22s %s\n" "capture sign-in" "the person runs: node $(cd "$(dirname "$0")" && pwd)/ui_capture.mjs login   and signs in to Atlabs in the window"; fi
echo "Disk"
free=$(df -g "$HOME" | awk 'NR==2{print $4}'); if [ "${free:-0}" -ge 8 ]; then say ok "free space" "${free} GB"; else say no "free space" "${free} GB free: a 5-minute render needs about 8 GB with --workers 1, about 15 GB with 2 workers. Scripting, voice and the animatic work with less"; fi
echo "Updates"
au=$(python3 -I -c "import json,sys;m=json.load(open(sys.argv[1])).get('atlabs-internal');print('none' if m is None else ('on' if m.get('autoUpdate') else 'off'))" "$HOME/.claude/plugins/known_marketplaces.json" 2>/dev/null)
case "$au" in
  on)  say ok "plugin auto-update" "new versions arrive by themselves; /reload-plugins or a new session applies them";;
  off) printf "  -        %-22s %s\n" "plugin auto-update" "OFF. The person turns it on once: /plugin, Marketplaces, atlabs-internal, enable auto-update. Until then: claude plugin marketplace update atlabs-internal && claude plugin update youtube-engine@atlabs-internal";;
  *)   printf "  -        %-22s %s\n" "plugin auto-update" "the atlabs-internal marketplace is not added on this computer (the skill was installed another way), so updates are manual";;
esac
echo "Accounts (checked by Claude, not by this script)"
echo "  -        Atlabs connector       call get_account: it must answer and show the credit balance"
echo "  -        Project access         the Atlabs project being taught opens in that account (its owner shares or clones it)"
echo "  -        HeyGen sign-in         only for a share link or reverse-any-video: npx --yes hyperframes@0.9.93 auth status"
echo; echo "$ok ready, $bad missing"
[ "$bad" -eq 0 ]
