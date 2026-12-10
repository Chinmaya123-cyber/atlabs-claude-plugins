#!/usr/bin/env python3
# On-camera beats must play the H3 take's OWN audio: the model re-times the voice it was given (pauses stretch, up to ~2 s late
# by the end of a 14 s take), so the separate voice wav no longer matches the lips. This extracts each take's audio, matches its
# level to the voice-over, and writes word timings on the take's clock.
#   prep_host_audio.py [--project DIR] [beat ids…]      default: every beat in episode.json "cam" that has host/h3_<id>.mp4
#   --start-after ID:WORD    start that take after the pause that follows WORD (drops an opening sentence without re-generating)
# Writes assets/host/aud_<id>.wav and host_timing.json {id: {dur, from, text, words, clip_dur, gain_db}}.
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytlib import project, load, norm, run, dur, lufs, whisper_words, silences, align, settle

P, a = project()
after = {}
while "--start-after" in a:
    i = a.index("--start-after"); k, w = a[i + 1].split(":"); after[k] = norm(w); del a[i:i + 2]
EP = load(f"{P}/episode.json"); T = load(f"{P}/timing.json", {}); HT = load(f"{P}/host_timing.json", {})
ids = a or [b for b in EP.get("cam", []) if os.path.exists(f"{P}/host/h3_{b}.mp4")]
if not ids: sys.exit("no takes found: save each H3 take as host/h3_<beat id>.mp4")
os.makedirs(f"{P}/assets/host", exist_ok=True)
for n in ids:
    src = f"{P}/host/h3_{n}.mp4"; d = dur(src)
    if n not in T: sys.exit(f"{n}: no entry in timing.json (the script line is needed to align the words)")
    ref = f"{P}/assets/vo/{n}.wav"
    gain = (lufs(ref) if os.path.exists(ref) else -16.0) - lufs(src)
    run("ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", f"highpass=f=70,volume={gain:.2f}dB,alimiter=limit=0.84:attack=2:release=40:level=false", "-ar", "48000", "-ac", "2", f"{P}/assets/host/aud_{n}.wav", check=True)
    sw = [w[0] for w in T[n]["words"]] if not T[n].get("estimated") else [w for w in (norm(x) for x in T[n]["text"].split()) if w]
    tm, ratio = align(sw, whisper_words(src))
    if tm is None: sys.exit(f"{n}: no speech heard in the take")
    sil = silences(src, -36, 0.1)
    sp_start = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0          # where speech really starts and ends
    sp_end = sil[-1][0] if sil and sil[-1][1] > d - 0.1 else d
    # the recogniser stretches the last words into the closing hold: put them back before the measured end of speech,
    # with each word as long as it is in the voice clip the take was made from
    refd = [w[2] - w[1] for w in T[n]["words"]] if not T[n].get("estimated") and len(T[n]["words"]) == len(sw) else None
    tm = settle(tm, sp_end, sw, refd)
    first, text = 0, T[n]["text"]
    if n in after:
        k = sw.index(after[n])
        pause = max((x for x in sil if tm[k][0] - 0.3 < x[0] < tm[k + 1][1] + 0.5 and x[0] > sp_start), key=lambda x: x[1] - x[0])
        start = pause[1] - 0.2; first = k + 1
        toks = [x for x in text.split() if norm(x)]; text = " ".join(toks[first:])
    else:
        start = max(0, sp_start - 0.2)
    end = min(sp_end + 0.35, d - 0.14)
    words = [[sw[i], round(max(0, tm[i][0] - start), 3), round(max(0.05, tm[i][1] - start), 3)] for i in range(first, len(sw))]
    HT[n] = {"dur": round(end - start, 3), "from": round(start, 3), "text": text, "words": words, "clip_dur": round(d, 3), "gain_db": round(gain, 2)}
    late = tm[-1][1] - T[n]["words"][-1][2] if not T[n].get("estimated") and os.path.exists(ref) else None
    print(f"{n}: plays from {start:.2f} s for {end - start:.2f} s, gain {gain:+.1f} dB, {ratio:.0%} of the words heard exactly" +
          (f", last word {late:+.2f} s against the voice clip (this drift is why the take's own audio is used)" if late is not None else "") +
          ("   ← words differ from the script: watch this take" if ratio < 0.95 else ""))
json.dump(HT, open(f"{P}/host_timing.json", "w"), indent=1)
print("wrote host_timing.json. Next: make_host.sh for the picture, then node build/build.mjs")
