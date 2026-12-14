#!/usr/bin/env python3
"""Generates the animated SVGs for the GitHub profile README.

Edit the data below, run `python3 scripts/build_svgs.py`, commit assets/.
GitHub renders these through <img>, so: no external fonts, no JS, no links inside.
CSS keyframes and SMIL both animate there.
"""
from pathlib import Path
from xml.sax.saxutils import escape as esc

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------- design tokens ----------
BG, PANEL, LINE = "#07080D", "#0B0D14", "#1C2030"
TEXT, MUTED, DIM = "#E8EAF2", "#9AA1B5", "#5B6278"
VIOLET, VIOLET_D, CYAN, GREEN, AMBER = "#C4B5FD", "#7C3AED", "#67E8F9", "#4ADE80", "#FBBF24"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SF Mono','JetBrains Mono',Menlo,Consolas,monospace"
ETHIOPIC = "'Kefa','Nyala','Ebrima','Noto Sans Ethiopic',sans-serif"

BASE_CSS = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}} .eth{{font-family:{ETHIOPIC}}}
@keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes breathe{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(70px,-34px)}}}}
@keyframes draw{{from{{stroke-dashoffset:var(--len)}}to{{stroke-dashoffset:0}}}}
.rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
.cursor{{animation:blink 1.05s steps(1) infinite}}
.breathe{{animation:breathe 2.4s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(w, h, title, body, css="", defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<style>{BASE_CSS}{css}</style>
<defs>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#fff" stroke-opacity=".04"/></pattern>
<radialGradient id="glowV"><stop offset="0" stop-color="{VIOLET_D}" stop-opacity=".55"/><stop offset="1" stop-color="{VIOLET_D}" stop-opacity="0"/></radialGradient>
<radialGradient id="glowC"><stop offset="0" stop-color="#0891B2" stop-opacity=".35"/><stop offset="1" stop-color="#0891B2" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18"/></clipPath>
{defs}
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{PANEL}"/>
<rect width="{w}" height="{h}" fill="url(#grid)"/>
{body}
</g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>
"""


def delay(i, step=0.08, start=0.1):
    return f'style="animation-delay:{start + i * step:.2f}s"'


def chip(x, y, label, color=MUTED, size=12):
    w = len(label) * size * 0.62 + 20
    return (f'<g transform="translate({x:.1f},{y})"><rect width="{w:.1f}" height="{size+12}" rx="{(size+12)/2}" '
            f'fill="#ffffff" fill-opacity=".04" stroke="{LINE}"/>'
            f'<text x="10" y="{size+3}" class="mono" font-size="{size}" fill="{color}">{esc(label)}</text></g>'), w


def chips(x, y, labels, color=MUTED):
    out = []
    for lab in labels:
        s, w = chip(x, y, lab, color)
        out.append(s)
        x += w + 8
    return "".join(out)


def lines(x, y, rows, size, color, lh, cls="sans", weight=400):
    return "".join(f'<text x="{x}" y="{y + i * lh}" class="{cls}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(r)}</text>'
                   for i, r in enumerate(rows))


def typing(x, y, text, start, dur, total, cid, size=15, color=TEXT, prefix="", pcolor=VIOLET):
    """Text that types itself out once per loop, via a discrete SMIL clip width."""
    cw = size * 0.62
    px = len(prefix) * cw
    n = len(text)
    times, widths = [0.0], [0.0]
    for i in range(1, n + 1):
        times.append((start + dur * i / n) / total)
        widths.append(i * cw + 2)
    times += [0.96, 0.99]
    widths += [n * cw + 2, 0]
    kt = ";".join(f"{t:.4f}" for t in times)
    vals = ";".join(f"{v:.1f}" for v in widths)
    return f"""<clipPath id="{cid}"><rect x="{x+px}" y="{y-size}" height="{size+8}" width="0">
<animate attributeName="width" values="{vals}" keyTimes="{kt}" dur="{total}s" calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>
<text x="{x}" y="{y}" class="mono" font-size="{size}" fill="{pcolor}">{esc(prefix)}</text>
<text x="{x+px}" y="{y}" class="mono" font-size="{size}" fill="{color}" clip-path="url(#{cid})">{esc(text)}</text>"""


def card_head(x, y, kicker, title, desc, tags, desc_w_lines):
    return (f'<g class="rise" {delay(0)}><text x="{x}" y="{y}" class="mono" font-size="12" letter-spacing="2" fill="{VIOLET}">{esc(kicker)}</text></g>'
            f'<g class="rise" {delay(1)}><text x="{x}" y="{y+44}" class="sans" font-size="32" font-weight="700" fill="{TEXT}">{esc(title)}</text></g>'
            f'<g class="rise" {delay(2)}>{lines(x, y+80, desc, 15, MUTED, 23)}</g>'
            f'<g class="rise" {delay(3)}>{chips(x, y + 80 + 23 * desc_w_lines + 14, tags)}</g>')


# ---------- hero ----------
def hero():
    W, H = 1280, 440
    status = [("location", "Addis Ababa, Ethiopia"), ("coords", "9.03°N · 38.74°E"), ("timezone", "UTC+03:00"),
              ("role", "Frontend Engineer @ Digicom"), ("focus", "UI architecture · perf · DX"),
              ("shipping", "TanStack Start · React Native")]
    rows = "".join(
        f'<g class="rise" {delay(i, .09, .5)}><text x="836" y="{176 + i*30}" class="mono" font-size="14" fill="{DIM}">{k}</text>'
        f'<text x="936" y="{176 + i*30}" class="mono" font-size="14" fill="{TEXT}">{esc(v)}</text></g>'
        for i, (k, v) in enumerate(status))
    body = f"""
<g style="animation:drift 16s ease-in-out infinite"><circle cx="300" cy="120" r="330" fill="url(#glowV)"/></g>
<g style="animation:drift 21s ease-in-out infinite reverse"><circle cx="1040" cy="420" r="300" fill="url(#glowC)"/></g>
<rect width="{W}" height="44" fill="#000" fill-opacity=".35"/><line x1="0" y1="44" x2="{W}" y2="44" stroke="{LINE}"/>
<circle cx="28" cy="22" r="6" fill="#FF5F57"/><circle cx="48" cy="22" r="6" fill="#FEBC2E"/><circle cx="68" cy="22" r="6" fill="#28C840"/>
<text x="{W/2}" y="27" text-anchor="middle" class="mono" font-size="13" fill="{DIM}">~/semere — zsh — 1280×440</text>

<g class="rise" {delay(0)}><text x="72" y="118" class="eth" font-size="18" fill="{VIOLET}">ሰላም</text>
<text x="118" y="117" class="mono" font-size="13" letter-spacing="3" fill="{DIM}">· HELLO, I'M</text></g>
<g class="rise" {delay(1)}><text x="68" y="190" class="sans" font-size="66" font-weight="800" letter-spacing="-2" fill="url(#nameGrad)">Semere Talegngeta</text></g>
<g class="rise" {delay(2)}><text x="72" y="232" class="sans" font-size="22" fill="{MUTED}">Software Engineer <tspan fill="{DIM}">·</tspan> Full Stack Developer</text></g>
<g class="rise" {delay(3)}><text x="72" y="266" class="sans" font-size="16" fill="{DIM}">Web &amp; mobile products for real businesses — shipped from Addis Ababa.</text></g>

<g class="rise" {delay(4)}>
<rect x="72" y="300" width="660" height="96" rx="12" fill="#000" fill-opacity=".35" stroke="{LINE}"/>
{typing(92, 334, "ls ~/projects", 0.4, 1.1, 12, "t1", prefix="$ ")}
{typing(92, 362, "vatflow  kiln  fleet  pulse  motionary", 1.9, 1.6, 12, "t2", color=CYAN)}
<text x="92" y="388" class="mono" font-size="15" fill="{VIOLET}">$ <tspan class="cursor" fill="{TEXT}">▍</tspan></text>
</g>

<g class="rise" {delay(3)}>
<rect x="804" y="96" width="412" height="304" rx="16" fill="#0E1019" fill-opacity=".85" stroke="{LINE}"/>
<circle cx="836" cy="132" r="5" fill="{GREEN}" class="breathe"/>
<text x="850" y="137" class="mono" font-size="13" letter-spacing="2" fill="{MUTED}">STATUS · ONLINE</text>
<line x1="820" y1="152" x2="1200" y2="152" stroke="{LINE}"/>
</g>
{rows}
<g class="rise" {delay(7, .09, .5)}><rect x="836" y="362" width="16" height="3" rx="1.5" fill="#078930"/><rect x="854" y="362" width="16" height="3" rx="1.5" fill="#FCDD09"/><rect x="872" y="362" width="16" height="3" rx="1.5" fill="#DA121A"/>
<text x="898" y="367" class="mono" font-size="11" fill="{DIM}">made in Ethiopia</text></g>
"""
    defs = f"""<linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
<animate attributeName="x2" values="1;1.6;1" dur="9s" repeatCount="indefinite"/></linearGradient>"""
    return svg(W, H, "Semere Talegngeta — Software Engineer, Full Stack Developer, Addis Ababa", body, defs=defs)


# ---------- project cards ----------
def vatflow():
    W, H = 1280, 380
    bars = [38, 52, 44, 70, 62, 88, 76, 104, 96, 120, 112, 138]
    bx = "".join(
        f'<rect x="{740 + i*22}" width="14" rx="3" fill="{VIOLET_D if i % 3 else CYAN}" fill-opacity="{.45 + i*.04:.2f}" y="300" height="0">'
        f'<animate attributeName="height" values="0;{h};{h};0" keyTimes="0;.2;.9;1" dur="8s" begin="{i*.06:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines=".2 .7 .2 1;0 0 1 1;.4 0 .2 1"/>'
        f'<animate attributeName="y" values="300;{300-h};{300-h};300" keyTimes="0;.2;.9;1" dur="8s" begin="{i*.06:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines=".2 .7 .2 1;0 0 1 1;.4 0 .2 1"/></rect>'
        for i, h in enumerate(bars))
    rec = [("G", "VAT applies", GREEN), ("S", "exempt / special", AMBER), ("G", "VAT applies", GREEN)]
    rows = "".join(
        f'<g class="rise" {delay(i, .15, .8)}><rect x="1032" y="{150 + i*42}" width="176" height="34" rx="8" fill="#ffffff" fill-opacity=".03" stroke="{LINE}"/>'
        f'<rect x="1042" y="{158 + i*42}" width="18" height="18" rx="4" fill="{c}" fill-opacity=".15"/><text x="1051" y="{171 + i*42}" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{c}">{k}</text>'
        f'<text x="1068" y="{171 + i*42}" class="mono" font-size="11" fill="{MUTED}">{v}</text></g>'
        for i, (k, v, c) in enumerate(rec))
    body = f"""
<circle cx="980" cy="60" r="280" fill="url(#glowV)" opacity=".7"/>
{card_head(48, 64, "01 · FEATURED · LEDGER & VAT", "VatFlow",
           ["A ledger & VAT desk for small Ethiopian retailers. Sellers record",
            "receipts by VAT category; admins get a dashboard, catalog, seller",
            "management and Ministry-ready VAT exports — with Ethiopian and",
            "Gregorian dates side by side. Offline-first mobile app syncs to web."],
           ["Next.js", "Expo", "Supabase", "TypeScript"], 4)}
<g class="rise" {delay(4)}><text x="48" y="338" class="mono" font-size="13" fill="{CYAN}">vatflow-web.vercel.app ↗</text></g>
<g class="rise" {delay(2)}>
<rect x="716" y="40" width="516" height="300" rx="14" fill="#0E1019" stroke="{LINE}"/>
<circle cx="738" cy="62" r="4" fill="{DIM}"/><circle cx="752" cy="62" r="4" fill="{DIM}"/><circle cx="766" cy="62" r="4" fill="{DIM}"/>
<text x="786" y="66" class="mono" font-size="12" fill="{DIM}">vatflow / dashboard</text>
<rect x="1106" y="52" width="104" height="22" rx="11" fill="{VIOLET_D}" fill-opacity=".18"/><text x="1158" y="67" text-anchor="middle" class="mono" font-size="11" fill="{VIOLET}">EC ⇄ GC</text>
<line x1="716" y1="84" x2="1232" y2="84" stroke="{LINE}"/>
<text x="740" y="118" class="mono" font-size="11" letter-spacing="2" fill="{DIM}">SALES</text>
<text x="1032" y="118" class="mono" font-size="11" letter-spacing="2" fill="{DIM}">RECEIPTS</text>
<line x1="740" y1="300" x2="1004" y2="300" stroke="{LINE}"/>
</g>
{bx}{rows}
<g class="rise" {delay(4, .15, .8)}><rect x="1032" y="282" width="176" height="34" rx="8" fill="{GREEN}" fill-opacity=".1" stroke="{GREEN}" stroke-opacity=".35"/>
<text x="1120" y="304" text-anchor="middle" class="mono" font-size="11" fill="{GREEN}">⤓ VAT export ready</text></g>
"""
    return svg(W, H, "VatFlow — ledger and VAT desk for small Ethiopian retailers", body)


SMALL_W, SMALL_H = 620, 340


def small(kicker, title, desc, tags, visual, label):
    body = f"""{card_head(36, 52, kicker, title, desc, tags, len(desc))}{visual}"""
    return svg(SMALL_W, SMALL_H, label, body)


def kiln():
    cx, cy = 470, 214
    rings = "".join(
        f'<ellipse cx="{cx}" cy="{cy + 60}" rx="{r}" ry="{r*.28:.1f}" fill="none" stroke="{VIOLET}" stroke-opacity="{o}" stroke-dasharray="{d}">'
        f'<animate attributeName="stroke-dashoffset" values="0;{-sum(map(int, d.split()))*6}" dur="{s}s" repeatCount="indefinite"/></ellipse>'
        for r, o, d, s in [(110, .25, "2 10", 6), (84, .4, "14 8", 4), (58, .6, "4 6", 3)])
    pot = (f'<path d="M{cx-34} {cy+56} C{cx-50} {cy+20} {cx-48} {cy-10} {cx-22} {cy-24} L{cx-18} {cy-46} L{cx+18} {cy-46} '
           f'L{cx+22} {cy-24} C{cx+48} {cy-10} {cx+50} {cy+20} {cx+34} {cy+56} Z" fill="{VIOLET_D}" fill-opacity=".22" stroke="{VIOLET}" stroke-width="1.5"/>'
           f'<path d="M{cx-44} {cy+8} Q{cx} {cy+18} {cx+44} {cy+8}" fill="none" stroke="{VIOLET}" stroke-opacity=".5">'
           f'<animate attributeName="d" values="M{cx-44} {cy+8} Q{cx} {cy+18} {cx+44} {cy+8};M{cx-44} {cy+8} Q{cx} {cy-2} {cx+44} {cy+8};M{cx-44} {cy+8} Q{cx} {cy+18} {cx+44} {cy+8}" dur="3s" repeatCount="indefinite"/></path>')
    visual = f'<circle cx="{cx}" cy="{cy}" r="180" fill="url(#glowV)" opacity=".6"/><g class="rise" {delay(3)}>{rings}{pot}</g>'
    return small("02 · INVENTORY · SALES", "Kiln",
                 ["Inventory, sales and order", "management for a ceramics", "business — admin dashboard", "plus a seller app."],
                 ["Next.js", "Expo", "Supabase"], visual, "Kiln — ceramics inventory, sales and orders")


def pulse():
    pts = "300,200 340,200 356,200 368,150 382,246 396,176 408,200 452,200 468,200 480,130 494,262 508,186 520,200 584,200"
    days = "".join(
        f'<rect x="{318 + i*38}" y="{300-h}" width="22" height="{h}" rx="4" fill="{CYAN}" fill-opacity="{.25 + h/160:.2f}"/>'
        f'<text x="{329 + i*38}" y="318" text-anchor="middle" class="mono" font-size="10" fill="{DIM}">{d}</text>'
        for i, (d, h) in enumerate(zip("MTWTFSS", [30, 46, 38, 58, 50, 14, 10])))
    visual = f"""<circle cx="440" cy="190" r="170" fill="url(#glowC)"/>
<g class="rise" {delay(3)}><polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-linejoin="round" stroke-dasharray="600" stroke-dashoffset="600">
<animate attributeName="stroke-dashoffset" values="600;0;0;-600" keyTimes="0;.45;.7;1" dur="4s" repeatCount="indefinite"/></polyline>
<circle r="4" fill="{TEXT}"><animateMotion dur="4s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.45;1" calcMode="linear" path="M{pts.replace(' ', ' L')}"/></circle>
{days}</g>"""
    return small("03 · DEV ANALYTICS", "Pulse",
                 ["Weekly GitHub activity", "reports — repositories,", "contributors and periods", "in one place."],
                 ["Next.js", "TypeScript"], visual, "Pulse — weekly GitHub activity reports")


def motionary():
    tracks = [("ease-in-out", "0.45 0 0.55 1", None), ("back.out", None, "0;1.12;0.97;1"), ("spring", None, "0;1.25;0.88;1.06;0.98;1")]
    out = []
    for i, (name, spline, vals) in enumerate(tracks):
        y = 120 + i * 64
        x0, x1 = 330, 560
        if spline:
            anim = (f'<animate attributeName="cx" values="{x0};{x1};{x1};{x0}" keyTimes="0;.45;.6;1" dur="3.2s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines="{spline};0 0 1 1;{spline}"/>')
        else:
            v = [float(s) for s in vals.split(";")]
            xs = [x0 + (x1 - x0) * t for t in v]
            n = len(xs)
            kt = ";".join(f"{.45 * k / (n - 1):.3f}" for k in range(n)) + ";.6;1"
            anim = (f'<animate attributeName="cx" values="{";".join(f"{x:.1f}" for x in xs)};{x1};{x0}" keyTimes="{kt}" dur="3.2s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines="{";".join([".3 0 .4 1"] * (n + 1))}"/>')
        out.append(f'<g class="rise" {delay(3 + i)}><text x="{x0}" y="{y-14}" class="mono" font-size="11" fill="{DIM}">{name}</text>'
                   f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="2" stroke-linecap="round"/>'
                   f'<line x1="{x1}" y1="{y-8}" x2="{x1}" y2="{y+8}" stroke="{DIM}" stroke-dasharray="2 3"/>'
                   f'<circle cx="{x0}" cy="{y}" r="8" fill="{VIOLET}">{anim}</circle></g>')
    visual = f'<circle cx="460" cy="180" r="170" fill="url(#glowV)" opacity=".6"/>' + "".join(out)
    return small("04 · MOTION VOCABULARY", "Motionary",
                 ["The right word for the", "animation you can picture —", "CSS, Framer Motion and GSAP", "names side by side."],
                 ["Next.js", "Motion"], visual, "Motionary — animation vocabulary reference")


def fleet():
    route = "M320 250 C360 170 420 260 470 190 S560 120 590 160"
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.3" fill="#fff" fill-opacity=".12"/>' for x in range(310, 600, 18) for y in range(90, 300, 18))
    visual = f"""<circle cx="460" cy="200" r="170" fill="url(#glowC)"/>{dots}
<g class="rise" {delay(3)}><path d="{route}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="6 6"/>
<path d="{route}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-dasharray="420" stroke-dashoffset="420">
<animate attributeName="stroke-dashoffset" values="420;0;0" keyTimes="0;.8;1" dur="5s" repeatCount="indefinite"/></path>
<circle cx="320" cy="250" r="6" fill="{PANEL}" stroke="{TEXT}" stroke-width="2"/>
<g><circle r="14" fill="{CYAN}" fill-opacity=".2"><animate attributeName="r" values="8;18;8" dur="1.6s" repeatCount="indefinite"/></circle>
<circle r="6" fill="{CYAN}"/><animateMotion dur="5s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear" path="{route}"/></g>
<path d="M590 160 m-9 -22 a9 9 0 1 1 18 0 c0 8 -9 18 -9 18 s-9 -10 -9 -18z" fill="{VIOLET}"/></g>"""
    return small("05 · IN PROGRESS", "Fleet",
                 ["Fleet management platform", "for cross-platform tracking", "and operations."],
                 ["React Native", "TanStack Start"], visual, "Fleet — fleet management platform, in progress")


# ---------- stack ----------
def stack():
    W, H = 1280, 330
    cols = [("frontend", VIOLET, ["TypeScript", "React", "Next.js", "TanStack Start", "TanStack Query", "Tailwind · shadcn/ui", "Motion"]),
            ("mobile", CYAN, ["React Native", "Expo", "Expo Router", "SQLite (offline)"]),
            ("backend", GREEN, ["Supabase", "PostgreSQL", "Node.js", "NestJS · Express", "Django", "Redis · MongoDB"]),
            ("ship", AMBER, ["Vercel", "AWS", "Docker", "Git"])]
    out, k = [], 0
    for c, (name, color, items) in enumerate(cols):
        x = 56 + c * 310
        out.append(f'<g class="rise" {delay(k)}><circle cx="{x+5}" cy="104" r="5" fill="{color}"/>'
                   f'<text x="{x+20}" y="109" class="mono" font-size="13" letter-spacing="2" fill="{color}">{name.upper()}</text>'
                   f'<line x1="{x}" y1="124" x2="{x+250}" y2="124" stroke="{LINE}"/></g>')
        k += 1
        for i, it in enumerate(items):
            out.append(f'<g class="rise" {delay(k, .05)}><text x="{x}" y="{154 + i*26}" class="mono" font-size="15" fill="{TEXT}">'
                       f'<tspan fill="{DIM}">›</tspan> {esc(it)}</text></g>')
            k += 1
    body = f"""<circle cx="1180" cy="0" r="260" fill="url(#glowV)" opacity=".5"/>
<rect width="{W}" height="44" fill="#000" fill-opacity=".35"/><line x1="0" y1="44" x2="{W}" y2="44" stroke="{LINE}"/>
<circle cx="28" cy="22" r="6" fill="#FF5F57"/><circle cx="48" cy="22" r="6" fill="#FEBC2E"/><circle cx="68" cy="22" r="6" fill="#28C840"/>
<text x="96" y="27" class="mono" font-size="13" fill="{DIM}">~/stack <tspan fill="{VIOLET}">$</tspan> <tspan fill="{TEXT}">tree --tools</tspan></text>
{''.join(out)}"""
    return svg(W, H, "Tech stack: TypeScript, React, Next.js, TanStack, React Native, Expo, Supabase, PostgreSQL, Node.js, NestJS, Vercel, AWS, Docker", body)


# ---------- section label + footer ----------
def label(n, name, hint):
    # Dark panel (not transparent) so it reads the same on GitHub's light and dark themes.
    W, H = 1280, 72
    body = f"""<rect x="0" y="0" width="4" height="{H}" fill="{VIOLET_D}"/>
<text x="32" y="45" class="mono" font-size="14" fill="{VIOLET}">{n}</text>
<text x="70" y="45" class="sans" font-size="24" font-weight="700" fill="{TEXT}">{esc(name)}</text>
<text x="{W-32}" y="45" text-anchor="end" class="mono" font-size="13" fill="{DIM}">{esc(hint)}</text>"""
    return svg(W, H, name, body)


def footer():
    W, H = 1280, 150
    body = f"""<circle cx="640" cy="200" r="300" fill="url(#glowV)" opacity=".6"/>
<line x1="80" y1="40" x2="1200" y2="40" stroke="{LINE}"/>
<line x1="80" y1="40" x2="380" y2="40" stroke="{VIOLET}" stroke-width="2"><animate attributeName="x1" values="-300;1200" dur="5s" repeatCount="indefinite"/>
<animate attributeName="x2" values="0;1500" dur="5s" repeatCount="indefinite"/></line>
<text x="640" y="88" text-anchor="middle" class="sans" font-size="22" font-weight="600" fill="{TEXT}">Thanks for scrolling — let's build something.</text>
<text x="640" y="120" text-anchor="middle" class="mono" font-size="13" fill="{DIM}"><tspan class="eth" font-size="15" fill="{VIOLET}">አመሰግናለሁ</tspan>  ·  EOF<tspan class="cursor" fill="{VIOLET}">▍</tspan></text>"""
    return svg(W, H, "Thanks for scrolling", body)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"hero.svg": hero(), "vatflow.svg": vatflow(), "kiln.svg": kiln(), "pulse.svg": pulse(),
             "motionary.svg": motionary(), "fleet.svg": fleet(), "stack.svg": stack(), "footer.svg": footer(),
             "label-work.svg": label("01", "Selected work", "~/projects"),
             "label-stack.svg": label("02", "Toolbox", "~/stack"),
             "label-activity.svg": label("03", "Activity", "live · updates daily"),
             "label-connect.svg": label("04", "Connect", "~/contact")}
    import xml.dom.minidom
    for name, s in files.items():
        xml.dom.minidom.parseString(s.encode())  # self-check: every SVG is well-formed XML
        (OUT / name).write_text(s)
    print("wrote", len(files), "svgs to", OUT)
