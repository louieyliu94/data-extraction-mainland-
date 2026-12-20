"""Shared helpers: HTTP with retries, Chinese encoding detection, run folders and the source log.

Standard library only. Works on Windows, macOS and Linux with Python 3.8+.
"""
import datetime as _dt
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (compatible; china-education-research/1.0)"


def utf8_console():
    """Make print() safe for Chinese text on Windows consoles."""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, io.UnsupportedOperation):
            pass


def today():
    return _dt.date.today().isoformat()


class FetchError(Exception):
    def __init__(self, message, status=None, blocked=False):
        Exception.__init__(self, message)
        self.status = status
        self.blocked = blocked


def http_get(url, timeout=60, retries=2, accept=None):
    """GET a URL. Returns (body_bytes, headers_dict, final_url, status).

    Retries timeouts and 5xx errors with backoff. A 401/403/429 is reported as
    blocked and is never retried with changed identity.
    """
    headers = {"User-Agent": USER_AGENT, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}
    if accept:
        headers["Accept"] = accept
    last = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read()
                hdrs = {k.lower(): v for k, v in resp.headers.items()}
                return body, hdrs, resp.geturl(), resp.status
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429):
                raise FetchError(
                    "HTTP %s: the site refuses automated access. Do not try to get around it; "
                    "open it in the browser as a visitor or use another source." % e.code,
                    status=e.code, blocked=True)
            if e.code == 404:
                raise FetchError("HTTP 404: page not found. Search the site for the title instead.", status=404)
            last = FetchError("HTTP %s" % e.code, status=e.code)
            if e.code < 500:
                raise last
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            reason = getattr(e, "reason", e)
            last = FetchError("Network error: %s" % reason)
        if attempt < retries:
            time.sleep(3 * (attempt + 1))
    raise last


_CHARSET_RE = re.compile(rb"""charset\s*=\s*["']?\s*([A-Za-z0-9_\-]+)""", re.I)
_GB_ALIASES = {"gb2312", "gbk", "gb_2312-80", "x-gbk", "cp936", "gb18030"}


def detect_encoding(body, headers=None):
    """Pick an encoding: HTTP header, then <meta>, then strict UTF-8, then GB18030."""
    candidates = []
    ctype = (headers or {}).get("content-type", "")
    m = _CHARSET_RE.search(ctype.encode("latin-1", "ignore"))
    if m:
        candidates.append(m.group(1).decode("ascii", "ignore"))
    m = _CHARSET_RE.search(body[:4096])
    if m:
        candidates.append(m.group(1).decode("ascii", "ignore"))
    for enc in candidates:
        enc = enc.lower()
        if enc in _GB_ALIASES:
            return "gb18030"  # superset of GB2312/GBK; avoids errors on rare characters
        try:
            body.decode(enc)
            return enc
        except (LookupError, UnicodeDecodeError):
            continue
    try:
        body.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "gb18030"


def decode(body, headers=None):
    enc = detect_encoding(body, headers)
    return body.decode(enc, errors="replace"), enc


def safe_name(text, limit=80):
    """A filename that is valid on Windows and macOS."""
    text = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", text).strip(" ._")
    text = re.sub(r"\s+", " ", text)
    return (text[:limit] or "file").rstrip(" ._")


def slugify(text, limit=50):
    text = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.strip().lower()).strip("-")
    return text[:limit] or "research"


# ----- run folder and source log -------------------------------------------------

def run_dir(path):
    p = Path(path).expanduser().resolve()
    if not p.exists():
        raise SystemExit("Run folder not found: %s (create it with scripts/new_run.py)" % p)
    for sub in ("raw", "tables", "data"):
        (p / sub).mkdir(exist_ok=True)
    return p


def _sources_path(run):
    return Path(run) / "sources.jsonl"


def load_sources(run):
    path = _sources_path(run)
    out = []
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
    return out


PUBLISHERS = {
    "moe.gov.cn": "中华人民共和国教育部 (Ministry of Education)",
    "stats.gov.cn": "国家统计局 (National Bureau of Statistics)",
    "www.gov.cn": "中国政府网 (Central People's Government)",
    "mof.gov.cn": "财政部 (Ministry of Finance)",
    "uis.unesco.org": "UNESCO Institute for Statistics",
    "worldbank.org": "World Bank",
    "openalex.org": "OpenAlex",
    "cnki.net": "中国知网 CNKI",
    "ncpssd.cn": "国家哲学社会科学文献中心 NCPSSD",
    "eol.cn": "中国教育在线 (EOL, secondary source)",
    "jyb.cn": "中国教育报 (China Education Daily)",
    "unicef.cn": "UNICEF China",
}


def guess_publisher(url):
    """Known publisher for the host, else the host itself (local .gov.cn sites are
    many different bodies, so pass --publisher for them)."""
    host = urllib.parse.urlparse(url).netloc.lower().split(":")[0]
    if host == "gov.cn":
        host = "www.gov.cn"
    best = ""
    for dom, name in PUBLISHERS.items():
        if (host == dom or host.endswith("." + dom)) and len(dom) > len(best):
            best = dom
    return PUBLISHERS.get(best, host)


def guess_tier(url):
    host = urllib.parse.urlparse(url).netloc.lower()
    if host.endswith("moe.gov.cn") or host.endswith("stats.gov.cn"):
        return 1
    if host.endswith(".gov.cn") or host == "gov.cn":
        return 2
    if "unesco.org" in host or "worldbank.org" in host or "oecd.org" in host or "unicef" in host:
        return 3
    if any(d in host for d in ("openalex.org", "doi.org", "cnki.net", "wanfangdata", "ncpssd", "edu.cn")):
        return 4
    return 5


CATALOG_FIELDS = ("category", "subcategory", "geo", "years", "format", "access", "indicators")


def add_source(run, url, title="", publisher="", published="", stype="", tier=None,
               files=None, note="", retrieved=None, overwrite=False, **catalog):
    """Log a source, or update it if the URL is already logged. Returns its ID (e.g. 'S3').

    Catalogue fields (all optional strings): category, subcategory, geo, years,
    format, access, indicators. Empty values never overwrite existing ones.
    """
    catalog = {k: v for k, v in catalog.items() if k in CATALOG_FIELDS and v}
    sources = load_sources(run)
    for s in sources:
        if s.get("url") == url:
            changed = False
            for f in files or []:
                if f not in s.setdefault("files", []):
                    s["files"].append(f)
                    changed = True
            updates = dict(catalog)
            # automatic re-fetches only fill gaps; manual edits (overwrite=True) replace
            for key, val in (("title", title), ("publisher", publisher), ("published", published),
                             ("type", stype), ("note", note)):
                if val and (overwrite or not s.get(key)):
                    updates[key] = val
            if tier is not None and (overwrite or s.get("tier") is None):
                updates["tier"] = tier
            for k, v in updates.items():
                if s.get(k) != v:
                    s[k] = v
                    changed = True
            if changed:
                _write_sources(run, sources)
            return s["id"]
    sid = "S%d" % (len(sources) + 1)
    rec = {
        "id": sid,
        "url": url,
        "title": title,
        "publisher": publisher or guess_publisher(url),
        "published": published,
        "type": stype,
        "tier": tier if tier is not None else guess_tier(url),
        "retrieved": retrieved or today(),
        "files": list(files or []),
        "note": note,
    }
    rec.update(catalog)
    with open(_sources_path(run), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return sid


def _write_sources(run, sources):
    tmp = _sources_path(run).with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for s in sources:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    os.replace(tmp, _sources_path(run))


def rel(run, path):
    try:
        return str(Path(path).resolve().relative_to(Path(run).resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def parse_number(text):
    """'1,234.5' -> 1234.5; '12.3%' -> 12.3; '—', '-', '' -> None."""
    if text is None:
        return None
    t = str(text).strip().replace(",", "").replace("，", "").replace(" ", "").replace("\u3000", "")
    t = t.rstrip("%％")
    if t in ("", "-", "—", "–", "…", "...", "..", "x", "X", "NA", "N/A", "nan"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def md_url(url):
    """A URL that is safe inside Markdown link parentheses."""
    return (url or "").strip().replace(" ", "%20").replace("(", "%28").replace(")", "%29")


def md_link(text, url):
    """[text](url): every resource in a run's outputs is an embedded link, never a bare URL."""
    text = (text or url or "").replace("[", "［").replace("]", "］").replace("|", "/")
    if not (url or "").startswith(("http://", "https://")):
        return text
    return "[%s](%s)" % (text, md_url(url))
