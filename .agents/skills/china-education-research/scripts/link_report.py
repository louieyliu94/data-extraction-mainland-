"""Embed links in a report: every source becomes a clickable link, never a bare URL.

    python scripts/link_report.py --run <run> <report.md>            (rewrites the file in place)
    python scripts/link_report.py --run <run> <report.md> --dry-run  (show what would change)

- [S5] becomes [S5](url of S5); [S4, S5] becomes [S4](url)、[S5](url) style groups
  ([S4](u4), [S5](u5)), using the URLs in sources.jsonl.
- A bare URL becomes [publisher or host](url).
- The Sources / 来源 section is rebuilt from sources.jsonl (all logged sources) with linked IDs and titles.
Running it twice changes nothing. Then run check_report.py.
"""
import argparse
import re
from pathlib import Path
from urllib.parse import urlparse

from common import guess_publisher, load_sources, md_link, run_dir, utf8_console

GROUP = re.compile(r"\[(S\d+(?:\s*[,，;；、]\s*S\d+)*)\](?!\()")
BARE = re.compile(r"(?<![(<\[\"'=])\bhttps?://[^\s<>)\]）。，、；]+")
SOURCES_HEAD = re.compile(r"^(#{1,3})\s*(?:Sources|References|来源|参考(?:文献|资料)?|资料来源)[^\n]*$", re.M)


def protect(text):
    """Hide existing Markdown links and code spans so they are not rewritten."""
    keep = []

    def stash(m):
        keep.append(m.group(0))
        return "\x00%d\x00" % (len(keep) - 1)
    text = re.sub(r"`[^`\n]*`|!?\[[^\]\n]*\]\([^)\n]*\)|<https?://[^>]+>", stash, text)
    return text, keep


def restore(text, keep):
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def link_body(text, sources, missing):
    text, keep = protect(text)

    def cite(m):
        ids = re.split(r"\s*[,，;；、]\s*", m.group(1))
        parts = []
        for sid in ids:
            s = sources.get(sid)
            if s and s.get("url", "").startswith("http"):
                parts.append(md_link(sid, s["url"]))
            else:
                missing.add(sid)
                parts.append("[%s]" % sid)
        return "[" + ", ".join(parts) + "]" if len(parts) > 1 else parts[0]
    text = GROUP.sub(cite, text)

    def bare(m):
        url = m.group(0).rstrip(".,;:")
        tail = m.group(0)[len(url):]
        label = guess_publisher(url) or urlparse(url).netloc
        return md_link(label, url) + tail
    text = BARE.sub(bare, text)
    return restore(text, keep)


def sources_section(sources_list):
    lines = []
    for s in sources_list:
        line = "%s %s" % (md_link(s["id"], s["url"]), "%s. " % s["publisher"] if s.get("publisher") else "")
        line += "%s." % md_link(s.get("title") or s["url"], s["url"])
        if s.get("published"):
            line += " Published %s." % s["published"]
        if s.get("retrieved"):
            line += " Retrieved %s." % s["retrieved"]
        if s.get("note"):
            line += " (%s)" % s["note"]
        lines.append("- " + line)
    return "\n".join(lines)


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report")
    ap.add_argument("--run", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run = run_dir(a.run)
    path = Path(a.report)
    text = path.read_text(encoding="utf-8")
    slist = load_sources(run)
    sources = {s["id"]: s for s in slist}
    missing = set()

    m = SOURCES_HEAD.search(text)
    if m:
        body, head = text[:m.start()], m.group(0)
        rest = text[m.end():]
        nxt = re.search(r"^#{1,%d}\s" % len(m.group(1)), rest, re.M)   # a later section at the same level
        after = rest[nxt.start():] if nxt else ""
        new = link_body(body, sources, missing) + head + "\n\n" + sources_section(slist) + "\n" + \
            ("\n" + link_body(after, sources, missing) if after else "")
    else:
        new = link_body(text, sources, missing)

    if missing:
        print("WARNING no URL in sources.jsonl for: %s (left unlinked)" % ", ".join(sorted(missing)))
    if new == text:
        print("No change: links already embedded.")
        return
    if a.dry_run:
        import difflib
        for l in difflib.unified_diff(text.splitlines(), new.splitlines(), lineterm="", n=0):
            print(l)
        return
    path.write_text(new, encoding="utf-8")
    print("Embedded links in %s" % path)


if __name__ == "__main__":
    main()
