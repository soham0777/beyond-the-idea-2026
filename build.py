"""Builds the website in docs/ from the facts in data/. Standard library only: python build.py"""
import json
import re
from collections import Counter
from html import escape as e
from pathlib import Path

HERE = Path(__file__).parent
load = lambda n: json.loads((HERE / "data" / f"{n}.json").read_text(encoding="utf-8"))
EV, FB, TEAMS, PHOTOS, SIZE = map(load, ("event", "feedback", "teams", "photos", "photo_sizes"))
REPO = "https://github.com/soham0777/beyond-the-idea-2026"
SITE = "https://soham0777.github.io/beyond-the-idea-2026/"
P = {p["id"]: p for p in PHOTOS}
TELL = REPO + "/issues/new?template=team-story.yml"
POSTS = "https://www.linkedin.com/search/results/content/?keywords=%22Beyond%20the%20Idea%22%20Sanjivani%20University%20workshop"
REMOVE = REPO + "/issues/new?template=photo-request.yml"
SAID = FB["replies"]
for t in TEAMS:
    t["slug"] = re.sub(r"[^a-z0-9]+", "-", t["team"].lower()).strip("-")
    t["key"] = t.get("photo", "team-" + t["slug"]).removeprefix("team-")     # how its slide files are named
KNOWN = [t for t in TEAMS if "line" in t]
QUIET = [t["team"] for t in TEAMS if "line" not in t]

NAV = [("index.html#days", "Two days"), ("teams.html", "Teams"), ("index.html#feedback", "Feedback"), ("index.html#numbers", "Numbers"),
       ("photos.html", "Photos"), ("toolkit.html", "Run your own")]


def page(file, title, desc, body):
    home = file == "index.html"
    links = "".join(f'<a href="{h.replace("index.html#", "#") if home else h}"{" aria-current=page" if h == file else ""}>{t}</a>' for h, t in NAV)
    (HERE / "docs" / file).write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}assets/img/share.jpg">
<meta property="og:url" content="{SITE}{"" if home else file}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1c3fd0">
<link rel="icon" href="assets/img/icon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to the story</a>
<div class="bar"><a class="home" href="{"#main" if home else "index.html"}">Beyond the <i>Idea</i></a><nav aria-label="Main">{links}</nav><details><summary>Menu</summary><nav aria-label="Main, small screens">{links}</nav></details></div>
<main id="main">
{body}
</main>
<footer><div>
<p><b>Beyond the Idea, 16 and 17 December 2026</b>An international workshop by Sanjivani University, Kopargaon, India. This page is kept by Soham Kadu, who ran the event desk and took part as a student. Shared with the university's permission.<br><br>Are you in a photo and want it changed or taken down? <a href="{REMOVE}">Ask here</a> or <a href="https://www.linkedin.com/in/soham-kadu-/">message Soham</a>. No reason needed.</p>
<p><b>Look inside</b><a href="{REPO}">Code and story on GitHub</a><a href="{REPO}/tree/main/data">All the data as files</a><a href="{REPO}/tree/main/playbook">The playbook</a></p>
<p><b>Use it</b><a href="{REPO}/blob/main/LICENSE">Code: MIT. Words: CC BY 4.0.</a><a href="{REPO}/blob/main/PRIVACY.md">Photos, names and privacy</a><a href="https://github.com/soham0777/inventx-2026-iit-jammu-journey">Soham's earlier story: InventX 2026</a></p>
</div></footer>
<script src="site.js" defer></script>
</body>
</html>
''', encoding="utf-8", newline="\n")


def img(pid, lazy=True, sizes="(max-width:760px) 92vw, 46vw"):
    w, h = SIZE[pid]
    tw = min(760, round(900 * w / h))      # the small copy is at most 760 wide and 900 tall
    return (f'<img src="assets/photos/thumb/{pid}.webp" srcset="assets/photos/thumb/{pid}.webp {tw}w, assets/photos/{pid}.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(P[pid]["alt"])}"{" loading=lazy" if lazy else ""}>')


def shot(pid, extra="", cls="shot", **k):
    p = P[pid]
    return f'<a class="{cls}" href="assets/photos/{pid}.webp" data-cap="{e(p["caption"])} ({p["time"]})"{extra}>{img(pid, **k)}</a>'


def slide(t, i, size="thumb/"):
    f, team = f'{t["key"]}-{i}.webp', e(t["team"])
    return (f'<a class="shot" href="assets/slides/{f}" data-cap="A slide from the {team} pitch deck">'
            f'<img src="assets/slides/{size}{f}" width="1280" height="720" loading="lazy" alt="Slide from the {team} pitch deck, picture {i}"></a>')


def name(t):      # the team, then its idea when that has another name
    return e(t["team"]) + (f'<small>{e(t["idea"])}</small>' if t["idea"] != t["team"] else "")


def rupees(lakh):
    return f"₹{lakh:g} lakh"


def chips(name, kind, options, label, all_text="All", extra=""):
    buttons = "".join(f'<button class="chip" data-{kind}="{e(v)}" aria-pressed="false">{e(t)}</button>' for v, t in options)
    return f'<div class="chips" data-filter="{name}" role="group" aria-label="{label}"><button class="chip" data-{kind}="" aria-pressed="true">{all_text}</button>{extra}{buttons}</div>'


def chart(w, title, text, body, head, rows):
    row = lambda r, tag: "<tr>" + "".join(f"<{tag}>{e(str(c))}</{tag}>" for c in r) + "</tr>"
    return (f'<div class="chart paper" style="--w:{w}"><h3>{title}</h3><p>{text}</p>{body}'
            f'<details><summary>Show as a table</summary><table>{row(head, "th")}{"".join(row(r, "td") for r in rows)}</table></details></div>')


def bars(rows, tip, show=str):
    top = max(v for _, v in rows)
    room = len(show(top)) * .56 + .9      # space kept for the number after the longest bar
    return f'<div class="bars" style="--r:{room:.1f}rem">' + "".join(
        f'<span class="k">{e(k)}</span><span class="v" style="--v:{v / top:.4f}" data-tip="{e(tip.format(k=k, v=show(v)))}"><i></i>{show(v)}</span>' for k, v in rows) + "</div>"


def clock(t):      # "14:05" -> "2:05 PM"
    return f'{(int(t[:2]) - 1) % 12 + 1}{t[2:]} {"AM" if int(t[:2]) < 12 else "PM"}'


# ---------- home ----------
WALL = ["onco4ai", "meghdoot", "tracex", "wealthwise", "shadow", "coolway", "quantum", "vision", "echoes", "synergy", "skillbridge", "lifelinkers", "greenspark", "agrosmart"]
by = {t["key"]: t for t in KNOWN}
hero = "".join(f'<a class="tile" style="--i:{i}" href="teams.html#{by[k]["slug"]}">{img("team-" + k, lazy=False, sizes="(max-width:980px) 48vw, 20vw")}<span>{e(by[k]["team"])}</span></a>'
               for i, k in enumerate(WALL))

asks = sorted(((t["team"], t["ask_lakh"]) for t in KNOWN if t["ask_lakh"]), key=lambda a: -a[1])
crore = f"₹{sum(a for _, a in asks) / 100:.2f} crore"
mean = lambda k: sum(r[k] for r in SAID) / len(SAID)
full = lambda k: sum(r[k] == 5 for r in SAID)
nums = "".join(f"<div><b>{n}</b><span>{t}</span></div>" for n, t in (
    (EV["registered"], f'students signed up, from {len(EV["departments"])} courses'), (EV["teams"], "teams, each with its own idea"),
    (EV["decks_uploaded"], "pitch decks in one queue"), (crore.replace(" crore", " cr"), f"is what {len(asks)} teams asked for on their slides"),
    (f'{mean("overall"):.2f}', f"out of 5 for the workshop, from {len(SAID)} replies"), (EV["certificates_sent"], "certificates sent, none failed")))

GUESTS = [
    ("potdar", "Dr. Vidyasagar Potdar in a black shirt and a red tie", "Leads the Blockchain R&D Lab at Curtin. Works on AI, blockchain and cyber security.",
     "Stopped at one student's slide, \"From pain to measurable value\", and turned it into a lesson for the whole hall.",
     [("$12M+", "in research funding"), ("23", "PhD students guided to the finish")]),
    ("saini", "Dr. Aarti Saini speaks into a microphone, in a blue and grey saree", "Studies why people buy, and what AI changes in the classroom.",
     "Followed the pitches from the front row, then took the mic and put questions to the teams.",
     [("Editor", "at the South Asian Journal of Marketing"), ("Book", "on new trends in marketing, with Palgrave Macmillan")])]
guests = "".join(
    f'<article class="guest"><img src="assets/img/guest-{k}.webp" width="880" height="1100" loading="lazy" alt="{a}"><div><h3>{g["name"]}</h3><p class="role">{g["role"]}</p><p>{e(work)}</p>'
    f'<p class="did"><b>In the hall</b>{e(did)}</p><ul class="facts">{"".join(f"<li><b>{b}</b>{t}</li>" for b, t in facts)}<li><b>{mean(k):.2f}</b>out of 5 here. {full(k)} of {len(SAID)} replies gave full marks</li></ul>'
    f'<p><a href="{g["link"]}">{g["name"]} on LinkedIn</a></p></div></article>'
    for (k, a, work, did, facts), g in zip(GUESTS, EV["guests"]))

DAYS = [("Day 1: say it in one sentence", [
    (7, "team-vision", "12:03", "The banner is up on the classroom screen. The first chairs fill, and the teams form."),
    (5, "day1-echoes-mic", "Midday", "Every team stands up and says who it helps, with what, and how. It sounds easy until you hold the mic."),
    (5, "team-ecoshine", "14:21", "Team after team, the same test. If the room can repeat your sentence, it is clear enough."),
    (7, "team-agrosmart", "15:37", "Worksheets open. Ten questions to answer, one slide for each."),
]), ("Day 2: show it, then sell it", [
    (7, "day2-demo-question", "11:34", "Vision Squad! open their real software, and Dr. Potdar has a question about it."),
    (5, "day2-demo", "11:42", "A small demo that works beats a big promise. The first pitch deck arrives at 11:59."),
    (6, "hall-coolway", "14:19", "Inside the TEDx Hall. CoolWay Infra are third in line."),
    (6, "stage-lifelinkers", "14:36", "Lights down. Life Linkers go first."),
    (12, "stage-synergy-lesson", "15:20", "One slide says \"From pain to measurable value\". Dr. Potdar stays on stage and makes a lesson of it."),
    (6, "stage-vision-listen", "On stage", "Dr. Saini asks, the team listens. Feedback comes at once, in front of everyone."),
    (6, "stage-vision-feedback", "The ask", "₹2.5 lakh, for three months and a trial in five shops. Now explain every rupee."),
    (6, "hall-potdar", "16:10", "Dr. Potdar asks Skillbridge how they differ from the big names on their own slide."),
    (6, "wall-faculty", "17:53", "The pitches are over. Time for one more photo before the guests leave."),
    (12, "all-thumbs", "All of us", "Two days in one picture. Students of pharmacy, engineering and management, both guests and the faculty."),
])]
days = "".join(f'<div class="day"><h3>{title}</h3>' + "".join(
    f'<figure class="w{w}">{shot(pid, sizes="92vw" if w == 12 else "(max-width:760px) 92vw, 55vw")}<figcaption><time>{time}</time><span>{e(text)}</span></figcaption></figure>'
    for w, pid, time, text in moments) + "</div>" for title, moments in DAYS)


def face(t):
    if t.get("photo"):
        return img(t["photo"], sizes="(max-width:560px) 92vw, (max-width:1060px) 46vw, 23vw")
    return f'<img src="assets/slides/thumb/{t["key"]}-1.webp" width="1280" height="720" loading="lazy" alt="Slide from the {e(t["team"])} pitch deck">'



def made_it(t):
    return f'<span class="built">{e(t["built"])}</span>' if "built" in t else ""


cards = "".join(
    f'<li data-area="{t["area"]}"{" data-built=yes" if "built" in t else ""}><a class="card" href="teams.html#{t["slug"]}"><span class="pic">{face(t)}{made_it(t)}</span><span class="no">{t["n"]}</span><h3>{name(t)}</h3>'
    f'<p>{e(t["line"])}</p><p class="ask">{"Asked for " + rupees(t["ask_lakh"]) if t["ask_lakh"] else "No fixed ask yet"}</p></a></li>' for t in KNOWN)
areas = [(a, a) for a in dict.fromkeys(t["area"] for t in KNOWN)]
waiting = (f'<p class="wait"><b>Four teams are missing.</b> {", ".join(QUIET[:-1])} and {QUIET[-1]} signed up, but we have no slide and no photo from them. '
           f'Is one of them yours? <a href="{TELL}">Send one photo and one sentence</a>, and your team gets its place here.</p>')

rate = "".join(
    f'<div><p><b>{q}</b><strong>{mean(k):.2f}</strong></p><div class="row" role="img" aria-label="{full(k)} people gave 5, {len(SAID) - full(k)} gave 4, nobody gave less" '
    f'data-tip="{full(k)} gave 5 out of 5, {len(SAID) - full(k)} gave 4 out of 5">{"<i></i>" * full(k)}{"<i class=f></i>" * (len(SAID) - full(k))}</div></div>'
    for k, q in (("overall", "The workshop overall"), ("potdar", "Dr. Vidyasagar Potdar's session"), ("saini", "Dr. Aarti Saini's session")))
BIG = {"Put your brain before using AI in any work", "Aligning technology and business together", "10 steps roadmap to pitch a startup idea in short but effective way !!"}
notes = "".join(
    f'<figure class="note{" big" if r["learned"] in BIG else ""}" data-team="{e(r["team"])}"><blockquote>{e(r["learned"])}</blockquote>'
    + (f'<div class="wish"><b>Suggestion</b>{e(r["suggestion"])}</div>' if "suggestion" in r else "")
    + f'<figcaption><span>{e(r["team"])}</span><time>{int(r["time"][8:10])} Dec, {clock(r["time"][11:])}</time></figcaption></figure>' for r in SAID)
heard = Counter(r["team"] for r in SAID)
pick = [(t["team"], f'{t["team"]} {heard[t["team"]]}') for t in TEAMS if heard[t["team"]]]

# the data room
groups, first = EV["groups"], "School"
dots = "".join(f'<div><div class="dots">{"<i></i>" * n}</div><p><b>{n}</b>{name}</p></div>' for name, n in groups[first].items())
who = (f'<div class="chips who" role="group" aria-label="Group the students by">' + "".join(f'<button class="chip" aria-pressed="{str(g == first).lower()}">{g}</button>' for g in groups)
       + f'</div><div class="lights">{dots}</div><script type="application/json" id="groups">{json.dumps(groups)}</script>')

ups = EV["deck_uploads"]
X = lambda t: (int(t[:2]) * 60 + int(t[3:]) - 690) / 210 * 100      # from 11:30 to 15:00
Y = lambda n: n / len(ups) * 100
line = " ".join(f"{X(t):.2f},{100 - Y(n - 1):.2f} {X(t):.2f},{100 - Y(n):.2f}" for n, (t, _) in enumerate(ups, 1))
steps = (f'<div class="steps"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polyline points="0,100 {line}"/></svg>'
         + "".join(f'<span class="y" style="--y:{Y(n):.0f}%">{n}</span>' for n in (4, 8, 12, 16))
         + "".join(f'<span class="dot" style="--x:{X(t):.2f}%;--y:{Y(n):.2f}%" data-tip="{clock(t)}: {e(team)}, deck {n} of {len(ups)}"></span>' for n, (t, team) in enumerate(ups, 1))
         + '<span class="say" style="--x:27%;--y:3%">First: Agro Smart, 11:59</span><span class="say" style="--x:5%;--y:84%">Last: CoolWay Infra, 2:32<br>First pitch: 2:36</span></div>'
         '<div class="ticks in"><span>11:30 AM</span><span>3 PM</span></div>')

slots = [f"2026-12-17 {h:02}" for h in range(21, 24)] + [f"2026-12-18 {h:02}" for h in range(21)]
hours = Counter(r["time"][:13] for r in SAID)
hour = lambda s: f'{int(s[8:10])} Dec, {clock(s[11:])}'
cols = ('<div class="cols">' + "".join(f'<div data-tip="From {hour(s)}: {hours[s]} {"reply" if hours[s] == 1 else "replies"}"><i style="--v:{hours[s] / max(hours.values()):.3f}"></i></div>' for s in slots)
        + f'</div><div class="ticks"><span>{hour(slots[0])}</span><span>{hour(slots[-1])}</span></div>')

quick = list(EV["signups_by_quarter_hour"].items())
fast = quick[0][1]
squares = f'<div class="squares" role="img" aria-label="{fast} of {EV["registered"]} squares are filled">{"<i></i>" * fast}{"<i class=o></i>" * (EV["registered"] - fast)}</div>'
THEMES = [("Turning an idea into a business", r"business|start ?up|stratup"), ("Pitching and presenting", r"pitch|present"),
          ("Customer, problem, market", r"customer|problem|market"), ("Time, and keeping it short", r"\btime\b|timing|short|90 second")]
themes = [(n, sum(bool(re.search(p, r["learned"], re.I)) for r in SAID)) for n, p in THEMES]
courses = list(EV["departments"].items())
room = (
    chart(7, f"What they asked for: {crore} in all", f"{len(asks)} teams put a figure on a slide, from {rupees(asks[-1][1])} to {rupees(asks[0][1])}. One lakh is ₹1,00,000.",
          bars(asks, "{k} asked for {v}", rupees), ("Team", "Ask"), [(k, rupees(v)) for k, v in asks])
    + chart(5, "Where they came from", f'{EV["registered"]} students from {len(courses)} courses, pharmacy to cyber security.', bars(courses, "{k}: {v} students"), ("Course", "Students"), courses)
    + chart(12, "Who they were", "Each dot is one student. Pick a group and watch them move. Most people filled in the form on Day 1, so the Day 2 count is lower than the real one.",
            who, ("Group", "Students"), [(f"{g}: {k}", v) for g, d in groups.items() for k, v in d.items()])
    + chart(7, f"{len(ups)} decks in two and a half hours", "Every dot is a pitch deck landing in the upload form on Day 2.", steps, ("Team", "Uploaded at"), [(b, clock(a)) for a, b in ups])
    + chart(5, f"{fast} sign-ups before 5 PM", "The form with the team names was ready at 4:49 PM on Day 1. Minutes later, almost everyone was in. Each square is one student.",
            squares, ("Quarter of an hour from", "Sign-ups"), quick)
    + chart(5, "What stayed with them", f"How many of the {len(SAID)} replies talk about each thing. One reply can count more than once.", bars(themes, "{v} replies: {k}"), ("Topic", "Replies"), themes)
    + chart(7, "When the feedback came in", "The form opened at 9:34 PM on Day 2. The first reply came 16 minutes later.", cols, ("Hour from", "Replies"), [(hour(s), hours[s]) for s in slots if hours[s]]))

TEN = [
    ("Can you say it in one sentence?", "Who you help, with what, and what gets better."),
    ("Who is on your team?", "Five jobs need an owner: technology, industry knowledge, selling, running it, and money."),
    ("Whose pain is it?", "How often does it hurt, and what do they do about it today?"),
    ("What do you fix?", "From a feature, to a benefit, to something you can measure."),
    ("Why now?", "What changed, so that this works today and did not five years ago?"),
    ("Can you show it?", "One working thing on screen says more than a page of text."),
    ("What have you proved?", "Interviews, tests, orders. If it is zero, say zero."),
    ("Who else solves it?", "Doing nothing is a competitor too."),
    ("Where do you stand?", "The market, the price, and what is left after costs."),
    ("How much do you need?", "And what will be true when the money is spent?"),
]

# the one-sentence exercise starts with real ideas from the stage
EX = [("Vision Squad!", "small shops", "stop selling their last bottle twice", "one stock count for the counter and online orders"),
      ("Life Linkers", "older people and busy families", "take every medicine on time", "a box that rings and tells the family"),
      ("Meghdoot", "farmers", "know when rain will reach their own field", "a weather station that stands on the farm"),
      ("Shadow Protocol", "first-time job seekers", "spot a fake offer before they pay", "a risk score that explains itself"),
      ("DermaSense", "nurses", "check a wound without lifting the dressing", "a foil strip and a small reader"),
      ("Synergy", "people with a balcony garden", "keep their plants alive while they are away", "stored rain and a soil sensor")]

LANES = [
    ("Day 1, 16 December",),
    ("11:07", "o", "While the first session runs, the attendance form and the certificate are started."),
    ("11:44", "o", "The form is published, and the link goes out."),
    ("14:00", "o", "Name sheets for 17 desks. Then three more teams join, so there is a second file."),
    ("15:58", "p", "Same person, other badge. The problem: gifts make people smile for one day, then sit in a drawer."),
    ("16:39", "p", "Time to make the first ten slides. They come out correct, and completely lifeless."),
    ("16:49", "o", "All 20 team names go into the form. By 5 PM, 67 students have signed up."),
    ("21:17", "p", "The slides go in the bin. New idea: a lamp that holds a family memory. It gets a Marathi name, Aathvan."),
    ("21:36", "o", "Thank-you gifts for both guests are ready to print: portraits you can only see with a light behind them."),
    ("22:15", "p", "The laptop battery dies in the middle of it all."),
    ("22:45", "o", "The certificate and its email take shape."),
    ("23:00", "p", "Every slide is checked, one by one. Most need another round."),
    ("Day 2, 17 December",),
    ("10:26", "p", "The deck still looks like a machine made it. Out go the stock pictures. In go the real lamp file, the real costs and a page that works."),
    ("10:30", "o", "The certificate is redrawn: a bulb, a rocket, and a flight path from India to Australia."),
    ("11:59", "o", "One upload form, one laptop, no cable swapping. The first deck lands."),
    ("12:06", "o", "The tracker has missed that deck. Found and fixed."),
    ("12:44", "o", "Message to every team: be at the TEDx Hall by 1:50 PM."),
    ("13:12", "p", "A two-minute pitch script, less than an hour before the hall fills."),
    ("14:36", "o", "The first team walks on stage, four minutes after the last deck came in."),
    ("21:34", "o", "The feedback form and the photo folder open. The first reply comes 16 minutes later."),
    ("Day 3, 18 December",),
    ("17:12", "o", "74 certificates leave in one go, each one checked against the sign-up list. None fail."),
]

BROKE = [
    ("The tracker missed the first deck", "A sheet showed which team had uploaded its deck. It skipped the very first one. Google Forms adds a fresh row for every answer, and that pushed the formula one row too low.", "Point formulas at the whole column, and send one real test answer before you share the form."),
    ("We lost the Day 2 headcount", "The form opened on Day 1 and asked \"which days did you attend?\" Anyone who filled it in that day could only tick Day 1. 52 people ticked both days. The true number is probably higher, and we cannot prove it.", "Do a ten-second check-in each morning."),
    ("Two certificates are still waiting", "Two students typed only a first name. A certificate needs a full one.", "Ask for first name and last name in two boxes."),
    ("Three teams came after the desk sheets were ready", "So there was a second file to make and print.", "Make the sheets with a script, not by hand. Ours is in the toolkit."),
    ("Four teams left no story behind", "16 of 20 teams uploaded a deck. The other four have no slide and no photo here.", "Ask for the one-sentence pitch in the sign-up form, on Day 1."),
    ("The first certificate was dull", "It was correct, and nobody would have shared it.", "Show your design to one honest person early. Then listen."),
]
ten = "".join(f"<li><b>{q}</b>{a}</li>" for q, a in TEN)
lanes = "".join(f'<li class="all"><h4>{x[0]}</h4></li>' if len(x) == 1 else f'<li class="{x[1]}"><time>{x[0]}</time>{e(x[2])}</li>' for x in LANES)
broke = "".join(f"<li><h3>{a}</h3><p>{e(b)}</p><p><strong>Next time:</strong> {e(c)}</p></li>" for a, b, c in BROKE)

MADE = [(6, "event-banner", 1600, 900, "The banner", "On the classroom screen on Day 1, and on top of every form and email.", "Event banner of Beyond the Idea with both guests"),
        (6, "deck-queue-slide", 1400, 788, "The upload slide", "One QR code instead of twenty laptops and one cable.", "Slide with a QR code and four steps to submit a pitch deck"),
        (8, "certificate-sample", 1600, 1131, "The certificate", "The first version was correct, and dull. This is the one that went out, without a name or signatures.", "Sample certificate with a light bulb and a rocket"),
        (4, "certificate-email", 402, 700, "The email", "It carried 74 certificates. The name in this picture is made up.", "Email that opens with: Everyone has ideas. You went beyond yours."),
        (12, "guest-gifts", 1800, 484, "The gifts", "A portrait for each guest, 3D-printed in white. It looks blank until light falls through it. These are computer previews.", "Four previews of framed portraits, with and without light")]
made = "".join(f'<figure class="w{w}"><a class="shot" href="assets/img/{i}.webp" data-cap="{t}. {d}"><img src="assets/img/{i}.webp" width="{iw}" height="{ih}" loading="lazy" alt="{a}"></a>'
               f'<figcaption><b>{t}</b>{d}</figcaption></figure>' for w, i, iw, ih, t, d, a in MADE)

page("index.html", "Beyond the Idea: two days, 20 student teams, one stage",
     "Every team, every pitch, every reply: 76 students, 20 teams and two guests at Sanjivani University, December 2026. With photos, slides, data and a free kit to run your own.", f'''
<section class="hero" aria-label="Beyond the Idea">
<div class="title"><h1>Beyond the <b>Idea</b></h1>
<p>Two days. Twenty student teams. Two guests, from Australia and Delhi. One question for everyone: will it work as a business?</p>
<div class="go"><a class="btn" href="#teams">Meet the teams</a><a class="btn line" href="#film">Watch the film</a><span>Sanjivani University, Kopargaon, India<br>16 and 17 December 2026</span></div></div>
{hero}
</section>

<section><div class="wrap">
<div class="nums">{nums}</div>
<figure class="film" id="film"><video src="assets/video/two-days.mp4" poster="assets/photos/all-thumbs.webp" controls playsinline preload="none" width="1920" height="1080" aria-label="Short silent film of the two days, with captions on screen"></video>
<figcaption class="small">The two days in under a minute, from photos and clips by the students and the event desk. There is no sound.</figcaption></figure>
</div></section>

<section class="navy"><div class="wrap">
<h2>Two guests who wanted proof, not promises</h2>
<p class="lead">Sanjivani University invited them for an international workshop with a long name: Turning Innovation into a Viable Business. On the first day they taught. On the second, they sat down and listened to the pitches.</p>
<div class="guests">{guests}</div>
<p class="small">The portraits and profile facts come from the guests' own public pages, December 2026.</p>
</div></section>

<section id="days"><div class="wrap">
<h2>Two days, from one sentence to the stage</h2>
{days}
<div class="go"><a class="btn" href="photos.html">See all {len(PHOTOS)} photos</a></div>
</div></section>

<section class="mist" id="teams"><div class="wrap">
<h2>Meet the teams</h2>
<p class="lead">They found their problems on farms, in hostels, hospitals, small shops and on the highway. Most ideas are still a plan. {sum("built" in t for t in KNOWN)} teams say on their slides that they have already built something. Open a team to see its slides, its numbers and what its members said.</p>
{chips("cards", "area", areas, "Show teams", f"All {len(KNOWN)}", f'<button class="chip" data-built="yes" aria-pressed="false">Already built something ({sum("built" in t for t in KNOWN)})</button>')}
<ol class="cards">{cards}</ol>
{waiting}
</div></section>

<section class="sun" id="feedback"><div class="wrap">
<h2>All {len(SAID)} replies. Nobody gave less than 4 out of 5.</h2>
<p class="lead">This is the whole feedback sheet, not a selection. Every reply is word for word, typing mistakes and all. We left out the names and kept the teams.</p>
<div class="paper rate">{rate}<p class="key"><span><i></i>5 out of 5</span><span><i class="f"></i>4 out of 5</span><span>Each block is one reply.</span></p></div>
<h3 class="sub">What is the most important thing you learned?</h3>
{chips("notes", "team", pick, "Show replies from", f"All teams {len(SAID)}")}
<div class="notes">{notes}</div><button class="btn more">Show all {len(SAID)} replies</button>
</div></section>

<section id="after"><div class="wrap after">
<div><b>{EV["linkedin_posts"]}</b><p>students told their own network about it on LinkedIn by 19 December. Several say the same thing in different words: having the idea is the easy part, the work starts after it.</p>
<a class="btn line" href="{POSTS}">See the posts on LinkedIn</a></div>
<figure><blockquote>Keep innovating, keep exploring, and keep believing in your ideas!</blockquote><figcaption>Dr. Aarti Saini, to the students, <a href="{EV["guests"][1]["link"]}recent-activity/all/">on LinkedIn</a> after the workshop</figcaption></figure>
</div></section>

<section class="mist" id="numbers"><div class="wrap">
<h2>The event in numbers</h2>
<p class="lead">Everything we could count, from the sign-up sheet, the upload form, the slides and the feedback. Point at a bar for the detail, or open the table below it.</p>
<div class="room">{room}</div>
<div class="go"><a class="btn line" href="{REPO}/tree/main/data">Get the data as files</a></div>
</div></section>

<section class="navy" id="ten"><div class="wrap">
<h2>Ten questions every idea has to answer</h2>
<p class="lead">The guests did not start with slides. They started with questions. Here they are in our own words. Answer all ten, and you have a pitch too.</p>
<ol class="ten">{ten}</ol>
<div class="pitch" id="pitch"><div><h3 class="sub">Try question one yourself</h3><p>This was the Day 1 exercise: your whole idea in one sentence. Fill in three boxes and read it out loud.</p>
<label for="p1">We help</label><input type="text" id="p1" maxlength="80" autocomplete="off" placeholder="{EX[0][1]}">
<label for="p2">to</label><input type="text" id="p2" maxlength="90" autocomplete="off" placeholder="{EX[0][2]}">
<label for="p3">with</label><input type="text" id="p3" maxlength="90" autocomplete="off" placeholder="{EX[0][3]}"></div>
<div class="line"><p id="line" aria-live="polite">We help <b>{EX[0][1]}</b> to <b>{EX[0][2]}</b> with <b>{EX[0][3]}</b>.</p><p id="count">This is the idea of {EX[0][0]}, in our words.</p>
<div class="go"><button class="btn" data-copy="line">Copy</button><button class="btn line" id="other">Show another team</button></div></div>
<script type="application/json" id="examples">{json.dumps(EX, ensure_ascii=False)}</script></div>
</div></section>

<section id="made"><div class="wrap">
<h2>Everything we made for it</h2>
<p class="lead">One event desk, two days, and a lot of small things that had to look good and work the first time.</p>
<div class="day made">{made}</div>
</div></section>

<section class="mist" id="badges"><div class="wrap">
<div class="me"><img src="assets/img/soham.webp" width="480" height="480" alt="Soham Kadu in the university blazer, smiling with a thumb up" loading="lazy">
<div><h2>One student, two badges</h2>
<p class="lead">Soham Kadu studies AI and machine learning at Sanjivani University. For two days Soham ran the event desk: forms, desk sheets, the deck queue, certificates, gifts and messages. Soham was also a participant, with a pitch to finish like everyone else.</p>
<p class="lead">On the first night a full set of slides went into the bin, and the laptop battery died at 10:15 PM. By morning there was a new idea: a lamp that holds a memory.</p></div></div>
<div class="lamp" id="lamp"><div class="pics"><img src="assets/img/lamp-day.webp" width="1600" height="900" alt="A white cylinder lamp with a faint raised pattern" loading="lazy"><img id="night" src="assets/img/lamp-night.webp" width="1600" height="900" alt="The same lamp switched on: a father runs beside his daughter's bicycle" loading="lazy"></div>
<div class="say"><p class="mr" lang="mr">आठवण</p><p><b>Aathvan means memory.</b> Your family photo becomes a 3D-printed lamp. Switched off, it is plain white. Switched on, the day comes back.</p>
<label for="dim">Dimmer</label><input type="range" id="dim" min="0" max="100" value="100">
<a class="btn" href="aathvan/index.html">Make a lamp from your photo</a></div></div>
<p class="small">The lamp is a computer picture of the real print file, and the photo on it was made with AI.</p>
<details class="more"><summary>Read both days, minute by minute</summary><ol class="lanes"><li class="o head">Organiser</li><li class="p head">Participant</li>{lanes}</ol></details>
</div></section>

<section id="broke"><div class="wrap">
<h2>What broke, and how to fix it</h2>
<p class="lead">A perfect event teaches nobody anything. This is what went wrong, so it does not have to go wrong for you.</p>
<ul class="broke">{broke}</ul>
</div></section>

<section class="sun" id="take"><div class="wrap">
<h2>Take it and run your own</h2>
<p class="lead">The forms, messages and scripts from these two days are here, cleaned up and free to use. Change the names and it is your event.</p>
<div class="kit">
<a href="toolkit.html#forms"><h3>Three forms</h3><p>Sign-up, deck upload and feedback, question by question.</p></a>
<a href="toolkit.html#desks"><h3>Desk name sheets</h3><p>Type your team names and print, right on the page.</p></a>
<a href="toolkit.html#queue"><h3>The deck queue</h3><p>Twenty teams, one laptop, no cable swapping.</p></a>
<a href="toolkit.html#messages"><h3>Group messages</h3><p>What we sent on WhatsApp, ready to copy.</p></a>
<a href="toolkit.html#certificates"><h3>Certificates in one go</h3><p>Right name, right person, and no repeats if you press send twice.</p></a>
<a href="toolkit.html#gifts"><h3>Gifts that light up</h3><p>Turn a portrait into a thank-you for your guest.</p></a>
</div>
<div class="try"><div><h3 class="sub">See your name on the certificate</h3><p>This is the design the students got. Yours says SAMPLE and has no signatures. For the real one, you have to stand up and pitch.</p>
<label for="name">Your name</label><input type="text" id="name" maxlength="40" autocomplete="off" placeholder="Your Name Here"></div>
<div class="cert"><img src="assets/img/certificate-sample.webp" width="1600" height="1131" alt="Sample certificate of participation" loading="lazy"><span aria-live="polite">Your Name Here</span></div></div>
</div></section>

<section class="thanks navy"><img src="assets/photos/all-hall.webp" width="{SIZE["all-hall"][0]}" height="{SIZE["all-hall"][1]}" loading="lazy" alt="{e(P["all-hall"]["alt"])}"><div class="wrap">
<h2>You have an idea too. Go beyond it.</h2>
<p class="lead">Thank you to Dr. Potdar and Dr. Saini for the questions, to the faculty and Sanjivani University for the stage, and to the {EV["registered"]} students who signed up to find out.</p>
<div class="go"><a class="btn" href="{REPO}">Open the repo on GitHub</a><a class="btn line" href="toolkit.html">Run your own event</a></div>
</div></section>''')

# ---------- teams ----------
entries = ""
for t in KNOWN:
    if t.get("photo"):
        pics = shot(t["photo"], lazy=t["n"] > 1, sizes="(max-width:860px) 92vw, 55vw") + (shot(t["photo2"]) if t.get("photo2") else "")
        rest = range(1, t["slides"] + 1)
    else:
        pics, rest = slide(t, 1, ""), range(2, t["slides"] + 1)
    money = (f'{rupees(t["ask_lakh"])}' + (f'<small>Planned price: {t["price"]}</small>' if t.get("price") else "")) if t["ask_lakh"] else f'<small>{e(t["ask_note"])}</small>'
    said = "".join(f'<q>{e(r["learned"])}</q>' for r in SAID if r["team"] == t["team"])
    entries += f'''<article class="team" id="{t["slug"]}"><div>
<div class="spread"><div>{pics}</div><div><span class="no">{t["n"]}</span><h2>{name(t)}</h2>
<p class="lead">{e(t["line"])}</p>
<dl><div><dt>The problem</dt><dd>{e(t["problem"])}</dd></div><div><dt>Their answer</dt><dd>{e(t["answer"])}</dd></div><div><dt>Proof so far</dt><dd>{f'<b class="built">{e(t["built"])}</b> ' if "built" in t else ""}{e(t["proof"])}</dd></div><div><dt>The ask</dt><dd class="money">{money}</dd></div></dl></div></div>
<div class="slides">{"".join(slide(t, i) for i in rest)}</div>
<h3>What they say they learned</h3>
<div class="said">{said}</div>
</div></article>
'''
page("teams.html", "The teams: Beyond the Idea 2026", "The student teams of Beyond the Idea: the problem, the answer, the proof, the ask, their own slides and their own words.", f'''
<section class="navy"><div class="wrap top">
<h1>The teams, in stage order</h1>
<p class="lead">Photos from the two days, a few slides from each deck, and the numbers the teams put on them. These are student ideas at an early stage. The figures are their own plans, and we did not check them.</p>
</div></section>
<nav class="jump" aria-label="Teams"><div>{"".join(f'<a href="#{t["slug"]}">{e(t["team"])}</a>' for t in KNOWN)}</div></nav>
{entries}<section><div class="wrap">{waiting}</div></section>''')

# ---------- photos ----------
parts = [(p, p) for p in dict.fromkeys(p["part"] for p in PHOTOS)]
wall = "".join(shot(p["id"], cls="", extra=f' data-part="{p["part"]}" style="--a:{SIZE[p["id"]][0] / SIZE[p["id"]][1]:.3f}"', sizes="(max-width:700px) 92vw, 33vw", lazy=i > 5)
               for i, p in enumerate(PHOTOS))
page("photos.html", "Photos: Beyond the Idea 2026", f"{len(PHOTOS)} photos from the workshop at Sanjivani University, most of them taken by the students themselves.", f'''
<section><div class="wrap top">
<h1>The two days, as we saw them</h1>
<p class="lead">{len(PHOTOS)} photos by the students and the event desk. We fixed the light, the colour and the crop, and left the people as they are. Open one to walk through them all.</p>
{chips("wall", "part", parts, "Show photos from")}
<div class="wall">{wall}</div>
</div></section>''')

# ---------- toolkit ----------
forms = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(f["title"])}</summary><p>{e(f["why"])}</p><ol>{"".join(f"<li>{e(q)}</li>" for q in f["questions"])}</ol></details>'
                for i, f in enumerate(load("forms")))
msgs = "".join(f'<article><header><h3>{e(m["title"])}</h3><button class="btn line" data-copy="m{i}">Copy</button></header><p class="small">{e(m["when"])}</p><div class="msg" id="m{i}">{e(m["text"])}</div></article>'
               for i, m in enumerate(load("messages")))
T = REPO + "/tree/main/toolkit"
page("toolkit.html", "Run your own event: the Beyond the Idea toolkit", "Forms, WhatsApp messages, desk sheets, a one-laptop deck queue, bulk certificates and 3D-printed gifts. Free to copy.", f'''
<section class="navy"><div class="wrap top">
<h1>Run your own, in six pieces</h1>
<p class="lead">This is what one student used to run the desk for {EV["registered"]} people. It needs a Google account and one laptop. The gifts need a 3D printer. Take only what you need.</p>
<div class="chips" style="margin-bottom:0">{"".join(f'<a class="chip" href="#{i}" style="display:inline-flex;align-items:center;text-decoration:none">{t}</a>' for i, t in (("forms", "Forms"), ("desks", "Desk sheets"), ("queue", "Deck queue"), ("messages", "Messages"), ("certificates", "Certificates"), ("gifts", "Gifts")))}</div>
</div></section>
<section><div class="wrap" style="padding-top:0">

<div class="tool" id="forms"><div><h2>Three forms</h2><p>One to sign in, one to upload the deck, one to say how it went. Every team picks its name from the same list, so the answers always match.</p>
<ul class="tick"><li>Ask for the name "exactly as it should appear on your certificate".</li><li>Make the team a dropdown, never a text box.</li><li>Say what you will use each answer for.</li></ul></div>
<div class="qs">{forms}</div></div>

<div class="tool" id="desks"><div><h2>Desk name sheets</h2><p>Type your teams, one per line. You get two big names on each A4 page. Cut along the middle and stand them on the desks.</p>
<p>Want a Word file instead? <a href="{T}/desk-sheets">The script is here</a>.</p></div>
<div><label for="names" style="font-weight:620">Team names</label><textarea id="names" rows="8" style="margin-top:.5rem">Life Linkers
Echoes
CoolWay Infra
Quantum Shield</textarea><div class="go"><button class="btn" id="print">Print the sheets</button></div></div></div>

<div class="tool" id="queue"><div><h2>The deck queue</h2><p>Twenty laptops and one HDMI cable can eat an hour of stage time. So nobody plugged anything in.</p>
<ul class="tick"><li>Show a QR slide before lunch. Each team leader uploads one file.</li><li>A tracker sheet shows who has uploaded and who has not.</li><li>Every deck runs from one laptop, in a fixed order.</li><li>Uploaded again? The newest file wins.</li></ul>
<p>The tracker is one formula. It reads the whole column on purpose: our first version missed a deck because it did not.</p><div class="go"><a class="btn" href="{T}/deck-queue">Get the formula and the QR slide</a></div></div>
<div><img src="assets/img/deck-queue-slide.webp" width="1400" height="788" alt="Slide titled Submit your pitch deck, with a QR code and four steps" loading="lazy"></div></div>

<div class="tool" id="messages"><div><h2>Messages for the group</h2><p>The group chat is where everyone looks first. Put the action on top, the deadline in bold, and keep it short. The stars make words bold in WhatsApp.</p></div><div class="msgs">{msgs}</div></div>

<div class="tool" id="certificates"><div><h2>Certificates in one go</h2><p>A small Google Apps Script reads the attendance sheet and sends each student their own PDF from your Gmail.</p>
<ul class="tick"><li>It can send one test to you first.</li><li>It stops if the sheet was sorted or edited, so nobody gets another person's certificate.</li><li>It marks each row after sending. Press it twice and nobody gets two.</li><li>It checks Gmail's daily limit before it starts.</li></ul>
<p>Ours sent {EV["certificates_sent"]}, and {EV["certificates_failed"]} failed. The artwork itself is not in the repo, so nobody can print a false one.</p><div class="go"><a class="btn" href="{T}/certificates">Get the sender and its test</a></div></div>
<div><img src="assets/img/certificate-sample.webp" width="1600" height="1131" alt="Sample certificate without a name or signatures" loading="lazy">
<img src="assets/img/certificate-email.webp" width="402" height="700" alt="The email each student got, with an example name. It opens with: Everyone has ideas. You went beyond yours." loading="lazy" style="width:min(100%,24rem);margin-top:1.5rem">
<p class="small" style="margin-top:.7rem">The email that carried it, shown with a made-up name.</p></div></div>

<div class="tool" id="gifts"><div><h2>Gifts that light up</h2><p>Instead of a bouquet: each guest's portrait as a white 3D-printed panel in an orange frame. Hold it to a window and the face appears.</p>
<ul class="tick"><li>Both gifts fit on one plate of a small printer.</li><li>The slicer said 7 hours and 1 minute, and 65.6 g of plastic.</li><li>No bulb and no wires.</li><li>The flat portraits came from <a href="https://lithophanemaker.com">lithophanemaker.com</a>. Our script makes the round lamp.</li></ul><div class="go"><a class="btn" href="{T}/lithophane">Get the photo-to-3D script</a><a class="btn line" href="aathvan/index.html">Try it in your browser</a></div></div>
<div><img src="assets/img/guest-gifts.webp" width="1800" height="484" alt="Computer previews of two framed portraits with light behind them, one without light, and the back" loading="lazy"><p class="small" style="margin-top:.7rem">Computer previews, made before printing.</p></div></div>
</div></section>''')
# ---------- team table in the README ----------
rows = "".join(f'| <img src="docs/assets/{"photos/thumb/" + t["photo"] if t.get("photo") else "slides/thumb/" + t["key"] + "-1"}.webp" width="190" alt="Team {t["team"]}"> | [**{t["team"]}**]({SITE}teams.html#{t["slug"]}) | {t["line"]} | {rupees(t["ask_lakh"]) if t["ask_lakh"] else "not fixed yet"} |\n' for t in KNOWN)
readme = HERE / "README.md"
top, rest = readme.read_text(encoding="utf-8").split("<!-- teams -->")
readme.write_text(top + "<!-- teams -->\n| | Team | What they are building | The ask |\n|---|---|---|---|\n" + rows + "<!-- /teams -->" + rest.split("<!-- /teams -->")[1], encoding="utf-8", newline="\n")
print("built", sorted(p.name for p in (HERE / "docs").glob("*.html")))
