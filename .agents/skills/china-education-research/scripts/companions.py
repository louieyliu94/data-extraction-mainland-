"""Check for, and install, the companion skills this skill works best with.

    python scripts/companions.py check                 (what is installed, what is missing)
    python scripts/companions.py install xlsx docx     (download the named ones from GitHub)
    python scripts/companions.py install all
    python scripts/companions.py install all --dest repo        (into ./.agents/skills, for Codex web)
    python scripts/companions.py install xlsx --zip skills-main.zip   (from a zip downloaded by hand)

This skill does not need them: its own scripts use only the Python standard library.
They make the outputs better (real Excel and Word files, PDF table reading, a real
browser for pages that need JavaScript). Ask the user before installing; never install
silently. Installs go to $CODEX_HOME/skills (default ~/.codex/skills) unless --dest is
given; an existing folder is never overwritten. Each skill keeps its own LICENSE.txt.
Start a new Codex session after installing so the skills are loaded.
"""
import argparse
import io
import os
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from common import utf8_console

# name: (GitHub repo, path in repo, licence, what it is for, which step uses it, notes)
COMPANIONS = {
    "xlsx": ("anthropics/skills", "skills/xlsx", "Apache-2.0",
             "Excel workbooks with formatting, formulas, charts and clickable source links",
             "step 6 when the output is Excel", "Needs Python with openpyxl (pip install openpyxl)."),
    "docx": ("anthropics/skills", "skills/docx", "Apache-2.0",
             "Word reports with headings, tables, images and real hyperlinks",
             "step 6 when the output is Word", "Uses python-docx or docx (Node); read its SKILL.md."),
    "pdf": ("openai/skills", "skills/.curated/pdf", "Apache-2.0",
            "reading tables from 公报 / yearbook PDFs and checking PDF output",
            "step 4 for PDF sources", "Needs pdfplumber or pypdf (pip install pdfplumber pypdf)."),
    "playwright": ("openai/skills", "skills/.curated/playwright", "Apache-2.0",
                   "opening pages that only show data after JavaScript runs, as a normal visitor",
                   "step 3 when fetch_page.py gets an empty page",
                   "Needs Node.js (npx). Wrapper is a shell script: macOS/Linux, or Git Bash/WSL on Windows. "
                   "Never use it to get around a login, CAPTCHA or 403 block."),
}


def codex_home():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def search_dirs():
    dirs = [codex_home() / "skills", codex_home() / "skills" / ".system",
            Path.home() / ".agents" / "skills", Path.home() / ".claude" / "skills"]
    here = Path.cwd().resolve()
    for p in [here] + list(here.parents):      # repo skills: .agents/skills from the cwd up
        dirs.append(p / ".agents" / "skills")
        if (p / ".git").exists():
            break
    return [d for d in dirs if d.is_dir()]


def skill_name(md):
    try:
        head = md.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return ""
    m = re.search(r"^name:\s*[\"']?([\w.-]+)", head, re.M)
    return m.group(1) if m else ""


def find_installed(name):
    for d in search_dirs():
        if (d / name / "SKILL.md").exists():
            return d / name
        for md in d.glob("*/SKILL.md"):
            if skill_name(md) == name:
                return md.parent
    return None


def check():
    missing = []
    print("Companion skills (optional; this skill works without them):\n")
    for name, (repo, path, lic, what, when, note) in COMPANIONS.items():
        where = find_installed(name)
        url = "https://github.com/%s/tree/main/%s" % (repo, path)
        if where:
            print("  [installed] %-10s %s" % (name, where))
        else:
            missing.append(name)
            print("  [missing]   %-10s %s" % (name, what))
            print("              used in %s; source %s (%s)" % (when, url, lic))
            print("              %s" % note)
    print("")
    if missing:
        print("To install (ask the user first):")
        print("  python scripts/companions.py install %s" % " ".join(missing))
        print("or in Codex: $skill-installer install https://github.com/<repo>/tree/main/<path> for each one.")
    else:
        print("All companion skills are installed.")
    return missing


def download_zip(repo, ref):
    url = "https://codeload.github.com/%s/zip/refs/heads/%s" % (repo, ref)
    print("Downloading %s ..." % url)
    req = urllib.request.Request(url, headers={"User-Agent": "china-education-research-skill"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def extract(zip_bytes, path, target):
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        names = z.namelist()
        root = names[0].split("/")[0]
        prefix = "%s/%s/" % (root, path.strip("/"))
        members = [n for n in names if n.startswith(prefix) and not n.endswith("/")]
        if not any(n == prefix + "SKILL.md" for n in members):
            raise SystemExit("%s not found in the zip (is it the right repo and branch?)" % (prefix + "SKILL.md"))
        tmp = target.with_name(target.name + ".partial")
        if tmp.exists():
            shutil.rmtree(tmp)
        for n in members:
            rel = n[len(prefix):]
            out = (tmp / rel).resolve()
            if not str(out).startswith(str(tmp.resolve())):     # no path traversal
                raise SystemExit("Unsafe path in zip: %s" % n)
            out.parent.mkdir(parents=True, exist_ok=True)
            with z.open(n) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)
            mode = (z.getinfo(n).external_attr >> 16) & 0o777
            if mode & 0o111:                                     # keep scripts executable
                os.chmod(out, mode)
        tmp.rename(target)


def install(names, dest, ref, local_zip):
    if names == ["all"]:
        names = list(COMPANIONS)
    unknown = [n for n in names if n not in COMPANIONS]
    if unknown:
        raise SystemExit("Unknown companion(s): %s. Choose from: %s" % (", ".join(unknown), ", ".join(COMPANIONS)))
    dest.mkdir(parents=True, exist_ok=True)
    cache = {}
    for name in names:
        repo, path = COMPANIONS[name][:2]
        target = dest / name
        if target.exists() or find_installed(name):
            print("[skip] %s is already installed (%s)" % (name, target if target.exists() else find_installed(name)))
            continue
        if local_zip:
            data = Path(local_zip).read_bytes()
        else:
            if repo not in cache:
                try:
                    cache[repo] = download_zip(repo, ref)
                except Exception as e:      # network, proxy or GitHub unreachable
                    print("[fail] %s: could not download from GitHub (%s)." % (name, e))
                    print("       Download https://github.com/%s/archive/refs/heads/%s.zip in a browser, then run:" % (repo, ref))
                    print("       python scripts/companions.py install %s --zip <the downloaded zip>" % name)
                    continue
            data = cache[repo]
        extract(data, path, target)
        print("[ok]   %s -> %s (licence: %s, see LICENSE.txt in the folder)" % (name, target, COMPANIONS[name][2]))
    print("\nStart a new Codex session so the new skills are loaded.")


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    ip = sub.add_parser("install")
    ip.add_argument("names", nargs="+", help="companion names or 'all'")
    ip.add_argument("--dest", default="", help="folder to install into; 'repo' means ./.agents/skills "
                                               "(default: $CODEX_HOME/skills)")
    ip.add_argument("--ref", default="main")
    ip.add_argument("--zip", default="", help="install from a repo zip downloaded by hand")
    a = ap.parse_args()
    if a.cmd == "check":
        check()
        return
    dest = Path.cwd() / ".agents" / "skills" if a.dest == "repo" else Path(a.dest) if a.dest else codex_home() / "skills"
    install(a.names, dest.expanduser(), a.ref, a.zip)


if __name__ == "__main__":
    sys.exit(main())
