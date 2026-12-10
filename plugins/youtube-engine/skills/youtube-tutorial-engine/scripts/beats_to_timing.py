#!/usr/bin/env python3
# Estimated word timings from the script alone, so the silent animatic builds before any voice is paid for.
# usage: beats_to_timing.py [--project DIR] [--wps 3.05] [--all]
#   reads vo/beats.txt, writes timing.json for beats that have no real timing yet (--all overwrites real ones too).
#   --wps is words per second of the finished voice files, pauses included. Riley at 1.15x measures 3.05 (847 words in 278.5 s).
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, read_beats, norm, load
P, a = project()
wps = float(a[a.index("--wps") + 1]) if "--wps" in a else 3.05
beats = read_beats(f"{P}/vo/beats.txt"); ids = {b for b, _ in beats}
T = {k: v for k, v in load(f"{P}/timing.json", {}).items() if k in ids or not v.get("estimated")}     # drop estimates of beats that left the script
total = n = 0
for b, text in beats:
    toks = [x for x in text.split() if norm(x)]; n += len(toks)
    if b in T and not T[b].get("estimated") and "--all" not in a: total += T[b]["dur"]; continue
    raw = [(max(0.10, min(0.55, len(norm(t)) * 0.05 + 0.06)), 0.22 if t[-1] in ".!?" else 0.10 if t[-1] in ",;:" else 0.0) for t in toks]
    lead, tail = 0.15, 0.2
    dur = max(1.0, len(toks) / wps)                                      # the beat lasts words ÷ wps; word lengths and pauses are scaled to fit
    k = (dur - lead - tail) / max(1e-6, sum(d + g for d, g in raw))
    t = lead; out = []
    for tok, (d, g) in zip(toks, raw):
        out.append([norm(tok), round(t, 3), round(t + d * k, 3)]); t += (d + g) * k
    T[b] = {"dur": round(dur, 3), "text": text, "words": out, "estimated": True}; total += dur
json.dump(T, open(f"{P}/timing.json", "w"))
mm = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
print(f"timing.json: {len(beats)} beats, {n} spoken words, about {total:.0f} s of voice ({mm(total)}) at {n / max(1, total):.2f} words per second.")
EP = load(f"{P}/episode.json", {}); seq = EP.get("seq") or []; pad = EP.get("pad") or {}
if ids and ids <= {s for s in seq if isinstance(s, str)}:                 # the order is this script's: add up what the build will add up
    extra = sum((EP.get("trailer") or {}).get("dur", 0) if s.get("trailer") else s["to"] - s["from"] if s.get("film") else s.get("end", 0) for s in seq if isinstance(s, dict))
    full = sum(T[s]["dur"] + pad.get(s, 0) for s in seq if isinstance(s, str) and s in T) + extra
    print(f"Finished video by this project's own order (episode.json: voice + {extra:.0f} s of trailer, film inserts and end card): about {mm(full)}. Compare THIS with the target length; node build/build.mjs prints the same total.")
    print(f"  (planning rule before an order exists: 154 spoken words per minute would give {mm(n / 154 * 60)})")
else:
    print(f"Finished video by the planning rule (154 spoken words per minute, which assumes a 15 s trailer and a few film inserts): about {mm(n / 154 * 60)}. Once episode.json \"seq\" lists these beats, this script adds up the real order instead.")
print("Estimated beats are marked \"estimated\": true; vo_prep.py replaces them with real timings.")
