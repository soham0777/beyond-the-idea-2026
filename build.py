"""Builds the website in docs/ from the facts in data/. Standard library only: python build.py"""
import json
from html import escape as e
from pathlib import Path

HERE = Path(__file__).parent
load = lambda n: json.loads((HERE / "data" / f"{n}.json").read_text(encoding="utf-8"))
EV, FB, TEAMS, PHOTOS = load("event"), load("feedback"), load("teams"), load("photos")
SIZE = load("photo_sizes")
REPO = "https://github.com/soham0777/beyond-the-idea-2026"
SITE = "https://soham0777.github.io/beyond-the-idea-2026/"
P = {p["id"]: p for p in PHOTOS}
TELL = REPO + "/issues/new?template=team-story.yml"
REMOVE = REPO + "/issues/new?template=photo-request.yml"

NAV = [("index.html#days", "Two days"), ("index.html#teams", "Teams"), ("index.html#feedback", "Feedback"),
       ("index.html#badges", "Two badges"), ("photos.html", "Photos"), ("toolkit.html", "Run your own")]


def page(file, title, desc, body, cls=""):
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
<meta name="theme-color" content="#0f0e16">
<link rel="icon" href="assets/img/icon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to the story</a>
<div class="bar"><a class="home" href="{"#main" if home else "index.html"}">Beyond the Idea</a><nav aria-label="Main">{links}</nav><details><summary>Menu</summary><nav aria-label="Main, small screens">{links}</nav></details></div>
<main id="main">
{body}
</main>
<footer><div>
<p><b>Beyond the Idea, 16 and 17 December 2026</b>An international workshop by Sanjivani University, Kopargaon, India. This page is kept by Soham Kadu, who ran the event desk and took part as a student. Shared with the university's permission.<br><br>Are you in a photo and want it changed or taken down? <a href="{REMOVE}">Ask here</a> or <a href="https://www.linkedin.com/in/soham-kadu-/">message Soham</a>. No reason needed.</p>
<p><b>Look inside</b><a href="{REPO}">Code and story on GitHub</a><a href="{REPO}/tree/main/playbook">The playbook</a><a href="{REPO}/tree/main/data">The numbers as data</a></p>
<p><b>Use it</b><a href="{REPO}/blob/main/LICENSE">Code: MIT. Words: CC BY 4.0.</a><a href="{REPO}/blob/main/PRIVACY.md">Photos, names and privacy</a><a href="https://github.com/soham0777/inventx-2026-iit-jammu-journey">Soham's earlier story: InventX 2026</a></p>
</div></footer>
<script src="site.js" defer></script>
</body>
</html>
''', encoding="utf-8", newline="\n")


def img(pid, lazy=True, sizes="(max-width:860px) 92vw, 46vw"):
    w, h = SIZE[pid]
    tw = min(760, round(900 * w / h))      # the small copy is at most 760 wide and 900 tall
    return (f'<img src="assets/photos/thumb/{pid}.webp" srcset="assets/photos/thumb/{pid}.webp {tw}w, assets/photos/{pid}.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(P[pid]["alt"])}"{" loading=lazy" if lazy else ""}>')


def shot(pid, cls="", extra="", **k):
    p = P[pid]
    return f'<a class="{cls}" href="assets/photos/{pid}.webp" data-cap="{e(p["caption"])} ({p["time"]})"{extra}>{img(pid, **k)}</a>'


# ---------- home ----------
groups = EV["groups"]
first = "School"
lights = "".join(f'<div><div class="dots">{"<i></i>" * n}</div><p><b>{n}</b>{name}</p></div>' for name, n in groups[first].items())

MOMENTS = [
    ("Day 1: learn it in the classroom",),
    ("w7", "day1-banner", "12:03", "The banner is up on the classroom screen. Students sign in on their phones, pick a team and take a seat."),
    ("w5", "day1-echoes-mic", "Afternoon", "Every team stands up and says its idea in one sentence: who it helps, with what, and how. It sounds easy until you hold the mic."),
    ("w5", "day1-ecoshine", "14:21", "Team after team, the same test. If the room can repeat your sentence back, it is clear enough."),
    ("w7", "day1-agrosmart", "15:37", "Worksheets open, ten questions to answer, one slide for each."),
    ("Day 2: stand up and sell it",),
    ("w7", "day2-demo-question", "11:34", "Vision Squad! open their real software, and Dr. Potdar has a question about it."),
    ("w5", "day2-demo", "11:42", "A small demo that works beats a big promise. The first pitch decks start arriving at 11:59."),
    ("w7", "hall-shadow-seated", "14:24", "Inside the TEDx Hall. Shadow Protocol wait for their turn, tenth in line."),
    ("w5", "stage-lifelinkers", "14:36", "Lights down. Life Linkers go first."),
    ("w12", "stage-synergy-lesson", "15:20", "A student's slide says \"From pain to measurable value\". Dr. Potdar stays on stage and turns that one slide into a lesson for the hall."),
    ("w6", "stage-vision-listen", "The questions", "Dr. Saini asks, the team listens. Feedback comes at once, in front of everyone."),
    ("w6", "stage-vision-feedback", "The ask", "₹2.5 lakh, for three months and a trial in five shops. Now explain every rupee."),
]
moments = "".join(
    f'<li class="day"><h3>{m[0]}</h3></li>' if len(m) == 1 else
    f'<li class="{m[0]}">{shot(m[1], sizes="92vw" if m[0] == "w12" else "(max-width:860px) 92vw, 55vw")}<time>{m[2]}</time><p>{e(m[3])}</p></li>'
    for m in MOMENTS)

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
ten = "".join(f"<li><p><b>{q}</b><span>{a}</span></p></li>" for q, a in TEN)

cards = ""
for t in TEAMS:
    num = f'<span class="num" aria-hidden="true">{t["n"]}</span>'
    if "line" not in t:
        cards += (f'<li class="off"><div class="pic"><span>waiting for its light</span>{num}</div><h3>{t["team"]}</h3>'
                  f'<p class="note">We have no deck or photo from this team yet. Is it yours? <a href="{TELL}">Send one photo and one sentence</a> and this panel lights up.</p></li>')
        continue
    more = ""
    if t.get("photo"):
        pic = shot(t["photo"], "pic", sizes="(max-width:620px) 92vw, (max-width:1000px) 46vw, 31vw").replace("</a>", num + "</a>")
    else:
        pic = (f'<a class="pic" href="{t["link"]}"><img src="assets/img/{t["image"]}.webp" width="1200" height="375" loading="lazy" style="object-position:92% 50%" '
               f'alt="Exploded 3D model of the DermaSense sensor strip and its clip-on reader">{num}</a>')
        more = f' <a href="{t["link"]}">See the project</a>'
    idea = "" if t["idea"].casefold() == t["team"].casefold() else f'<small>{e(t["idea"])}</small>'
    cards += f'<li>{pic}<h3>{e(t["team"])}{idea}</h3><p>{e(t["line"])}</p><p class="note">{e(t["note"])}{more}</p></li>'

cards += ('<li class="next"><a class="pic" href="#ten"><span>Your idea</span><span class="num" aria-hidden="true">21</span></a><h3>Your team</h3>'
          '<p>Who do you help, with what, and what gets better?</p><p class="note"><a href="#ten">Answer the ten questions</a> and this panel is yours.</p></li>')

rate = "".join(
    f'<div><b>{e(r["question"])}</b><div class="row" role="img" aria-label="{r["five"]} people gave 5, {r["four"]} gave 4, nobody gave less">'
    f'{"<i></i>" * r["five"]}{"<i class=f></i>" * r["four"]}</div></div>' for r in FB["ratings"])
quotes = "".join(f'<figure{" class=big" if i == 0 else ""}><blockquote>“{e(q["text"])}”</blockquote><figcaption>{e(q["team"])}</figcaption></figure>'
                 for i, q in enumerate(FB["learned"]))
asks = "".join(f'<li><h3>{a["ask"]}</h3><q>{e(a["text"])}</q><cite>{a["team"]}</cite></li>' for a in FB["change"])

LANES = [
    ("Day 1, 16 December",),
    ("11:07", "o", "While the first session runs, the attendance form and the certificate are started."),
    ("11:44", "o", "The form goes live on every phone in the room."),
    ("14:00", "o", "Name sheets for 17 desks. Then three more teams join, so there is a second file."),
    ("15:58", "p", "Same person, other badge. The problem: gifts make people smile for one day, then sit in a drawer."),
    ("16:39", "p", "Time to make the first ten slides. They come out correct, and completely lifeless."),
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
lanes = "".join(
    f'<li><h3 class="dayline" style="grid-row:{n}">{l[0]}</h3></li>' if len(l) == 1 else
    f'<li class="{l[1]}"><time style="grid-row:{n}">{l[0]}</time><p style="grid-row:{n}">{e(l[2])}</p></li>'
    for n, l in enumerate(LANES, 1))

BROKE = [
    ("The tracker missed the first deck", "A sheet showed which team had uploaded its deck. It skipped the very first one. Google Forms adds a fresh row for every answer, and that pushed the formula one row too low.", "Point formulas at the whole column, and send one real test answer before you share the form."),
    ("We lost the Day 2 headcount", "The form opened on Day 1 and asked \"which days did you attend?\" Anyone who filled it in that day could only tick Day 1. 52 people ticked both days. The true number is probably higher, and we cannot prove it.", "Do a ten-second check-in each morning."),
    ("Two certificates are still waiting", "Two students typed only a first name. A certificate needs a full one.", "Ask for first name and last name in two boxes."),
    ("Three teams came after the desk sheets were ready", "So there was a second file to make and print.", "Make the sheets with a script, not by hand. Ours is in the toolkit."),
    ("Four teams left no story behind", "16 of 20 teams uploaded a deck. The other four are the dark panels above.", "Ask for the one-sentence pitch in the sign-up form, on Day 1."),
    ("The first certificate was dull", "It was correct, and nobody would have shared it.", "Show your design to one honest person early. Then listen."),
]
broke = "".join(f"<li><h3>{a}</h3><div><p>{e(b)}</p><p><strong>Next time:</strong> {e(c)}</p></div></li>" for a, b, c in BROKE)

film = ""
if (HERE / "docs/assets/video/two-days.mp4").exists():
    film = ('<figure class="film"><video src="assets/video/two-days.mp4" poster="assets/video/two-days.webp" controls playsinline preload="none" width="1920" height="1080" '
            'aria-label="Short silent film of the two days, with captions on screen"></video>'
            '<p class="mute">The two days in under a minute, from photos and clips the students shared. There is no sound.</p></figure>')

page("index.html", "Beyond the Idea: two days, 20 student teams, one stage",
     "20 student teams, two guests and one stage at Sanjivani University, December 2026. The photos, the pitches, the feedback, what broke, and a free kit to run your own.", f'''
<section class="hero">
<div class="panel" role="img" aria-label="Dr. Potdar points at a slide that reads From pain to measurable value, while a student team listens on the TEDx Hall stage">
<picture><source media="(max-width:700px)" srcset="assets/img/hero-unlit-m.webp"><img src="assets/img/hero-unlit.webp" width="2000" height="1126" alt="" fetchpriority="high"></picture>
<picture><source media="(max-width:700px)" srcset="assets/img/hero-lit-m.webp"><img class="lit" src="assets/img/hero-lit.webp" width="2000" height="1126" alt="" fetchpriority="high"></picture>
</div>
<div class="hero-text"><h1>Beyond the Idea</h1>
<div><p>Twenty student teams, two days, one stage in Kopargaon, India. Move the light across the panel to see what happened.</p>
<button class="btn" id="all" aria-pressed="false">Light the whole panel</button></div></div>
</section>

<section class="dark"><div class="wrap">
<h2>An idea is like this panel</h2>
<p class="lead">It is called a lithophane: a thin 3D-printed sheet that looks blank until you hold a light behind it. Good ideas are the same. On 16 and 17 December 2026, Sanjivani University invited <a href="{EV["guests"][0]["link"]}">Dr. Vidyasagar Potdar</a> from Curtin University, Australia, and <a href="{EV["guests"][1]["link"]}">Dr. Aarti Saini</a> from the University of Delhi to hold the light.</p>
<h3 class="sub">{EV["registered"]} students signed up. Each light is one of them.</h3>
<div class="chips who" role="group" aria-label="Group the students by">{"".join(f'<button class="chip" aria-pressed="{str(g == first).lower()}">{g}</button>' for g in groups)}</div>
<div class="lights">{lights}</div>
<p class="mute" style="margin-top:2rem;max-width:44em">More than half were in their first year. They came from {len(EV["departments"])} courses, from pharmacy to cyber security. Most people filled in the form on Day 1, so the Day 2 count is lower than the real one.</p>
<script type="application/json" id="groups">{json.dumps(groups)}</script>
</div></section>

<section class="led" id="days"><div class="wrap">
<h2>Two days, from a sentence to a stage</h2>
{film}
<ol class="moments">{moments}</ol>
<p style="margin-top:3rem"><a class="btn" href="photos.html">See all {len(PHOTOS)} photos</a></p>

<h3 class="sub" id="ten">Ten questions, ten slides</h3>
<p class="lead">The guests did not start with slides. They started with questions. Answer these ten and you have a pitch. Here they are in our own words, for your idea too.</p>
<ol class="ten">{ten}</ol>
</div></section>

<section class="dark" id="teams"><div class="wrap">
<h2>Twenty teams, in stage order</h2>
<p class="lead">They found their problems on farms, in hostels, hospitals, small shops and on the highway. Most are early ideas, and many teams said so on their own slides. That honesty is the best part.</p>
<ol class="teams">{cards}</ol>
</div></section>

<section class="led" id="feedback"><div class="wrap">
<h2>Nobody gave less than 4 out of 5</h2>
<p class="lead">{FB["replies"]} replies from {FB["teams_heard_from"]} teams. Each bar below is one reply.</p>
<div class="rate">{rate}</div>
<p class="key"><span><i></i>5 out of 5</span><span><i class="f"></i>4 out of 5</span></p>
<h3 class="sub">What they took home, in their own words</h3>
<div class="quotes" style="margin-top:2rem">{quotes}</div>
<h3 class="sub" style="margin-top:2rem">And what they want changed</h3>
<ul class="asks">{asks}</ul>
</div></section>

<section class="dark" id="badges"><div class="wrap">
<div class="badges">
<div><h2>One student, two badges</h2>
<p class="lead">Soham Kadu studies AI and machine learning at Sanjivani University. For two days Soham ran the event desk: the forms, desk sheets, deck queue, certificates, gifts and messages. Soham also sat in the same classroom as everyone else, with a pitch to finish.</p>
<p class="lead mute">Read down the middle. Blue is the organiser. Red is the participant.</p></div>
<div class="badge o"><img src="assets/img/soham.webp" width="480" height="480" alt="Soham Kadu in the university blazer, smiling with a thumb up" loading="lazy"><b>Soham Kadu</b><span>Organiser</span></div>
<div class="badge p"><img src="assets/img/soham.webp" width="480" height="480" alt="" loading="lazy"><b>Soham Kadu</b><span>Participant</span></div>
</div>
<ol class="lanes">{lanes}</ol>
</div></section>

<section class="lamp" id="lamp">
<div class="pic"><img src="assets/img/lamp-day.webp" width="1600" height="900" alt="A white cylinder lamp with a faint raised pattern" loading="lazy"><img id="night" src="assets/img/lamp-night.webp" width="1600" height="900" alt="The same lamp switched on: a father runs beside his daughter's bicycle" loading="lazy"></div>
<div class="say"><p class="mr" lang="mr">आठवण</p>
<p><b>Aathvan means memory.</b> It is the idea Soham worked on through the night: your family photo becomes a 3D-printed lamp. Switched off, it is plain white. Switched on, the day comes back.</p>
<label for="dim">Dimmer</label><input type="range" id="dim" min="0" max="100" value="100">
<a class="btn" style="margin-top:1.1rem" href="aathvan/index.html">Make a lamp from your photo</a></div>
<div class="sums"><p><b>₹999</b><span>price of one lamp, delivered</span></p><p><b>₹616</b><span>what it costs to make and send</span></p><p><b>83 g, 7 h</b><span>of plastic and printing time</span></p><p><b>0</b><span>lamps printed at pitch time. These pictures are renders of the real print file, and the photo on the lamp is AI-made.</span></p></div>
</section>

<section class="led" id="broke"><div class="wrap">
<h2>What broke</h2>
<p class="lead">A perfect event teaches nobody anything. This is what went wrong, so it does not have to go wrong for you.</p>
<ul class="broke">{broke}</ul>
</div></section>

<section class="led" id="take" style="background:#dfdbf1"><div class="wrap">
<h2>Take it and run your own</h2>
<p class="lead">The forms, messages and scripts from these two days are here, cleaned up and free to use. Change the names and it is your event.</p>
<div class="kit">
<a class="w6" href="toolkit.html#queue"><div class="pic"><img src="assets/img/deck-queue-slide.webp" width="1400" height="788" alt="Slide with a QR code and four steps to submit a pitch deck" loading="lazy"></div><h3>The deck queue</h3><p>Twenty teams, one laptop, no cable swapping.</p></a>
<a class="w6" href="toolkit.html#certificates"><div class="pic"><img src="assets/img/certificate-sample.webp" width="1600" height="1131" alt="Sample certificate with a light bulb and a rocket" loading="lazy"></div><h3>{EV["certificates_sent"]} certificates in one go</h3><p>Right name, right person, and no repeats if you press send twice.</p></a>
<a class="item" href="toolkit.html#forms"><h3>Three forms</h3><p>Attendance, deck upload and feedback, question by question.</p></a>
<a class="item" href="toolkit.html#desks"><h3>Desk name sheets</h3><p>Type your team names and print, right on the page.</p></a>
<a class="item" href="toolkit.html#gifts"><h3>Gifts that light up</h3><p>Turn a portrait into a thank-you for your guest.</p></a>
</div>
<div class="try"><div><h3>Want to see your name on it?</h3><p style="margin-top:.6rem">This is the design the students got. Yours says SAMPLE and has no signatures. For the real one, you have to stand up and pitch.</p>
<label for="name">Your name</label><input type="text" id="name" maxlength="40" autocomplete="off" placeholder="Your Name Here"></div>
<div class="cert"><img src="assets/img/certificate-sample.webp" width="1600" height="1131" alt="Sample certificate of participation" loading="lazy"><span aria-live="polite">Your Name Here</span></div></div>
</div></section>

<section class="dark thanks"><div class="wrap">
<h2>You already have an idea. Go and put a light behind it.</h2>
<p class="lead">Thank you to Dr. Potdar and Dr. Saini for the questions, to Sanjivani University for the stage, and to the {EV["registered"]} students who signed up to find out.</p>
<div class="go"><a class="btn" href="{REPO}">Open the repo on GitHub</a><a class="btn line" href="toolkit.html">Run your own event</a></div>
</div></section>''', "night")

# ---------- photos ----------
parts = list(dict.fromkeys(p["part"] for p in PHOTOS))
wall = "".join(shot(p["id"], extra=f' data-part="{p["part"]}" style="--a:{SIZE[p["id"]][0] / SIZE[p["id"]][1]:.3f}"', sizes="(max-width:700px) 92vw, 33vw", lazy=i > 5)
               for i, p in enumerate(PHOTOS))
page("photos.html", "Photos: Beyond the Idea 2026", f"{len(PHOTOS)} photos from the workshop at Sanjivani University, taken by the students themselves.", f'''
<section class="dark"><div class="wrap" style="padding-top:3.5rem">
<h1 style="font-size:clamp(2.4rem,6vw,4.8rem);font-stretch:112%">The two days, as the students saw them</h1>
<p class="lead">These {len(PHOTOS)} come from the photos and scans the students shared after the event. Open one to walk through them all.</p>
<div class="chips parts" role="group" aria-label="Show photos from"><button class="chip" data-part="" aria-pressed="true">All</button>{"".join(f'<button class="chip" data-part="{p}" aria-pressed="false">{p}</button>' for p in parts)}</div>
<div class="wall">{wall}</div>
</div></section>''', "night")

# ---------- toolkit ----------
forms = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(f["title"])}</summary><p>{e(f["why"])}</p><ol>{"".join(f"<li>{e(q)}</li>" for q in f["questions"])}</ol></details>'
                for i, f in enumerate(load("forms")))
msgs = "".join(f'<article><header><h3>{e(m["title"])}</h3><button class="btn line" data-copy="m{i}">Copy</button></header><p class="mute">{e(m["when"])}</p><div class="msg" id="m{i}">{e(m["text"])}</div></article>'
               for i, m in enumerate(load("messages")))
T = REPO + "/tree/main/toolkit"
page("toolkit.html", "Run your own event: the Beyond the Idea toolkit", "Forms, WhatsApp messages, desk sheets, a one-laptop deck queue, bulk certificates and 3D-printed gifts. Free to copy.", f'''
<section class="dark"><div class="wrap" style="padding-block:3.5rem 4rem">
<h1 style="font-size:clamp(2.4rem,6vw,4.8rem);font-stretch:112%">Run your own, in six pieces</h1>
<p class="lead">This is what one student used to run the desk for {EV["registered"]} people. It needs a Google account and one laptop. The gifts need a 3D printer. Take only what you need.</p>
<div class="chips" style="margin-bottom:0">{"".join(f'<a class="chip" href="#{i}" style="display:inline-flex;align-items:center;text-decoration:none">{t}</a>' for i, t in (("forms", "Forms"), ("desks", "Desk sheets"), ("queue", "Deck queue"), ("messages", "Messages"), ("certificates", "Certificates"), ("gifts", "Gifts")))}</div>
</div></section>
<section class="led"><div class="wrap" style="padding-top:0">

<div class="tool" id="forms" style="border:0"><div><h2>Three forms</h2><p>One to sign in, one to upload the deck, one to say how it went. Every team picks its name from the same list, so the answers always match.</p>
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
<p class="mute" style="margin-top:.7rem">The email that carried it, shown with a made-up name.</p></div></div>

<div class="tool" id="gifts"><div><h2>Gifts that light up</h2><p>Instead of a bouquet: each guest's portrait as a white 3D-printed panel in an orange frame. Hold it to a window and the face appears.</p>
<ul class="tick"><li>Both gifts fit on one plate of a small printer.</li><li>The slicer said 7 hours and 1 minute, and 65.6 g of plastic.</li><li>No bulb and no wires.</li><li>The flat portraits came from <a href="https://lithophanemaker.com">lithophanemaker.com</a>. Our script makes the round lamp.</li></ul><div class="go"><a class="btn" href="{T}/lithophane">Get the photo-to-3D script</a><a class="btn line" href="aathvan/index.html">Try it in your browser</a></div></div>
<div><img src="assets/img/guest-gifts.webp" width="1800" height="484" alt="Computer previews of two framed portraits with light behind them, one without light, and the back" loading="lazy"><p class="mute" style="margin-top:.7rem">Computer previews, made before printing.</p></div></div>
</div></section>''')
# ---------- team table in the README ----------
rows = "".join(f'| {t["n"]} | **{t["team"]}** | {t.get("line", "*waiting for its light*")} |\n' for t in TEAMS)
readme = HERE / "README.md"
top, rest = readme.read_text(encoding="utf-8").split("<!-- teams -->")
readme.write_text(top + "<!-- teams -->\n| Order | Team | What they are building |\n|---|---|---|\n" + rows + "<!-- /teams -->" + rest.split("<!-- /teams -->")[1], encoding="utf-8", newline="\n")
print("built", sorted(p.name for p in (HERE / "docs").glob("*.html")))
