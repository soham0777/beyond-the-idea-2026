"""Stops private details, broken links and wrong totals before they go public: python check.py"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).parent
bad = []
load = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8"))

# 1. Private details. Made-up addresses end in .invalid, and nothing else is allowed.
PRIVATE = {"email": r"[\w.+-]+@(?!test\.invalid)[\w-]+\.[a-z]{2,}", "phone": r"(?<![\d.])(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?![\d.])",
           "student ID": r"\b(?:\d{2}[A-Z]{2,5}\d{2,}|[A-Z]{2,5}\d{8,}|20\d{8,})\b", "Google link": r"(?:docs|drive|forms)\.(?:google\.com|gle)/\S+|forms\.gle/\S+",
           "token": r"gh[pousr]_\w{20,}|AIza[\w-]{30,}", "home folder": r"[A-Z]:[\\/]Users[\\/]\w+"}
TEXT = {".html", ".css", ".js", ".json", ".md", ".py", ".yml", ".gs", ".txt", ".svg", ""}
files = [f for f in ROOT.rglob("*") if f.is_file() and not {".git", "__pycache__"} & set(f.parts)]
for f in files:
    if f.suffix in TEXT and f.name != "check.py":
        t = re.sub(r"data:[\w/+;-]+base64,[\w+/=]+", "", f.read_text(encoding="utf-8"))
        for what, pattern in PRIVATE.items():
            bad += [f"{f.relative_to(ROOT)}: {what}: {m}" for m in re.findall(pattern, t)]

# 2. Photos must not carry camera or place data.
for f in files:
    if f.suffix in {".webp", ".jpg", ".png"}:
        b = f.read_bytes()
        if b"Exif\0\0" in b or b"EXIF" in b[:4000] + b[-70000:] or b"http://ns.adobe.com/xap" in b:
            bad.append(f"{f.relative_to(ROOT)}: has camera data")


# 3. Every local link, image and #place must exist, and every image needs alt text.
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        if tag == "img" and "alt" not in a:
            bad.append(f"image without alt text: {a.get('src')}")
        self.links += [a[k] for k in ("href", "src", "poster") if a.get(k)] + [s.split()[0] for s in a.get("srcset", "").split(",") if s.strip()]


pages = {}
for f in (ROOT / "docs").rglob("*.html"):
    pages[f.resolve()] = p = Page()
    p.feed(f.read_text(encoding="utf-8"))
for f, p in pages.items():
    for link in p.links:
        if re.match(r"https?:|data:", link):
            continue
        path, _, place = link.partition("#")
        target = (f.parent / path).resolve() if path else f
        target = target / "index.html" if target.is_dir() else target
        if not target.exists() or (place and target in pages and place not in pages[target].ids):
            bad.append(f"{f.name}: broken link {link}")
for f in files:
    if f.suffix == ".md":
        for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", f.read_text(encoding="utf-8")):
            if not (f.parent / link).exists():
                bad.append(f"{f.relative_to(ROOT)}: broken link {link}")

# 4. The numbers must agree with each other.
ev, fb, teams, photos, sizes = map(load, ("event", "feedback", "teams", "photos", "photo_sizes"))
for name, parts in ev["groups"].items():
    if sum(parts.values()) != ev["registered"]:
        bad.append(f"{name} does not add up to {ev['registered']}")
if sum(ev["departments"].values()) != ev["registered"]:
    bad.append("courses do not add up")
names = {t["team"] for t in teams}
for r in fb["replies"]:
    if set(r) - {"time", "team", "overall", "potdar", "saini", "learned", "suggestion"} or r["team"] not in names or not {r["overall"], r["potdar"], r["saini"]} <= set(range(1, 6)):
        bad.append(f"feedback reply has a wrong team, rating or extra detail: {r['time']}")
if [t["n"] for t in teams] != list(range(1, ev["teams"] + 1)) or sum("line" in t for t in teams) != ev["decks_uploaded"]:
    bad.append("team list and deck count do not agree")
ids = {p["id"] for p in photos}
if not ids == set(sizes) == {f.stem for f in (ROOT / "docs/assets/photos").glob("*.webp")} == {f.stem for f in (ROOT / "docs/assets/photos/thumb").glob("*.webp")}:
    bad.append("photo list and photo files do not agree")

print("\n".join(bad) or f"all good: {len(files)} files, {len(pages)} pages, {len(ids)} photos")
sys.exit(bool(bad))
