#!/usr/bin/env python3
# After the final build: chapters for the description, an .srt for YouTube captions, and the transcript of what is actually spoken.
# usage: publish_kit.py [--project DIR] [--listen <the rendered video>]
#   writes publish/chapters.txt, publish/captions.srt, publish/transcript.txt (every spoken line with its beat and time)
#   --listen: transcribes the trailer and film-insert spans of the render and writes what it heard, timed, to publish/film_lines.heard.txt.
#             Check those lines against the film's screenplay, then copy the right ones into publish/film_lines.txt and run again.
#   Chapter names: episode.json "chapters": { "intro": "…", "names": ["…", …], "outro": "…" } (defaults: Intro, the step names, Wrap-up).
#   Lines spoken in the trailer or in film inserts are not in the voice timings. Add them in publish/film_lines.txt, one per line:
#       0:03.2-0:05.0|Nothing exciting ever happened in Barnacle Bay.        (times in the finished video)
import difflib, functools, json, math, os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, load, norm

P, ARGS = project()
EP = load(f"{P}/episode.json"); T = load(f"{P}/timing.json", {}); HT = load(f"{P}/host_timing.json", {}); beats = load(f"{P}/build/beats.json")
if not beats: sys.exit("build/beats.json is missing: run node build/build.mjs first (the build writes it).")
B = {b["id"]: b for b in beats}; END = beats[-1]["start"] + beats[-1]["dur"]; os.makedirs(f"{P}/publish", exist_ok=True)
tm_of = lambda bid: HT.get(bid) or T.get(bid)
mmss = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
def ts(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
def spoken_at(bid):                                   # the second in which the beat's first word is spoken
    tm = tm_of(bid); return B[bid]["start"] + (tm["words"][0][1] if tm and tm.get("words") else 0)

# ---- chapters
st = EP.get("steps") or {}; cn = EP.get("chapters") or {}
names = cn.get("names") or st.get("names") or []
ch = [(0, cn.get("intro", "Intro"))]
for bid, num in sorted((st.get("first") or {}).items(), key=lambda kv: kv[1]):
    if bid in B and 1 <= num <= len(names): ch.append((spoken_at(bid), names[num - 1]))
    elif bid not in B: print(f"  ! chapter for step {num}: beat {bid} is not in the build")
    else: print(f"  ! step {num} has no name (episode.json \"chapters\".names or \"steps\".names has {len(names)}): its chapter was left out")
if st.get("end") in B:
    e = B[st["end"]]
    nxt = next((b for b in beats if b["start"] >= e["start"] + e["dur"] - 0.01 and tm_of(b["id"])), None)
    if nxt: ch.append((spoken_at(nxt["id"]), cn.get("outro", "Wrap-up")))
kept = []
for c in sorted(ch):                                  # YouTube: first chapter at 0:00, at least three, each 10 s or longer
    if not kept or c[0] - kept[-1][0] >= 10: kept.append(c)
open(f"{P}/publish/chapters.txt", "w").write("\n".join(f"{mmss(t)} {n}" for t, n in kept) + "\n")

# ---- captions: the script's own words and punctuation, timed from the word timings; words the recogniser heard differently share the gap they left
def word_times(tm, dur):
    toks = [x for x in tm["text"].split() if norm(x)]; ws = tm["words"]; out = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(w[0]) for w in ws], autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            for i in range(a1 - a0): out[a0 + i] = [ws[b0 + i][1], max(ws[b0 + i][2], ws[b0 + i][1] + 0.05)]
        elif a1 > a0 and b1 > b0:
            t0, t1 = ws[b0][1], max(ws[b1 - 1][2], ws[b0][1] + 0.05); k = a1 - a0
            for i in range(k): out[a0 + i] = [t0 + (t1 - t0) * i / k, t0 + (t1 - t0) * (i + 1) / k]
    missing = sum(1 for x in out if x is None); i = 0
    while i < len(out):
        if out[i] is None:
            j = i
            while j < len(out) and out[j] is None: j += 1
            lo = out[i - 1][1] if i else 0.0; hi = out[j][0] if j < len(out) else dur
            if i == 0 and j < len(out): lo = hi = out[j][0]
            hi = max(hi, lo)
            for k in range(i, j): out[k] = [lo + (hi - lo) * (k - i) / (j - i), lo + (hi - lo) * (k - i + 1) / (j - i)]
            i = j
        else: i += 1
    return toks, out, missing
MAXL = 42
ends = lambda tok: tok.rstrip("\"')”’")[-1:] in ".!?"
def split_sentence(toks):                             # lines of at most MAXL characters: even lengths, breaks after commas preferred, no one-word leftovers
    text = " ".join(toks)
    if len(text) <= MAXL: return [list(range(len(toks)))]
    L = [len(t) for t in toks]; ln = lambda i, j: sum(L[i:j]) + (j - i - 1)
    for n in range(math.ceil(len(text) / MAXL), len(toks) + 1):
        target = len(text) / n
        @functools.lru_cache(None)
        def best(i, k):
            if k == 1:
                l = ln(i, len(toks)); return (math.inf, ()) if l > MAXL else ((l - target) ** 2 + (400 if len(toks) - i == 1 else 0), ())
            res = (math.inf, ())
            for j in range(i + 1, len(toks) - k + 2):
                l = ln(i, j)
                if l > MAXL: break
                c = (l - target) ** 2 + (400 if j - i == 1 else 0) - (150 if toks[j - 1][-1] in ",:;" else 0); r = best(j, k - 1)
                if c + r[0] < res[0]: res = (c + r[0], (j,) + r[1])
            return res
        cost, cuts = best(0, n)
        if cost < math.inf:
            idx = [0, *cuts, len(toks)]; return [list(range(idx[q], idx[q + 1])) for q in range(len(idx) - 1)]
    return [[i] for i in range(len(toks))]
cues, full, silent, interp = [], [], [], []
when = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
for b in beats:
    tm = tm_of(b["id"])
    if not tm or not tm.get("words"):
        if b["id"] != "END" and b["dur"] > 1.5: silent.append(b)
        continue
    toks, wt, miss = word_times(tm, b["dur"]); full.append((b["start"] + wt[0][0], f"[{mmss(b['start'] + wt[0][0])} · {b['id']}{' · on camera' if b.get('cam') else ''}]\n{tm['text']}"))
    if miss:
        heard = {norm(w[0]) for w in tm["words"]}; interp.append((b["id"], [t for t in toks if norm(t) not in heard][:6] or [f"{miss} word(s)"]))
    sents, g = [], []
    for k in range(len(toks)):
        g.append(k)
        if ends(toks[k]) or k == len(toks) - 1: sents.append(g); g = []
    lines = [[s[i] for i in part] for s in sents for part in split_sentence([toks[i] for i in s])]
    merged = []
    for l in lines:                                   # a very short sentence joins the line before it when both fit and no real pause separates them
        if merged and wt[l[-1]][1] - wt[l[0]][0] < 0.9 and len(" ".join(toks[i] for i in merged[-1] + l)) <= MAXL and wt[l[0]][0] - wt[merged[-1][-1]][1] < 0.45 and ends(toks[merged[-1][-1]]): merged[-1] = merged[-1] + l
        else: merged.append(l)
    for l in merged: cues.append([b["start"] + wt[l[0]][0], min(b["start"] + wt[l[-1]][1] + 0.25, b["start"] + b["dur"] + 0.2), " ".join(toks[i] for i in l)])
def sec(s):
    p = s.strip().split(":"); return float(p[-1]) + (int(p[-2]) * 60 if len(p) > 1 else 0)
extra = 0
if os.path.exists(f"{P}/publish/film_lines.txt"):
    for ln, l in enumerate(open(f"{P}/publish/film_lines.txt").read().splitlines(), 1):
        if not l.strip() or l.startswith("#"): continue
        try:
            span, text = l.split("|", 1); a, z = span.split("-"); a, z = sec(a), sec(z)
            if not text.strip() or z <= a: raise ValueError
        except ValueError:
            print(f"  ! publish/film_lines.txt line {ln} was skipped (it must read  0:03.2-0:05.0|the line ): {l.strip()[:70]}"); continue
        cues.append([a, z, text.strip()]); full.append((a, f"[{mmss(a)} · film or trailer]\n{text.strip()}")); extra += 1
cues.sort(key=lambda c: c[0])
for i in range(len(cues) - 1):                        # where a line gets too little time, share the span with the next line by length
    c, n = cues[i], cues[i + 1]; room = n[0] - 0.04 - c[0]
    if n[0] - c[1] < 0.5 and (room < 0.8 or len(c[2]) / max(room, 0.01) > 25):
        cut = c[0] + (n[1] - 0.25 - c[0]) * len(c[2]) / (len(c[2]) + len(n[2]))
        if cut > n[0]: n[0] = min(cut, n[0] + 0.6)
for i, c in enumerate(cues):                          # at least a second on screen and about 20 characters a second where there is room; never into the next line
    nxt = cues[i + 1][0] - 0.04 if i + 1 < len(cues) else END
    c[1] = max(c[0] + 0.3, min(max(c[1], c[0] + max(1.0, len(c[2]) / 20)), nxt))
open(f"{P}/publish/captions.srt", "w").write("\n".join(f"{i + 1}\n{ts(a)} --> {ts(z)}\n{t}\n" for i, (a, z, t) in enumerate(cues)))
open(f"{P}/publish/transcript.txt", "w").write("\n\n".join(x for _, x in sorted(full)) + "\n")
print(f"publish/chapters.txt ({len(kept)} chapters{'' if len(kept) >= 3 else ': YouTube needs at least 3, add step names in episode.json'}), publish/captions.srt ({len(cues)} cues, {extra} from film_lines.txt), publish/transcript.txt")
if interp: print("  words timed by interpolation (heard differently, usually numbers; the text is still the script's, spot-check these captions): " + "; ".join(f"{b}: {' '.join(w)}" for b, w in interp))
short = [c for c in cues if c[1] - c[0] < 1.0]; fast = [c for c in cues if len(c[2]) / max(0.01, c[1] - c[0]) > 21]
if short or fast: print(f"  {len(short)} cue(s) under one second and {len(fast)} over 21 characters a second (the next line starts too soon to give them more). Shortest: " + "; ".join(f"{mmss(c[0])} \"{c[2]}\" {c[1] - c[0]:.2f} s" for c in sorted(short, key=lambda c: c[1] - c[0])[:3]))
empty = [b for b in silent if not any(b["start"] - 0.2 <= c[0] <= b["start"] + b["dur"] for c in cues)]
if "--listen" in ARGS:
    from ytlib import whisper_words, run
    import tempfile
    src = os.path.join(P, ARGS[ARGS.index("--listen") + 1]) if not os.path.isabs(ARGS[ARGS.index("--listen") + 1]) else ARGS[ARGS.index("--listen") + 1]
    if not os.path.exists(src): sys.exit(f"--listen: no such file {src}")
    out = ["# What was heard in the trailer and film-insert spans of " + os.path.basename(src) + ". A recogniser wrote this: check every line against the film's",
           "# screenplay (names and odd words come out wrong), then copy the right lines into publish/film_lines.txt and run publish_kit.py again."]
    for b in silent:
        d = tempfile.mkdtemp(); seg = os.path.join(d, "s.wav"); run("ffmpeg", "-v", "error", "-y", "-ss", b["start"], "-t", b["dur"], "-i", src, "-vn", "-ar", "16000", "-ac", "1", seg, check=True)
        ws = whisper_words(seg); out.append(f"# {mmss(b['start'])}–{mmss(b['start'] + b['dur'])}  {b['id']}" + ("" if ws else "   (no speech heard)")); g = []
        for i, w in enumerate(ws):
            g.append(w)
            if i == len(ws) - 1 or ws[i + 1][1] - w[2] > 0.45 or len(" ".join(x[0] for x in g)) > 42:
                out.append(f"{when(b['start'] + g[0][1])}-{when(b['start'] + g[-1][2] + 0.2)}|{' '.join(x[0] for x in g)}"); g = []
    open(f"{P}/publish/film_lines.heard.txt", "w").write("\n".join(out) + "\n"); print(f"  publish/film_lines.heard.txt: what was heard in {len(silent)} span(s). Check it, then copy lines into publish/film_lines.txt.")
if empty:
    print("  ! no captions for these spans (trailer or film inserts). If anyone speaks there, the captions are incomplete:")
    for b in empty: print(f"      {mmss(b['start'])}–{mmss(b['start'] + b['dur'])}  {b['id']}")
    print("    to fill them: publish_kit.py --listen <the rendered video> writes what is heard there with times; check it against the screenplay and copy the lines into publish/film_lines.txt")
print("  transcript.txt is what is spoken in the cut, with each beat's time: write titles and the description from it, not from an older SCRIPT.md.")
