#!/usr/bin/env python3
# Brings a finished render to the delivery level: -14 LUFS integrated, true peak under -1 dBFS. The picture is copied untouched.
# The voice is levelled when it is cut, so this is a small final trim; it also covers short videos and ones with long quiet stretches.
#   master.py <render.mp4> [--target -14] [-o out.mp4]        default: the render is replaced in place
import os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import run

a = sys.argv[1:]
def opt(name, default=None):
    if name in a:
        i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    return default
if "--project" in a: i = a.index("--project"); del a[i:i + 2]
target = float(opt("--target", "-14")); out = opt("-o")
if not a or not os.path.exists(a[0]): sys.exit("usage: master.py <render.mp4> [--target -14] [-o out.mp4]")
V = a[0]

def measure(p):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])

I0, pk0 = measure(V)
if abs(I0 - target) <= 0.4 and pk0 <= -1.0:
    print(f"{I0} LUFS, true peak {pk0} dBFS: already on target, nothing changed"); sys.exit(0)
tmp = os.path.splitext(V)[0] + ".master-tmp.mp4"; gain = target - I0
for attempt in range(3):                 # the limiter takes a little loudness back, so measure and correct
    run("ffmpeg", "-v", "error", "-y", "-i", V, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af",
        f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", tmp, check=True)
    I1, pk1 = measure(tmp)
    if abs(I1 - target) <= 0.4: break
    gain += target - I1
dst = out or V
os.replace(tmp, dst)
print(f"{I0} LUFS, peak {pk0} dBFS  ->  {I1} LUFS, peak {pk1} dBFS   ({dst})" + ("" if pk1 <= -0.9 else "   ! peak is still high: listen for distortion"))
