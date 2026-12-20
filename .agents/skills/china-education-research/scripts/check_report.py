"""Check a report before delivery.

    python scripts/check_report.py --run <run> <report.md>
    python scripts/check_report.py --run <run> <report.md> --offline     (skip link checks)

Errors (exit code 1): a cited [S#] that is not in sources.jsonl; no citations at all;
no sources section; a citation or URL that is not an embedded link (fix: link_report.py). Warnings: numbers with no citation in the same sentence or table row,
no limitations section, cited links that no longer open, sources never cited.
"""
import argparse
import re
import sys
from pathlib import Path

from common import FetchError, http_get, load_sources, run_dir, utf8_console

CITE = re.compile(r"\[(S\d+(?:\s*[,，;；、]\s*S\d+)*)\]")          # [S5], [S4, S5]
LINKED = re.compile(r"\[(S\d+)\]\((https?://[^)\s]+)\)")               # [S5](url)
MDLINK = re.compile(r"!?\[([^\]\n]*)\]\(([^)\n]*)\)")
BARE = re.compile(r"(?<![(<])\bhttps?://\S+")
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])\d[\d,，]*(?:\.\d+)?\s*(?:%|％|万|亿|千|百万|million|billion|bn)?")
YEAR_ONLY = re.compile(r"^(?:19|20)\d{2}$")


def split_units(text):
    """Sentences for prose; whole rows for tables."""
    units = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("```") or set(s) <= set("|-: "):
            continue
        if s.startswith("|"):
            units.append(s)
            continue
        for part in re.split(r"(?<=[。！？!?；;])|(?<=\.)\s+(?=[A-Z\u4e00-\u9fff])", s):
            if part.strip():
                units.append(part.strip())
    return units


def numbers_needing_citation(unit):
    out = []
    plain = LINKED.sub("", unit)
    plain = MDLINK.sub(lambda m: m.group(1), plain)
    plain = CITE.sub("", plain)
    plain = re.sub(r"https?://\S+", "", plain)
    plain = re.sub(r"\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?", "", plain)     # dates
    plain = re.sub(r"(?:19|20)\d{2}\s*[-–—/至到]\s*(?:19|20)?\d{2}", "", plain)  # year ranges
    plain = re.sub(r"(?:19|20)\d{2}\s*年(?:度)?", "", plain)             # 2024年
    plain = re.sub(r"《[^》]*》|“[^”]*”", "", plain)                      # titles, quotes
    plain = re.sub(r"^\s*(?:\d+[.)、]|[-*])\s+", "", plain)              # list markers
    for m in NUMBER.finditer(plain):
        tok = m.group(0).strip()
        digits = re.sub(r"[^\d.]", "", tok)
        if not digits or YEAR_ONLY.match(digits) or (len(digits) == 1 and not tok.endswith(("%", "％"))):
            continue
        out.append(tok)
    return out


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report")
    ap.add_argument("--run", required=True)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--timeout", type=int, default=30)
    a = ap.parse_args()

    run = run_dir(a.run)
    text = Path(a.report).read_text(encoding="utf-8")
    sources = {s["id"]: s for s in load_sources(run)}
    errors, warnings = [], []

    # split off the sources section so its URLs and numbers are not checked as claims
    sec = re.split(r"\n#{1,3}\s*(?:Sources|References|来源|参考(?:文献|资料)?|资料来源)[^\n]*\n", text, maxsplit=1)
    main_text = sec[0]
    has_sources = len(sec) > 1
    has_limits = re.search(r"\n#{1,3}\s*[^\n]*(?:Limitation|Caveat|局限|说明与限制|不足)", text, re.I) is not None

    cited = set()
    unlinked = set()
    for m in LINKED.finditer(text):
        cited.add(m.group(1))
        want = (sources.get(m.group(1)) or {}).get("url", "")
        if want and m.group(2).rstrip("/") != want.replace(" ", "%20").replace("(", "%28").replace(")", "%29").rstrip("/"):
            warnings.append("[%s] links to %s but sources.jsonl has %s" % (m.group(1), m.group(2), want))
    no_links = LINKED.sub("", text)
    for m in CITE.finditer(no_links):
        for sid in re.split(r"\s*[,，;；、]\s*", m.group(1)):
            cited.add(sid)
            unlinked.add(sid)
    if unlinked:
        errors.append("Citations not embedded as links: %s. Run: python scripts/link_report.py --run <run> <report>"
                      % ", ".join(sorted(unlinked, key=lambda x: int(x[1:]))))
    bare = set()
    for line in text.splitlines():
        s = re.sub(r"`[^`]*`", "", MDLINK.sub("", line))
        bare.update(u.rstrip(".,;:)）。") for u in BARE.findall(s))
    if bare:
        errors.append("Bare URLs (embed them as [name](url)): %s" % ", ".join(sorted(bare)[:10]))
    if not cited:
        errors.append("No [S#] citations found.")
    for sid in sorted(cited, key=lambda x: int(x[1:])):
        if sid not in sources:
            errors.append("[%s] is cited but not in sources.jsonl." % sid)
    if not has_sources:
        errors.append("No sources section (heading 'Sources' or '来源').")
    if not has_limits:
        warnings.append("No limitations section (heading 'Limitations' or '局限').")

    uncited = []
    for unit in split_units(main_text):
        nums = numbers_needing_citation(unit)
        if nums and not (CITE.search(unit) or LINKED.search(unit)):
            uncited.append((nums[:4], unit[:140]))
    for nums, unit in uncited[:40]:
        warnings.append("Number(s) without a citation %s: %s" % (", ".join(nums), unit))
    if len(uncited) > 40:
        warnings.append("... %d more uncited lines" % (len(uncited) - 40))

    never = [sid for sid in sources if sid not in cited]
    if never:
        warnings.append("Logged but never cited: %s (fine if they were background reading)." % ", ".join(never))

    for sid in sorted(cited, key=lambda x: int(x[1:])):
        s = sources.get(sid)
        if not s:
            continue
        for f in s.get("files", []):
            if not (run / f).exists():
                warnings.append("[%s] saved file missing: %s" % (sid, f))
        if a.offline or not s.get("url", "").startswith("http"):
            continue
        try:
            http_get(s["url"], timeout=a.timeout, retries=0)
        except FetchError as e:
            if e.blocked:
                warnings.append("[%s] link refuses scripts (%s); confirm it opens in a browser: %s" % (sid, e.status, s["url"]))
            else:
                warnings.append("[%s] link did not open (%s): %s" % (sid, e, s["url"]))

    print("Checked %s: %d citation IDs, %d logged sources." % (a.report, len(cited), len(sources)))
    for e in errors:
        print("ERROR   " + e)
    for w in warnings:
        print("WARNING " + w)
    if not errors and not warnings:
        print("All checks passed.")
    elif not errors:
        print("No errors. Review the warnings: fix real gaps, ignore false alarms (e.g. a number that is a label).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
