#!/usr/bin/env python3
# Shorts from the finished tutorial: several vertical 1080x1920 clips for Reels, YouTube Shorts and TikTok, each one short lesson
# with its own hook, its own caption style and a camera that follows what matters. Text stays inside the area no platform covers.
#
#   shorts.py moments [--project DIR] [--video file]   the spoken beats with times, likely clip starts marked; writes shorts/moments.json
#                                                      and a starter shorts/plan.json
#   shorts.py frames  <clip id | t1,t2,...>            a labelled sheet of frames from the long video, to choose the camera views
#   shorts.py build   [--only id,id] [--check]         cuts each clip from the render and writes its vertical composition (shorts/<id>/)
#   shorts.py render  [--only id,id]                   renders and masters each one to shorts/out/<id>.mp4, one at a time
#   shorts.py check   [--only id,id]                   size, length, loudness, black frames, the words, and a safe-zone sheet per clip
#   shorts.py kit                                      titles, captions and tags per clip: shorts/out/kit.md
#   shorts.py clean                                    removes the working copies (the finished clips stay)
#
# The plan (shorts/plan.json) is described in references/shorts.md. Nothing here costs credits.
import glob, json, math, os, re, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ytlib import run, load, dur, lufs, norm, whisper_bin, align, settle, speech_end, MODEL

TPL = os.path.join(HERE, "..", "assets", "template", "assets")
HF = "hyperframes@0.9.93"
W, H = 1080, 1920
# The area TikTok, Instagram Reels and YouTube Shorts all leave clear on a 1080x1920 frame: the same numbers the HyperFrames
# check uses (outside_safe_zone). Below railY the right edge moves in, where TikTok's button rail widens. Every word stays inside;
# outside it only the picture. The platforms move their buttons from time to time: the plan's "safe" can override these.
SAFE = {"top": 288, "bottom": 1248, "left": 120, "right": 888, "railY": 840, "railRight": 780}
INK, CREAM, BRICK, MUSTARD, PAPER, DARK = "#2B2622", "#FBF6EC", "#A8392B", "#F6C945", "#F3EBDD", "#1D1A17"
WIN = {"wide": (20, 440, 1040, 585), "square": (20, 330, 1040, 1040), "host": (0, 285, 1080, 1215), "fill": (0, 0, 1080, 1920)}
CAP_STYLES = ["pop", "box", "karaoke", "hand"]
HOOK_STYLES = ["slam", "ink", "hand", "card"]
QUIET = {"low_contrast_text", "contrast_aa_failure"}   # the checker cannot see the dark outline that carries the caption and hook words
HOOKY = re.compile(r"\b(pro tip|problem|never|always|secret|rule|mistake|why|how|stop|trick|the one|most people|nobody|instead)\b|\?|\d", re.I)

a = sys.argv[1:]
cmd = a.pop(0) if a else ""
def opt(name, default=None, flag=False):
    if name in a:
        i = a.index(name)
        if flag: del a[i]; return True
        v = a[i + 1]; del a[i:i + 2]; return v
    return False if flag else default
P = os.path.abspath(os.path.expanduser(opt("--project", os.getcwd())))
S = os.path.join(P, "shorts"); OUT = os.path.join(S, "out"); PLAN = os.path.join(S, "plan.json")
ONLY = set(opt("--only", "").split(",")) - {""}
r3 = lambda x: round(float(x), 3)
esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
mmss = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
ENV = dict(os.environ, NODE_OPTIONS=(os.environ.get("NODE_OPTIONS", "") + " --network-family-autoselection-attempt-timeout=5000 --dns-result-order=ipv4first").strip())

def source(plan=None):
    v = opt("--video") or (plan or {}).get("video")
    if v:
        v = v if os.path.isabs(v) else os.path.join(P, v)
        if not os.path.exists(v): sys.exit(f"the long video is not there: {v}")
        return v
    c = [f for f in glob.glob(f"{P}/renders/*.mp4") if "short" not in os.path.basename(f) and ".master-tmp" not in f]
    if not c: sys.exit(f"no finished video in {P}/renders. Pass --video <file>.")
    return max(c, key=os.path.getmtime)

def beats():
    """[{id, start, end, cam, text, burned}] from the build, or None when this folder has no build data."""
    bs = load(f"{P}/build/beats.json")
    if not bs: return None
    T = load(f"{P}/timing.json", {}); HT = load(f"{P}/host_timing.json", {}); EP = load(f"{P}/episode.json", {}) or {}
    cb = (EP.get("captions") or {}).get("beats") or []
    out = []
    for b in bs:
        tm = HT.get(b["id"]) or T.get(b["id"]) or {}
        out.append({"id": b["id"], "start": b["start"], "end": r3(b["start"] + b["dur"]), "cam": bool(b.get("cam")), "text": tm.get("text", ""),
                    "burned": cb == "all" or b["id"] in cb})
    return out

def heard(src):
    """[(shown word, plain word, start, end)]: what is actually said in the file, with times."""
    if not os.path.exists(MODEL): sys.exit(f"whisper model missing: {MODEL} (scripts/check_setup.sh shows the download command)")
    d = tempfile.mkdtemp(); w = os.path.join(d, "a.wav")
    run("ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ar", "16000", "-ac", "1", w, check=True)
    run(whisper_bin(), "-m", MODEL, "-f", w, "-ml", "1", "-sow", "-oj", "-of", os.path.join(d, "o"), check=True)
    js = json.load(open(os.path.join(d, "o.json")))["transcription"]; shutil.rmtree(d, ignore_errors=True)
    out = [(s["text"].strip(), norm(s["text"]), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000) for s in js]
    return [x for x in out if x[1] and not x[0].startswith("[")]

# ---------------------------------------------------------------- moments
if cmd == "moments":
    os.makedirs(S, exist_ok=True)
    V = source(load(PLAN)); bs = beats(); rows = []
    if bs:
        rows = [b for b in bs if b["text"]]
    else:
        print("no build data in this folder: listening to the whole video (a few minutes) …")
        ws = heard(V); cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            if re.search(r"[.!?]$", w[0]) or i == len(ws) - 1 or ws[i + 1][2] - w[3] > 0.7:
                rows.append({"id": f"s{len(rows) + 1:02d}", "start": r3(cur[0][2]), "end": r3(cur[-1][3] + 0.15), "cam": False, "text": " ".join(x[0] for x in cur), "burned": False}); cur = []
    print(f"{os.path.relpath(V, P)}   {mmss(dur(V))}\n")
    print("     id      start    length  on camera  says")
    for b in rows:
        star = "★" if HOOKY.search(b["text"][:70]) else " "
        print(f"  {star}  {b['id']:<7} {mmss(b['start']):>7} {b['end'] - b['start']:6.1f}s  {'host' if b['cam'] else '    '}{' CAP' if b['burned'] else '    '}  {b['text'][:104]}")
    # windows of 12 to 45 seconds that start on a marked beat and end at the end of a beat
    sug = []
    for i, b in enumerate(rows):
        if not HOOKY.search(b["text"][:70]): continue
        j = i
        while j + 1 < len(rows) and rows[j]["end"] - b["start"] < 14 and abs(rows[j + 1]["start"] - rows[j]["end"]) < 0.6: j += 1
        L = rows[j]["end"] - b["start"]
        if 8 <= L <= 45: sug.append({"from": b["id"], "to": rows[j]["id"], "seconds": r3(L), "starts": b["text"][:80]})
    print("\nPossible clips (a start that hooks, one lesson, 12 to 45 seconds). Choose by what teaches something on its own:")
    for s in sug: print(f"  {s['from']} → {s['to']}  {s['seconds']:5.1f}s   {s['starts']}")
    if any(b["burned"] for b in rows): print("\nCAP = this beat has captions burned into the picture. A clip from it would show two sets of captions:\n  choose other beats, or render a clean copy of the long video first (references/shorts.md, \"Clean copy\").")
    json.dump({"video": os.path.relpath(V, P), "beats": rows, "suggested": sug}, open(f"{S}/moments.json", "w"), indent=1)
    if not os.path.exists(PLAN):
        json.dump({"video": os.path.relpath(V, P), "max": 60, "handle": "", "cta": {"text": "Full tutorial on YouTube", "sub": "link in the description"}, "clips": []}, open(PLAN, "w"), indent=1)
        print(f"\nstarter plan written: {PLAN}  (add the clips; the format is in references/shorts.md)")
    sys.exit(0)

plan = load(PLAN)
if cmd in ("frames", "build", "render", "check", "kit", "clean") and not plan: sys.exit(f"no {PLAN}. Run: shorts.py moments --project {P}")
if cmd not in ("frames", "build", "render", "check", "kit", "clean"): sys.exit(__doc__ or "usage: shorts.py moments | frames | build | render | check | kit | clean   (see the top of this file)")
SAFE.update(plan.get("safe") or {})
BS = beats() or (load(f"{S}/moments.json", {}) or {}).get("beats") or []
B = {b["id"]: b for b in BS}

def span(x, what):
    if isinstance(x, dict): x = [x.get("from", x.get("start")), x.get("to", x.get("end"))]
    s, e = x
    for v in (s, e):
        if isinstance(v, str) and v not in B: sys.exit(f"{what}: there is no beat called {v} (shorts.py moments lists them)")
    s = B[s]["start"] if isinstance(s, str) else float(s); e = B[e]["end"] if isinstance(e, str) else float(e)
    if e - s < 0.5: sys.exit(f"{what}: the span {s}-{e} is empty")
    return [r3(s), r3(e)]

def clips():
    """Every clip of the plan, one entry per hook when a clip lists several ("hooks")."""
    out = []
    for i, c in enumerate(plan.get("clips") or []):
        if not c.get("id"): sys.exit(f"clip {i + 1} in the plan has no id")
        sp = [span(x, c["id"]) for x in c["spans"]] if c.get("spans") else [span([c.get("from", c.get("start")), c.get("to", c.get("end", c.get("from")))], c["id"])]
        tr = c.get("trim") or [0, 0]; sp[0][0] = r3(sp[0][0] + tr[0]); sp[-1][1] = r3(sp[-1][1] - tr[1])
        if c.get("open"): sp.insert(0, span(c["open"], c["id"] + " open"))
        hooks = c.get("hooks") or [c.get("hook")]
        for k, hk in enumerate(hooks):
            cid = c["id"] + ("-" + "abcdefgh"[k] if len(hooks) > 1 else "")
            if isinstance(hk, str): hk = {"text": hk}
            hk = dict(hk or {}); hk.setdefault("style", HOOK_STYLES[(i + k) % len(HOOK_STYLES)])
            cap = c.get("captions", {}); cap = {"style": cap} if isinstance(cap, str) else dict(cap)
            cap.setdefault("style", CAP_STYLES[(i + k) % len(CAP_STYLES)])
            out.append({**c, "id": cid, "base": c["id"], "spans": sp, "hook": hk, "captions": cap, "n": i})
    if ONLY:
        miss = ONLY - {c["id"] for c in out} - {c["base"] for c in out}
        if miss: sys.exit(f"--only: no clip called {', '.join(sorted(miss))} in the plan")
        out = [c for c in out if c["id"] in ONLY or c["base"] in ONLY]
    return out

# ---------------------------------------------------------------- frames
if cmd == "frames":
    V = source(plan); os.makedirs(f"{S}/frames", exist_ok=True)
    what = a[0] if a else sys.exit("usage: shorts.py frames <clip id | t1,t2,...>")
    if re.fullmatch(r"[\d.,: ]+", what): ts = [float(x) for x in what.split(",")]; name = "at"
    else:
        c = next((c for c in clips() if c["id"] == what or c["base"] == what), None) or sys.exit(f"no clip called {what}")
        ts = []; name = c["base"]
        for s, e in c["spans"]:
            n = max(2, min(8, int((e - s) / 2.5) + 1)); ts += [s + (e - s) * (k + 0.5) / n for k in range(n)]
    ts = ts[:24]; d = tempfile.mkdtemp(); fs = []
    for k, t in enumerate(ts):
        f = f"{d}/{k:02d}.png"
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=640:360,drawgrid=w=160:h=90:t=1:c=white@0.25", f, check=True)
        fs.append(f)
    cols = min(4, len(fs)); rows_ = math.ceil(len(fs) / cols); out = f"{S}/frames/{name}.jpg"
    run("ffmpeg", "-v", "error", "-y", *sum((["-i", f] for f in fs), []), "-filter_complex", f"{''.join(f'[{i}:v]' for i in range(len(fs)))}xstack=inputs={len(fs)}:layout={'|'.join(f'{(i % cols) * 640}_{(i // cols) * 360}' for i in range(len(fs)))}:fill=black" if len(fs) > 1 else "null", "-frames:v", "1", "-q:v", "3", out, check=True)
    shutil.rmtree(d, ignore_errors=True)
    print(f"{out}\n{cols} across, in reading order: {'  '.join(f'{k + 1}) {t:.1f}s' for k, t in enumerate(ts))}\nEach picture is the 1920x1080 frame at 1/3 size; the grid lines are every 480 px across and 270 px down in the real frame.\nUse it to choose views: where the host's face is, where the screen detail is.")
    sys.exit(0)

# ---------------------------------------------------------------- build
def view_of(v, face):
    """A view → the window on the 1080x1920 frame, and where the 1920x1080 picture sits behind it."""
    if isinstance(v, str): v = [v]
    if isinstance(v, dict): v = [v.get("view", "wide"), v.get("cx"), v.get("cy"), v.get("z", 1)]
    name = v[0]
    if name not in WIN: sys.exit(f"view {name!r}: choose one of {', '.join(WIN)}")
    wx, wy, ww, wh = WIN[name]
    cx = v[1] if len(v) > 1 and v[1] is not None else (face[0] if name in ("host", "fill") else 960)
    cy = v[2] if len(v) > 2 and v[2] is not None else 540
    z = v[3] if len(v) > 3 and v[3] else 1
    s = max(ww / 1920, wh / 1080) * max(1, z)
    x = min(wx, max(wx + ww - 1920 * s, wx + ww / 2 - cx * s)); y = min(wy, max(wy + wh - 1080 * s, wy + wh / 2 - cy * s))
    return {"name": name, "clip": f"inset({wy}px {W - wx - ww}px {H - wy - wh}px {wx}px round {0 if name == 'fill' else 28}px)", "x": r3(x), "y": r3(y), "s": round(s, 4)}

def hook_lines(text, per=15):
    """The hook as lines of words; *word* marks the word to colour. A | forces a line break."""
    lines = []
    for part in text.split("|"):
        cur = []
        for w in part.split():
            if cur and len(" ".join(x.strip("*") for x in cur + [w])) > per: lines.append(cur); cur = []
            cur.append(w)
        if cur: lines.append(cur)
    return lines

def build_clip(c, V, EP):
    D0 = sum(e - s for s, e in c["spans"]); cid = c["id"]; d = f"{S}/{cid}"; A = f"{d}/assets"
    os.makedirs(A, exist_ok=True)
    limit = c.get("max", plan.get("max", 60))
    if D0 > limit: sys.exit(f"{cid}: {D0:.1f} s is over the {limit} s limit. Shorten it, or raise \"max\" in the plan (YouTube Shorts allow up to 3 minutes; short is better).")
    burned = [b["id"] for b in BS if b.get("burned") and any(b["start"] < e - 0.2 and b["end"] > s + 0.2 for s, e in c["spans"])]
    if burned and c["captions"]["style"] != "none": print(f"  ! {cid}: {', '.join(burned)} already carr{'ies' if len(burned) == 1 else 'y'} captions in the picture: two sets will show. Use a clean copy of the long video, other beats, or \"captions\": \"none\".")
    # 1. the cut: picture and sound of the spans, joined, sound with tiny fades at the joins
    src_v, src_a = f"{A}/src.mp4", f"{A}/src.m4a"
    stamp = json.dumps([os.path.abspath(V), os.path.getmtime(V), c["spans"]])
    if not (os.path.exists(src_v) and os.path.exists(src_a) and load(f"{d}/cut.json") == json.loads(stamp)):
        ins = sum((["-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", V] for s, e in c["spans"]), [])
        n = len(c["spans"])
        fc = "".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,afade=t=in:d=0.012,afade=t=out:st={max(0, e - s - 0.03):.3f}:d=0.03,asetpts=PTS-STARTPTS[a{i}];" for i, (s, e) in enumerate(c["spans"]))
        fc += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", "30", "-bf", "0", "-pix_fmt", "yuv420p", src_v,
            "-map", "[a]", "-vn", "-c:a", "aac", "-b:a", "256k", src_a, check=True)
        json.dump(json.loads(stamp), open(f"{d}/cut.json", "w"))
    D = r3(min(dur(src_v), dur(src_a)))
    # 2. the words, from the cut itself, so captions follow what is heard
    wfile = f"{d}/words.json"; wj = load(wfile)
    if not wj or wj.get("stamp") != stamp:
        hw = heard(src_a)
        texts = []
        for s, e in c["spans"]:
            inside = [b for b in BS if b.get("text") and b["start"] >= s - 0.3 and b["end"] <= e + 0.3]
            covered = sum(b["end"] - b["start"] for b in inside)
            texts.append(" ".join(b["text"] for b in inside) if inside and covered > (e - s) * 0.8 else None)
        ws = None; match = None
        if all(texts) and hw:
            toks = [t for t in " ".join(texts).split() if norm(t)]
            tm, match = align([norm(t) for t in toks], [(x[1], x[2], x[3]) for x in hw])
            if tm and match >= 0.75:
                tm = settle(tm, speech_end(src_a), [norm(t) for t in toks])
                ws = [[toks[i], r3(tm[i][0]), r3(tm[i][1])] for i in range(len(toks))]
        if not ws: ws = [[x[0], r3(x[2]), r3(x[3])] for x in hw]
        for i in range(len(ws) - 1): ws[i][2] = min(ws[i][2], ws[i + 1][1])
        wj = {"stamp": stamp, "match": match, "words": ws}; json.dump(wj, open(wfile, "w"), indent=0)
    ws = wj["words"]
    if not ws: print(f"  ! {cid}: no speech was heard in this clip: it gets no captions")
    def when(t, what):                       # a time in the clip: seconds, a beat id (where it starts), or "@word" (when it is said)
        if isinstance(t, (int, float)): return float(t)
        if t.startswith("@"):
            k = norm(t[1:]); m = next((w for w in ws if norm(w[0]) == k), None)
            if not m: sys.exit(f"{cid} {what}: the word {t[1:]!r} is not said in this clip")
            return m[1]
        if t not in B: sys.exit(f"{cid} {what}: {t!r} is neither a time, a beat id nor an @word")
        off = 0
        for s, e in c["spans"]:
            if s - 0.01 <= B[t]["start"] < e: return off + B[t]["start"] - s
            off += e - s
        sys.exit(f"{cid} {what}: beat {t} is not inside this clip")
    # 3. files the page needs
    for sub, names in (("fonts", ["hanken-var.woff2", "caveat-brush.woff2", "ebgaramond-italic.ttf"]), ("vendor", ["gsap.min.js"]), ("img", ["paper.jpg"]), ("brand", ["atlabs-mark.png"])):
        os.makedirs(f"{A}/{sub}", exist_ok=True)
        for nme in names:
            srcf = next((p for p in (f"{P}/assets/{sub}/{nme}", f"{TPL}/{sub}/{nme}") if os.path.exists(p)), None)
            if srcf and not os.path.exists(f"{A}/{sub}/{nme}"): shutil.copy(srcf, f"{A}/{sub}/{nme}")
    html, tl = [], []
    # 4. the camera
    fm = re.match(r"(\d+)px\s+(\d+)px", EP.get("face", "") or ""); face = (int(fm.group(1)), int(fm.group(2))) if fm else (960, 360)
    vk = []
    if c.get("views"): vk = sorted([[when(t, "views"), v] for t, v in c["views"]], key=lambda x: x[0])
    else:
        off = 0
        for s, e in c["spans"]:
            segs = [b for b in BS if b["start"] < e - 0.05 and b["end"] > s + 0.05] or [{"start": s, "cam": False}]
            for b in segs:
                nm = "fill" if b.get("cam") else "wide"
                if not vk or vk[-1][1] != nm: vk.append([max(0, off + b["start"] - s), nm])
            off += e - s
    if not vk or vk[0][0] > 0.05: vk.insert(0, [0, vk[0][1] if vk else "wide"])
    vk[0][0] = 0
    v0 = view_of(vk[0][1], face)
    dark = c.get("backdrop", plan.get("backdrop", "ink")) != "paper"
    frames = {}                                   # a soft card edge behind each window the camera uses (the window itself is a clip path)
    def frame(v, t, on):
        if v["name"] == "fill": return
        wx, wy, ww, wh = WIN[v["name"]]; k = frames.setdefault(v["name"], len(frames))
        if on and f'id="fr{k}"' not in "".join(html): html.insert(0, f'<div id="fr{k}" style="position:absolute;left:{wx}px;top:{wy}px;width:{ww}px;height:{wh}px;border-radius:28px;background:{PAPER};box-shadow:0 30px 70px rgba(0,0,0,{0.5 if dark else 0.28}), 0 0 0 2px rgba({"251,246,236,.16" if dark else "43,38,34,.12"});opacity:0;z-index:0"></div>')
        tl.append(f'tl.to("#fr{k}", {{ opacity: {1 if on else 0}, duration: 0.2 }}, {r3(max(0, t))});' if t > 0 else f'tl.set("#fr{k}", {{ opacity: 1 }}, 0);')
    frame(v0, 0, True)
    tl.append(f'tl.set("#mv", {{ x: {v0["x"]}, y: {v0["y"]}, scale: {v0["s"]} }}, 0);')
    prev = v0
    for t, v in vk[1:]:
        nv = view_of(v, face); cut = prev["name"] != nv["name"] and "fill" in (prev["name"], nv["name"])
        dd = 0.5 if not cut else 0.36
        tl.append(f'tl.to("#mv", {{ x: {nv["x"]}, y: {nv["y"]}, scale: {nv["s"]}, duration: {dd}, ease: "power3.inOut" }}, {r3(max(0, t - dd / 2))});')
        if nv["clip"] != prev["clip"]:
            tl.append(f'tl.to("#win", {{ clipPath: "{nv["clip"]}", duration: {dd}, ease: "power3.inOut" }}, {r3(max(0, t - dd / 2))});')
            frame(prev, t - dd / 2 - 0.05, False); frame(nv, t + dd / 2, True)
        prev = nv
    html.append(f'<div id="win" style="position:absolute;inset:0;z-index:1;clip-path:{v0["clip"]}"><div id="mv" style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0">'
                f'<video id="v" class="clip" src="assets/src.mp4" muted playsinline data-start="0" data-duration="{D}" data-track-index="1" style="display:block;width:1920px;height:1080px"></video></div></div>')
    html.append(f'<audio id="voice" src="assets/src.m4a" data-start="0" data-duration="{D}" data-track-index="2" data-volume="1"></audio>')
    # 5. the hook (on screen from the very first frame, which is also the cover), then the small title and the progress line
    ov = []; top, LFT, SW = SAFE["top"] + 14, SAFE["left"], SAFE["right"] - SAFE["left"]; hk = c["hook"]; hold = 0
    band = f"position:absolute;left:{LFT}px;width:{SW}px;top:{top}px;text-align:center"
    if hk.get("text"):
        st = hk["style"]
        if st not in HOOK_STYLES: sys.exit(f"{cid}: hook style {st!r}: choose one of {', '.join(HOOK_STYLES)}")
        hold = min(D - 0.6, when(hk["hold"], "hook hold") if "hold" in hk else min(max(1.8, D * 0.26), max(2.4, min(3.6, 0.32 * len(hk["text"].split()) + 1.4))))
        lines = hook_lines(hk["text"], 22 if st == "card" else 16)
        longest = max(len(" ".join(w.strip("*") for w in l)) for l in lines)
        accent = hk.get("accent") or {"slam": BRICK, "ink": MUSTARD, "hand": MUSTARD, "card": BRICK}[st]
        word = lambda w: f'<span style="color:{accent}">{esc(w.strip("*"))}</span>' if w.startswith("*") else esc(w)
        if st == "card":
            size = max(50, min(84, int((SW - 100) / (0.46 * longest))))
            tag = f'<div style="font:800 30px \'Hanken Grotesk\',sans-serif;letter-spacing:.16em;color:{BRICK};margin-bottom:10px">{esc(hk["tag"].upper())}</div>' if hk.get("tag") else ""
            ov.append(f'<div id="hk" style="{band}"><div id="hk0" style="display:inline-block;padding:28px 40px 36px;border-radius:30px;background:{CREAM};box-shadow:0 22px 50px rgba(30,18,10,.35)">{tag}'
                      f'<div style="font:italic 600 {size}px/1.08 \'EB Garamond\',serif;color:{INK}">{"<br>".join(" ".join(word(w) for w in l) for l in lines)}</div></div></div>')
            nl = 1
        else:
            k = {"slam": 0.62, "ink": 0.62, "hand": 0.47}[st]
            size = max(60, min({"hand": 150}.get(st, 118), int((SW - 64) / (k * longest))))
            css = {"slam": f"font:800 {size}px/1 'Hanken Grotesk',sans-serif;text-transform:uppercase;letter-spacing:-.01em;color:{INK};background:{CREAM};padding:10px 30px 16px;border-radius:16px;box-shadow:0 14px 30px rgba(30,18,10,.32)",
                   "ink": f"font:800 {size}px/1 'Hanken Grotesk',sans-serif;text-transform:uppercase;letter-spacing:-.01em;color:{CREAM};background:{DARK};padding:10px 30px 16px;border-radius:16px;box-shadow:0 0 0 3px {CREAM}, 0 14px 30px rgba(0,0,0,.45)",
                   "hand": f"font:400 {size}px/0.92 'Caveat Brush',cursive;color:{CREAM};-webkit-text-stroke:{max(12, size // 9)}px {DARK};paint-order:stroke fill;padding:0 12px"}[st]
            rows = "".join(f'<div style="margin-top:{0 if i == 0 else (4 if st == "hand" else 14)}px"><div id="hk{i}" style="display:inline-block;white-space:nowrap;{css}">{" ".join(word(w) for w in l)}</div></div>' for i, l in enumerate(lines))
            ov.append(f'<div id="hk" style="{band}{";padding-top:26px" if st == "hand" else ""}">{rows}</div>')
            nl = len(lines)
        for i in range(nl):
            rot = 0 if st == "card" else [-2, 1.5, -1][i % 3]
            tl.append(f'tl.fromTo("#hk{i}", {{ scale: 1.06, rotation: {rot * 2} }}, {{ scale: 1, rotation: {rot}, duration: 0.42, ease: "back.out(2.2)" }}, {r3(0.02 + i * 0.07)});')
            tl.append(f'tl.to("#hk{i}", {{ y: -40, opacity: 0, duration: 0.22, ease: "power2.in" }}, {r3(hold + i * 0.04)});')
        hold += 0.2
    title = c.get("title") or ""
    cta = c.get("cta", plan.get("cta")) or None
    cta_d = min(D * 0.3, (cta or {}).get("dur", 2.6)) if cta else 0
    if title:
        ov.append(f'<div id="tt" style="{band};opacity:0"><div style="display:inline-flex;align-items:center;gap:16px;padding:12px 30px 13px 16px;border-radius:999px;background:{CREAM};box-shadow:0 10px 24px rgba(0,0,0,.35)">'
                  f'<img src="assets/brand/atlabs-mark.png" alt="" style="width:44px;height:44px;border-radius:10px"><span style="font:800 34px/1.1 \'Hanken Grotesk\',sans-serif;color:{INK};white-space:nowrap">{esc(title)}</span></div>'
                  f'<div style="margin:18px auto 0;width:420px;height:8px;border-radius:4px;background:rgba(150,140,128,.55);overflow:hidden"><div id="pg" style="width:420px;height:8px;border-radius:4px;background:{MUSTARD};transform-origin:0 50%"></div></div></div>')
        tl.append(f'tl.fromTo("#tt", {{ opacity: 0, y: -18 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, {r3(hold)});')
        tl.append(f'tl.fromTo("#pg", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {D}, ease: "none" }}, 0);')
        if cta: tl.append(f'tl.to("#tt", {{ opacity: 0, y: -18, duration: 0.2, ease: "power2.in" }}, {r3(D - cta_d - 0.1)});')
    if cta:
        sub = f'<div style="font:600 28px/1.2 \'Hanken Grotesk\',sans-serif;color:#6B6158;margin-top:6px">{esc(cta["sub"])}</div>' if cta.get("sub") else ""
        ov.append(f'<div id="cta" style="{band};opacity:0"><div style="display:inline-flex;align-items:center;gap:20px;padding:20px 32px 22px 22px;border-radius:28px;background:{CREAM};box-shadow:0 18px 40px rgba(30,18,10,.35);text-align:left">'
                  f'<div style="flex:none;width:76px;height:76px;border-radius:16px;background:url(assets/brand/atlabs-mark.png) center/cover"></div><div><div style="font:800 40px/1.1 \'Hanken Grotesk\',sans-serif;color:{INK}">{esc(cta.get("text", "Full tutorial on YouTube"))}</div>{sub}</div></div></div>')
        tl.append(f'tl.fromTo("#cta", {{ opacity: 0, y: 30, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.8)" }}, {r3(D - cta_d)});')
    html.append(f'<div id="ov" style="position:absolute;inset:0;z-index:5;pointer-events:none">{"".join(ov)}</div>')
    # 6. captions
    cp = c["captions"]; cs = cp["style"]; caps = []
    if cs != "none" and ws:
        if cs not in CAP_STYLES: sys.exit(f"{cid}: caption style {cs!r}: choose one of {', '.join(CAP_STYLES)} or none")
        maxN = cp.get("max", {"pop": 3, "box": 3, "karaoke": 5, "hand": 2}[cs]); size = cp.get("size", {"pop": 76, "box": 70, "karaoke": 54, "hand": 116}[cs])
        accent = cp.get("accent", MUSTARD); pad = 44 if cs == "hand" else 6      # room for the tilt
        capL = SAFE["left"] + pad; capW = SAFE["railRight"] - SAFE["left"] - 2 * pad; cb = H - cp.get("bottom", SAFE["bottom"] - (64 if cs == "hand" else 34))
        emph = {norm(w) for w in (c.get("emph") or [])}
        groups, g = [], []
        for k, w in enumerate(ws):
            g.append(k)
            gap = ws[k + 1][1] - w[2] if k < len(ws) - 1 else 9
            held = (ws[k + 1][1] if k < len(ws) - 1 else w[2]) - ws[g[0]][1]
            chars = sum(len(ws[i][0]) for i in g)
            if (len(g) >= maxN and (held >= 0.4 or len(g) >= maxN + 1)) or re.search(r"[.,!?;:][\"')]?$", w[0]) or gap > 0.35 or chars > {"karaoke": 30, "hand": 14}.get(cs, 18): groups.append(g); g = []
        if g: groups.append(g)
        show = (lambda t: re.sub(r"^[\"'(]+|[\"').,;:]+$", "", t)) if cs != "karaoke" else (lambda t: t)
        base = {"pop": f"font:800 {size}px/1.04 'Hanken Grotesk',sans-serif;text-transform:uppercase;color:#fff;-webkit-text-stroke:{max(10, size // 7)}px {DARK};paint-order:stroke fill",
                "box": f"font:800 {size}px/1.2 'Hanken Grotesk',sans-serif;text-transform:uppercase;color:#fff;-webkit-text-stroke:{max(8, size // 9)}px {DARK};paint-order:stroke fill",
                "karaoke": f"font:800 {size}px/1.22 'Hanken Grotesk',sans-serif;color:#A79E93",
                "hand": f"font:400 {size}px/0.9 'Caveat Brush',cursive;color:{CREAM};-webkit-text-stroke:{max(14, size // 8)}px {DARK};paint-order:stroke fill"}[cs]
        for gi, gr in enumerate(groups):
            t0 = r3(max(0, ws[gr[0]][1] - 0.04)); nxt = groups[gi + 1] if gi + 1 < len(groups) else None
            t1 = r3(min(D - 0.02, max(0, ws[nxt[0]][1] - 0.04) if nxt else ws[gr[-1]][2] + 0.35))
            if t1 - t0 < 0.08: continue
            wsp = []
            for j, k in enumerate(gr):
                boxb = f'<i id="c{gi}b{j}" style="position:absolute;left:-12px;right:-12px;top:4px;bottom:0;border-radius:14px;background:{BRICK};opacity:0"></i>' if cs == "box" else ""
                col = f"color:#FF8A5C;" if norm(ws[k][0]) in emph and cs != "karaoke" else ""
                wsp.append(f'<span id="c{gi}w{j}" style="display:inline-block;position:relative;z-index:0;{col}">{boxb}<b style="position:relative;font-weight:inherit">{esc(show(ws[k][0]))}</b></span>')
            inner = " ".join(wsp)
            if cs == "karaoke": inner = f'<span style="display:inline-block;padding:14px 30px 18px;border-radius:22px;background:rgba(24,18,14,.84)">{inner}</span>'
            caps.append(f'<div id="c{gi}" style="position:absolute;left:{capL}px;width:{capW}px;bottom:{cb}px;text-align:center;opacity:0;{base}">{inner}</div>')
            rot = [-3, 2.5][gi % 2] if cs == "hand" else 0
            tl.append(f'tl.fromTo("#c{gi}", {{ opacity: 0, scale: 0.84, y: 8, rotation: {rot} }}, {{ opacity: 1, scale: 1, y: 0, rotation: {rot}, duration: 0.13, ease: "back.out(2.4)" }}, {t0});')
            tl.append(f'tl.set("#c{gi}", {{ opacity: 0 }}, {t1});')
            for j, k in enumerate(gr):
                tw = r3(ws[k][1]); tn = r3(ws[gr[j + 1]][1]) if j < len(gr) - 1 else None
                isE = norm(ws[k][0]) in emph
                if cs == "box":
                    tl.append(f'tl.set("#c{gi}b{j}", {{ opacity: 1 }}, {tw});')
                    if tn: tl.append(f'tl.set("#c{gi}b{j}", {{ opacity: 0 }}, {tn});')
                elif cs == "karaoke":
                    tl.append(f'tl.set("#c{gi}w{j}", {{ color: "{accent}" }}, {tw});')
                    if tn: tl.append(f'tl.set("#c{gi}w{j}", {{ color: "#fff" }}, {tn});')
                else:
                    tl.append(f'tl.set("#c{gi}w{j}", {{ color: "{accent}", scale: 1.1 }}, {tw});')
                    if tn: tl.append(f'tl.set("#c{gi}w{j}", {{ color: "{"#FF8A5C" if isE else ("#fff" if cs == "pop" else CREAM)}", scale: 1 }}, {tn});')
    html.append(f'<div id="caps" style="position:absolute;inset:0;z-index:6;pointer-events:none">{"".join(caps)}</div>')
    sfx = hk.get("sfx")
    if sfx:
        sf = next((p for p in (f"{P}/assets/sfx/{sfx}.mp3", f"{TPL}/sfx/{sfx}.mp3") if os.path.exists(p)), None)
        if not sf: sys.exit(f"{cid}: no sound called {sfx} in assets/sfx")
        os.makedirs(f"{A}/sfx", exist_ok=True); shutil.copy(sf, f"{A}/sfx/{sfx}.mp3")
        html.append(f'<audio id="hooksfx" src="assets/sfx/{sfx}.mp3" data-start="0" data-duration="{r3(min(D, dur(sf)))}" data-track-index="5" data-volume="{hk.get("sfxVol", 0.5)}"></audio>')
    BG = "radial-gradient(120% 70% at 50% 38%, #3B332C 0%, #1D1A17 72%)" if dark else f"{PAPER} url(assets/img/paper.jpg) center/cover"
    page = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {DARK if dark else PAPER}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      i {{ font-style: normal; }}
      @font-face {{ font-family: "Hanken Grotesk"; src: url("assets/fonts/hanken-var.woff2") format("woff2"); font-weight: 400 800; }}
      @font-face {{ font-family: "Caveat Brush"; src: url("assets/fonts/caveat-brush.woff2") format("woff2"); font-weight: 400; }}
      @font-face {{ font-family: "EB Garamond"; src: url("assets/fonts/ebgaramond-italic.ttf") format("truetype"); font-weight: 400 800; font-style: italic; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="short" data-start="0" data-duration="{D}" data-width="{W}" data-height="{H}">
      <div id="bg" class="clip" data-start="0" data-duration="{D}" data-track-index="0" style="position:absolute;inset:0;z-index:0;background:{BG}"></div>
      {chr(10).join("      " + h for h in html).strip()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + t for t in tl).strip()}
      tl.set({{}}, {{}}, {D});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["short"] = tl;
    </script>
  </body>
</html>
"""
    open(f"{d}/index.html", "w").write(page)
    json.dump({"id": f"short-{cid}", "name": f"short-{cid}", "createdAt": "2026-01-01T00:00:00.000Z"}, open(f"{d}/meta.json", "w"))
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}, "authoringSkill": "hyperframes"}, open(f"{d}/hyperframes.json", "w"), indent=1)
    json.dump({"id": cid, "seconds": D, "hook": hk.get("text", ""), "hook_style": hk.get("style") if hk.get("text") else None, "captions": cs, "words": len(ws), "match": wj.get("match"), "views": [v if isinstance(v, str) else v for _, v in vk]}, open(f"{d}/built.json", "w"), indent=1)
    m = wj.get("match")
    print(f"  {cid:<14} {D:5.1f}s  hook: {hk.get('style') if hk.get('text') else '-':<5} captions: {cs:<8} words: {len(ws)}{'' if m is None else f' (script match {m:.0%})'}   views: {' → '.join(v if isinstance(v, str) else str(v[0]) + '*' for _, v in vk)}")
    return d

if cmd == "build":
    V = source(plan); EP = load(f"{P}/episode.json", {}) or {}; cs = clips()
    if not cs: sys.exit("the plan has no clips yet (shorts/plan.json, format in references/shorts.md)")
    print(f"from {os.path.relpath(V, P)}")
    dirs = [build_clip(c, V, EP) for c in cs]
    if opt("--check", flag=True):
        for d in dirs:
            r = subprocess.run(["npx", "--yes", HF, "check", "--json"], cwd=d, capture_output=True, text=True, env=ENV)
            try: j = json.loads(r.stdout); bad = [f for k in ("lint", "runtime", "layout", "motion", "contrast") for f in (j.get(k) or {}).get("findings", []) if f.get("severity") in ("error", "warning") and f.get("code") not in QUIET]
            except Exception: j = None; bad = [{"severity": "error", "message": (r.stderr or r.stdout)[-400:]}]
            print(f"  check {os.path.basename(d)}: {'ok' if j and j.get('ok') and not bad else str(len(bad)) + ' finding(s)'}")
            for f in bad[:8]: print(f"      {f.get('severity')}: {(f.get('code') or f.get('rule') or '')} {(f.get('message') or '')[:200]}")
    print(f"\nLook before rendering:  cd {os.path.relpath(dirs[0], os.getcwd())} && npx --yes {HF} snapshot --at 0,1.5,4 --no-end -o snaps\nThen:  shorts.py render --project {P}")
    sys.exit(0)

# ---------------------------------------------------------------- render
if cmd == "render":
    os.makedirs(OUT, exist_ok=True)
    for c in clips():
        d = f"{S}/{c['id']}"; out = f"{OUT}/{c['id']}.mp4"
        if not os.path.exists(f"{d}/index.html"): sys.exit(f"{c['id']} is not built yet: shorts.py build")
        print(f"rendering {c['id']} …", flush=True)
        r = subprocess.run(["nice", "-n", "10", "npx", "--yes", HF, "render", "--workers", "1", "-o", out], cwd=d, capture_output=True, text=True, env=ENV)
        if r.returncode or not os.path.exists(out): sys.exit(f"render failed for {c['id']}:\n{(r.stderr or r.stdout)[-1500:]}")
        m = run(sys.executable, "-I", f"{HERE}/master.py", out)
        if os.path.getsize(out) * 8 / dur(out) > 9e6:          # grainy footage scaled up renders heavy: bring it to a size that uploads from a phone
            tmp = out[:-4] + ".small-tmp.mp4"
            run("ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", tmp, check=True); os.replace(tmp, out)
        print(f"  {out}   {m.stdout.strip().splitlines()[-1] if m.stdout.strip() else m.stderr.strip()[-200:]}")
    print(f"\nNow:  shorts.py check --project {P}")
    sys.exit(0)

# ---------------------------------------------------------------- check
if cmd == "check":
    bad = 0
    for c in clips():
        f = f"{OUT}/{c['id']}.mp4"; d = f"{S}/{c['id']}"; probs = []
        if not os.path.exists(f): print(f"  {c['id']}: not rendered yet"); bad += 1; continue
        pr = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration,size", "-of", "json", f, check=True).stdout)
        vs = next(s for s in pr["streams"] if s["codec_type"] == "video"); D = float(pr["format"]["duration"]); limit = c.get("max", plan.get("max", 60))
        if (vs["width"], vs["height"]) != (W, H): probs.append(f"size is {vs['width']}x{vs['height']}, not {W}x{H}")
        if not any(s["codec_type"] == "audio" for s in pr["streams"]): probs.append("no sound")
        if D > limit: probs.append(f"{D:.1f} s is over the {limit} s limit")
        if D < 6: probs.append(f"only {D:.1f} s long")
        L = lufs(f)
        if abs(L + 14) > 1.2: probs.append(f"loudness {L} LUFS (target -14)")
        bl = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", run("ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-").stderr)
        if bl: probs.append(f"black picture at {', '.join(s + '-' + e for s, e in bl[:3])} s")
        want = [norm(w[0]) for w in (load(f"{d}/words.json", {}) or {}).get("words", []) if norm(w[0])]
        got = [x[1] for x in heard(f)]
        if want:
            import difflib
            ratio = difflib.SequenceMatcher(None, want, got, autojunk=False).ratio()
            if ratio < 0.9: probs.append(f"the words heard match the captions only {ratio:.0%}: listen to it")
        # the safe-zone sheet: five frames with the covered areas in red and the caption area outlined
        s = 360 / W; tmp = tempfile.mkdtemp(); fs = []
        top, bot, lf, rt, ry, rr = (int(SAFE[k] * s) for k in ("top", "bottom", "left", "right", "railY", "railRight"))
        boxes = (f"drawbox=x=0:y=0:w=360:h={top}:c=red@0.24:t=fill,drawbox=x=0:y={bot}:w=360:h={640 - bot}:c=red@0.24:t=fill,"
                 f"drawbox=x=0:y={top}:w={lf}:h={bot - top}:c=red@0.24:t=fill,drawbox=x={rt}:y={top}:w={360 - rt}:h={ry - top}:c=red@0.24:t=fill,"
                 f"drawbox=x={rr}:y={ry}:w={360 - rr}:h={bot - ry}:c=red@0.24:t=fill")
        times = [0, 1.2, D * 0.35, D * 0.6, max(0, D - 0.6)]
        for k, t in enumerate(times):
            run("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", f"scale=360:640,{boxes}", f"{tmp}/{k}.png", check=True); fs.append(f"{tmp}/{k}.png")
        sheet = f"{OUT}/{c['id']}_guides.jpg"
        run("ffmpeg", "-v", "error", "-y", *sum((["-i", x] for x in fs), []), "-filter_complex", f"{''.join(f'[{i}:v]' for i in range(5))}hstack=inputs=5", "-frames:v", "1", "-q:v", "3", sheet, check=True)
        shutil.rmtree(tmp, ignore_errors=True)
        probs = [p for p in probs if p]
        print(f"  {'ok ' if not probs else '!! '} {c['id']:<14} {D:5.1f}s  {L} LUFS  {int(pr['format']['size']) / 1e6:.1f} MB   {sheet}")
        for p in probs: print(f"        {p}"); bad += 1
    print("\nOpen every guides sheet: no word of ours may sit in a red area (the apps cover those with their own bars, captions and buttons;\nthe picture may run under them). The first picture is the cover: it must show the hook, not a blank frame.")
    sys.exit(1 if bad else 0)

# ---------------------------------------------------------------- kit
if cmd == "kit":
    os.makedirs(OUT, exist_ok=True); EP = load(f"{P}/episode.json", {}) or {}
    host = (EP.get("host") or {}).get("name") or plan.get("host"); L = ["# Shorts: what to post\n"]
    L.append("Upload each file by hand. Turn on the AI / altered-content label on every platform" + (f", because {host} is an AI host" if host else "") + ".\n")
    for c in clips():
        b = load(f"{S}/{c['id']}/built.json", {}) or {}; ws = (load(f"{S}/{c['id']}/words.json", {}) or {}).get("words", [])
        said = " ".join(w[0] for w in ws)
        tags = c.get("tags") or plan.get("tags") or ["#aivideo", "#aitools", "#atlabs"]
        L += [f"## {c['id']}  ({b.get('seconds', '?')} s) — `shorts/out/{c['id']}.mp4`\n",
              f"**Title:** {c.get('post_title') or c.get('title') or (c['hook'].get('text', '').replace('*', '').replace('|', ' '))}\n",
              f"**Caption:** {c.get('caption') or ''}".rstrip() + (f" {host} is the Atlabs AI host." if host else "") + f" Full tutorial: {plan.get('link', '<link to the long video>')}\n",
              f"**Tags:** {' '.join(tags)}\n", f"**Says:** {said}\n"]
    open(f"{OUT}/kit.md", "w").write("\n".join(L)); print(f"{OUT}/kit.md")
    sys.exit(0)

# ---------------------------------------------------------------- clean
if cmd == "clean":
    n = 0
    for d in glob.glob(f"{S}/*/assets"):
        for f in glob.glob(f"{d}/src.*"): n += os.path.getsize(f); os.remove(f)
    for f in glob.glob(f"{S}/*/cut.json"): os.remove(f)
    print(f"removed the working cuts ({n / 1e6:.0f} MB). The finished clips in shorts/out stay; build again to change one.")
