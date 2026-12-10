#!/usr/bin/env python3
# Voice files → per-beat wavs in assets/vo/ and word timings in timing.json.
#   vo_prep.py [--project DIR] take  <raw take .mp3/.wav> [--speed 1.15]   one long take of the whole script (beats separated by [long pause]); cut at the silences
#   vo_prep.py [--project DIR] beat  <id> <raw .mp3/.wav>  [--speed 1.15]   one line (a replacement, or per-beat generation)
#   vo_prep.py [--project DIR] beats <folder of id.mp3/.wav> [--speed 1.15] every beat recorded separately
# Needs ffmpeg and whisper.cpp. Write numbers as words in vo/beats.txt so the voice says them as you expect (the recogniser hears digits; those words are timed by interpolation).
import difflib, json, os, statistics, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, read_beats, norm, load, run, dur, lufs, whisper_words, silences, align, speech_end, settle

P, a = project()
speed = float(a[a.index("--speed") + 1]) if "--speed" in a else 1.15
if "--speed" in a: i = a.index("--speed"); del a[i:i + 2]
if not a: sys.exit(__doc__ or "usage: vo_prep.py take|beat|beats …")
beats = read_beats(f"{P}/vo/beats.txt"); TXT = dict(beats); B = [b for b, _ in beats]
os.makedirs(f"{P}/assets/vo", exist_ok=True)
T = load(f"{P}/timing.json", {})
tempo = f"atempo={speed}," if abs(speed - 1) > 1e-3 else ""
VOICE_LUFS = -15.0          # the level every guide assumes for the voice (music sits about 20 dB under it); generated voices arrive near -19
LIMIT = "alimiter=limit=0.84:attack=2:release=40:level=false"      # keeps peaks under about -1.5 dBFS after the gain

def level_to(path, target=VOICE_LUFS):
    g = target - lufs(path); tmp = path + ".tmp.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", path, "-af", f"volume={g:.2f}dB,{LIMIT}", "-ar", "48000", tmp, check=True); os.replace(tmp, path)
    return g

def one(b, raw, level=None):
    out = f"{P}/assets/vo/{b}.wav"
    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    run("ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"{tempo}{trim},adelay=200:all=1,apad=pad_dur=0.14", "-ar", "48000", "-ac", "1", out, check=True)
    level_to(out, level if level is not None else VOICE_LUFS)
    sw = [w for w in (norm(x) for x in TXT[b].split()) if w]
    tm, ratio = align(sw, whisper_words(out))
    if tm is None: sys.exit(f"{b}: whisper heard nothing in {raw}")
    d = dur(out); tm = settle(tm, speech_end(out), sw)
    T[b] = {"dur": round(d, 3), "text": TXT[b], "words": [[sw[i], round(min(tm[i][0], d), 3), round(min(tm[i][1], d), 3)] for i in range(len(sw))]}
    print(f"{b}: {T[b]['dur']} s, {len(sw)} words, {ratio:.0%} heard exactly" + ("   ← listen to this one" if ratio < 0.9 else ""))

mode = a[0]
if mode == "beat":
    b, raw = a[1], a[2]
    if b not in TXT: sys.exit(f"{b} is not in vo/beats.txt")
    done = [f"{P}/assets/vo/{x}.wav" for x in B if x != b and os.path.exists(f"{P}/assets/vo/{x}.wav")]
    one(b, raw, statistics.median(lufs(x) for x in done[:8]) if done else None)      # match the level of the neighbours
elif mode == "beats":
    for b in B:
        raw = next((f"{a[1]}/{b}{e}" for e in (".mp3", ".wav", ".m4a") if os.path.exists(f"{a[1]}/{b}{e}")), None)
        if raw: one(b, raw)
        else: print(f"{b}: no file in {a[1]}")
elif mode == "take":
    take = f"{P}/vo/take.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", a[1], "-af", f"{tempo}anull", "-ar", "48000", take, check=True)
    g = level_to(take); print(f"voice levelled to {VOICE_LUFS:.0f} LUFS ({g:+.1f} dB)")
    hyp = whisper_words(take)
    exp = [(b, w) for b, t in beats for w in (norm(x) for x in t.split()) if w]
    sm = difflib.SequenceMatcher(a=[w for _, w in exp], b=[w for w, _, _ in hyp], autojunk=False)
    m = {}
    for x, y, n in sm.get_matching_blocks():
        for k in range(n): m[x + k] = y + k
    print(f"matched {len(m)} of {len(exp)} script words (numbers and names are often heard differently: their timings are interpolated, the text stays the script's)")
    tm, _ = align([w for _, w in exp], hyp)                # a time for every script word
    sil = silences(take, -40, 0.15); total = dur(take)
    first, last = {}, {}
    for b in B:
        idx = [i for i, (bb, _) in enumerate(exp) if bb == b and i in m]
        if not idx: sys.exit(f"{b}: none of its words were heard in the take. Is the line in the recording?")
        first[b] = hyp[m[idx[0]]]; last[b] = hyp[m[idx[-1]]]
    gaps = []
    for k in range(len(B) - 1):                       # the longest silence between the last word of one beat and the first word of the next
        lo, hi = last[B[k]][1], first[B[k + 1]][2]
        c = [(s, e) for s, e in sil if e > lo and s < hi + 0.8 and s > lo - 0.8]
        if not c: print(f"  ! no pause found after {B[k]}: check that cut by ear"); c = [((lo + hi) / 2 - 0.1, (lo + hi) / 2 + 0.1)]
        gaps.append(max(c, key=lambda x: x[1] - x[0]))
    for k, b in enumerate(B):
        s0 = 0.0 if k == 0 else gaps[k - 1][1] - 0.22
        e0 = total if k == len(B) - 1 else gaps[k][0] + 0.3
        run("ffmpeg", "-v", "error", "-y", "-i", take, "-ss", f"{s0:.3f}", "-to", f"{e0:.3f}", "-af", "afade=t=in:d=0.03,areverse,afade=t=in:d=0.05,areverse", f"{P}/assets/vo/{b}.wav", check=True)
        ws = []
        for i, (bb, w) in enumerate(exp):
            if bb != b: continue
            st = min(max(0.0, tm[i][0] - s0), e0 - s0 - 0.05); en = min(max(tm[i][1] - s0, st + 0.05), e0 - s0)
            if ws and st < ws[-1][1]: st = min(ws[-1][1], en - 0.03)          # keep words in order
            ws.append([w, round(st, 3), round(en, 3)])
        miss = sum(1 for i, (bb, _) in enumerate(exp) if bb == b and i not in m)
        # Time the words again from the cut clip: in a long take the recogniser bunches the first words after a long pause
        # and stretches the last ones, and a cue on such a word lands up to a second off. Keep the take's timings if the clip hears less.
        clip = f"{P}/assets/vo/{b}.wav"; sw = [w for w, _, _ in ws]; d = e0 - s0
        tm2, r2 = align(sw, whisper_words(clip))
        if tm2 and r2 >= 1 - miss / max(1, len(ws)) - 1e-9: tmb = tm2
        else: tmb = [(x[1], x[2]) for x in ws]
        tmb = settle(tmb, speech_end(clip), sw)
        ws = [[sw[i], round(min(max(0.0, tmb[i][0]), d - 0.05), 3), round(min(max(tmb[i][1], tmb[i][0] + 0.05), d), 3)] for i in range(len(sw))]
        if miss > max(2, 0.25 * len(ws)): print(f"  ! {b}: {miss} of {len(ws)} words not heard as written: listen to this beat")
        T[b] = {"dur": round(e0 - s0, 3), "text": TXT[b], "words": ws}
    tot = sum(T[b]["dur"] for b in B); nw = len(exp)
    print(f"total voice {tot:.1f} s ({int(tot // 60)}:{int(tot % 60):02d}), {nw / tot:.2f} words/s")
else:
    sys.exit("usage: vo_prep.py take <file> | beat <id> <file> | beats <folder>")
json.dump(T, open(f"{P}/timing.json", "w"))
print("wrote timing.json and assets/vo/*.wav. Now: listen to a few cuts, then node build/build.mjs")
