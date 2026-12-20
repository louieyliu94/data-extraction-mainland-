"""Build the data map: every logged source organised by category, as Markdown and CSV.

    python scripts/catalog.py --run <run>
    python scripts/catalog.py --run <run> --title "广东 学前教育 数据地图"

Reads sources.jsonl and writes <run>/data-map.md and <run>/data-map.csv (UTF-8 with
BOM, opens in Excel). Sources are grouped by `category` then `subcategory` (set them
with add_source.py). It also prints coverage warnings: categories with no official
(tier 1-3) source, sources with no category, and sources that are blocked or need a login.
"""
import argparse
import csv
from collections import OrderedDict, defaultdict

from common import load_sources, md_link, run_dir, today, utf8_console

TIER = {1: "官方统计 Official statistics", 2: "官方政策/发布 Official policy/release",
        3: "国际机构 International official", 4: "研究/调查 Research/survey",
        5: "二手来源 Secondary"}
COLS = ["id", "category", "subcategory", "title", "publisher", "tier", "geo", "years",
        "format", "access", "indicators", "published", "url", "retrieved", "note"]


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    run = run_dir(a.run)
    sources = load_sources(run)
    if not sources:
        raise SystemExit("No sources logged yet.")

    groups = OrderedDict()
    for s in sorted(sources, key=lambda x: (0 if x.get("category") else 1, x.get("category") or "",
                                            x.get("subcategory") or "", x.get("tier") or 9)):
        cat = s.get("category") or "未分类 Uncategorised"
        groups.setdefault(cat, OrderedDict()).setdefault(s.get("subcategory") or "", []).append(s)

    out = []
    w = out.append
    w("# %s" % (a.title or "数据地图 Data map"))
    w("")
    w("_Built %s from %d logged sources. Tier: 1 official statistics, 2 official policy/release, "
      "3 international official, 4 research/survey, 5 secondary._" % (today(), len(sources)))
    w("")
    w("## 概览 Overview")
    w("")
    w("| 类别 Category | 来源数 Sources | 官方 Official (tier 1-3) | 地理 Geography | 年份 Years |")
    w("|---|---|---|---|---|")
    warnings = []
    for cat, subs in groups.items():
        items = [s for lst in subs.values() for s in lst]
        official = sum(1 for s in items if (s.get("tier") or 9) <= 3)
        geos = sorted({s.get("geo") for s in items if s.get("geo")})
        years = sorted({s.get("years") for s in items if s.get("years")})
        w("| %s | %d | %d | %s | %s |" % (cat, len(items), official, "; ".join(geos)[:80] or "–",
                                          "; ".join(years)[:60] or "–"))
        if official == 0 and not cat.startswith("未分类"):
            warnings.append("No official (tier 1-3) source yet in: %s" % cat)
    w("")

    for cat, subs in groups.items():
        w("## %s" % cat)
        w("")
        for sub, items in subs.items():
            if sub:
                w("### %s" % sub)
                w("")
            w("| ID | 来源 Source | 发布方 Publisher | 层级 Tier | 地理 Geography | 年份 Years | 格式 Format | 获取 Access | 指标 Indicators |")
            w("|---|---|---|---|---|---|---|---|---|")
            for s in items:
                title = (s.get("title") or s["url"])[:70]
                w("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    md_link(s["id"], s["url"]), md_link(title, s["url"]),
                    (s.get("publisher") or "").replace("|", "/")[:40],
                    s.get("tier", ""), s.get("geo", "") or "–", s.get("years", "") or "–",
                    s.get("format", "") or "–", s.get("access", "") or "–",
                    (s.get("indicators", "") or "–").replace("|", "/")[:90]))
            w("")

    blocked = [s for s in sources if (s.get("access") or "").lower() in ("blocked", "login", "paywall", "browser only")]
    if blocked:
        w("## 受限来源 Restricted sources")
        w("")
        for s in blocked:
            w("- %s %s: %s" % (md_link(s["id"], s["url"]), md_link(s.get("title") or s["url"], s["url"]),
                                s.get("access")))
        w("")
    uncategorised = [s["id"] for s in sources if not s.get("category")]
    if uncategorised:
        warnings.append("Sources with no category: %s (set with add_source.py --url <url> --category ...)"
                        % ", ".join(uncategorised))
    missing_meta = [s["id"] for s in sources if s.get("category") and not (s.get("geo") and s.get("years"))]
    if missing_meta:
        warnings.append("Categorised sources missing geography or years: %s" % ", ".join(missing_meta))

    md = run / "data-map.md"
    md.write_text("\n".join(out) + "\n", encoding="utf-8")
    with open(run / "data-map.csv", "w", newline="", encoding="utf-8-sig") as f:
        cw = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        cw.writeheader()
        for s in sources:
            cw.writerow({k: s.get(k, "") for k in COLS})

    counts = defaultdict(int)
    for s in sources:
        counts[s.get("tier")] += 1
    print("Data map: %s" % md)
    print("CSV:      %s" % (run / "data-map.csv"))
    print("%d categories, %d sources (%s)" % (len(groups), len(sources),
          ", ".join("tier %s: %d" % (t, n) for t, n in sorted(counts.items(), key=lambda x: (x[0] or 9)))))
    for msg in warnings:
        print("WARNING " + msg)


if __name__ == "__main__":
    main()
