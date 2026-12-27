"""Stage only the images used by the profile, including narrow-screen variants."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path("assets/sketchbook")
SITE = ROOT / "_site"


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    names = set(re.findall(
        r'(?:src|srcset)="[^"]*/assets/sketchbook/([\w-]+\.(?:svg|webp|jpg))(?:\?[^"]*)?"',
        readme,
    ))
    if not {"rank.svg", "pulls.svg"} <= names:
        raise ValueError("Missing profile statistics in README.md")

    target = SITE / ASSETS
    target.mkdir(parents=True)
    for name in sorted(names):
        data = (ROOT / ASSETS / name).read_bytes()
        if name.endswith(".svg"):
            # Keep the same bytes as the Git blobs on Windows runners.
            data = data.replace(b"\r\n", b"\n")
        (target / name).write_bytes(data)
    (SITE / "index.html").write_text(
        '<!doctype html><meta http-equiv="refresh" content="0;url=https://github.com/Qiyuanqiii">'
        '<title>Qiyuanqiii</title><a href="https://github.com/Qiyuanqiii">Qiyuanqiii</a>\n',
        encoding="utf-8",
    )
    print(f"Staged {len(names)} profile images")


if __name__ == "__main__":
    main()
