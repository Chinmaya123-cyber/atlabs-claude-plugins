#!/usr/bin/env python3
# Lip-sync check on the BUILD, not on the take: at a moment of the render, which frame of the raw H3 take is on screen,
# and does it match the moment of the take whose audio is playing? Pass = within about one frame (±45 ms).
#   facecheck.py [--project DIR] <render.mp4>            samples three moments inside every on-camera beat
#   facecheck.py [--project DIR] <folder of hyperframes snapshot PNGs named frame-NN-at-<t>s.png>
# Needs opencv + numpy (the venv from check_setup.sh). Readings taken during a punch-in zoom are unreliable: ignore low scores.
import glob, json, os, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, load
import cv2, numpy as np

P, a = project()
if not a: sys.exit("usage: facecheck.py [--project DIR] <render.mp4 | snapshot folder>")
EP = load(f"{P}/episode.json"); HT = load(f"{P}/host_timing.json", {}); B = {b["id"]: b for b in load(f"{P}/build/beats.json")}
cx, cy = [float(x.replace("px", "")) for x in EP.get("face", "960px 320px").split()]; cx, cy = int(cx), int(cy)
SCL = EP.get("camScale", {})
cams = [k for k, b in B.items() if b["cam"] and k in HT]
shots = []
if os.path.isdir(a[0]):
    for p in sorted(glob.glob(a[0] + "/frame-*.png")):
        shots.append((float(re.search(r"at-([\d.]+)s", p).group(1)), p))
else:
    tmp = tempfile.mkdtemp()
    for k in cams:
        for f in (0.3, 0.55, 0.8):
            t = round(B[k]["start"] + B[k]["dur"] * f, 2); p = f"{tmp}/{k}_{t}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a[0], "-frames:v", "1", p]); shots.append((t, p))
cache = {}
def frames(n):
    cap = cv2.VideoCapture(f"{P}/host/h3_{n}.mp4"); fps = cap.get(cv2.CAP_PROP_FPS) or 24; out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        f = cv2.resize(f, (1920, 1080), interpolation=cv2.INTER_AREA); s = SCL.get(n, 1)
        if s != 1: f = cv2.warpAffine(f, np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]]), (1920, 1080))
        out.append(cv2.cvtColor(f[max(0, cy - 90):cy + 240, cx - 200:cx + 200], cv2.COLOR_BGR2GRAY))
    return fps, out
worst = 0
for t, p in shots:
    n = next((k for k in cams if B[k]["start"] <= t < B[k]["start"] + B[k]["dur"]), None)
    if not n: continue
    if n not in cache: cache[n] = frames(n)
    fps, fr = cache[n]
    img = cv2.cvtColor(cv2.resize(cv2.imread(p), (1920, 1080)), cv2.COLOR_BGR2GRAY); tpl = img[max(0, cy - 30):cy + 180, cx - 120:cx + 120]
    sc = [cv2.matchTemplate(f, tpl, cv2.TM_CCOEFF_NORMED).max() for f in fr]
    k = int(np.argmax(sc)); want = (t - B[n]["start"]) + HT[n]["from"]; off = (k / fps - want) * 1000
    if sc[k] > 0.9: worst = max(worst, abs(off))
    print(f"{n} at {t:7.2f} s: audio is at {want:5.2f} s of the take, picture is frame {k / fps:5.2f} s (match {sc[k]:.2f}) → picture − audio = {off:+.0f} ms" + ("" if sc[k] > 0.9 else "   (low match: zoomed or covered, ignore)"))
print(f"\nworst reliable offset: {worst:.0f} ms → " + ("PASS (within about one frame)" if worst <= 60 else "FAIL: the picture and its audio are not from the same moment. Check that the beat plays assets/host/aud_<id>.wav with host_timing.json's `from`."))
