#!/usr/bin/env python3
# Start a tutorial project from the template.   usage: new_project.py <target folder> ["Episode title"]
# The new project builds at once as a silent animatic (placeholder art, estimated timings): node build/build.mjs
import glob, json, os, shutil, subprocess, sys
sys.dont_write_bytecode = True
pulled = ""
H = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(H)
if len(sys.argv) < 2: sys.exit("usage: new_project.py <target folder> [\"Episode title\"]")
dst = os.path.abspath(os.path.expanduser(sys.argv[1])); title = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(dst)
if os.path.exists(f"{dst}/episode.json"): sys.exit(f"{dst} is already a tutorial project (it has episode.json)")
for root, _, files in os.walk(f"{SK}/assets/template"):           # copy the template; files already in the folder (a script, notes) are kept
    rel = os.path.relpath(root, f"{SK}/assets/template"); os.makedirs(os.path.join(dst, rel), exist_ok=True)
    for f in files:
        t = os.path.join(dst, rel, f)
        if not os.path.exists(t): shutil.copy(os.path.join(root, f), t)
for d in ("host", "renders", "publish", "reference", "vo/raw"): os.makedirs(f"{dst}/{d}", exist_ok=True)
shutil.copy(f"{SK}/assets/host/riley_cardigan.jpg", f"{dst}/host/riley_cardigan.jpg")
name = os.path.basename(dst)
ep = json.load(open(f"{dst}/episode.json")); ep["title"] = title; json.dump(ep, open(f"{dst}/episode.json", "w"), indent=2)
pk = json.load(open(f"{dst}/package.json")); pk["name"] = name; json.dump(pk, open(f"{dst}/package.json", "w"), indent=2)
json.dump({"id": name, "name": name}, open(f"{dst}/meta.json", "w"))
open(f"{dst}/.gitignore", "w").write("renders/\nnode_modules/\n.hyperframes/cache/\nvo/take.wav\n")
# sounds: the team's shared kit first, then the interface sounds from the HyperFrames library this computer already has
if subprocess.run([sys.executable, "-I", f"{H}/studio.py", "where"], capture_output=True, text=True).stdout.startswith("studio: /"):
    subprocess.run([sys.executable, "-I", f"{H}/studio.py", "kit", "--project", dst])
    hj = f"{dst}/host/host.json"
    if not os.path.exists(hj): pulled = subprocess.run([sys.executable, "-I", f"{H}/studio.py", "pull-host", "riley", "--project", dst], capture_output=True, text=True).stdout.strip()
UI = {"pop-option": "pop", "click-dull": "click-soft", "select-bubbly": "click", "whoosh-soft": "whoosh-short", "whoosh-air": "whoosh"}
lib = next((d for pat in ("~/.claude/plugins/cache/hyperframes/*/*/skills/media-use/audio/assets/sfx", "~/.claude/skills/media-use/audio/assets/sfx", "~/.agents/skills/media-use/audio/assets/sfx")
            for d in sorted(glob.glob(os.path.expanduser(pat)), reverse=True) if os.path.exists(f"{d}/pop.mp3")), None)
filled, lens = [], {}
for ours, theirs in UI.items():
    t = f"{dst}/assets/sfx/{ours}.mp3"
    if os.path.exists(t) or not lib or not os.path.exists(f"{lib}/{theirs}.mp3"): continue
    shutil.copy(f"{lib}/{theirs}.mp3", t); filled.append(ours)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", t], capture_output=True, text=True).stdout.strip()
    if d: lens[ours] = round(float(d), 2)
if lens:
    ep = json.load(open(f"{dst}/episode.json")); ep.setdefault("sfx", {}).setdefault("len", {}).update(lens); json.dump(ep, open(f"{dst}/episode.json", "w"), indent=2)
quiet = [k for k in UI if not os.path.exists(f"{dst}/assets/sfx/{k}.mp3")]
em = f"{dst}/EPISODE.md"
if os.path.exists(em):
    log = open(em).read().replace("<title>", title, 1)      # read first: opening for writing empties the file
    open(em, "w").write(log)
print("the sample script that comes with the template (replace it with yours):", flush=True)
subprocess.run([sys.executable, "-I", f"{H}/beats_to_timing.py", "--project", dst])
print(f"""created {dst}
  SCRIPT.md            the screenplay (approved before anything is generated)
  EPISODE.md           the episode log: choices, credits, prompts, notes
  vo/beats.txt         one line per beat: id|spoken text  (ids starting with R are on-camera beats, listed in episode.json "cam")
  episode.json         order of beats, host beats, steps, captions, music, trailer. It holds SAMPLE values: when your beats go in,
                       rewrite "seq", "cam", "steps", "captions" and "punch" (a punch-in on a word of the sample script) and the "trailer" title
  build/scenes.mjs     one function per beat (empty to start; build/scenes.examples.mjs has patterns to copy)
  build/film.json      sample data for the page, step bar and timeline helpers: replace with this episode's
  reference/           the source prompt (page.txt), reference analysis, screenshots
next: cd "{dst}" && node build/build.mjs && npx --yes hyperframes@0.9.93 check""")
if pulled: print(f"  host from the team studio: {pulled.splitlines()[-1]}")
if filled: print(f"  interface sounds taken from the HyperFrames library on this computer: {', '.join(filled)}")
if quiet: print(f"  ! no file yet for these interface sounds (their moments stay silent): {', '.join(quiet)}. Install the HyperFrames plugin, or put your own in assets/sfx/ or the studio's kit/sfx/ (see references/sound.md)")
