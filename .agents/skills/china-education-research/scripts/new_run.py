"""Create a run folder with a brief template.

    python scripts/new_run.py "Gaokao registrants trend"
    python scripts/new_run.py "广东 学前教育 学位" --base research
"""
import argparse
from pathlib import Path

from common import slugify, today, utf8_console

BRIEF = """# Research brief

- **Question:**
- **What it feeds (decision / product):**
- **Audience and output language:**
- **Scope:** level = ; region = ; years = ; other =
- **Measures that answer it:**
- **Depth:** Quick / Standard / Deep
- **Output format:** A quick answer / B data brief / C full report / D teaching pack / E data file
- **Assumptions made:**

## Source plan

| Measure | First-choice source | Cross-check | 中文检索词 | English search terms |
|---|---|---|---|---|
| | | | | |

## Access log (blocked, slow or unavailable sources)

-
"""


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic")
    ap.add_argument("--base", default="research", help="parent folder (default: ./research)")
    a = ap.parse_args()
    base = Path(a.base)
    name = "%s-%s" % (today(), slugify(a.topic))
    run = base / name
    n = 2
    while run.exists():
        run = base / ("%s-%d" % (name, n))
        n += 1
    for sub in ("raw", "tables", "data"):
        (run / sub).mkdir(parents=True, exist_ok=True)
    (run / "brief.md").write_text(BRIEF, encoding="utf-8")
    (run / "sources.jsonl").write_text("", encoding="utf-8")
    print("Run folder: %s" % run.resolve())
    print("Fill in %s before searching." % (run / "brief.md"))


if __name__ == "__main__":
    main()
