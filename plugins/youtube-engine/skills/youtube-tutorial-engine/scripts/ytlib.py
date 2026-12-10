# Shared helpers for the tutorial scripts: ffmpeg/ffprobe wrappers, whisper word timings, script-to-audio alignment.
import difflib, json, os, re, shutil, subprocess, sys, tempfile

MODEL = os.environ.get("WHISPER_MODEL", os.path.expanduser("~/.local/share/whisper.cpp/ggml-medium.en.bin"))

def run(*a, check=False):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"command failed: {' '.join(str(x) for x in a[:6])} …\n{r.stderr[-1200:]}")
    return r

def project(argv=None):
    """--project DIR (default: current folder). Returns (absolute project path, remaining args)."""
    a = list(sys.argv[1:] if argv is None else argv)
    p = os.getcwd()
    if "--project" in a:
        i = a.index("--project"); p = a[i + 1]; del a[i:i + 2]
    p = os.path.abspath(os.path.expanduser(p))
    if not os.path.exists(os.path.join(p, "episode.json")):
        sys.exit(f"{p} is not a tutorial project (no episode.json). Pass --project <folder>.")
    return p, a

def load(p, default=None):
    return json.load(open(p)) if os.path.exists(p) else default

def dur(p):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p, check=True).stdout)

def lufs(p):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def read_beats(path):
    """vo/beats.txt: one beat per line, `id|spoken text`. Lines starting with # are ignored."""
    out = []
    for l in open(path).read().splitlines():
        if l.strip() and not l.startswith("#"):
            b, t = l.split("|", 1); out.append((b.strip(), t.strip()))
    return out

def whisper_bin():
    for n in ("whisper-cli", "whisper-cpp"):
        if shutil.which(n): return n
    old = os.path.expanduser("~/.local/share/whisper.cpp/main")
    if os.path.exists(old): return old
    sys.exit("whisper.cpp not found. Run scripts/check_setup.sh for the install command.")

def _w16(src):
    d = tempfile.mkdtemp(); w = os.path.join(d, "a.wav")
    run("ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ar", "16000", "-ac", "1", w, check=True)
    return d, w

def whisper_words(src):
    """[(word, start, end)] in seconds, lower-case, punctuation stripped."""
    if not os.path.exists(MODEL): sys.exit(f"whisper model missing: {MODEL} (scripts/check_setup.sh shows the download command)")
    d, w = _w16(src)
    run(whisper_bin(), "-m", MODEL, "-f", w, "-ml", "1", "-sow", "-oj", "-of", os.path.join(d, "o"), check=True)
    js = json.load(open(os.path.join(d, "o.json")))["transcription"]
    out = [(norm(s["text"]), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000) for s in js]
    return [x for x in out if x[0]]

def whisper_text(src):
    d, w = _w16(src)
    run(whisper_bin(), "-m", MODEL, "-f", w, "-otxt", "-of", os.path.join(d, "o"), check=True)
    return open(os.path.join(d, "o.txt")).read()

def silences(src, noise=-40, d=0.15):
    e = run("ffmpeg", "-hide_banner", "-i", src, "-af", f"silencedetect=noise={noise}dB:d={d}", "-f", "null", "-").stderr
    return [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", e)]

def align(script_words, heard):
    """Give every script word a (start, end) from the heard words. Mis-heard spans are spread evenly; gaps take the nearest known word."""
    sm = difflib.SequenceMatcher(None, script_words, [x[0] for x in heard], autojunk=False)
    tm = [None] * len(script_words); exact = 0
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            for i in range(a1 - a0): tm[a0 + i] = (heard[b0 + i][1], heard[b0 + i][2]); exact += 1
        elif a1 > a0 and b1 > b0:
            t0, t1 = heard[b0][1], heard[b1 - 1][2]; k = a1 - a0
            for i in range(k): tm[a0 + i] = (t0 + (t1 - t0) * i / k, t0 + (t1 - t0) * (i + 1) / k)
    known = [i for i, x in enumerate(tm) if x]
    if not known: return None, 0
    for i in range(len(tm)):
        if not tm[i]: tm[i] = tm[min(known, key=lambda q: abs(q - i))]
    return tm, exact / max(1, len(script_words))

def speech_end(src, noise=-38):
    """The second where speech stops (the start of the silence that runs to the end of the file), or the file's length."""
    d = dur(src); sil = silences(src, noise, 0.1)
    return sil[-1][0] if sil and sil[-1][1] > d - 0.1 else d

def settle(tm, sp_end, words, ref=None):
    """The recogniser lets the last words run on into the silence after them (a closing hold, the pad at the end of a clip),
    which makes captions and cues on those words late. Pull them back so the last word ends where speech ends.
    ref: how long each word takes to say when that is known (the same line in the voice clip); else estimated from its letters."""
    tm = [list(x) for x in tm]
    if not tm or tm[-1][1] <= sp_end + 0.08: return tm
    e = sp_end
    for i in range(len(tm) - 1, -1, -1):
        if tm[i][1] <= e + 0.02: break
        d = min(max(ref[i] if ref else 0.06 * len(words[i]) + 0.06, 0.08), 0.6)
        s = tm[i][0] if tm[i][0] <= e - 0.6 * d else e - d          # keep the heard start when it leaves room for the word
        tm[i] = [max(0.0, s), max(e, s + 0.05)]; e = tm[i][0]
    return tm
