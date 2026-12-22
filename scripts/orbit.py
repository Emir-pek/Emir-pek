"""Reads the GitHub contribution calendar (GraphQL JSON) on stdin, writes assets/orbit.svg to stdout.

The year is bent around the Earth's horizon. Every day is a light on the night side and HÜRSAT
flies along the arc, imaging one week at a time. Standard library only.
"""
import json
import math
import pathlib
import random
import sys

GLYPHS = json.loads((pathlib.Path(__file__).parent / "glyphs.json").read_text())
LEVELS = {"NONE": "#213a68", "FIRST_QUARTILE": "#8a5136", "SECOND_QUARTILE": "#cf7440", "THIRD_QUARTILE": "#f5a55c", "FOURTH_QUARTILE": "#ffe3ad"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
W, H, CX, R = 1200, 430, 600, 1500          # canvas, horizontal centre, radius of the outermost row
CY, ROW, WEEK, CELL = 172 + R, 19.6, 21.0, 15.5
PERIOD, REACH, START = 18.0, 0.455, 6.0     # seconds per pass, half-angle flown, head start so HÜRSAT is in view at once


def text(s, x, y, size):
    out, k = [], size / 1000
    for c in s:
        width, d = GLYPHS[c]
        out.append(f'<path transform="translate({x:.1f} {y}) scale({k})" d="{d}"/>')
        x += width * k
    return "".join(out)


def width(s, size):
    return sum(GLYPHS[c][0] for c in s) * size / 1000


calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks, total = calendar["weeks"], calendar["totalContributions"]
assert weeks and sum(d["contributionCount"] for w in weeks for d in w["contributionDays"]) == total
label = f"{total:,} contribution{'' if total == 1 else 's'} in the last year"

step = WEEK / (R - 3 * ROW)
deg = lambda i: math.degrees((i - (len(weeks) - 1) / 2) * step)
columns, months, last = [], [], None
for i, week in enumerate(weeks):
    cells = "".join(
        f'<rect x="{-CELL / 2}" y="{d["weekday"] * ROW - R:.1f}" width="{CELL}" height="{CELL}" rx="4" fill="{LEVELS[d["contributionLevel"]]}"/>'
        for d in week["contributionDays"]
    )
    passes = (math.radians(deg(i)) + REACH) / (2 * REACH) * PERIOD
    columns.append(f'<g transform="rotate({deg(i):.3f})"><g class="w" style="animation-delay:{passes - PERIOD - START:.2f}s">{cells}</g></g>')
    month = int(week["contributionDays"][0]["date"][5:7])
    if month != last and i < len(weeks) - 1 and (last is not None or int(week["contributionDays"][0]["date"][8:]) < 15):
        name = MONTHS[month - 1]
        months.append(f'<g transform="rotate({deg(i):.3f})">{text(name, -CELL / 2, round(7 * ROW - R + 19), 18)}</g>')
    last = month

rnd = random.Random(4)
stars = ""
while stars.count("<circle") < 70:
    x, y = rnd.uniform(10, W - 10), rnd.uniform(8, 300)
    if math.hypot(x - CX, y - CY) > R + 40 and not (x < 520 and y < 80):
        stars += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.8, 1, 1.3, 1.9])}" opacity="{rnd.uniform(.35, .95):.2f}"/>'


def wing(x):
    cells = "".join(f'<path d="M{x + c * 11 + 2} -10V10" stroke="#7fa6c9" stroke-width=".9"/>' for c in range(1, 4))
    cells += "".join(f'<path d="M{x + 2} {y}H{x + 44}" stroke="#7fa6c9" stroke-width=".6" opacity=".7"/>' for y in (-5, 0, 5))
    return f'<rect x="{x}" y="-12" width="46" height="24" rx="1.500" fill="#e6ebee"/><rect x="{x + 2}" y="-10" width="42" height="20" fill="#17365c"/>{cells}'


# HÜRSAT in profile: foil body, white radiators, telescope towards the ground
satellite = f'''{wing(-72)}{wing(26)}<path d="M-27 -6h8M-27 6h8M19 -6h8M19 6h8" stroke="#c9ced3" stroke-width="3"/>
<rect x="-20" y="-22" width="40" height="44" rx="2" fill="url(#foil)"/><path d="M-20 -22h9v44h-9z" fill="#ffd2a0" opacity=".55"/><path d="M-20 1L6 -2V-22M6 -2V22M6 8L20 6" stroke="#7a3318" stroke-width="1.200" fill="none"/>
<path d="M-8 -14l7 -1 1 7 -7 1zM-5 8l8 -1 1 8 -8 1z" fill="#f2efe6"/><rect x="10" y="-12" width="6" height="7" fill="#dfe8ee"/>
<path d="M-11 22h22l2 9h-26z" fill="#10272e"/><ellipse cy="31" rx="13" ry="2.600" fill="#2f5560"/><ellipse cy="31" rx="9.500" ry="1.700" fill="#050b0d"/>'''
ORBIT = R + 74
beam = f'<path d="M-3 {-ORBIT + 34}H3L{WEEK * 1.7:.1f} {-R + 7 * ROW:.0f}H{-WEEK * 1.7:.1f}Z" fill="url(#beam)"/>'
a = math.degrees(REACH)
print(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">{label}, drawn as lights along the Earth's horizon while a satellite passes over them</title>
<style>
.w{{animation:pass {PERIOD:.0f}s linear infinite}}
@keyframes pass{{0%{{opacity:1;filter:brightness(2.6)}}3%{{filter:brightness(1.6)}}9%{{opacity:1;filter:none}}55%{{opacity:1}}97%{{opacity:.5}}99.200%{{opacity:.5;filter:none}}}}
.s{{animation:orbit {PERIOD:.0f}s linear -{START:.0f}s infinite}}
@keyframes orbit{{from{{transform:rotate({-a:.2f}deg)}}to{{transform:rotate({a:.2f}deg)}}}}
@media (prefers-reduced-motion:reduce){{.w,.s{{animation:none}}}}
</style>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#050a1a"/><stop offset="1" stop-color="#10275a"/></linearGradient>
<radialGradient id="earth" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{R + 22}"><stop offset=".84" stop-color="#050b1c"/><stop offset=".95" stop-color="#0a1836"/><stop offset=".988" stop-color="#14346f"/><stop offset="1" stop-color="#5fb0f0"/></radialGradient>
<radialGradient id="air" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{R + 96}"><stop offset="{(R + 21) / (R + 96):.4f}" stop-color="#bfe6ff" stop-opacity=".95"/><stop offset="{(R + 27) / (R + 96):.4f}" stop-color="#4c9df0" stop-opacity=".5"/><stop offset="1" stop-color="#2a66c8" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{-ORBIT + 34}" y2="{-R + 7 * ROW:.0f}"><stop stop-color="#dff3ff" stop-opacity=".75"/><stop offset=".3" stop-color="#9fd6ff" stop-opacity=".34"/><stop offset="1" stop-color="#9fd6ff" stop-opacity=".04"/></linearGradient>
<linearGradient id="foil" x2="1" y2="1"><stop stop-color="#ffb877"/><stop offset=".45" stop-color="#d9713c"/><stop offset="1" stop-color="#8c3d22"/></linearGradient>
<clipPath id="r"><rect width="{W}" height="{H}" rx="24"/></clipPath>
</defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#sky)"/><g fill="#fff">{stars}</g>
<g transform="translate({CX} {CY})"><circle r="{R + 96}" fill="url(#air)"/><circle r="{R + 22}" fill="url(#earth)"/>
{chr(10).join(columns)}
<g fill="#a9bfe0">{"".join(months)}</g>
<g class="s">{beam}<g transform="translate(0 {-ORBIT})">{satellite}</g></g></g>
<g fill="#f3f7ff">{text(label, 44, 58, 28)}</g></g>
</svg>''')
