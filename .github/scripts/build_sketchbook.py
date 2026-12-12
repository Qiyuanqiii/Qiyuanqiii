"""Draw the profile's static lettering on Windows with fontTools.

    python .github/scripts/build_sketchbook.py

Short labels come from README image alternatives. PROFILE.md holds the long
passages and a searchable text edition. The daily job only redraws numbers.
"""
from html import escape, unescape
from math import ceil
from pathlib import Path
import re

import build_ai_philosophy as notes
import build_community as community
from build_ai_philosophy import ROOT, Typeface, number, wrap
from refresh_profile_stats import ink_stats


OUT = ROOT / "assets/sketchbook"
FONTS = Path("C:/Windows/Fonts")
INK = "currentColor"
LINK = "var(--link)"
QUIET = "var(--quiet)"
GOLD = "var(--gold)"
SKY = "var(--sky)"
PAPER = "var(--milk)"
STYLE = """<style>
svg{color:#342e2c;--link:#305b75;--quiet:#5b5552;--gold:#e9a834;--wash:#ffd57e;--sky:#7997a9;--milk:#fffaf0}
@media(prefers-color-scheme:dark){svg{color:#f5e9d8;--link:#b3d9ef;--quiet:#d2c8be;--gold:#f3bc57;--wash:#efb54a;--sky:#a4bfcf;--milk:#19222d}}
</style>"""
pen = Typeface(FONTS / "Inkfree.ttf", "p")
bold = Typeface(FONTS / "segoeprb.ttf", "b")
body = Typeface(FONTS / "segoepr.ttf", "r")
readme = (ROOT / "README.md").read_text("utf-8")
labels = {name: unescape(alt) for name, alt in re.findall(
    r'src="\./assets/sketchbook/([\w-]+)\.svg" alt="([^"]+)"', readme)}


def save(name, w, h, contents, title=None):
    faces = (pen, bold, body)
    definitions = "\n".join(font.definitions() for font in faces if font.used)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
<title id="t">{escape(title or labels[name])}</title>
{STYLE}
<defs>
{definitions}
</defs>
{contents}
</svg>
'''
    for font in faces:
        font.used.clear()
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def star(x, y, scale=.7):
    return f'<path transform="translate({x} {y}) scale({scale})" fill="{GOLD}" d="M-6 0Q-.7-.7 0-8Q.7-.7 6 0Q.7.5 0 8Q-.7.5-6 0Z"/>'


def underline(x, y, width, color="var(--wash)"):
    return f'''<g transform="translate({x} {y}) scale({number(width/100)} 1)" fill="{color}">
<path opacity=".62" d="M0 0Q32-2.6 99-2l-2 1 3 1.5-3 .8Q31 1 1 4Z"/>
<path d="M2 5Q54 1 96 3" stroke="{GOLD}" stroke-width=".85" fill="none"/>
</g>'''


def title(text, x, y, size, color=INK, marked=True):
    rule = underline(-2, -2, pen.measure(text, size) + 7) if marked else ""
    return (f'<g transform="translate({x} {y}) rotate(-1)">{rule}'
            f'<g stroke="{color}" stroke-width="28" stroke-linejoin="round" transform="skewX(-5)">'
            + pen.line(text, 0, 0, size, color) + "</g></g>")


def paragraph(text, x, y, width, size, leading, color=INK, face=body):
    lines = wrap(text, face, size, width)
    return ("\n".join(face.line(line, x, y + i * leading, size, color)
                      for i, line in enumerate(lines)), y + len(lines) * leading)


def link(name, size=15, arrow=False, inset=4):
    text = labels[name]
    w = ceil(bold.measure(text, size))
    line = underline(inset, 21, w, SKY if arrow else "var(--wash)")
    line += bold.line(text, inset, 18, size, LINK)
    if arrow:
        line += (f'<path transform="translate({w+inset+4} 7)" d="M0 8L8 0M1 0H8L7.8 7"'
                 f' fill="none" stroke="{LINK}" stroke-width="1.45" stroke-linecap="round"/>')
    save(name, w + 2 * inset + (14 if arrow else 0), 28, line)


def plain(name):
    text = labels[name]
    margin = 1 if name == "and" else 2
    save(name, ceil(body.measure(text, 15)) + 2*margin, 28, body.line(text, margin, 18, 15, INK))


def summary(name):
    text = labels[name]
    w = ceil(bold.measure(text, 14.5))
    s = bold.line(text, 3, 18, 14.5, QUIET)
    s += f'<path d="M3 23q{w//2}-3 {w} 0" fill="none" stroke="{SKY}" stroke-width="1.25" stroke-dasharray="3 4" stroke-linecap="round"/>'
    save(name, w+9, 28, s)


def intro():
    lead, detail = labels["intro"].split(". ", 1)
    for suffix, w, lines in [
        ("", 514, [detail]),
        ("-small", 302, detail.replace(" and ", " and\n").splitlines()),
    ]:
        size = min(21, (w-33) / pen.measure(lead+".", 1))
        start = (w-pen.measure(lead+".", size))/2
        art = star(start-10, 16, .57) + star(w-start+10, 13, .46)
        art += title(lead+".", start, 24, size, marked=False)
        for i, line in enumerate(lines):
            art += body.line(line, (w-body.measure(line, 15.5))/2, 49+i*23, 15.5, QUIET)
        save("intro"+suffix, w, 58+23*(len(lines)-1), art, labels["intro"])


SOCIAL = {
    "email": '<path fill="var(--milk)" d="M2 6l16-1 .2 12L2 18Z"/><path d="m2 6 8 6 8-7M2 17l5-7m11 6-5-6"/>',
    "x": '<path d="M3 4L8 4 18 18H13ZM17 4L3 18"/>',
    "bilibili": '<path d="m5 2 4 4m6-4-4 4M4 6h12q3 0 3 3v6q0 3-3 3H4q-3 0-3-3V9q0-3 3-3Z"/><path stroke-width="2" d="M6 10v3m8-3v3"/>',
    "leetcode": '<path stroke-width="2" d="M13 2 4 11q-2 2 1 5l2 2q3 2 6-1l2-2M8 7q4-4 8 1m-6 4h8"/>',
}


def contacts():
    for name, mark in SOCIAL.items():
        text = labels[name]
        length = ceil(bold.measure(text, 14.5))
        icon = (f'<g transform="translate(4 3) rotate(-8 10 10)" stroke="{INK}" stroke-linecap="round" '
                f'stroke-width="1.4" stroke-linejoin="round" fill="none">'
                f'<path fill="{SKY if name in ("x","bilibili") else GOLD}" opacity=".32" stroke="none" '
                'd="M-1 10Q0-2 13 1Q24 4 20 15Q17 23 5 20Q-1 19-1 10Z"/>'
                + mark + "</g>")
        if name == "x":
            save(name, 29, 29, icon)
        else:
            save(name, 34+length, 29, icon+bold.line(text, 27, 19, 14.5, INK))

# Small pen drawings share a 48 x 48 square. The paper remains transparent.
MARKS = {
    "review": '''<g transform="rotate(-8 21 23)">
<path d="M8 9H30L35 14V37H8Z" fill="var(--milk)"/><path d="M30 9V15H35M12 15H23M12 20H26M12 25H18M12 30H16"/>
<path d="M33 33L41 40Q42 43 38 44L30 36" fill="var(--gold)"/>
<circle cx="27" cy="28" r="10" fill="var(--milk)"/><circle cx="27" cy="28" r="7.6" stroke-width="1"/>
<path d="M23 28L26 31L31 25" stroke-width="2.2"/></g>''',
    "gym": '''<g transform="rotate(9 25 25)">
<path d="M16 7H31V11H28V19L40 36Q42 41 37 41H10Q5 40 9 35L20 19V11H16Z" fill="var(--milk)"/>
<path d="M16 28Q19 24 25 27T33 29L39 37Q40 39 36 39H11Q9 39 11 36Z" fill="var(--wash)" stroke-width="1"/>
<path d="M19 11H28M23 15L23 19L19 25M14 34L16 31M33 19l4-1m-2-4 3-3"/>
<circle cx="22" cy="32" r="1.6"/><circle cx="29" cy="35" r="1"/><circle cx="34" cy="6" r="2"/></g>''',
    "issue": '''<g transform="rotate(-8 23 24)">
<path fill="var(--milk)" d="M6 10Q20 8 41 10L40 34L26 34L15 41L16 34H6Z"/>
<circle cx="23" cy="22" r="9" fill="var(--wash)" stroke-width="1.2"/>
<path stroke-width="2.5" d="M23 17V23M23 27v.3"/><path d="M32 14l3 1m-2 2 4 1M10 28l3 2"/></g>''',
    "pr": '''<g transform="rotate(8 24 24)"><path stroke-width="2.8" d="M13 17V32M34 32V19Q34 12 27 12H22M26 7L21 12L26 17"/>
<g fill="var(--milk)"><circle cx="13" cy="12.5" r="4.5"/><circle cx="13" cy="36" r="4.5"/>
<circle cx="34" cy="36" r="4.5" fill="var(--wash)"/></g><path d="M18 20l-1 6m4-6-1 4" stroke-width="1"/></g>''',
    "memory": '''<g transform="rotate(-9 24 24)">
<path fill="var(--sky)" d="M8 10L36 8L39 38L11 41Z"/>
<path fill="var(--milk)" d="M7 6H35V37H7Z"/>
<path d="M7 32L35 32M12 7L12 32M12 35L31 35" stroke-width="1.1"/>
<path d="M28 32V42L25 39L21 42V32" fill="var(--gold)"/>
<path d="M18 15Q22 9 28 14T27 25Q22 28 18 23M17 11L17 17L23 16"/>
<path d="M24 16V20L27 21" stroke-width="1.4"/></g>''',
    "rules": '''<g transform="rotate(7 24 24)">
<path d="M7 5H30L36 11L35 36H7Z" fill="var(--milk)"/>
<path d="M30 5V12H35M12 13H24M12 18H29M12 23H19M12 28H16" stroke-width="1.35"/>
<path d="M17 23L42 22L33 33V40L27 43V33Z" fill="var(--wash)"/>
<path d="M20 26L39 25M25 28L28 31" stroke-width="1.1"/></g>''',
}


def mark(kind, x, y, color, scale=1):
    rays = ('<path d="M5 13 1 11M9 8 6 3" stroke="var(--gold)" stroke-width="2"/>'
            if kind in ("issue", "rules", "gym") else star(42, 8, .68) + star(46, 2, .27))
    return f'''<g transform="translate({x} {y}) scale({scale})">
<path fill="{color}" opacity=".28" d="M4 22Q7 2 31 4C52 8 47 36 36 42Q24 50 9 39Q2 35 4 22Z"/>
<path fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round" d="M7 42Q21 46 41 41M14 46Q23 48 34 45"/>
{rays}<g stroke="currentColor" fill="none" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{MARKS[kind]}</g></g>'''


def projects():
    for name, kind, color in [("opencodereview", "review", GOLD), ("vulngym", "gym", SKY)]:
        label, role = labels[name].split(" · ")
        next_x = ceil(pen.measure(label, 24)) + 76
        for small in (False, True):
            y = 25 if small else 32
            art = mark(kind, 2, 1, color, .97) + title(label, 59, y, 24)
            if small:
                art += body.line(role, 59, 47, 14.5, QUIET)
                width = max(next_x, ceil(body.measure(role, 14.5))+64)
            else:
                art += star(next_x, 25, .58)
                art += body.line(role, next_x+13, 31, 15, QUIET)
                width = next_x+18+ceil(body.measure(role, 15))
            save(name+("-small" if small else ""), width, 54, art, labels[name])


def project_mark(project, repo):
    logo = community.logo_path()
    art = f'''<!-- OpenCodeReview symbol: Copyright 2026 Alibaba, Apache-2.0. See ../open-code-review-NOTICE.md -->
<g transform="rotate(-8 33 45)" stroke-linejoin="round">
<path d="M9 20L59 19L58 73L8 74Z" fill="{SKY}" opacity=".38"/>
<path d="M6 17L57 16L56 69L5 70Z" stroke="currentColor" stroke-width="1.35" fill="{PAPER}"/>
<path d="M20 13L44 14L42 21L19 19Z" fill="var(--wash)" opacity=".85"/>
<svg x="12" y="25" width="37" height="37" viewBox="10 12 44 44">{logo}</svg></g>'''
    art += star(62, 14) + title(project, 75, 43, 26) + body.line(repo, 76, 68, 14.5, QUIET)
    save("project", 296, 91, art)


def contributions(items, w, suffix):
    columns = 2 if not suffix else 1
    gap = 28
    col = (w - 16 - gap*(columns-1))/columns
    art = title("My contributions", 10, 31, 24)
    art += star(188, 9, .68) + star(195, 4, .34)
    art += f'<path d="M215 24Q{w//2+65} 20 {w-16} 25" fill="none" stroke="{SKY}" opacity=".65" stroke-width="1.25" stroke-linecap="round" stroke-dasharray="3 6"/>'
    y = 51
    for i, (heading, text) in enumerate(items):
        if i % columns == 0:
            top = y
        x = 8 + (i % columns) * (col+gap)
        art += mark(("memory", "rules", "issue", "pr")[i], x, top+1, SKY if i in (0, 3) else GOLD, .84)
        size = min(17, (col-56) / bold.measure(heading, 1))
        art += bold.line(heading, x+51, top+26, size, INK)
        rows, bottom = paragraph(text, x+2, top+62, col-4, 15.5, 25, QUIET)
        art += rows
        y = max(y, bottom+5)
    save("contributions"+suffix, w, ceil(y-9), art, labels["contributions"])


def slot(name, x, y, size):
    return (f'<g transform="translate({x} {y}) scale({size})" stroke="currentColor" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-width="1.65">'
            f'<g id="{name}" transform="translate(0)"></g></g>')


def numbers():
    label = "Commit contributor rank"
    art = body.line(label, (298-body.measure(label, 15))/2, 19, 15, QUIET)
    art += underline(70, 52, 158) + star(42, 46, .6) + star(256, 40, .75) + star(262, 32, .36)
    art += slot("rank", 149, 41, 1.65)
    art += slot("commits", 46, 74, .78) + body.line("commits", 66, 79, 13, QUIET)
    art += star(138, 74, .47) + slot("date", 206, 74, .8)
    save("rank", 298, 91, art)
    chart = slot("total", 42, 18, 1.26) + body.line("public PRs", 78, 24, 16, INK)
    chart += slot("merged-count", 303, 18, 1.26) + body.line("merged", 339, 24, 16, INK)
    chart += '''<path d="M14 48q98 -2 196 0t196 0" fill="none" stroke="currentColor" stroke-opacity=".6" stroke-linecap="round" stroke-width="2" stroke-dasharray="4 5"/>
<clipPath id="merged"><rect x="14" y="39" width="0" height="18"/></clipPath>
<g clip-path="url(#merged)" fill="#ecac3e">
  <path d="M10 44Q94 40 220 44T410 43l-2 8Q291 54 173 51T10 53l4-5Z" opacity=".73"/>
  <path d="M10 49Q110 44 193 48T410 48Q280 53 186 50T10 51Z"/>
</g>
<g transform="translate(14 47) rotate(-12)" stroke="#352d2b" stroke-width="1.45" stroke-linecap="round" fill="#352d2b">
  <path d="M-7 3l-2 4m7-4-1 4m6-4 1 4M8-2q-2-8 2-8m0 9q1-6 4-5" fill="none"/>
  <circle cx="7.8" cy=".5" r="4.1"/>
  <path d="M-11 2a9.2 9.2 0 0 1 18.4 0Q1 8-11 2Z" fill="#ffcb58"/>
  <circle cx="-7" cy="0" r="1.1"/><circle cx="-1" cy="-4" r="1.3"/><circle cx="2" cy="1" r="1.2"/>
  <circle cx="9" cy="0" r=".9" fill="white" stroke="none"/>
</g>
'''
    save("pulls", 420, 67, chart)
    totals = re.fullmatch(r"(\d+) public pull requests, (\d+) merged", labels["pulls"])
    rank = re.fullmatch(r"Commit contributor rank #(\d+) / (\d+)\. (\d+) attributed commits on (.+)\.", labels["rank"])
    paths = [OUT/"pulls.svg", OUT/"rank.svg"]
    revised = ink_stats(*(p.read_text("utf-8") for p in paths), *map(int, totals.groups()),
                        *map(int, rank.groups()[:3]), rank[4])
    for path, svg in zip(paths, revised):
        path.write_text(svg, encoding="utf-8", newline="\n")

def working(w, suffix):
    question, first, remaining = re.fullmatch(r"(.+?\?) (.+?\.) (.+)", labels["method"]).groups()
    size = min(21, (w-42)/pen.measure(question, 1))
    art = f'''<g transform="translate(5 9) rotate(-7 10 10)" stroke-linecap="round" stroke-linejoin="round">
<path d="M1 1H18L17 18L0 17Z" fill="var(--wash)" fill-opacity=".75" stroke="currentColor" stroke-width="1.3"/>
<path d="M4 8L9 13L21-2" stroke="currentColor" fill="none" stroke-width="2.5"/></g>'''
    art += title(question, 37, 26, size, marked=False)
    left = 37 + pen.measure(question, size) + 16
    if left+body.measure(first, 15.5) < w-6:
        art += body.line(first, left, 25, 15.5, INK)
        text = remaining
    else:
        text = first+" "+remaining
    lines, bottom = paragraph(text, 6, 54, min(w-12, 612), 15.5, 25)
    save("method"+suffix, w, bottom-14, art+lines, " ".join((question, first, remaining)))


def notebook(w, suffix):
    name, paragraphs, quote, attribution, motto = notes.source()
    margin = 18 if suffix else 34
    size = 15 if suffix else 16
    leading = 25 if suffix else 27
    art = ""
    y = 24
    for text in paragraphs:
        art += star(margin-12, y-5, .48)
        lines, y = paragraph(text, margin, y, w-margin-7, size, leading)
        art += lines
        y += 14
    start = y
    for text in quote:
        lines, y = paragraph(text, margin+14, y, w-margin-24, size, leading, QUIET, bold)
        art += lines
    art += f'<path d="M{margin} {start-14}q-3 {(y-start)//2} 0 {y-start-9}" stroke="var(--wash)" opacity=".85" fill="none" stroke-linecap="round" stroke-width="4"/>'
    art += body.line(attribution, margin+14, y+3, 14, QUIET)
    art += title(motto, margin, y+44, 23)
    save("notes"+suffix, w, y+61, art, name)


def small_print(w, suffix):
    lines, y = paragraph(labels["counting"], 5, 17, w-10, 13.5, 22, QUIET)
    save("counting"+suffix, w, y-11, lines, labels["counting"])
    lines, y = paragraph(labels["models"], 5, 20, w-10, 15, 24, QUIET)
    save("models"+suffix, w, y-13, lines, labels["models"])


# Each page link is also the intrinsic width of the page in GitHub's scrollable
# Markdown table. Shorten the dotted line to match the available column width.
def page_link(direction, width):
    forward = direction == "next"
    label = "VulnGym" if forward else "OpenCodeReview"
    size = 14 if width < 215 else 15
    label_width = ceil(bold.measure(label, size))
    left = width-32-label_width if forward else 31
    arrow = f'translate({width-8} 15)' if forward else 'translate(8 15) scale(-1 1)'
    dots = 7 if forward else width-22
    art = f'''<g transform="translate({dots} 15)" stroke-width="1.2">
<path stroke="var(--gold)" fill="{'var(--gold)' if forward else 'none'}" d="M-4 0a4 4 0 1 0 8 .3A4 4 0 0 0-4 0Z"/>
<path stroke="{'var(--sky)' if forward else 'var(--gold)'}" fill="{'none' if forward else 'var(--gold)'}" d="M10 0a4 4 0 1 0 8-.4A4 4 0 0 0 10 0Z"/></g>
<path transform="{arrow}" d="M-17 1Q-7-1 3 0M-4-6L3 0L-4 5" fill="none" stroke="var(--link)" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'''
    if width > label_width+90:
        x1, x2 = (40, left-16) if forward else (left+label_width+18, dots-18)
        art += f'<path d="M{x1} 15Q{(x1+x2)//2} 12 {x2} 15" stroke="{SKY}" stroke-linecap="round" opacity=".6" stroke-dasharray="2 6" fill="none"/>'
    art += underline(left, 21, label_width) + bold.line(label, left, 19, size, LINK)
    save(f"{direction}-{width}", width, 29, art, labels[direction+"-790"])


def tencent(w, suffix):
    text = labels["vulngym-award"]
    line, copy = text.split(". ", 1)
    name, role = line.split(" · ")
    if suffix:
        art = mark("gym", 3, 3, SKY) + title(name, 61, 26, 25)
        art += bold.line(role, 62, 48, 15, QUIET)
        lines, end = paragraph(copy, 5, 77, w-9, 15, 23)
    else:
        art = mark("gym", 6, 11, SKY, 1.15) + title(name, 77, 33, 26)
        art += star(192, 24, .6) + bold.line(role, 207, 32, 16, QUIET)
        lines, end = paragraph(copy, 76, 61, w-83, 15, 23)
    save("vulngym-award"+suffix, w, end-12, art+lines, text)


def workbench(w, suffix):
    section = (ROOT/"PROFILE.md").read_text("utf-8").split("### VulnGym T2\n\n", 1)[1].split("\n## ", 1)[0].strip()
    intro, *rest = section.split("\n\n")
    left = 8 if suffix else 26
    art = title("VulnGym T2", left, 33, 26) + star(left+154, 13, .58) + star(left+161, 7, .32)
    lines, y = paragraph(intro, left, 66, w-left-8, 15.5, 25)
    art += lines
    for i, item in enumerate(rest):
        heading, copy = item.removeprefix("**").split(".** ", 1)
        y += 23
        art += mark(("rules", "review")[i], left-4, y-26, (GOLD, SKY)[i], .75)
        art += bold.line(heading, left+42, y, 16.5, INK)
        lines, y = paragraph(copy, left, y+34, w-left-8, 15.5, 25, QUIET)
        art += lines
    save("vulngym-t2"+suffix, w, y-8, art, labels["vulngym-t2"])

if __name__ == "__main__":
    for direction, width in re.findall(r"assets/sketchbook/(next|previous)-(\d+)\.svg", readme):
        page_link(direction, int(width))
    tencent(778, "")
    tencent(442, "-medium")
    tencent(282, "-small")
    workbench(454, "")
    workbench(282, "-small")
    intro()
    contacts()
    projects()
    for name in ("added", "proposed", "and", "alibaba", "tencent"):
        plain(name)
    for name in ("antigravity", "datasets", "traces"):
        link(name)
    # Keep the conjunction and this link together on a 320px phone.
    link("coverage", size=14.5, inset=2)
    for name in ("ranking", "work-notes"):
        summary(name)
    for name in ("contributors", "my-pulls", "actions", "text", "notes-text"):
        link(name, size=13.5, arrow=True, inset=6)
    project, repo, rank, items = community.source()
    project_mark(project, repo)
    numbers()
    for width, suffix in ((794, ""), (460, "-medium"), (302, "-small")):
        contributions(items, width, suffix)
        working(width, suffix)
        notebook(width, suffix)
        small_print(width, suffix)
