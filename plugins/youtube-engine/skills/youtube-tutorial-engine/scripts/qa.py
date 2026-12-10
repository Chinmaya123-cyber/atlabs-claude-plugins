#!/usr/bin/env python3
# Checks on a finished render: size and length, loudness, every script line present (whisper transcript against the script), dead air, black frames.
# usage: qa.py [--project DIR] <render.mp4>
import difflib, json, os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, load, run, whisper_text, silences

P, a = project()
if not a: sys.exit("usage: qa.py [--project DIR] <render.mp4>")
V = a[0]
print(run("ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate", "-of", "default=nw=1", V).stdout.strip())
e = run("ffmpeg", "-hide_banner", "-nostats", "-i", V, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
print(f"loudness {I} LUFS (target −14 ± 1), true peak {pk} dBFS (keep under −1)" + ("" if -15.2 <= I <= -12.8 and pk <= -0.9 else "   ← off target: run master.py on this file"))
T = load(f"{P}/timing.json", {}); HT = load(f"{P}/host_timing.json", {}); beats = [b["id"] for b in load(f"{P}/build/beats.json")]
want_txt = " ".join((HT.get(b) or T.get(b) or {}).get("text", "") for b in beats)
nz = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split()
got, want = nz(whisper_text(V)), nz(want_txt)
sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
fixed = []                                   # "voice over" heard as "voiceover" (or the reverse) is the same words
for op, a0, a1, b0, b1 in sm.get_opcodes():
    fixed += want[a0:a1] if op == "replace" and "".join(want[a0:a1]) == "".join(got[b0:b1]) else got[b0:b1]
got = fixed; sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
print(f"script words {len(want)}, heard {len(got)}, match {sm.ratio():.3f}")
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op != "equal" and (a1 - a0 > 1 or op == "delete"): print(f"  {op}: script \"{' '.join(want[a0:a1])}\" | heard \"{' '.join(got[b0:b1])}\"")
print("(words from a trailer or film insert show up as extra heard words: that is expected)")
gaps = [(s, x) for s, x in silences(V, -45, 1.2)]
print("silent stretches over 1.2 s: " + (", ".join(f"{s:.1f}–{x:.1f} s" for s, x in gaps) if gaps else "none"))
bl = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", run("ffmpeg", "-hide_banner", "-i", V, "-vf", "blackdetect=d=0.2:pix_th=0.06", "-an", "-f", "null", "-").stderr)
print("black frames: " + (", ".join(f"{s}–{x} s" for s, x in bl) if bl else "none"))
