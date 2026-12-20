"""Summarise a tidy CSV: change over time, CAGR, year-on-year, ranking, optional chart.

    python scripts/analyze.py <run>/data/file.csv
    python scripts/analyze.py file.csv --from 2015 --to 2024 --chart <run>/chart.png --title "高校毛入学率"
    python scripts/analyze.py file.csv --entity-col 地区 --year-col 年份 --value-col 在校生 --indicator-col ""

Default columns are the tidy format from fetch_api.py (entity, year, value, indicator,
unit, source_id). Other CSVs work if you name the columns. Values such as "1,234" or
"12.3%" are read as numbers; blanks and dashes are skipped.
Writes a Markdown summary to stdout (and to --out if given). The chart needs matplotlib
(`python -m pip install matplotlib`); without it the summary still runs.
"""
import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

from common import parse_number, utf8_console

CJK_FONTS = ["Microsoft YaHei", "SimHei", "PingFang SC", "Heiti SC", "Hiragino Sans GB",
             "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Micro Hei", "Arial Unicode MS"]


def read_rows(path):
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return list(csv.DictReader(text.splitlines()))


def year_of(v):
    s = str(v).strip()
    digits = "".join(ch for ch in s[:4] if ch.isdigit())
    return int(digits) if len(digits) == 4 else None


def fmt(x, nd=2):
    if x is None:
        return "–"
    if abs(x) >= 1000:
        return "{:,.0f}".format(x)
    return ("{:,.%df}" % nd).format(x)


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--entity-col", default="entity")
    ap.add_argument("--year-col", default="year")
    ap.add_argument("--value-col", default="value")
    ap.add_argument("--indicator-col", default="indicator", help='"" if the file has one indicator')
    ap.add_argument("--unit-col", default="unit")
    ap.add_argument("--source-col", default="source_id")
    ap.add_argument("--from", dest="y0", type=int)
    ap.add_argument("--to", dest="y1", type=int)
    ap.add_argument("--chart", help="save a line chart (PNG/SVG)")
    ap.add_argument("--title", default="")
    ap.add_argument("--out", help="also write the Markdown summary here")
    a = ap.parse_args()

    rows = read_rows(a.csv)
    if not rows:
        raise SystemExit("Empty CSV")
    cols = rows[0].keys()
    for need in (a.entity_col, a.year_col, a.value_col):
        if need not in cols:
            raise SystemExit("Column '%s' not found. Columns: %s" % (need, ", ".join(cols)))

    series = defaultdict(dict)       # (indicator, entity) -> {year: value}
    units, sources = {}, defaultdict(set)
    skipped = 0
    for r in rows:
        y, v = year_of(r[a.year_col]), parse_number(r[a.value_col])
        if y is None or v is None or (a.y0 and y < a.y0) or (a.y1 and y > a.y1):
            skipped += 1
            continue
        ind = r.get(a.indicator_col, "") if a.indicator_col else ""
        key = (ind, r[a.entity_col].strip())
        series[key][y] = v
        if r.get(a.unit_col):
            units[ind] = r[a.unit_col]
        if r.get(a.source_col):
            sources[key].add(r[a.source_col])

    lines = []
    out = lines.append
    out("## Summary of %s" % Path(a.csv).name)
    if skipped:
        out("_%d rows skipped (blank, non-numeric, or outside the year range)._" % skipped)
    by_ind = defaultdict(list)
    for (ind, ent) in series:
        by_ind[ind].append(ent)

    for ind, ents in by_ind.items():
        unit = units.get(ind, "")
        show_unit = unit and ("(%s)" % unit) not in (ind or "")
        out("\n### %s%s" % (ind or "Indicator", (" (%s)" % unit) if show_unit else ""))
        out("| Entity | First | Last | Change | % change | CAGR | Latest YoY | Min (year) | Max (year) | Source |")
        out("|---|---|---|---|---|---|---|---|---|---|")
        latest_common = None
        for ent in sorted(ents):
            s = series[(ind, ent)]
            ys = sorted(s)
            y0, y1 = ys[0], ys[-1]
            v0, v1 = s[y0], s[y1]
            ch = v1 - v0
            pct = (ch / v0 * 100) if v0 else None
            cagr = ((v1 / v0) ** (1.0 / (y1 - y0)) - 1) * 100 if v0 > 0 and v1 > 0 and y1 > y0 else None
            yoy = None
            if len(ys) >= 2 and ys[-2] == y1 - 1 and s[ys[-2]]:
                yoy = (v1 - s[ys[-2]]) / s[ys[-2]] * 100
            ymin = min(ys, key=lambda y: s[y])
            ymax = max(ys, key=lambda y: s[y])
            gaps = [y for y in range(y0, y1 + 1) if y not in s]
            out("| %s | %s (%d) | %s (%d) | %s | %s | %s | %s | %s (%d) | %s (%d) | %s |" % (
                ent, fmt(v0), y0, fmt(v1), y1, fmt(ch), fmt(pct, 1) + ("%" if pct is not None else ""),
                fmt(cagr, 2) + ("%" if cagr is not None else ""),
                fmt(yoy, 1) + ("%" if yoy is not None else ""),
                fmt(s[ymin]), ymin, fmt(s[ymax]), ymax, ", ".join(sorted(sources[(ind, ent)])) or "–"))
            if gaps:
                out("|  ↳ missing years: %s |||||||||" % ", ".join(map(str, gaps[:15])))
            latest_common = y1 if latest_common is None else min(latest_common, y1)
        if len(ents) > 1 and latest_common:
            ranked = sorted(((series[(ind, e)].get(latest_common), e) for e in ents
                             if series[(ind, e)].get(latest_common) is not None), reverse=True)
            if ranked:
                out("\n**Ranking in %d** (latest year all entities share): %s" % (
                    latest_common, "; ".join("%d. %s %s" % (i, e, fmt(v)) for i, (v, e) in enumerate(ranked, 1))))
                if ranked[-1][0] and ranked[-1][0] > 0:
                    out("Spread: highest is %.2f× the lowest." % (ranked[0][0] / ranked[-1][0]))
    out("\n_CAGR = (last/first)^(1/years) − 1. Check that definitions (口径) are constant across the period._")

    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")

    if a.chart:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            from matplotlib import font_manager
        except ImportError:
            print("\n(chart skipped: install matplotlib with `python -m pip install matplotlib`)")
            return
        have = {f.name for f in font_manager.fontManager.ttflist}
        fonts = [f for f in CJK_FONTS if f in have]
        if fonts:
            plt.rcParams["font.sans-serif"] = fonts + plt.rcParams["font.sans-serif"]
        else:
            print("(no Chinese font found; Chinese labels may show as boxes)")
        plt.rcParams["axes.unicode_minus"] = False
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
        for (ind, ent), s in sorted(series.items()):
            ys = sorted(s)
            label = ent if len(by_ind) == 1 else "%s – %s" % (ent, ind)
            ax.plot(ys, [s[y] for y in ys], marker="o", linewidth=1.8, markersize=3, label=label)
        ax.set_title(a.title or (list(by_ind)[0] if len(by_ind) == 1 else ""))
        unit = units.get(list(by_ind)[0], "") if len(by_ind) == 1 else ""
        if unit:
            ax.set_ylabel(unit)
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
        if len(series) > 1:
            ax.legend(frameon=False, fontsize=8)
        srcs = sorted(set().union(*sources.values())) if sources else []
        if srcs:
            fig.text(0.01, 0.01, "Source: " + ", ".join(srcs), fontsize=7, color="#555555")
        fig.tight_layout()
        fig.savefig(a.chart)
        print("\nChart saved: %s" % a.chart)


if __name__ == "__main__":
    main()
