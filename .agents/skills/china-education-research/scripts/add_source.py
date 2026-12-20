"""Log a source read in the browser or by other means, or list the source log.

    python scripts/add_source.py --run <run> --url <url> --title "2024年全国教育事业发展统计公报" \
        --publisher "教育部" --published 2025-06-11 --tier 1 --note "read in browser"
    python scripts/add_source.py --run <run> --url <url> --category "教师 Teachers" \
        --subcategory "生师比 Student-teacher ratio" --geo "national; 31 provinces" --years 2015-2024 \
        --format "HTML table" --access open --indicators "生师比; 专任教师数"
    python scripts/add_source.py --run <run> --list
    python scripts/add_source.py --run <run> --list --markdown      (sources section for the report)

Tiers: 1 official statistics, 2 official policy/press, 3 international official,
4 peer-reviewed research or survey publications, 5 secondary (news, industry, aggregators).
"""
import argparse

from common import add_source, load_sources, md_link, run_dir, utf8_console

TIER = {1: "official statistics", 2: "official policy/press", 3: "international official",
        4: "research", 5: "secondary"}


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--url")
    ap.add_argument("--title", default="")
    ap.add_argument("--publisher", default="")
    ap.add_argument("--published", default="", help="YYYY-MM-DD or YYYY")
    ap.add_argument("--type", default="", help="e.g. bulletin, yearbook table, policy, paper, news")
    ap.add_argument("--tier", type=int, choices=[1, 2, 3, 4, 5])
    ap.add_argument("--note", default="", help="e.g. 'read in browser', 'transcribed from image', 'abstract only'")
    ap.add_argument("--file", action="append", default=[], help="local file saved for this source")
    ap.add_argument("--category", default="", help="top-level category for the data map (see references/categories-and-coverage.md)")
    ap.add_argument("--subcategory", default="")
    ap.add_argument("--geo", default="", help="geographic coverage and granularity, e.g. 'national; by province'")
    ap.add_argument("--years", default="", help="years covered, e.g. 1995-2024")
    ap.add_argument("--format", default="", help="HTML table / Excel / PDF / image / API / text")
    ap.add_argument("--access", default="", help="open / browser only / login / blocked / paywall")
    ap.add_argument("--indicators", default="", help="key measures, separated by ';'")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args()
    run = run_dir(a.run)

    if a.list:
        for s in load_sources(run):
            if a.markdown:
                # the source ID and the title are embedded links; no bare URL
                line = "%s %s" % (md_link(s["id"], s["url"]), "%s. " % s["publisher"] if s.get("publisher") else "")
                line += "%s." % md_link(s.get("title") or s["url"], s["url"])
                if s.get("published"):
                    line += " Published %s." % s["published"]
                line += " Retrieved %s." % s.get("retrieved", "")
                if s.get("note"):
                    line += " (%s)" % s["note"]
                print(line + "\n")
            else:
                print("%-4s tier %s  %s | %s | %s" % (s["id"], s.get("tier", "?"), s.get("title", "")[:60],
                                                      s.get("publisher", "")[:30], s["url"]))
        return

    if not a.url:
        raise SystemExit("--url is required (or use --list)")
    sid = add_source(run, a.url, title=a.title, publisher=a.publisher, published=a.published,
                     stype=a.type, tier=a.tier, files=a.file, note=a.note, overwrite=True,
                     category=a.category, subcategory=a.subcategory, geo=a.geo, years=a.years,
                     format=a.format, access=a.access, indicators=a.indicators)
    print("Logged as [%s]" % sid)


if __name__ == "__main__":
    main()
