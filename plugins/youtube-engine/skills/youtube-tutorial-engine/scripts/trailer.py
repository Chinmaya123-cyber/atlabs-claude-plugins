#!/usr/bin/env python3
# Opening trailer: cuts locked to the music's beat grid, graded, with a full sound mix. Driven by build/trailer_plan.json
# (see references/hook-trailer.md for the format and the rules that make it work).
#   trailer.py [--project DIR] [video|audio]
# Writes assets/film/trailer.mp4, assets/film/trailer_audio.m4a and build/trailer.json (the cut list build.mjs turns into title cards and moves).
# Times in the plan are seconds (a number) or beats: "b19", "b19-0.3", "b27+0.1".
import json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, load

P, a = project()
PL = load(f"{P}/build/trailer_plan.json")
if not PL: sys.exit("build/trailer_plan.json is missing (copy the example from references/hook-trailer.md)")
FPS = PL.get("fps", 30); BEAT = 60 / PL["bpm"]
fr = lambda beat: round(beat * BEAT * FPS)
T = lambda beat: fr(beat) / FPS
def tm(x):
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"b([\d.]+)([+-][\d.]+)?", x.strip())
    if not m: sys.exit(f"bad time in trailer_plan.json: {x!r}")
    return T(float(m.group(1))) + float(m.group(2) or 0)
ab = lambda p: p if os.path.isabs(p) else os.path.join(P, p)
CUTS = PL["cuts"]; END = T(CUTS[-1]["out"]); TAIL = PL.get("tail", 2.0)
TMP = tempfile.mkdtemp(prefix="trailer_")
GRADE = PL.get("grade", "eq=contrast=1.07:saturation=1.16:gamma=0.98,unsharp=5:5:0.5,vignette=PI/6")
os.makedirs(f"{P}/assets/film", exist_ok=True)

def run(*x):
    r = subprocess.run(x, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return r

def video():
    lst = []
    for i, c in enumerate(CUTS):
        n = fr(c["out"]) - fr(c["in"]) + (round(0.87 * FPS) if i == len(CUTS) - 1 else 0)     # the last shot runs on so the layer never goes black under the dissolve
        out = f"{TMP}/c{i:02d}.mp4"; card = c.get("tag") == "card"
        run("ffmpeg", "-v", "error", "-y", "-ss", str(c.get("src", 0)), "-i", ab(f"{PL['shots']}/{c['shot']}.mp4"), "-an",
            "-vf", f"setpts=PTS/{c.get('speed', 1.0)},fps={FPS},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{GRADE}{',gblur=sigma=26,eq=brightness=-0.05:saturation=0.9' if card else ''},tpad=stop_mode=clone:stop_duration=1.5,format=yuv420p",
            "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "1", out)
        got = int(run("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out).stdout)
        if got != n: sys.exit(f"shot {c['shot']}: got {got} frames, needed {n}. The source is too short from {c.get('src', 0)} s.")
        lst.append(f"file '{out}'")
    open(f"{TMP}/list.txt", "w").write("\n".join(lst))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p", "-r", str(FPS), f"{P}/assets/film/trailer.mp4")

def peak(path, ss=None, t=None):
    x = ["ffmpeg", "-hide_banner", "-nostats"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t is not None else []) + ["-i", path, "-af", "volumedetect", "-f", "null", "-"]
    return float(re.findall(r"max_volume: (-?[\d.]+) dB", subprocess.run(x, capture_output=True, text=True).stderr)[-1])

def ramp(points):                       # piecewise-linear volume expression from [(t, gain), …]
    e = str(points[-1][1])
    for (t0, g0), (t1, g1) in reversed(list(zip(points, points[1:]))):
        e = f"if(lt(t,{t1}),{g0}+({g1}-{g0})*(t-{t0})/({t1}-{t0}),{e})"
    return f"if(lt(t,{points[0][0]}),{points[0][1]},{e})"

def audio():
    total = END + TAIL; EL = []
    M = PL.get("music")
    if M:
        ln = M.get("len", total)
        duck = [(tm(t), g) for t, g in M.get("duck", [])]
        env = f"volume='{ramp(duck)}':eval=frame," if len(duck) > 1 else ""
        EL.append([ab(M["file"]), M.get("from", 0), ln, 0.0, M.get("peak", -1.0), f"acompressor=threshold=0.14:ratio=4:attack=4:release=70:makeup=2.2,{env}afade=t=in:d=0.02,afade=t=out:st={max(0, ln - M.get('fadeOut', 0.25))}:d={M.get('fadeOut', 0.25)}"])
    for s in PL.get("sounds", []):
        EL.append([ab(s["file"]), s.get("from", 0), s["len"], tm(s["at"]), s.get("peak", -6.0), s.get("fx", "")])
    cs = PL.get("cardSound")
    if cs:
        for c in CUTS:
            if c.get("tag") != "card": continue
            if cs.get("whoosh"): EL.append([ab(cs["whoosh"]), 0, 1.0, T(c["in"]) - 0.3, -13.0, ""])
            if cs.get("boom"): EL.append([ab(cs["boom"]), 0, 1.3, T(c["in"]), -12.0, "afade=t=out:st=0.5:d=0.8"])
    if not EL: sys.exit("the plan has no music and no sounds")
    args, fc, lab = [], [], []
    for i, (f, ss, ln, at, pk, extra) in enumerate(EL):
        if not os.path.exists(f): sys.exit(f"missing sound file: {f}")
        g = pk - peak(f, ss, ln)
        args += ["-ss", f"{ss}", "-t", f"{ln}", "-i", f]
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB{',' + extra if extra else ''},adelay={max(0, int(round(at * 1000)))}:all=1[a{i}]")
        lab.append(f"[a{i}]")
    mix = f"{TMP}/mix.wav"
    fc.append(f"{''.join(lab)}amix=inputs={len(EL)}:normalize=0:duration=longest,atrim=0:{total},apad=whole_dur={total},alimiter=limit=0.8:attack=2:release=80:level=disabled[o]")
    run("ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", mix)
    lu = lambda p: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-t", str(END), "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    g = PL.get("lufs", -14.0) - lu(mix)
    out = f"{P}/assets/film/trailer_audio.m4a"
    run("ffmpeg", "-v", "error", "-y", "-i", mix, "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=80:level=disabled", "-c:a", "aac", "-b:a", "256k", out)
    print(f"audio: {lu(out):.1f} LUFS, peak {peak(out):.1f} dB")

what = a[0] if a else "all"
if what in ("all", "video"): video()
if what in ("all", "audio"): audio()
cuts = [{"t": T(c["in"]), "dur": round(T(c["out"]) - T(c["in"]), 4), "shot": c["shot"], "tag": c.get("tag", ""), **({"card": c["card"]} if c.get("card") else {}), **({"text": c["text"]} if c.get("text") else {})} for c in CUTS]
json.dump({"dur": END, "beat": BEAT, "cuts": cuts}, open(f"{P}/build/trailer.json", "w"), indent=1)
print(f"trailer: {END:.2f} s, {len(CUTS)} cuts. In episode.json set trailer.dur to {END + 0.5:.2f} (the host starts half a second after the last hit) and trailer.audioDur to {END + TAIL:.2f}.")
