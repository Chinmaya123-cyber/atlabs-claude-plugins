#!/usr/bin/env python3
"""Turn captures taken in the person's own signed-in browser into screens the build can use (references/ui-capture.md, route A).

The browser tool saves a screen as a few zoomed tiles (each tile is one region of the page at the display's full sharpness).
This joins them into one picture and records the screen in ui/shots.json, exactly as scripts/ui_capture.mjs would.

  python3 ui_chrome.py add --project <dir> --name editor --size 1440x749 \
      --tiles t1.png t2.png t3.png t4.png [--cols 2] \
      [--targets '{"editMotion": [569, 433, 110, 24]}' | --targets-file boxes.json] [--label "app.atlabs.ai/story"]
  python3 ui_chrome.py list --project <dir>
  python3 ui_chrome.py drop --project <dir> --name editor

--size is the page's own size in CSS pixels (what __yt.tiles() reports); --tiles are in reading order, left to right, top to bottom,
for the regions __yt.tiles(cols, rows) printed. Target boxes are [x, y, w, h] in the same CSS pixels (what __yt.boxes() prints).
Needs ffmpeg. Reads and writes only inside the project folder; it does not touch the browser.
"""
import argparse, json, os, shutil, subprocess, sys


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    if out.returncode:
        die(f"cannot read {path}: {out.stderr.strip()[:200]}")
    w, h = out.stdout.strip().split(",")[:2]
    return int(w), int(h)


def load(project):
    f = os.path.join(project, "ui", "shots.json")
    if os.path.exists(f):
        with open(f) as fh:
            return f, json.load(fh)
    return f, {"viewport": [1440, 810], "scale": 2, "shots": {}}


def save(f, man):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w") as fh:
        json.dump(man, fh, indent=1)
        fh.write("\n")


def add(a):
    if not shutil.which("ffmpeg"):
        die("ffmpeg is not installed (references/setup.md)")
    try:
        W, H = (int(v) for v in a.size.lower().split("x"))
    except ValueError:
        die("--size is the page size in CSS pixels, like 1440x749")
    cols = a.cols
    if len(a.tiles) % cols:
        die(f"{len(a.tiles)} tiles do not fill rows of {cols}")
    rows = len(a.tiles) // cols
    for t in a.tiles:
        if not os.path.exists(t):
            die(f"no such tile: {t}")
    # the same split __yt.tiles() makes, so every tile lands on its own region
    xs = [round(i * W / cols) for i in range(cols + 1)]
    ys = [round(j * H / rows) for j in range(rows + 1)]
    tw, th = probe(a.tiles[0])
    S = tw / (xs[1] - xs[0])                                   # pixels per CSS pixel in the tiles
    if S < 1.5:
        print(f"  ! the tiles are only {S:.2f}x the page: a zoom past about {S * 1.3:.1f}x will look soft. Capture more tiles (3 x 2) for close-ups.")
    S = max(1, round(S * 2) / 2)
    target = set()
    if a.targets and a.targets_file:
        die("give --targets or --targets-file, not both")
    raw = {}
    if a.targets_file:
        with open(a.targets_file) as fh:
            raw = json.load(fh)
    elif a.targets:
        raw = json.loads(a.targets)
    raw = raw.get("boxes", raw) if isinstance(raw, dict) else die("targets must be a JSON object of name: [x, y, w, h]")
    targets = {}
    for k, b in raw.items():
        if b is None:
            print(f"  ! target \"{k}\" was not on the page: left out")
            continue
        if not (isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) for v in b)):
            die(f"target \"{k}\" must be [x, y, w, h]")
        x, y, w, h = b
        if x + w <= 0 or y + h <= 0 or x >= W or y >= H:
            print(f"  ! target \"{k}\" {b} is outside the {W}x{H} picture: left out (scroll it into view and capture again)")
            continue
        x2, y2 = min(W, x + w), min(H, y + h)                  # a card that runs off the edge keeps its visible part
        x, y = max(0, x), max(0, y)
        if [x, y, x2 - x, y2 - y] != b:
            print(f"  ! target \"{k}\" runs past the edge: trimmed to what is in the picture")
        targets[k] = [round(x), round(y), round(x2 - x), round(y2 - y)]
        target.add(k)

    rel = f"assets/ui/{a.name}.jpg"
    out = os.path.join(a.project, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd, fc, n = ["ffmpeg", "-v", "error", "-y"], [], 0
    for t in a.tiles:
        cmd += ["-i", t]
    for j in range(rows):
        for i in range(cols):
            fc.append(f"[{n}:v]scale={int((xs[i + 1] - xs[i]) * S)}:{int((ys[j + 1] - ys[j]) * S)}:flags=lanczos,setsar=1[t{n}]")
            n += 1
    for j in range(rows):
        ins = "".join(f"[t{j * cols + i}]" for i in range(cols))
        fc.append(f"{ins}hstack=inputs={cols}[r{j}]" if cols > 1 else f"{ins}null[r{j}]")
    fc.append("".join(f"[r{j}]" for j in range(rows)) + (f"vstack=inputs={rows}[o]" if rows > 1 else "null[o]"))
    cmd += ["-filter_complex", ";".join(fc), "-map", "[o]", "-frames:v", "1", "-q:v", "2", "-pix_fmt", "yuvj444p", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        die(f"could not join the tiles: {r.stderr.strip()[:400]}")
    pw, ph = probe(out)
    f, man = load(a.project)
    if not man["shots"]:
        man["viewport"], man["scale"] = [W, H], S
    man["shots"][a.name] = {"file": rel, "w": W, "h": H, "url": a.label or "", "targets": targets, "from": "browser"}
    save(f, man)
    print(f"{a.name}: {rel}  {pw}x{ph} px for a {W}x{H} page ({S:g}x)  targets: {', '.join(sorted(target)) or 'none'}")
    print("Open the picture and check it before using it: the right screen, nothing personal, no mouse arrow, no half-loaded thumbnail.")


def listing(a):
    f, man = load(a.project)
    if not man["shots"]:
        print("no screens captured yet")
        return
    print(f"page {man['viewport'][0]}x{man['viewport'][1]} at {man.get('scale', 2)}x")
    for k, s in man["shots"].items():
        ok = "" if os.path.exists(os.path.join(a.project, s["file"])) else "   (picture missing!)"
        print(f"  {k}: {s['w']}x{s['h']}  {s['file']}{ok}\n      targets: {', '.join(sorted(s.get('targets', {}))) or 'none'}")


def drop(a):
    f, man = load(a.project)
    s = man["shots"].pop(a.name, None)
    if not s:
        die(f"no screen called {a.name}")
    p = os.path.join(a.project, s["file"])
    if os.path.exists(p):
        os.remove(p)
    save(f, man)
    print(f"removed {a.name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--project", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--size", required=True)
    p.add_argument("--tiles", nargs="+", required=True)
    p.add_argument("--cols", type=int, default=2)
    p.add_argument("--targets")
    p.add_argument("--targets-file")
    p.add_argument("--label", help="a note about where this was captured; never the real project link")
    p.set_defaults(fn=add)
    p = sub.add_parser("list")
    p.add_argument("--project", required=True)
    p.set_defaults(fn=listing)
    p = sub.add_parser("drop")
    p.add_argument("--project", required=True)
    p.add_argument("--name", required=True)
    p.set_defaults(fn=drop)
    a = ap.parse_args()
    if getattr(a, "name", None) and not a.name.replace("-", "").replace("_", "").isalnum():
        die("--name is letters, digits, - and _ only")
    a.fn(a)


if __name__ == "__main__":
    main()
