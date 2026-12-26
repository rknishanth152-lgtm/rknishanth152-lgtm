"""Builds the profile from one list of stations. Run: python scripts/build.py

Adding a project: draw its card in scripts/cards.py, add one entry to STATIONS
below (with its line: evidence, ml or apps), run this script. It regenerates the cards, the route map, the footer,
the earlier-station signs, and the stations block in README.md. The four
newest stations are shown as full cards; older ones become small linked
signs, at most five to a row, so the README barely grows as the line gets longer.
(A collapsible <details> section was tried and dropped: GitHub always draws
its disclosure arrow, and READMEs cannot style it away.)
"""
import math
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USER = "rknishanth152-lgtm"

PAPER, SURFACE, INK, MUTED, ACCENT = "#F4F1EA", "#EAE5DA", "#14161A", "#5F6168", "#2F55E4"
FONTS = """
    .d{font-family:'Segoe UI Variable Display','Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif}
    .m{font-family:ui-monospace,SFMono-Regular,'Cascadia Mono',Consolas,Menlo,monospace}
    .ink{fill:#14161A}.mut{fill:#5F6168}.acc{fill:#2F55E4}"""

FEATURED = 4

STATIONS = [
    dict(place="SHOP", title="Smart Billing", card="smart-billing", line="apps", repo="smart-billing-system",
         alt="Smart Billing. Java Swing billing and inventory for Shree Annapurna Edible Oil Company."),
    dict(place="CLASSROOM", title="SpaceXR", card="spacexr", line="apps", repo="SpaceXR",
         alt="SpaceXR. An interactive Solar System in the browser with WebXR."),
    dict(place="FIELD", title="FarmSense AI", card="farmsense-ai", line="ml", repo="farmsense-ai",
         alt="FarmSense AI. Crop disease diagnosis from a photo, plus irrigation and yield planning."),
    dict(place="SKY", title="WeatherGuard AI", card="weatherguard-ai", line="ml", repo="WeatherGuard-AI",
         alt="WeatherGuard AI. Random Forest rain prediction with a four-tier advisory."),
    dict(place="BROWSER", title="PhishSentinel", card="phishsentinel", line="ml", repo="PhishSentinel",
         alt="PhishSentinel. XGBoost phishing URL detection with a Chrome extension."),
    dict(place="PHONE", title="JanKavach", card="jankavach", line="ml", repo="JanKavach",
         alt="JanKavach. A Telegram bot that flags scam texts and voice notes."),
    dict(place="HOME", title="Family Finance", card="family-finance", line="apps", repo="family-finance-manager",
         alt="Family Finance. Offline-first Android money manager in Tamil and English, kept to the paisa."),
    dict(place="GIT HISTORY", title="Change Archaeologist", card="change-archaeologist", line="evidence", repo="change-archaeologist",
         alt="Change Archaeologist. Shows how a function changed between two Git versions and whether its tests moved with it."),
    dict(place="LIBRARY", title="PaperPilot", card="paperpilot", line="evidence", repo="paperpilot",
         alt="PaperPilot. Answers questions about research papers with every sentence linked to the passage it quotes."),
    dict(place="MOON BASE", title="Airlock", card="airlock", line="evidence", repo="airlock-habitat-layout",
         alt="Airlock. Lays out a space habitat, checks it against NASA-based rules, then starts a fire to see which crew reach an airlock."),
    dict(place="EMULATOR", title="RaidLedger", card="raidledger", line="evidence", repo="raidledger",
         alt="RaidLedger. A visual raid engine that survives crashes and disconnects without repeating a finished raid."),
    dict(place="FARM GATE", title="Naaledu", card="naaledu", line="apps", repo="naaledu-android",
         alt="Naaledu. An offline-first Android ledger for farming families: attendance, cash given and Saturday wages, in Tamil and English."),
]

WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()

# ---------------------------------------------------------------- route map
# A small metro network instead of one long line. Every project belongs to a
# line by what it does; all lines leave one shared start station and fan out
# into their own track. Names sit flat under each stop with room to breathe.
# A new project goes on the end of its line (five stops per line fit).
LINES = [
    # key, name, how it is drawn, track y
    ("evidence", "EVIDENCE LINE · SHOWS ITS WORK", "accent", 214),
    ("ml", "ML LINE · READS THE SIGNALS", "ink", 344),
    ("apps", "APP LINE · EVERYDAY APPS", "cased", 474),
]
HUB = (150, 344)
STOP_X0, STOP_DX, FAN_END = 372, 182, 282
SPEED = 150  # px per second for the trains


def route():
    n = len(STATIONS)
    hx, hy = HUB
    height = LINES[-1][3] + 96
    word = WORDS[n].upper() if n < len(WORDS) else str(n)
    newest = n - 1
    defs, tracks, overlay, stops, labels, trains, pings, names = [], [], [], [], [], [], [], []
    begin = 1.9
    for li, (key, name, style, y) in enumerate(LINES):
        members = [(i, s) for i, s in enumerate(STATIONS) if s["line"] == key]
        xs = [STOP_X0 + k * STOP_DX for k in range(len(members))]
        has_next = any(i == newest for i, _ in members)
        end_x = xs[-1]
        fan = abs(y - hy)
        d = f"M{hx} {hy} L{hx + fan} {y} H{end_x}" if fan else f"M{hx} {hy} H{end_x}"
        start_flat = hx + fan
        length = (fan * math.sqrt(2)) + (end_x - start_flat)
        dash = math.ceil(length)
        defs.append(f'<path id="l{li}" d="{d}"/>')
        stroke = ACCENT if style == "accent" else INK
        tracks.append(f'<use xlink:href="#l{li}" class="route" style="stroke-dasharray:{dash};stroke-dashoffset:{dash};animation-delay:{.2 + .25 * li:.2f}s" fill="none" stroke="{stroke}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
        if style == "cased":
            overlay.append(f'<use xlink:href="#l{li}" class="route" style="stroke-dasharray:{dash};stroke-dashoffset:{dash};animation-delay:{.2 + .25 * li:.2f}s" fill="none" stroke="{PAPER}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
        if has_next:
            nx = end_x + STOP_DX
            tracks.append(f'<path d="M{end_x} {y} H{nx}" fill="none" stroke="{stroke}" stroke-width="10" stroke-linecap="round" stroke-dasharray="2 18" opacity=".55"/>')
            stops.append(f'<g class="next"><circle cx="{nx}" cy="{y}" r="11" fill="{PAPER}" stroke="{MUTED}" stroke-width="3" stroke-dasharray="3 4"/></g>')
            labels.append(f'<text x="{nx}" y="{y + 40}" text-anchor="middle" class="m mut" font-size="11.5" letter-spacing="1.2">NEXT STATION</text>')
        names.append(f'<text x="{FAN_END + 10 if fan else hx + 50}" y="{y - 20}" class="m {"acc" if style == "accent" else "mut"}" font-size="11" font-weight="700" letter-spacing="1.3">{name}</text>')
        travel = length / SPEED
        dur = travel / 0.9
        b = begin + 1.3 * li
        for k, ((i, s), x) in enumerate(zip(members, xs)):
            last = i == newest
            at = (fan * math.sqrt(2)) + (x - start_flat)
            pings.append(f'<circle cx="{x}" cy="{y}" r="{14 if last else 11}" class="ping" style="animation-duration:{dur:.2f}s;animation-delay:{b + at / SPEED:.2f}s"/>')
            ring = f'r="15" stroke="{ACCENT}" stroke-width="6"' if last else f'r="11" stroke="{INK}" stroke-width="4.5"'
            stops.append(f'<circle cx="{x}" cy="{y}" {ring} fill="{PAPER}" class="st" style="animation-delay:{.5 + .25 * li + .1 * k:.2f}s"/>')
            labels.append(
                f'<g class="lb" style="animation-delay:{.7 + .25 * li + .1 * k:.2f}s">'
                f'<text x="{x}" y="{y + 40}" text-anchor="middle" class="d ink" font-size="17" font-weight="{700 if last else 600}">{s["title"]}</text>'
                f'<text x="{x}" y="{y + 61}" text-anchor="middle" class="m {"acc" if last else "mut"}" font-size="11" letter-spacing="1.2">{i + 1:02d} · {s["place"]}</text></g>')
        trains.append(f"""<g opacity="0">
    <set attributeName="opacity" to="1" begin="{b:.2f}s" fill="freeze"/>
    <rect x="-18" y="-7" width="36" height="14" rx="7" fill="{ACCENT if style != "accent" else INK}"/>
    <rect x="5" y="-3" width="7" height="6" rx="2" fill="{PAPER}"/>
    <animateMotion dur="{dur:.2f}s" begin="{b:.2f}s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;1" keyTimes="0;.9;1" calcMode="linear"><mpath xlink:href="#l{li}"/></animateMotion>
  </g>""")
    nl = "\n  "
    lines_desc = "; ".join(
        f'{name.split(" · ")[0].title()}: ' + ", ".join(s["title"] for s in STATIONS if s["line"] == key)
        for key, name, _, _ in LINES)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="t d">
  <title id="t">The network so far</title>
  <desc id="d">{word.capitalize()} projects on three lines that leave one start station. {lines_desc}. Newest: {STATIONS[-1]["title"]}.</desc>
  <defs>
    {nl.join(defs)}
  </defs>
  <style>{FONTS}
    @keyframes draw{{to{{stroke-dashoffset:0}}}}
    @keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
    @keyframes pop{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:none}}}}
    @keyframes pass{{0%{{opacity:.9;transform:scale(1)}}9%{{opacity:0;transform:scale(2.6)}}100%{{opacity:0;transform:scale(2.6)}}}}
    @keyframes breathe{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
    .route{{animation:draw 1.6s cubic-bezier(.6,0,.2,1) both}}
    .h{{animation:up .7s ease-out both}}
    .st{{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.3,1.6,.5,1) both}}
    .lb{{animation:up .6s ease-out both}}
    .ping{{transform-box:fill-box;transform-origin:center;opacity:0;animation-name:pass;animation-timing-function:ease-out;animation-iteration-count:infinite}}
    .next{{animation:breathe 2.4s ease-in-out infinite}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.route{{stroke-dashoffset:0}}.ping{{opacity:0}}}}
  </style>

  <rect width="1200" height="{height}" rx="28" fill="{PAPER}"/>

  <g class="h">
    <text x="60" y="72" class="d ink" font-size="32" font-weight="700" letter-spacing="-.8">The network so far</text>
    <text x="60" y="102" class="m mut" font-size="12.5" letter-spacing="1.2">{word} PROJECTS · THREE LINES · ONE START</text>
  </g>
  <g class="h" style="animation-delay:.15s">
    <circle cx="806" cy="67" r="8" fill="{PAPER}" stroke="{ACCENT}" stroke-width="4"/>
    <text x="822" y="71.5" class="m mut" font-size="12" letter-spacing="1.2">NEWEST</text>
    <circle cx="930" cy="67" r="8" fill="{PAPER}" stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="3 4"/>
    <text x="946" y="71.5" class="m mut" font-size="12" letter-spacing="1.2">NEXT · BEING BUILT</text>
  </g>

  {nl.join(tracks)}
  {nl.join(overlay)}

  <g fill="none" stroke="{ACCENT}" stroke-width="3">
    {nl.join(pings)}
  </g>
  <g class="st" style="animation-delay:.3s">
    <rect x="{hx - 26}" y="{hy - 26}" width="52" height="52" rx="26" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>
    <rect x="{hx - 12}" y="{hy - 12}" width="24" height="24" rx="12" fill="{INK}"/>
  </g>
  <text x="{hx}" y="{hy + 52}" text-anchor="middle" class="m mut h" font-size="11" letter-spacing="1.2">START</text>
  {nl.join(stops)}
  <g class="h" style="animation-delay:.4s">
    {nl.join(names)}
  </g>
  {nl.join(labels)}

  {nl.join(trains)}
</svg>
"""
    (ASSETS / "route.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- footer
def footer():
    last = STATIONS[-1]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="170" viewBox="0 0 1200 170" role="img" aria-labelledby="t d">
  <title id="t">Next station</title>
  <desc id="d">The line continues past {last["title"]} towards the next project. Thanks for riding.</desc>
  <style>{FONTS}
    @keyframes run{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX(1000px);opacity:0}}}}
    @keyframes breathe{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
    .train{{animation:run 7s cubic-bezier(.45,0,.35,1) infinite}}
    .next{{animation:breathe 2.4s ease-in-out infinite}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <rect width="1200" height="170" rx="28" fill="{PAPER}"/>
  <path d="M80 70 H940" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
  <path d="M940 70 H1110" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-dasharray="2 18"/>
  <circle cx="80" cy="70" r="15" fill="{PAPER}" stroke="{ACCENT}" stroke-width="6"/>
  <circle cx="1120" cy="70" r="11" fill="{PAPER}" stroke="{INK}" stroke-width="4.5" class="next"/>
  <g class="train"><rect x="94" y="62" width="40" height="16" rx="8" fill="{ACCENT}"/><rect x="120" y="66.5" width="8" height="7" rx="2" fill="{PAPER}"/></g>
  <text x="80" y="124" class="m mut" font-size="12" letter-spacing="1.3">{len(STATIONS):02d} · {last["place"]}</text>
  <text x="1120" y="124" text-anchor="end" class="m mut" font-size="12" letter-spacing="1.3">NEXT STATION · BEING BUILT</text>
  <text x="600" y="130" text-anchor="middle" class="d ink" font-size="20" font-weight="600">Thanks for riding the line.</text>
</svg>
"""
    (ASSETS / "footer.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- earlier stations
SIGNS_PER_ROW = 5


def earlier_label(count):
    """Section heading in the same style as label-toolkit.svg."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="120" viewBox="0 0 1200 120" role="img" aria-labelledby="t">
  <title id="t">Earlier stations</title>
  <style>{FONTS}
    @keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
    @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:none}}}}
    .h{{animation:up .7s ease-out both}}
    .bar{{transform-box:fill-box;transform-origin:left;animation:grow 1s cubic-bezier(.6,0,.2,1) .2s both}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
  </style>
  <rect width="1200" height="120" rx="28" fill="{PAPER}"/>
  <g class="h">
    <text x="60" y="62" class="d ink" font-size="32" font-weight="700" letter-spacing="-.8">Earlier stations</text>
    <text x="60" y="90" class="m mut" font-size="12.5" letter-spacing="1.2">01–{count:02d} · EACH SIGN OPENS ITS REPOSITORY</text>
  </g>
  <rect x="360" y="56" width="780" height="9" rx="4.5" fill="{INK}" class="bar"/>
  <circle cx="1140" cy="60.5" r="11" fill="{PAPER}" stroke="{MUTED}" stroke-width="4.5"/>
</svg>
"""
    (ASSETS / "label-earlier.svg").write_text(svg, encoding="utf-8")


def sign(i, s):
    """A small station sign: number, place, name and an arrow. Shown at about 160px wide."""
    title = s["title"]
    size = min(30, round(224 / (0.56 * len(title)), 1))
    delay = .08 * (i % SIGNS_PER_ROW)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="300" height="128" viewBox="0 0 300 128" role="img" aria-labelledby="t">
  <title id="t">Station {i + 1:02d}, {s["place"].title()}: {title}</title>
  <style>{FONTS}
    @keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
    @keyframes nudge{{0%,100%{{transform:none}}50%{{transform:translateX(5px)}}}}
    @keyframes ping{{0%{{opacity:.9;transform:scale(1)}}30%,100%{{opacity:0;transform:scale(2.4)}}}}
    .h{{animation:up .6s ease-out {delay:.2f}s both}}
    .arrow{{animation:nudge 1.8s ease-in-out infinite}}
    .ping{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ping 4s ease-out {1 + .7 * i:.1f}s infinite}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ping{{opacity:0}}}}
  </style>
  <rect width="300" height="128" rx="20" fill="{PAPER}"/>
  <g class="h">
    <circle cx="32" cy="38" r="9" fill="none" stroke="{ACCENT}" stroke-width="3" class="ping"/>
    <circle cx="32" cy="38" r="9" fill="{PAPER}" stroke="{INK}" stroke-width="4.5"/>
    <text x="52" y="44" class="m mut" font-size="16" letter-spacing="1.4">{i + 1:02d} · {s["place"]}</text>
    <text x="22" y="96" class="d ink" font-size="{size:g}" font-weight="700" letter-spacing="-.6">{title}</text>
    <g class="arrow"><text x="278" y="96" text-anchor="end" class="d" fill="{ACCENT}" font-size="24" font-weight="700">→</text></g>
  </g>
</svg>
"""
    (ASSETS / "signs").mkdir(exist_ok=True)
    (ASSETS / "signs" / f"{s['card']}.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- README block
def card_link(i, s):
    return (f'<a href="https://github.com/{USER}/{s["repo"]}"><img src="assets/cards/{s["card"]}.svg" width="49%" '
            f'alt="Station {i + 1:02d}, {s["place"].title()}: {s["alt"]}"/></a>')


def pairs(items):
    return "\n\n".join("\n".join(card_link(i, s) for i, s in items[k:k + 2]) for k in range(0, len(items), 2))


def sign_rows(count):
    """Signs per row and their width: as few rows as five-a-row needs, filled evenly (7 -> 4 + 3, not 5 + 2)."""
    rows = math.ceil(count / SIGNS_PER_ROW)
    per = math.ceil(count / rows)
    return per, {5: 19, 4: 23, 3: 30, 2: 40, 1: 40}[per]


def sign_link(i, s, width):
    return (f'<a href="https://github.com/{USER}/{s["repo"]}"><img src="assets/signs/{s["card"]}.svg" width="{width}%" '
            f'alt="Station {i + 1:02d}, {s["place"].title()}: {s["title"]}"/></a>')


def readme(featured, older):
    block = pairs(featured)
    if older:
        per, width = sign_rows(len(older))
        rows = "\n\n".join("\n".join(sign_link(i, s, width) for i, s in older[k:k + per])
                           for k in range(0, len(older), per))
        block += f"""

<br/>

<img src="assets/label-earlier.svg" width="100%" alt="Earlier stations"/>

{rows}"""
    p = ROOT / "README.md"
    text = p.read_text(encoding="utf-8")
    new, count = re.subn(r"(<!-- stations:start -->\r?\n).*?(<!-- stations:end -->)",
                         lambda m: m.group(1) + block + "\n" + m.group(2), text, flags=re.S)
    assert count == 1, "README needs one <!-- stations:start --> ... <!-- stations:end --> block"
    n = len(STATIONS)
    word = WORDS[n] if n < len(WORDS) else str(n)
    alt = (f"The network so far: {word} projects on three lines that leave one start station. The evidence line, "
           f"the machine learning line and the app line. Newest: {STATIONS[-1]['title']}.")
    new, count = re.subn(r'(<img src="assets/route\.svg"[^>]*? alt=")[^"]*', lambda m: m.group(1) + alt, new)
    assert count == 1, "README needs one route.svg image"
    p.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    runpy.run_path(str(ROOT / "scripts" / "cards.py"))
    numbered = list(enumerate(STATIONS))
    featured = numbered[::-1][:FEATURED]
    older = numbered[: max(len(STATIONS) - FEATURED, 0)]
    route()
    footer()
    if older:
        earlier_label(len(older))
    for i, s in older:
        sign(i, s)
    readme(featured, older)
    print(f"built {len(STATIONS)} stations: {len(featured)} featured, {len(older)} earlier")
