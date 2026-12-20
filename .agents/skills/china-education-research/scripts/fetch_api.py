"""Fetch data from public APIs (no key needed) into tidy CSV files, and log the sources.

    python scripts/fetch_api.py --run <run> uis-search tertiary enrolment
    python scripts/fetch_api.py --run <run> uis --indicator GER.5T8 CR.3 --geo CHN IND --start 2010 --end 2025
    python scripts/fetch_api.py --run <run> wb-search pupil teacher
    python scripts/fetch_api.py --run <run> worldbank --indicator SE.XPD.TOTL.GD.ZS --country CHN USA --date 2010:2024
    python scripts/fetch_api.py --run <run> openalex --query "double reduction policy tutoring" --from 2021 --n 15
    python scripts/fetch_api.py --run <run> openalex --query 双减 --lang zh

Tidy CSV columns: source_id, entity, entity_code, indicator_code, indicator, year, value, unit, note.
OpenAlex works without a key on a small shared daily allowance; set the environment variable
OPENALEX_API_KEY to a free personal key (https://openalex.org/settings/api) for more.
"""
import argparse
import csv
import json
import os
import urllib.parse
from pathlib import Path

from common import FetchError, add_source, http_get, run_dir, safe_name, today, utf8_console

TIDY = ["source_id", "entity", "entity_code", "indicator_code", "indicator", "year", "value", "unit", "note"]
UIS = "https://api.uis.unesco.org/api/public"
WB = "https://api.worldbank.org/v2"


def get_json(url, timeout):
    body, _h, _f, _s = http_get(url, timeout=timeout, accept="application/json")
    return json.loads(body.decode("utf-8"))


def write_tidy(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=TIDY)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in TIDY})


def cached(run, name, url, timeout):
    path = Path(run) / "data" / name
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    data = get_json(url, timeout)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def search(items, words, key):
    words = [w.lower() for w in words]
    return [x for x in items if all(w in key(x).lower() for w in words)]


# ----- UNESCO UIS -------------------------------------------------------------

def uis_defs(run, timeout):
    return cached(run, "uis_indicators.json", UIS + "/definitions/indicators", timeout)


def cmd_uis_search(a, run):
    defs = uis_defs(run, a.timeout)
    hits = search(defs, a.words, lambda x: x["indicatorCode"] + " " + x["name"])
    for x in hits[:a.max]:
        tl = (x.get("dataAvailability") or {}).get("timeLine") or {}
        print("%-22s %s  [%s-%s]" % (x["indicatorCode"], x["name"], tl.get("min", "?"), tl.get("max", "?")))
    print("%d match(es)%s" % (len(hits), " (showing %d)" % a.max if len(hits) > a.max else ""))


def cmd_uis(a, run):
    params = [("indicator", i) for i in a.indicator] + [("geoUnit", g) for g in a.geo]
    if a.start:
        params.append(("start", str(a.start)))
    if a.end:
        params.append(("end", str(a.end)))
    url = UIS + "/data/indicators?" + urllib.parse.urlencode(params)
    data = get_json(url, a.timeout)
    for h in data.get("hints", []):
        print("UIS note: %s" % h.get("message"))
    names = {}
    try:
        names = {x["indicatorCode"]: x["name"] for x in uis_defs(run, a.timeout)}
    except FetchError:
        pass
    sid = add_source(run, url, title="UNESCO UIS data: %s for %s" % (", ".join(a.indicator), ", ".join(a.geo)),
                     publisher="UNESCO Institute for Statistics", stype="dataset", tier=3)
    rows = []
    for r in data.get("records", []):
        name = names.get(r["indicatorId"], "")
        unit = "%" if "(%)" in name else ("number" if "(number)" in name else "")
        note = ";".join(x for x in (r.get("qualifier"), r.get("magnitude")) if x)
        rows.append({"source_id": sid, "entity": r["geoUnit"], "entity_code": r["geoUnit"],
                     "indicator_code": r["indicatorId"], "indicator": name, "year": r["year"],
                     "value": r["value"], "unit": unit, "note": note})
    if not rows:
        print("No data. Check codes with uis-search and the geo code (ISO3, e.g. CHN).")
        return
    out = Path(run) / "data" / (safe_name("uis_%s_%s" % ("-".join(a.indicator), "-".join(a.geo)), 90) + ".csv")
    write_tidy(out, rows)
    print("[%s] %d rows -> %s" % (sid, len(rows), out))


# ----- World Bank -------------------------------------------------------------

def cmd_wb_search(a, run):
    data = cached(run, "wb_wdi_indicators.json", WB + "/sources/2/indicators?format=json&per_page=20000", a.timeout)
    items = data[1] if isinstance(data, list) and len(data) > 1 else []
    hits = search(items, a.words, lambda x: x["id"] + " " + x["name"])
    for x in hits[:a.max]:
        print("%-24s %s" % (x["id"], x["name"]))
    print("%d match(es)" % len(hits))


def cmd_worldbank(a, run):
    rows = []
    for ind in a.indicator:
        for c in a.country:
            url = "%s/country/%s/indicator/%s?format=json&per_page=1000%s" % (
                WB, c, ind, ("&date=" + a.date) if a.date else "")
            try:
                data = get_json(url, a.timeout)
            except FetchError as e:
                print("FAILED %s %s: %s. The World Bank API is often slow or down from mainland networks; "
                      "retry later, or use the uis command (WDI education series come from UIS)." % (c, ind, e))
                continue
            if not isinstance(data, list) or len(data) < 2 or not data[1]:
                msg = data[0].get("message") if isinstance(data, list) and data and isinstance(data[0], dict) else ""
                print("No data for %s %s %s" % (c, ind, msg or ""))
                continue
            meta = data[0]
            first = data[1][0]
            sid = add_source(run, url, title="World Bank WDI: %s (%s), %s" % (first["indicator"]["value"], ind, c),
                             publisher="World Bank", stype="dataset", tier=3,
                             note="lastupdated %s" % meta.get("lastupdated", ""))
            for r in data[1]:
                if r.get("value") is None:
                    continue
                rows.append({"source_id": sid, "entity": r["country"]["value"],
                             "entity_code": r.get("countryiso3code") or c,
                             "indicator_code": ind, "indicator": r["indicator"]["value"], "year": r["date"],
                             "value": r["value"], "unit": r.get("unit") or "", "note": r.get("obs_status") or ""})
            print("[%s] %s %s: %d values" % (sid, c, ind, len([x for x in data[1] if x.get("value") is not None])))
    if not rows:
        print("No rows saved.")
        return
    out = Path(run) / "data" / (safe_name("worldbank_%s_%s" % ("-".join(a.indicator), "-".join(a.country)), 90) + ".csv")
    write_tidy(out, rows)
    print("%d rows -> %s" % (len(rows), out))


# ----- OpenAlex ---------------------------------------------------------------

def cmd_openalex(a, run):
    filters = []
    if a.from_year:
        filters.append("from_publication_date:%d-01-01" % a.from_year)
    if a.lang:
        filters.append("language:%s" % a.lang)
    params = {"search": a.query, "per_page": str(a.n),
              "select": "id,display_name,publication_year,doi,cited_by_count,primary_location,authorships,language,type"}
    if filters:
        params["filter"] = ",".join(filters)
    if a.sort == "cited":
        params["sort"] = "cited_by_count:desc"
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        params["api_key"] = key
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = get_json(url, a.timeout)
    works = data.get("results", [])
    out = Path(run) / "data" / (safe_name("openalex_%s_%s" % (a.query, today()), 80) + ".json")
    out.write_text(json.dumps(works, ensure_ascii=False, indent=1), encoding="utf-8")
    print("%s results in total; showing %d. Saved -> %s\n" % (data.get("meta", {}).get("count", "?"), len(works), out))
    for w in works:
        loc = w.get("primary_location") or {}
        venue = ((loc.get("source") or {}).get("display_name")) or ""
        authors = ", ".join((x.get("author") or {}).get("display_name", "") for x in (w.get("authorships") or [])[:3])
        link = w.get("doi") or loc.get("landing_page_url") or w.get("id")
        print("- %s (%s). %s. %s. cited %s. %s" % (w.get("display_name"), w.get("publication_year"),
                                                   authors or "?", venue or "?", w.get("cited_by_count"), link))
    print("\nOpen the ones you use, then log each with scripts/add_source.py (tier 4 if peer-reviewed).")


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--timeout", type=int, default=90)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("uis-search")
    s.add_argument("words", nargs="+")
    s.add_argument("--max", type=int, default=40)
    s = sub.add_parser("uis")
    s.add_argument("--indicator", nargs="+", required=True)
    s.add_argument("--geo", nargs="+", default=["CHN"])
    s.add_argument("--start", type=int)
    s.add_argument("--end", type=int)
    s = sub.add_parser("wb-search")
    s.add_argument("words", nargs="+")
    s.add_argument("--max", type=int, default=40)
    s = sub.add_parser("worldbank")
    s.add_argument("--indicator", nargs="+", required=True)
    s.add_argument("--country", nargs="+", default=["CHN"])
    s.add_argument("--date", default="", help="e.g. 2010:2024")
    s = sub.add_parser("openalex")
    s.add_argument("--query", required=True)
    s.add_argument("--from", dest="from_year", type=int)
    s.add_argument("--lang", help="e.g. zh or en")
    s.add_argument("--n", type=int, default=10)
    s.add_argument("--sort", choices=["relevance", "cited"], default="relevance")

    a = ap.parse_args()
    run = run_dir(a.run)
    try:
        {"uis-search": cmd_uis_search, "uis": cmd_uis, "wb-search": cmd_wb_search,
         "worldbank": cmd_worldbank, "openalex": cmd_openalex}[a.cmd](a, run)
    except FetchError as e:
        raise SystemExit("FAILED: %s" % e)


if __name__ == "__main__":
    main()
