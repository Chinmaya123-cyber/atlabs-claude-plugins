#!/usr/bin/env python3
# The team studio: one shared folder with the hosts everyone uses, a card for every episode, and the board that shows who is making what.
# Every record is its own small file, so two people working at once never overwrite each other. The folder can live in a shared
# drive (Google Drive, Dropbox, OneDrive) or a git repo; this script only reads and writes files in it.
#
#   studio.py init <folder> [--name "Team"]        create a studio (seeds the bundled host) and point this computer at it
#   studio.py use <folder>                         point this computer at a studio that already exists
#   studio.py where                                which studio this computer uses, and who you are in it
#   studio.py me "Your Name"                       the name written on the cards you create
#   studio.py board                                everything the team has made or is making (also writes BOARD.md)
#   studio.py find <words or a story id>           is there already an episode on this? run before starting one
#   studio.py claim <slug> "Title" --subject "…" [--source <story id or link>] [--host riley] [--look cardigan] [--length 5:30] [--cap 160]
#                 [--new-angle "how it differs"]     needed when an episode on the same film or subject exists already
#   studio.py drop <slug>                          take back your own card while it is an idea or a brief and nothing was spent
#   studio.py status <slug> <status> [--note "…"]  idea, brief, script, budget, production, first-cut, approved, published, parked
#                                                  (the note shows on the board until the next status change)
#   studio.py set <slug> key=value …               cap=160 length=5:18 video=<link> youtube=<link> owner="Name" look=night-desk …
#   studio.py spend <slug> <credits> "what for"    add to the episode's credit log
#   studio.py lesson <slug> "one sentence" [--guide <guide file name, e.g. packaging>]   |   lesson <slug> --remove <number>
#   studio.py sync <slug> --project <folder> [--video <file>] [--force]   copy the script, log, publish kit and thumbnails to the studio
#   studio.py show <slug>                          one episode's card
#   studio.py hosts                                the hosts and their approved looks
#   studio.py host <id>                            one host in full: voice code, persona, every look's prompt slots
#   studio.py add-host <id> --name "Name" --voice-code <code> [--tag "ATLABS AI HOST"] [--speed 1.15] [--persona <file.md>]
#   studio.py add-look <host> <look> <photo> [--slots <file.json>] [--note "…"] [--replace]     saved as a draft
#   studio.py approve-look <host> <look> --by "Owner" --pilot "which take passed"                 draft → approved
#   studio.py pull-host <host> [<look>] --project <folder>      put that host's photo and slots into a project
#   studio.py kit --project <folder>               copy the team's shared sounds into a project (never overwrites)
# Changing an episode that someone else owns needs --owner-agreed. Environment: YT_STUDIO=<folder> uses that studio for one
# command (handy for trying things on a copy); YT_ENGINE_CONFIG=<file> moves the per-computer settings file.
import datetime, glob, json, os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(H)
CFG = os.path.expanduser(os.environ.get("YT_ENGINE_CONFIG") or "~/.config/youtube-engine/config.json")   # per-computer: which studio, and your name
STATUSES = ["idea", "brief", "script", "budget", "production", "first-cut", "approved", "published", "parked"]
SLOTS = ["photo", "person", "outfit", "set", "light", "fixed_objects", "start_pose"]
RILEY = {"name": "Riley", "full_name": "Riley Carter", "tag": "ATLABS AI HOST", "voice_code": "en-US-elevenlabs-kXsOSDWolD7e9l1Z0sbH",
         "voice_speed": 1.15, "words_per_second_speaking": 3.2, "words_per_second_with_pauses": 3.05, "opener": "Hey, I'm Riley.", "sign_off": "Go make something move.",
         "persona": "The animator friend who knows exactly why your shot looks wrong, and fixes it with a joke. Full brief: the skill's references/host.md.",
         "default_look": "cardigan"}
RILEY_LOOK = {"photo": "a young woman with curly copper-red hair seated at a wooden desk behind a black podcast microphone on a boom arm, in a warm sunlit apartment, both hands open in mid-gesture, looking straight into the lens",
              "person": "in her late twenties, with fair freckled skin, blue-grey eyes and shoulder-length curly copper-red hair",
              "outfit": "a heather-blue chunky knit cardigan and a white t-shirt",
              "set": "a brick wall and a glowing floor lamp on the left, a silver laptop lid and a glass of water in the left foreground, the black microphone on its boom arm coming in from the right, plants, a bookshelf and a bright window on the right",
              "light": "soft golden window light",
              "fixed_objects": "The microphone, boom arm, laptop, glass, lamp, plants, bookshelf and window",
              "start_pose": "both hands open in front of her"}

def today(): return datetime.date.today().isoformat()
def load(p, d=None): return json.load(open(p)) if os.path.exists(p) else d
def save(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); t = p + ".tmp"
    json.dump(o, open(t, "w"), indent=2, ensure_ascii=False); os.replace(t, p)
def cfg(): return load(CFG, {})
def me():
    n = cfg().get("me")
    if not n:
        n = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True).stdout.strip() or os.environ.get("USER", "someone")
    return n
def name_hint(): return "" if cfg().get("me") else f'\n  ! your name is not set, so cards would say \'{me()}\'. Ask the person and run: studio.py me "Their Name"'
def studio(need=True):
    p = os.environ.get("YT_STUDIO") or cfg().get("studio")
    if p and os.path.exists(os.path.join(os.path.expanduser(p), "studio.json")): return os.path.abspath(os.path.expanduser(p))
    if need:
        sys.exit("No team studio on this computer yet.\n  join the team's:   studio.py use <the shared folder>\n  start a new one:   studio.py init <folder>\n"
                 + (f"  (the saved path {p} is not there now: is the shared drive mounted?)" if p else ""))
    return None
def opt(a, name, default=None):
    if name in a:
        i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    return default
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def card_path(S, s): return f"{S}/episodes/{s}/card.json"
def card(S, s):
    c = load(card_path(S, s))
    if not c: sys.exit(f"no episode '{s}' in the studio. studio.py board lists them; studio.py claim creates one.")
    return c
def cards(S): return sorted((load(p) for p in glob.glob(f"{S}/episodes/*/card.json")), key=lambda c: (STATUSES.index(c.get("status", "idea")), c.get("updated", "")))
def touch(c, what):
    c["updated"] = today(); c.setdefault("history", []).append({"date": today(), "by": me(), "what": what})
STOP = set("the and for with how was made make made this that from into your what why are you a an of to in on it is".split())
def stem(w):
    for suf in ("ing", "ers", "ors", "er", "or", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4: return w[:-len(suf)]
    return w
def words(t): return {stem(w) for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2 and w not in STOP}
def similar(S, text, source=None, skip=None):
    q = words(text); out = []
    for c in cards(S):
        if c["slug"] == skip: continue
        w = words(c.get("title", "") + " " + c.get("subject", "") + " " + c["slug"].replace("-", " ")); n = len(q & w)
        same = bool(source and c.get("source") and (source in c["source"] or c["source"] in source))
        score = 1.0 if same else (n / max(1, min(len(q), len(w))) if n >= 2 or (n == 1 and len(q) <= 3) else 0)
        if score >= 0.3: out.append((score, c))
    return sorted(out, key=lambda x: -x[0])
def mine(c, a, what):
    """Changing someone else's episode needs --owner-agreed."""
    agreed = "--owner-agreed" in a
    if agreed: a.remove("--owner-agreed")
    o = c.get("owner", "")
    if o and o.strip().lower() != me().strip().lower() and not agreed:
        sys.exit(f"'{c['slug']}' belongs to {o} (you are '{me()}'). It was not changed. If {o} agreed to this, run the same command with --owner-agreed; to {what} your own episode, use its name.")
def look_check(S, host, look):
    if not look: return ""
    l = load(f"{S}/hosts/{host}/looks/{look}/look.json")
    if not l: return f"\n  ! {host} has no look '{look}' in the studio (studio.py host {host}). The card names it anyway: add the look or correct the card."
    return f"\n  ! look '{look}' is still a draft: it needs the owner's yes and a passed pilot take (studio.py approve-look)." if l.get("status") != "approved" else ""
def photo_info(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,codec_name", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    try: return r[0], int(r[1]), int(r[2])
    except Exception: return None, 0, 0
def line(c): return f"{c['slug']:<28} {c.get('status',''):<11} {c.get('owner',''):<16} {c.get('host','')}/{c.get('look','')}  {c.get('title','')}" + (f"\n{'':<30}note: {c['note']}" if c.get("note") else "")

def board(S, quiet=False):
    cs = cards(S); L = [f"# {load(f'{S}/studio.json').get('name', 'Team')} · YouTube studio board", "", f"Written by `studio.py board` on {today()}. Do not edit: change the cards with `studio.py status`, `set`, `lesson`.", ""]
    L += ["## Episodes", "", "| Episode | Status | Owner | Host / look | Length | Credits (spent / cap) | Updated | Links |", "|---|---|---|---|---|---|---|---|"]
    for c in cs:
        cr = c.get("credits", {}); links = " · ".join(f"[{k}]({c['links'][k]})" for k in c.get("links", {}) if str(c["links"][k]).startswith("http")) or " ".join(c.get("links", {}).keys())
        L.append(f"| **{c.get('title','')}**<br>`{c['slug']}` · {c.get('subject','')}{'<br>_' + c['note'] + '_' if c.get('note') else ''} | {c.get('status','')} | {c.get('owner','')} | {c.get('host','')} / {c.get('look','')} | {c.get('length','')} | {cr.get('spent', 0):g} / {cr.get('cap', '')} | {c.get('updated','')} | {links} |")
    L += ["", "## Hosts", "", "| Host | Voice code | Looks |", "|---|---|---|"]
    for hp in sorted(glob.glob(f"{S}/hosts/*/host.json")):
        h = load(hp); hid = os.path.basename(os.path.dirname(hp))
        looks = ", ".join(f"{os.path.basename(os.path.dirname(p))} ({load(p).get('status', 'draft')})" for p in sorted(glob.glob(f"{S}/hosts/{hid}/looks/*/look.json")))
        L.append(f"| {h.get('name', hid)} (`{hid}`) | `{h.get('voice_code','')}` | {looks} |")
    les = [(c, l) for c in cs for l in c.get("lessons", [])]
    if les:
        L += ["", "## Lessons from past episodes", ""]
        for c, l in sorted(les, key=lambda x: x[1].get("date", ""), reverse=True):
            L.append(f"- {l['text']} ({c['slug']}, {l.get('date','')}{', guide: ' + l['guide'] if l.get('guide') else ''})")
    open(f"{S}/BOARD.md", "w").write("\n".join(L) + "\n")
    if not quiet:
        print(f"studio: {S}   ({len(cs)} episodes)\n"); [print(" ", line(c)) for c in cs]
        print("\nhosts:"); [print(f"  {os.path.basename(os.path.dirname(hp))}: looks " + (", ".join(f"{os.path.basename(os.path.dirname(p))} ({load(p).get('status', 'draft')})" for p in sorted(glob.glob(os.path.dirname(hp) + "/looks/*/look.json"))) or "none yet")) for hp in sorted(glob.glob(f"{S}/hosts/*/host.json"))]
        if les: print(f"\nlessons ({len(les)}, newest first):"); [print(f"  - {l['text']}  ({c['slug']})") for c, l in sorted(les, key=lambda x: x[1].get("date", ""), reverse=True)]
        print(f"\nfull board: {S}/BOARD.md")

def seed_riley(S):
    d = f"{S}/hosts/riley"
    if os.path.exists(f"{d}/host.json"): return
    save(f"{d}/host.json", RILEY); os.makedirs(f"{d}/looks/cardigan", exist_ok=True)
    shutil.copy(f"{SK}/assets/host/riley_cardigan.jpg", f"{d}/looks/cardigan/photo.jpg")
    save(f"{d}/looks/cardigan/look.json", {"status": "approved", "added": today(), "note": "The default look: warm apartment desk, daylight. Takes from this photo have been word-exact.", "slots": RILEY_LOOK})

def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(open(__file__).read().split("import datetime")[0]); return
    cmd, a = a[0], a[1:]
    if cmd == "init":
        if not a: sys.exit("usage: studio.py init <folder> [--name \"Team\"]")
        name = opt(a, "--name", "Team"); S = os.path.abspath(os.path.expanduser(a[0]))
        if os.path.exists(f"{S}/studio.json"): sys.exit(f"{S} is already a studio. Use: studio.py use \"{S}\"")
        for d in ("hosts", "episodes", "kit/sfx", "kit/music"): os.makedirs(f"{S}/{d}", exist_ok=True)
        save(f"{S}/studio.json", {"name": name, "created": today(), "format": 1}); seed_riley(S)
        open(f"{S}/README.md", "w").write(f"""# {name} · YouTube studio

The team's shared folder for the YouTube tutorial engine. Claude keeps it up to date; you can read everything here.

- `BOARD.md`: every episode, who owns it, where it stands, what it cost, and the lessons learned. Open this first.
- `hosts/<host>/`: the host's voice code and persona, and under `looks/` every approved photo with the prompt wording that goes with it. Use these; do not re-make a host.
- `episodes/<name>/`: one folder per episode: its card, the approved script, the episode log, the publishing kit and thumbnails. The heavy project files (renders, voice, takes) stay on the maker's computer.
- `kit/sfx`, `kit/music`: sounds the team is allowed to reuse; they are copied into every new project.

Join from another computer: `studio.py use "<this folder>"`. Never render inside this folder.
""")
        c = cfg(); c["studio"] = S; save(CFG, c); board(S, quiet=True)
        print(f"studio created at {S}\n  hosts/riley seeded (look: cardigan, approved)\n  this computer now uses it; teammates run: studio.py use \"<the shared folder>\"\n  you are '{me()}' on the cards (change with: studio.py me \"Name\")" + name_hint())
    elif cmd == "use":
        S = os.path.abspath(os.path.expanduser(a[0])) if a else sys.exit("usage: studio.py use <folder>")
        if not os.path.exists(f"{S}/studio.json"): sys.exit(f"{S} is not a studio (no studio.json). Start one with: studio.py init \"{S}\"")
        c = cfg(); c["studio"] = S; save(CFG, c); print(f"this computer now uses the studio at {S}   (you are '{me()}')" + name_hint())
    elif cmd == "where":
        S = studio(need=False); print(f"studio: {S or 'none yet (studio.py init <folder>, or studio.py use <shared folder>)'}\nyou:    {me()}" + name_hint())
    elif cmd == "me":
        c = cfg(); c["me"] = " ".join(a); save(CFG, c); print(f"you are '{c['me']}' on new cards")
    elif cmd == "board": board(studio())
    elif cmd == "find":
        S = studio(); hits = similar(S, " ".join(a), source=" ".join(a))
        if not hits: print("no close match. This compares words in titles and subjects, so also read the list: studio.py board"); return
        print("already in the studio:")
        for s, c in hits:
            sp = f"{S}/episodes/{c['slug']}/SCRIPT.md"
            print(f"  {s:.0%}  {line(c)}\n{'':<30}" + (f"its script: {sp}" if os.path.exists(sp) else f"its script is not in the studio yet: ask {c.get('owner')}"))
        print("A match is a question for the person: a new episode with a different angle, or a revision of that one? Read its script first.")
    elif cmd == "claim":
        S = studio(); subject = opt(a, "--subject", ""); source = opt(a, "--source"); host = opt(a, "--host", "riley"); look = opt(a, "--look"); length = opt(a, "--length", ""); cap = opt(a, "--cap")
        if len(a) < 2: sys.exit('usage: studio.py claim <slug> "Title" --subject "…" [--source <story id or link>]')
        s = slug(a[0])
        if os.path.exists(card_path(S, s)): sys.exit(f"'{s}' exists already (owner {card(S, s).get('owner')}, status {card(S, s).get('status')}). Pick another name, or continue that episode.")
        angle = opt(a, "--new-angle"); hits = similar(S, a[1] + " " + subject, source=source); strong = [(x, o) for x, o in hits if x >= 0.6]
        if strong and not angle:
            print(f"not claimed: the studio already has an episode this close to '{a[1]}':"); [print(f"      {x:.0%}  {line(o)}") for x, o in strong]
            sys.exit('Ask the person: a new episode with a different angle, or a revision of that one? For a new episode, run the same command with --new-angle "how it differs". Nothing was written.')
        h = load(f"{S}/hosts/{host}/host.json") or sys.exit(f"no host '{host}' in the studio (studio.py hosts)")
        c = {"slug": s, "title": a[1], "subject": subject, "source": source or "", "owner": me(), "host": host, "look": look or h.get("default_look", ""), "status": "idea",
             "length": length, "credits": {"cap": float(cap) if cap else "", "spent": 0, "log": []}, "links": {}, "lessons": [], "created": today()}
        if angle: c["related"] = [o["slug"] for _, o in strong]; c["note"] = f"new angle on {', '.join(c['related'])}: {angle}" if strong else angle
        touch(c, "claimed" + (f" ({c['note']})" if angle else "")); save(card_path(S, s), c); board(S, quiet=True); print(f"claimed '{s}' for {c['owner']}" + look_check(S, host, c["look"]) + name_hint())
        if hits: print("  ! similar episodes on the board (the owner of each will see your card and its note):"); [print(f"      {x:.0%}  {line(o)}") for x, o in hits]
    elif cmd == "drop":
        S = studio(); c = card(S, a[0]); mine(c, a, "drop")
        if c.get("status") not in ("idea", "brief") or c.get("credits", {}).get("spent"): sys.exit(f"'{a[0]}' is at '{c.get('status')}' with {c.get('credits', {}).get('spent', 0):g} credits spent: it stays on the board. Park it instead: studio.py status {a[0]} parked --note \"why\"")
        os.makedirs(f"{S}/.dropped", exist_ok=True); shutil.move(f"{S}/episodes/{a[0]}", f"{S}/.dropped/{a[0]}-{today()}"); board(S, quiet=True); print(f"'{a[0]}' is off the board (kept in {S}/.dropped in case it was a mistake)")
    elif cmd == "status":
        S = studio(); note = opt(a, "--note"); c = card(S, a[0]); mine(c, a, "move")
        if len(a) < 2 or a[1] not in STATUSES: sys.exit("status is one of: " + ", ".join(STATUSES))
        c["status"] = a[1]; c["note"] = note or ""; touch(c, f"status → {a[1]}" + (f": {note}" if note else "")); save(card_path(S, a[0]), c); board(S, quiet=True); print(f"{a[0]}: {a[1]}")
        if a[1] == "published" and not c.get("links", {}).get("youtube"): print(f"  ! no YouTube link on the card yet: studio.py set {a[0]} youtube=<link>")
    elif cmd == "set":
        S = studio(); c = card(S, a[0]); mine(c, a, "change")
        KEYS = ("title", "subject", "source", "owner", "host", "look", "length", "cap", "video", "youtube", "project", "editor", "thumbnail", "story")
        bad = [kv for kv in a[1:] if "=" not in kv or kv.split("=", 1)[0] not in KEYS]
        if bad or len(a) < 2: sys.exit("usage: studio.py set <slug> key=value …   keys: " + ", ".join(KEYS) + (f"\n  not understood: {' '.join(bad)}" if bad else "") + "\n  (status has its own command; lessons: studio.py lesson)")
        for kv in a[1:]:
            k, v = kv.split("=", 1)
            if k == "cap": c.setdefault("credits", {})["cap"] = float(v)
            elif k in ("video", "youtube", "project", "editor", "thumbnail", "story"): c.setdefault("links", {})[k] = v
            else: c[k] = v
        touch(c, "set " + ", ".join(x.split("=")[0] for x in a[1:])); save(card_path(S, a[0]), c); board(S, quiet=True); print(f"{a[0]} updated" + (look_check(S, c.get("host", ""), c.get("look", "")) if any(x.startswith(("look=", "host=")) for x in a[1:]) else ""))
    elif cmd == "spend":
        S = studio(); c = card(S, a[0]); mine(c, a, "log credits on"); n = float(a[1]); cr = c.setdefault("credits", {"cap": "", "spent": 0, "log": []})
        cr.setdefault("log", []).append({"date": today(), "by": me(), "credits": n, "what": " ".join(a[2:])}); cr["spent"] = round(sum(x["credits"] for x in cr["log"]), 2)
        c["updated"] = today(); save(card_path(S, a[0]), c); board(S, quiet=True)
        print(f"{a[0]}: {cr['spent']:g} credits spent" + (f" of {cr['cap']:g}" + ("   ! OVER THE CAP: stop and ask" if cr["spent"] > cr["cap"] else "") if cr.get("cap") != "" else ""))
    elif cmd == "lesson":
        S = studio(); guide = opt(a, "--guide"); rm = opt(a, "--remove"); c = card(S, a[0]); ls = c.setdefault("lessons", []); text = " ".join(a[1:]).strip()
        if rm is not None:
            if not rm.isdigit() or not 1 <= int(rm) <= len(ls): sys.exit(f"'{a[0]}' has {len(ls)} lesson(s). Remove one by its number:\n" + "\n".join(f"  {i + 1}. {l['text']}" for i, l in enumerate(ls)))
            gone = ls.pop(int(rm) - 1); c["updated"] = today(); save(card_path(S, a[0]), c); board(S, quiet=True); print(f"removed: {gone['text']}" + ("\n  (to correct it, save the right sentence now with: studio.py lesson " + a[0] + ' "…")' if not text else ""))
            if not text: return
        if not text: sys.exit('usage: studio.py lesson <slug> "one sentence" [--guide <guide file name, e.g. packaging>]   |   studio.py lesson <slug> --remove <number>')
        if any(l["text"].strip().lower() == text.lower() for c2 in cards(S) for l in c2.get("lessons", [])): sys.exit("that lesson is already on the board, word for word. Nothing was added.")
        ls.append({"date": today(), "by": me(), "text": text, **({"guide": guide} if guide else {})})
        c["updated"] = today(); save(card_path(S, a[0]), c); board(S, quiet=True); print(f"lesson {len(ls)} saved on '{a[0]}'; it shows on the board for the next episode")
    elif cmd == "sync":
        S = studio(); P = opt(a, "--project"); video = opt(a, "--video"); c = card(S, a[0]); mine(c, a, "sync"); D = f"{S}/episodes/{a[0]}"
        if not P or not os.path.exists(f"{os.path.expanduser(P)}/episode.json"): sys.exit("usage: studio.py sync <slug> --project <tutorial project folder>")
        P = os.path.abspath(os.path.expanduser(P)); n = 0; force = "--force" in a; mark = f"{P}/.studio-episode"; was = open(mark).read().strip() if os.path.exists(mark) else ""
        if was and was != a[0] and not force: sys.exit(f"this project was synced as '{was}', not '{a[0]}'. Nothing was copied. If the project really moved to '{a[0]}', run again with --force.")
        open(mark, "w").write(a[0] + "\n"); core = ["SCRIPT.md", "EPISODE.md", "episode.json", "vo/beats.txt", "trailer_plan.json", "reference/page.txt"]; done = []
        for rel in core + [os.path.relpath(p, P) for p in glob.glob(f"{P}/publish/**/*", recursive=True) if os.path.isfile(p) and os.path.getsize(p) < 8e6]:
            if os.path.exists(f"{P}/{rel}"): os.makedirs(os.path.dirname(f"{D}/{rel}"), exist_ok=True); shutil.copy2(f"{P}/{rel}", f"{D}/{rel}"); n += 1; done.append(rel)
        b = load(f"{P}/build/beats.json")
        if b: t = max(x["start"] + x["dur"] for x in b); c["length"] = f"{int(t // 60)}:{int(t % 60):02d}"
        if video:
            v = os.path.expanduser(video); shutil.copy2(v, f"{D}/{os.path.basename(v)}"); c.setdefault("links", {})["video"] = os.path.basename(v)
        if c.get("history") and c["history"][-1].get("what", "").startswith("synced") and c["history"][-1].get("date") == today(): c["history"].pop()
        touch(c, f"synced {n} files"); save(card_path(S, a[0]), c); board(S, quiet=True)
        print(f"{a[0]}: {n} files copied to {D}" + (f", length {c['length']}" if b else "") + ("" if video else "\n  the video itself was not copied (pass --video <file>, or: studio.py set " + a[0] + " video=<link>)"))
        print("  copied: " + ", ".join(done))
        gone = [r for r in ("SCRIPT.md", "EPISODE.md") if r not in done]
        if gone: print("  ! not in the project, so not in the studio: " + ", ".join(gone) + (" (EPISODE.md is the episode's log: write it from assets/template/EPISODE.md before the last sync)" if "EPISODE.md" in gone else ""))
        if not any(r.startswith("publish/") for r in done) and c.get("status") in ("approved", "published"): print("  ! no publish/ folder yet: the publishing kit is not in the studio")
    elif cmd == "show":
        if not a: sys.exit("usage: studio.py show <slug>   (studio.py board lists the slugs)")
        print(json.dumps(card(studio(), a[0]), indent=2, ensure_ascii=False))
    elif cmd == "hosts":
        S = studio()
        for hp in sorted(glob.glob(f"{S}/hosts/*/host.json")):
            h = load(hp); hid = os.path.basename(os.path.dirname(hp)); used = [c["slug"] for c in cards(S) if c.get("host") == hid]
            print(f"{hid}: {h.get('name')} · voice {h.get('voice_code')} at {h.get('voice_speed', 1.15)}× · used in {len(used)} episode(s)")
            for lp in sorted(glob.glob(f"{S}/hosts/{hid}/looks/*/look.json")):
                l = load(lp); lid = os.path.basename(os.path.dirname(lp)); print(f"    look {lid:<16} {l.get('status','draft'):<9} {l.get('note','')}")
    elif cmd == "host":
        S = studio(); d = f"{S}/hosts/{a[0]}" if a else sys.exit("usage: studio.py host <id>"); h = load(f"{d}/host.json") or sys.exit(f"no host '{a[0]}' (studio.py hosts)")
        print(json.dumps(h, indent=2, ensure_ascii=False))
        if os.path.exists(f"{d}/persona.md"): print(f"\npersona: {d}/persona.md")
        for lp in sorted(glob.glob(f"{d}/looks/*/look.json")):
            print(f"\nlook '{os.path.basename(os.path.dirname(lp))}'  photo: {os.path.dirname(lp)}/photo.jpg"); print(json.dumps(load(lp), indent=2, ensure_ascii=False))
    elif cmd == "add-host":
        S = studio(); name = opt(a, "--name"); vc = opt(a, "--voice-code"); tag = opt(a, "--tag", "AI HOST"); sp = float(opt(a, "--speed", 1.15)); per = opt(a, "--persona")
        if not a or not name or not vc: sys.exit('usage: studio.py add-host <id> --name "Name" --voice-code <code> [--tag …] [--speed 1.15] [--persona file.md]')
        d = f"{S}/hosts/{slug(a[0])}"
        if os.path.exists(f"{d}/host.json"): sys.exit(f"host '{slug(a[0])}' exists already")
        save(f"{d}/host.json", {"name": name, "tag": tag, "voice_code": vc, "voice_speed": sp, "added": today(), "added_by": me(), "default_look": ""})
        if per: shutil.copy(os.path.expanduser(per), f"{d}/persona.md")
        board(S, quiet=True); print(f"host '{slug(a[0])}' added. Next: studio.py add-look {slug(a[0])} <look name> <photo>")
    elif cmd == "add-look":
        S = studio(); sl = opt(a, "--slots"); note = opt(a, "--note"); replace = "--replace" in a
        if replace: a.remove("--replace")
        if "--approved-by" in a: sys.exit("a look is saved as a draft first. Approve it afterwards: studio.py approve-look <host> <look> --by \"Owner\" --pilot \"which take passed\"")
        if len(a) < 3: sys.exit("usage: studio.py add-look <host> <look> <photo> [--slots file.json] [--note …] [--replace]")
        hp = f"{S}/hosts/{a[0]}/host.json"; h = load(hp) or sys.exit(f"no host '{a[0]}' (studio.py hosts)"); lk = slug(a[1]); d = f"{S}/hosts/{a[0]}/looks/{lk}"; old = load(f"{d}/look.json")
        if old and not replace: sys.exit(f"{a[0]} already has a look '{lk}' ({old.get('status')}). Nothing was changed. Pick another name, or pass --replace to overwrite it (it goes back to draft).")
        src = os.path.abspath(os.path.expanduser(a[2]))
        if not os.path.isfile(src): sys.exit(f"photo not found: {src}")
        if sl and not os.path.isfile(os.path.expanduser(sl)): sys.exit(f"slots file not found: {sl}")
        codec, w, hgt = photo_info(src)
        if not w: sys.exit(f"{src} is not an image ffprobe can read")
        if w < 1920 or hgt < 1080 or abs(w / hgt - 16 / 9) > 0.03: sys.exit(f"the photo is {w}×{hgt}. A host photo must be 16:9 and at least 1920×1080 (the build and the takes depend on it): upscale or re-frame it first.")
        slots = load(os.path.expanduser(sl), {}) if sl else (old or {}).get("slots", {}); miss = [k for k in SLOTS if not slots.get(k)]
        os.makedirs(d, exist_ok=True); dst = f"{d}/photo.jpg"
        if os.path.abspath(dst) != src:
            if codec == "mjpeg": shutil.copy(src, dst)
            else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", "-q:v", "2", dst], check=True)
        save(f"{d}/look.json", {"status": "draft", "added": today(), "added_by": me(), "note": note if note is not None else (old or {}).get("note", ""), "slots": slots})
        board(S, quiet=True); print(f"look '{lk}' saved for {a[0]} as a draft ({w}×{hgt}). It becomes approved with: studio.py approve-look {a[0]} {lk} --by \"Owner\" --pilot \"which take passed\"")
        if miss: print("  ! prompt slots still missing (the H3 guide needs all seven, written from this photo): " + ", ".join(miss))
    elif cmd == "approve-look":
        S = studio(); by = opt(a, "--by"); pilot = opt(a, "--pilot")
        if len(a) < 2 or not by or not pilot: sys.exit('usage: studio.py approve-look <host> <look> --by "Owner who said yes" --pilot "the take that passed, e.g. cut-room-captions R1, facecheck 30 ms"')
        lk = slug(a[1]); lp = f"{S}/hosts/{a[0]}/looks/{lk}/look.json"; l = load(lp) or sys.exit(f"no look '{lk}' for {a[0]} (studio.py host {a[0]})")
        miss = [k for k in SLOTS if not l.get("slots", {}).get(k)]
        if miss: sys.exit("not approved: these prompt slots are empty, so nobody could use the look: " + ", ".join(miss) + f". Add them: studio.py add-look {a[0]} {lk} <photo> --slots <file.json> --replace")
        l.update({"status": "approved", "approved_by": by, "approved": today(), "pilot": pilot}); save(lp, l)
        hp = f"{S}/hosts/{a[0]}/host.json"; h = load(hp)
        if not h.get("default_look"): h["default_look"] = lk; save(hp, h)
        board(S, quiet=True); print(f"look '{lk}' of {a[0]} is approved (by {by}; pilot: {pilot})")
    elif cmd == "pull-host":
        S = studio(); P = opt(a, "--project")
        if not a or not P: sys.exit("usage: studio.py pull-host <host> [<look>] --project <folder>")
        P = os.path.abspath(os.path.expanduser(P)); h = load(f"{S}/hosts/{a[0]}/host.json") or sys.exit(f"no host '{a[0]}'"); lk = slug(a[1]) if len(a) > 1 else h.get("default_look")
        d = f"{S}/hosts/{a[0]}/looks/{lk}"; l = load(f"{d}/look.json") or sys.exit(f"no look '{lk}' for {a[0]} (studio.py host {a[0]})")
        os.makedirs(f"{P}/host", exist_ok=True); shutil.copy(f"{d}/photo.jpg", f"{P}/host/{a[0]}_{lk}.jpg"); save(f"{P}/host/host.json", {**h, "id": a[0], "look": lk, "photo": f"host/{a[0]}_{lk}.jpg", "slots": l.get("slots", {}), "look_status": l.get("status")})
        ep = load(f"{P}/episode.json")
        if ep: ep["host"] = {"name": h.get("name"), "tag": h.get("tag", "AI HOST")}; save(f"{P}/episode.json", ep)
        print(f"{P}/host/{a[0]}_{lk}.jpg and host/host.json written (voice {h.get('voice_code')}, look '{lk}' {l.get('status')})")
        if l.get("status") != "approved": print("  ! this look is a draft: show it to the owner and run a pilot take before a full set")
    elif cmd == "kit":
        S = studio(); P = opt(a, "--project") or sys.exit("usage: studio.py kit --project <folder>"); P = os.path.abspath(os.path.expanduser(P)); n = 0
        for sub in ("sfx", "music"):
            for f in glob.glob(f"{S}/kit/{sub}/*"):
                t = f"{P}/assets/{sub}/{os.path.basename(f)}"
                if os.path.isfile(f) and not os.path.exists(t): os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy2(f, t); n += 1
        print(f"{n} shared sound file(s) copied into {P}/assets")
    else: sys.exit(f"unknown command '{cmd}'. studio.py --help lists them.")

if __name__ == "__main__":
    try: main()
    except (IndexError, ValueError) as e:
        sys.exit(f"that command is missing something or has a value it cannot read ({e}). Usage:\n" + "\n".join(l for l in open(__file__).read().split("import datetime")[0].splitlines() if l.startswith("#   studio.py " + (sys.argv[1] if len(sys.argv) > 1 else ""))))
