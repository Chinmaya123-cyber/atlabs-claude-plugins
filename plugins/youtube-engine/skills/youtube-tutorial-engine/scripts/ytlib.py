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
