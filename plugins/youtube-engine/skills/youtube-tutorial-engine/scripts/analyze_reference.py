#!/usr/bin/env python3
# Measure a reference video the person supplied, so pacing advice comes from numbers and not from memory:
# cut rhythm, speech rate, how long before the first word, what the first 60 seconds do, plus frame sheets to look at.
#   analyze_reference.py <video file> [--out DIR]       writes DIR/report.md, DIR/first15.jpg, DIR/cuts60.jpg, DIR/transcript.txt
# Borrow structure and pacing only. Never copy the words, shots or branding, and never name the creator in a deliverable.
import json, os, re, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import run, dur, whisper_words, silences

a = sys.argv[1:]
if not a or a[0] in ("-h", "--help") or not os.path.exists(a[0]): sys.exit("usage: analyze_reference.py <video file> [--out DIR]     (put DIR in the project's reference/ folder)")
V = os.path.abspath(a[0]); OUT = os.path.abspath(a[a.index("--out") + 1]) if "--out" in a else os.path.splitext(V)[0] + "_analysis"
os.makedirs(OUT, exist_ok=True)
D = dur(V)
e = run("ffmpeg", "-hide_banner", "-i", V, "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-").stderr
cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", e)]
ws = whisper_words(V)
first_word = ws[0][1] if ws else None
def rate(t0, t1):
    n = sum(1 for w in ws if t0 <= w[1] < t1); return n / max(1e-6, (t1 - t0)) * 60
def shots(t0, t1):
    n = sum(1 for c in cuts if t0 <= c < t1) + 1; return (t1 - t0) / n
speech = sum(w[2] - w[1] for w in ws)
gaps = [(ws[i + 1][1] - ws[i][2]) for i in range(len(ws) - 1)]
long_gaps = sum(1 for g in gaps if g > 1.0)
run("ffmpeg", "-v", "error", "-y", "-i", V, "-t", "15", "-vf", "fps=1,scale=384:-2,tile=5x3", "-frames:v", "1", f"{OUT}/first15.jpg")
sel = "+".join(f"eq(n,0)" if i == 0 else f"gte(t,{c + 0.2})*lt(t,{c + 0.2 + 0.05})" for i, c in enumerate([0] + [c for c in cuts if c < 60][:23]))
run("ffmpeg", "-v", "error", "-y", "-i", V, "-t", "62", "-vf", f"select='{sel}',scale=384:-2,tile=6x4", "-fps_mode", "vfr", "-frames:v", "1", f"{OUT}/cuts60.jpg")
run("ffmpeg", "-v", "error", "-y", "-i", V, "-t", "90", "-vf", "fps=0.4,scale=320:-2,tile=6x6", "-frames:v", "1", f"{OUT}/every2s.jpg")     # one frame every 2.5 s of the first 90 s
made = [f for f in ("first15.jpg", "cuts60.jpg", "every2s.jpg") if os.path.exists(f"{OUT}/{f}")]
for f in ("first15.jpg", "cuts60.jpg", "every2s.jpg"):
    if f not in made: print(f"  ! {f} was not written (ffmpeg refused the command): make that sheet by hand before judging the pacing")
phr, cur = [], []
for i, w in enumerate(ws):                                   # phrases: a new line at every pause, and at least every 12 words
    if cur and (w[1] - ws[i - 1][2] > 0.35 or len(cur) >= 12): phr.append(cur); cur = []
    cur.append(w)
if cur: phr.append(cur)
def text(t0, t1): return " ".join(w[0] for w in ws if t0 <= w[1] < t1)
open(f"{OUT}/transcript.txt", "w").write("\n".join(f"[{int(p[0][1] // 60)}:{p[0][1] % 60:04.1f}] " + " ".join(w[0] for w in p) for p in phr) + "\n")
mins = max(1, int(D // 60))
R = [f"# Reference analysis: {os.path.basename(V)}", "",
     f"- Length {int(D // 60)}:{int(D % 60):02d}; {len(cuts)} cuts detected (a cut every {D / (len(cuts) + 1):.1f} s on average)",
     f"- First spoken word at {first_word:.1f} s" if first_word is not None else "- No speech found",
     f"- Speech rate {rate(0, D):.0f} words per minute overall; {rate(0, 30):.0f} in the first 30 s; speech fills {speech / D:.0%} of the runtime",
     f"- Pauses over 1 s between words: {long_gaps}",
     f"- Average shot length: first 15 s {shots(0, 15):.1f} s · first 60 s {shots(0, min(60, D)):.1f} s · whole video {shots(0, D):.1f} s", "",
     "## Minute by minute", "", "| Minute | Cuts | Words per minute |", "|---|---|---|"]
for m in range(0, int(D // 60) + 1):
    t0, t1 = m * 60, min(D, m * 60 + 60)
    if t1 - t0 > 5: R.append(f"| {m}:00 | {sum(1 for c in cuts if t0 <= c < t1)} | {rate(t0, t1):.0f} |")
R += ["", "## First 60 seconds, as heard", "", "| Time | Words |", "|---|---|"] + [f"| 0:{t:02d} | {text(t, t + 5)} |" for t in range(0, 60, 5) if t < D]
R += ["", "## Look at", "", "- `first15.jpg`: one frame per second of the first 15 s (the hook).", "- `cuts60.jpg`: the frame after each cut in the first minute.",
      "- `every2s.jpg`: one frame every 2.5 s of the first 90 s. Use this for motion-graphics videos, where the picture changes by things entering, not by cuts.",
      "- `transcript.txt`: the transcript by phrase, each with its start time.", "",
      "## Read these numbers with care", "",
      "- Every voice is counted. If the video opens on a trailer or a clip with dialogue, \"first spoken word\" is that dialogue: find the host's first word in `transcript.txt`.",
      "- Cut detection finds hard cuts only. Dissolves, wipes and animated entrances are missed, so a motion-graphics body shows few cuts although the picture changes often: count changes on `every2s.jpg`.",
      "- Word times are approximate (a quarter second or so); use them for rates and placement, not for frame-exact claims.", "",
      "Read the hook from these: what is shown before the first word, when the promise is stated, when the host first appears, and how often the picture changes."]
open(f"{OUT}/report.md", "w").write("\n".join(R) + "\n")
print("\n".join(R[:8])); print(f"\nfull report: {OUT}/report.md")
