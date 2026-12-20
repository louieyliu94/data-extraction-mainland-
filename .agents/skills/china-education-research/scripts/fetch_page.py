"""Download a web page or file, save it in the run folder, log it as a source, and list its links.

    python scripts/fetch_page.py --run <run> <url>
    python scripts/fetch_page.py --run <run> <url> --links 2024 统计公报
    python scripts/fetch_page.py --run <run> <url> --no-log      (look only, don't log)

Handles UTF-8, GB2312/GBK/GB18030 pages, simple JavaScript or meta-refresh redirects
(common on moe.gov.cn) and framed pages (stats.gov.cn yearbooks). Saves the raw file
and, for HTML, a readable .txt copy with tables as tab-separated rows.
"""
import argparse
import re
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

from common import (FetchError, add_source, decode, http_get, rel, run_dir, safe_name,
                    utf8_console)

FILE_EXT = {
    "application/pdf": ".pdf",
    "application/vnd.ms-excel": ".xls",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/csv": ".csv",
    "application/json": ".json",
    "application/zip": ".zip",
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
}
ATTACH_RE = re.compile(r"\.(xlsx?|pdf|docx?|csv|zip|rar|et|wps)(\?|$)", re.I)
BLOCK_TAGS = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section",
              "article", "table", "ul", "ol", "header", "footer", "title"}


class PageParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.links = []
        self._a = None
        self.frames = []
        self.title = ""
        self._in_title = False
        self.h1 = ""
        self._in_h1 = False
        self.meta = {}
        self.tables = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        elif tag == "a" and d.get("href"):
            self._a = [d["href"], ""]
        elif tag in ("frame", "iframe") and d.get("src"):
            self.frames.append(d["src"])
        elif tag == "meta":
            key = (d.get("name") or d.get("property") or "").lower()
            if key and d.get("content"):
                self.meta[key] = d["content"]
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_h1 = True
        elif tag == "table":
            self.tables += 1
        if tag in ("td", "th"):
            self.out.append("\t")
        elif tag == "tr" or tag in BLOCK_TAGS:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        elif tag == "a" and self._a:
            self.links.append((self._a[0], re.sub(r"\s+", " ", self._a[1]).strip()))
            self._a = None
        elif tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False
        if tag in BLOCK_TAGS or tag == "tr":
            self.out.append("\n")

    def handle_data(self, data):
        if self.skip:
            return
        if self._a is not None:
            self._a[1] += data
        if self._in_title:
            self.title += data
        if self._in_h1:
            self.h1 += data
        self.out.append(data)

    def text(self):
        t = "".join(self.out)
        t = re.sub(r"[ \u3000\xa0]+", " ", t)
        t = re.sub(r" *\t *", "\t", t)
        t = re.sub(r"\n[ \t]*\n[\s]*", "\n\n", t)
        return t.strip()


JS_REPLACE = re.compile(r"""location\.(?:replace|assign)\(\s*["']([^"']+)["']\s*\)""", re.I)
JS_ASSIGN = re.compile(r"""location(?:\.href)?\s*=\s*["']([^"']+)["']""", re.I)
META_REFRESH = re.compile(r"""<meta[^>]+http-equiv=["']?refresh["']?[^>]+url=([^"'>\s]+)""", re.I)


def find_redirect(html):
    """Only for near-empty stub pages, so normal pages with scripts are not redirected."""
    if len(html) > 3000:
        return None
    for rx in (META_REFRESH, JS_REPLACE, JS_ASSIGN):
        m = rx.search(html)
        if m:
            return m.group(1)
    return None


def published_date(meta, url, text):
    for key in ("pubdate", "publishdate", "firstpublishedtime", "article:published_time", "date", "dc.date"):
        if meta.get(key):
            m = re.search(r"(\d{4})[-/年.](\d{1,2})[-/月.](\d{1,2})", meta[key])
            if m:
                return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.search(r"/t(20\d{2})(\d{2})(\d{2})_", url)
    if m:
        return "%s-%s-%s" % m.groups()
    m = re.search(r"(?:发布(?:时间|日期)|成文日期)[:：]?\s*(\d{4})[-年.](\d{1,2})[-月.](\d{1,2})", text[:3000])
    if m:
        return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3)))
    return ""


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--run", required=True, help="run folder from new_run.py")
    ap.add_argument("--links", nargs="*", default=None,
                    help="list links; with words, only links whose text or URL contains all of them")
    ap.add_argument("--max-links", type=int, default=80)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--title", default="", help="override the detected title")
    ap.add_argument("--no-log", action="store_true", help="do not add to sources.jsonl")
    ap.add_argument("--category", default="", help="data-map category for this source")
    ap.add_argument("--subcategory", default="")
    ap.add_argument("--preview", type=int, default=1500, help="characters of text to print (0 = none)")
    a = ap.parse_args()

    run = run_dir(a.run)
    url = a.url
    try:
        for _hop in range(4):
            body, headers, final, status = http_get(url, timeout=a.timeout)
            ctype = headers.get("content-type", "").split(";")[0].strip().lower()
            is_html = ctype in ("text/html", "application/xhtml+xml") or (
                not ctype and body.lstrip()[:15].lower().startswith((b"<!doctype", b"<html")))
            if not is_html:
                break
            html, enc = decode(body, headers)
            target = find_redirect(html)
            if not target:
                break
            url = urllib.parse.urljoin(final, target)
            print("Following page redirect -> %s" % url)
    except FetchError as e:
        print("FAILED %s\n  %s" % (url, e))
        if e.blocked:
            print("  BLOCKED: record this in the brief's access log and use the browser or a cross-check source.")
        sys.exit(2)

    host = urllib.parse.urlparse(final).netloc.replace(":", "_")
    stem = safe_name(host + "_" + (urllib.parse.urlparse(final).path.strip("/").replace("/", "_") or "index"), 100)
    files = []

    if not is_html:
        ext = FILE_EXT.get(ctype) or (Path(urllib.parse.urlparse(final).path).suffix or ".bin")
        if not stem.lower().endswith(ext.lower()):
            stem = stem + ext
        out = run / "raw" / stem
        out.write_bytes(body)
        files.append(rel(run, out))
        title = a.title or Path(urllib.parse.urlparse(final).path).name
        print("Saved file (%s, %d bytes): %s" % (ctype or "unknown type", len(body), out))
        if ctype.startswith("image/") or ext.lower() in (".jpg", ".jpeg", ".png", ".gif"):
            print("Image: view it, transcribe the table into a tidy CSV in data/, note 'transcribed from image', "
                  "and re-read the image to check every value and the totals.")
        else:
            print("Next: python scripts/extract_tables.py \"%s\" --out \"%s\"" % (out, run / "tables"))
        if not a.no_log:
            sid = add_source(run, final, title=title, files=files, stype="file", category=a.category, subcategory=a.subcategory)
            print("Logged as [%s]" % sid)
        return

    p = PageParser()
    p.feed(html)
    text = p.text()
    title = a.title or re.sub(r"\s+", " ", (p.meta.get("articletitle") or p.h1 or p.title)).strip()
    parts = re.split(r"\s+[-_|–—]\s+|\s*[-_|–—]\s*(?=[^-_|–—]*(?:网站|门户|官网|网)$)", title)
    if len(parts) > 1 and len(parts[0]) >= 4:
        title = parts[0].strip()  # drop the site name suffix
    pub = published_date(p.meta, final, text)

    base = stem[:-5] if stem.lower().endswith((".html", ".shtm")) else stem
    base = re.sub(r"\.s?html?$", "", base, flags=re.I)
    raw_path = run / "raw" / (base + ".html")
    txt_path = run / "raw" / (base + ".txt")
    raw_path.write_bytes(body)
    header = "URL: %s\nTitle: %s\nPublished: %s\nEncoding: %s\n\n" % (final, title, pub or "unknown", enc)
    txt_path.write_text(header + text, encoding="utf-8")
    files += [rel(run, raw_path), rel(run, txt_path)]

    print("OK %s" % final)
    print("Title: %s" % (title or "(none)"))
    print("Published: %s | encoding: %s | tables: %d | text: %d chars" % (pub or "unknown", enc, p.tables, len(text)))
    print("Saved: %s\n       %s" % (raw_path, txt_path))
    if p.tables:
        print("Tables found. Extract: python scripts/extract_tables.py \"%s\" --out \"%s\"" % (raw_path, run / "tables"))
    if p.frames:
        print("This page uses frames; open these instead:")
        for f in p.frames:
            print("  %s" % urllib.parse.urljoin(final, f))
    if len(text) < 200 and not p.frames:
        print("Very little text: the page may need JavaScript. Use the browser if available.")

    if not a.no_log:
        sid = add_source(run, final, title=title, published=pub, files=files, stype="web page", category=a.category, subcategory=a.subcategory)
        print("Logged as [%s]" % sid)

    if a.preview and text:
        start = 0
        for marker in ("当前位置", title[:12] if title else None):
            if marker:
                i = text.find(marker, 50)
                if i > 0:
                    start = i
                    break
        print("\n--- text preview ---\n%s\n---" % text[start:start + a.preview])

    if a.links is not None:
        words = [w.lower() for w in a.links]
        seen = set()
        shown = 0
        print("\n--- links%s ---" % ((" matching " + " ".join(a.links)) if words else ""))
        for href, label in p.links:
            if href.startswith(("javascript:", "mailto:", "#")):
                continue
            absu = urllib.parse.urljoin(final, href)
            if absu in seen:
                continue
            seen.add(absu)
            hay = (label + " " + absu).lower()
            if words and not all(w in hay for w in words):
                continue
            flag = " [FILE]" if ATTACH_RE.search(absu) else ""
            print("%s%s\n    %s" % (label or "(no text)", flag, absu))
            shown += 1
            if shown >= a.max_links:
                print("... more links not shown (raise --max-links or add filter words)")
                break
        if not shown:
            print("(no matching links)")


if __name__ == "__main__":
    main()
