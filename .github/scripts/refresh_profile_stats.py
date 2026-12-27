"""Refresh public PR counts and OpenCodeReview commit rank.

The figures come from GitHub's REST API. Run with GITHUB_TOKEN
set; the script leaves existing files untouched if any API request fails.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[2]
USER = "Qiyuanqiii"
COMMUNITY = "alibaba/open-code-review"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def github(url: str):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {TOKEN}",
            "User-Agent": "Qiyuanqiii-profile-stats",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if isinstance(result, dict) and result.get("errors"):
        raise ValueError(result["errors"])
    return result


def search_count(query: str) -> int:
    params = urllib.parse.urlencode({"q": query, "per_page": 1})
    result = github(f"https://api.github.com/search/issues?{params}")
    if result.get("incomplete_results"):
        raise ValueError(f"GitHub returned incomplete search results for {query}")
    return result["total_count"]


def contributor_rank() -> tuple[int, int, int]:
    people = []
    for page in range(1, 21):
        batch = github(
            f"https://api.github.com/repos/{COMMUNITY}/contributors?per_page=100&page={page}"
        )
        if not isinstance(batch, list):
            raise ValueError("Contributor list is unavailable")
        people.extend(batch)
        if len(batch) < 100:
            break
    else:
        raise ValueError("Contributor list exceeded the pagination limit")
    humans = [
        person for person in people
        if person.get("type") != "Bot" and not person.get("login", "").endswith("[bot]")
    ]
    for position, person in enumerate(humans, start=1):
        if person.get("login", "").lower() == USER.lower():
            return position, len(humans), person["contributions"]
    raise ValueError(f"{USER} is absent from the contributor list")


def replace_once(text: str, pattern: str, replacement: str) -> str:
    updated, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one match for: {pattern}")
    return updated


# Draw the numbers with pen paths so the scheduled refresh needs no fonts.
STROKES = {
    "0": "M8 1C3-1-1 14 3 15S12 4 8 1Q6 0 5 2",
    "1": "M2 6Q5 4 8 1L5 15M1 15L9 15",
    "2": "M1 5C4-1 12 0 9 6Q7 10 1 15Q4 14 10 14",
    "3": "M2 3Q8-1 10 3Q11 6 5 8C14 7 8 19 1 14",
    "4": "M7 1Q3 6 1 10L11 9M9 5L7 15",
    "5": "M11 1L4 2L2 8C11 3 12 15 4 15Q2 15 1 14",
    "6": "M10 1C5 1-2 15 5 15C10 15 12 4 3 9",
    "7": "M2 2Q7 1 11 1Q5 9 3 15M3 8L9 7",
    "8": "M6 8C-2 4 9-2 10 3C11 7 1 8 1 13C1 17 15 15 6 8",
    "9": "M10 4C9-4-1 6 3 8Q6 10 10 4L6 15",
    "#": "M5 2L2 15M10 2L7 15M1 7L12 6M0 11L11 10",
    "/": "M10 0L1 16",
    ".": "M2 14L1.8 14.5",
}


def numerals(text):
    """Lay out the pen strokes and return the width in drawing units."""
    parts = []
    x = 0
    for char in text:
        if char != " ":
            parts.append(f'<path transform="translate({x})" d="{STROKES[char]}"/>')
        x += {".": 5, " ": 6, "#": 16}.get(char, 13)
    return "".join(parts), x


def stamp(svg, name, value, limit):
    """Center a number within its slot, shrinking only unusually long counts."""
    paths, width = numerals(value)
    factor = min(1, limit / width)
    return replace_once(
        svg, rf'<g id="{name}" [^>]*>.*?</g>',
        # Only paths live below each slot. Keep its position and scale.
        f'<g id="{name}" transform="scale({factor:.4f}) translate({-width/2:.1f} -8)">{paths}</g>',
    )


def captions(prs, merged, rank, people, commits, day):
    return (f"{prs} public pull requests, {merged} merged",
            f"Commit contributor rank #{rank} / {people}. {commits} attributed commits on {day}.")


def ink_stats(chart, ranking, prs, merged, rank, people, commits, day):
    """Update the two drawings in memory before replacing any tracked files."""
    if not 0 <= merged <= prs or not 1 <= rank <= people:
        raise ValueError("Inconsistent contribution counts")
    summary, label = captions(prs, merged, rank, people, commits, day)
    length = 392 * merged / prs if prs else 0
    chart = replace_once(chart, r'<title id="t">.*?</title>', f'<title id="t">{summary}</title>')
    chart = stamp(chart, "total", str(prs), 51)
    chart = stamp(chart, "merged-count", str(merged), 51)
    chart = replace_once(chart, r'(?<=<rect x="14" y="39" width=")[\d.]+', f"{length:.2f}")
    chart = replace_once(chart, r'(?<=translate\()[\d.]+(?= 47\) rotate\(-12\))', f"{14+length:.2f}")
    ranking = replace_once(ranking, r'<title id="t">.*?</title>', f'<title id="t">{label}</title>')
    ranking = stamp(ranking, "rank", f"#{rank} / {people}", 116)
    ranking = stamp(ranking, "commits", str(commits), 46)
    ranking = stamp(ranking, "date", datetime.strptime(day, "%d %B %Y").strftime("%Y.%m.%d"), 114)
    return chart, ranking


def refresh(root, prs, merged, rank, people, commits, day):
    data = prs, merged, rank, people, commits, day
    summary, label = captions(*data)
    assets = root / "assets/sketchbook"
    paths = [root / "README.md", root / "PROFILE.md", assets / "pulls.svg", assets / "rank.svg"]
    readme, plain, chart, ranking = (path.read_text(encoding="utf-8") for path in paths)
    chart, ranking = ink_stats(chart, ranking, *data)
    # Give Camo a new URL only when the drawing itself changes.
    for name, text, drawing in (("pulls", summary, chart), ("rank", label, ranking)):
        version = sha256(drawing.encode("utf-8")).hexdigest()[:12]
        readme = replace_once(
            readme, rf'(?<=/assets/sketchbook/{name}\.svg)(?:\?v=[0-9a-f]+)?" alt="[^"]+"',
            f'?v={version}" alt="{text}"',
        )
    plain = replace_once(plain, r"\d+ public pull requests, \d+ merged", summary)
    plain = replace_once(plain, r"Commit contributor rank: #\d+ / \d+", f"Commit contributor rank: #{rank} / {people}")
    plain = replace_once(plain, r"Snapshot: [^\n]+? attributed commits in",
                         f"Snapshot: {day}. Ranked by {commits} attributed commits in")
    for path, text in zip(paths, (readme, plain, chart, ranking)):
        path.write_text(text, encoding="utf-8", newline="\n")


def main():
    if not TOKEN:
        raise SystemExit("Set GITHUB_TOKEN or GH_TOKEN before refreshing profile stats")
    prs = search_count(f"is:pr author:{USER} is:public")
    merged = search_count(f"is:pr author:{USER} is:merged is:public")
    rank, people, commits = contributor_rank()
    local_day = datetime.now(timezone(timedelta(hours=8)))
    today = f"{local_day.day} {local_day.strftime('%B %Y')}"
    refresh(ROOT, prs, merged, rank, people, commits, today)
    print(f"Public PRs {prs} / {merged} merged; commit rank #{rank} / {people} ({commits} commits)")


if __name__ == "__main__":
    main()
