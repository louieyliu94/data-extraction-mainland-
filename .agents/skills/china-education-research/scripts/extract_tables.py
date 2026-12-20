"""Extract tables from a saved HTML page, Excel workbook, CSV or PDF into UTF-8 CSV files.

    python scripts/extract_tables.py <file> --out <run>/tables
    python scripts/extract_tables.py <file> --out <run>/tables --match 专任教师
    python scripts/extract_tables.py <file> --list            (preview only, write nothing)

HTML: every <table>, with merged cells (rowspan/colspan) filled in.
.xlsx: every sheet (standard library; no extra install).
.xls: needs `pip install xlrd`.
.pdf: tables with `pip install pdfplumber`, or text only with `pip install pypdf`.
CSV files are written with a BOM (utf-8-sig) so Excel on Windows shows Chinese correctly.
"""
import argparse
import csv
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

from common import decode, safe_name, utf8_console


# ----- HTML -------------------------------------------------------------------

class TableParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.tables = []      # list of (caption, rows); rows = list of cells (text, rowspan, colspan)
        self.stack = []
        self.cell = None
        self.skip = 0
        self.last_text = ""   # last short text node before a table, used as a caption fallback
        self._caption = None
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "table":
            self.stack.append({"caption": "", "rows": [], "before": self.last_text})
        elif not self.stack:
            return
        elif tag == "caption":
            self._caption = ""
        elif tag == "tr":
            self.stack[-1]["rows"].append([])
        elif tag in ("td", "th"):
            if not self.stack[-1]["rows"]:
                self.stack[-1]["rows"].append([])
            self.cell = {"text": "", "rs": _int(d.get("rowspan")), "cs": _int(d.get("colspan"))}
        elif tag == "br" and self.cell is not None:
            self.cell["text"] += " "

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        elif tag == "title":
            self._in_title = False
        elif tag in ("td", "th") and self.cell is not None and self.stack:
            self.stack[-1]["rows"][-1].append(self.cell)
            self.cell = None
        elif tag == "caption" and self._caption is not None and self.stack:
            self.stack[-1]["caption"] = self._caption.strip()
            self._caption = None
        elif tag == "table" and self.stack:
            t = self.stack.pop()
            if self.stack and self.cell is not None:
                pass  # nested table inside a cell: keep it separately
            self.tables.append((t["caption"] or t["before"], t["rows"]))

    def handle_data(self, data):
        if self.skip:
            return
        if self._in_title:
            self.title += data
        if self._caption is not None:
            self._caption += data
        if self.cell is not None:
            self.cell["text"] += data
        elif data.strip() and len(data.strip()) <= 60 and not self.stack:
            self.last_text = data.strip()


def _int(v):
    try:
        return max(1, int(str(v).strip()))
    except (TypeError, ValueError):
        return 1


def grid_from_rows(rows):
    """Expand rowspan/colspan so every row has one value per column."""
    grid = []
    pending = {}  # (row, col) -> text carried down by rowspan
    for r, row in enumerate(rows):
        out = []
        c = 0
        cells = list(row)
        while cells or (r, c) in pending:
            if (r, c) in pending:
                out.append(pending.pop((r, c)))
                c += 1
                continue
            cell = cells.pop(0)
            text = re.sub(r"\s+", " ", cell["text"]).strip()
            for i in range(cell["cs"]):
                out.append(text)
                for k in range(1, cell["rs"]):
                    pending[(r + k, c + i)] = text
            c += cell["cs"]
        grid.append(out)
    # rowspans that run past the last <tr>
    width = max([len(x) for x in grid] or [0])
    return [g + [""] * (width - len(g)) for g in grid if any(x.strip() for x in g)]


def html_tables(path):
    body = Path(path).read_bytes()
    text, _enc = decode(body)
    p = TableParser()
    p.feed(text)
    out = []
    page_title = re.sub(r"\s*[-–|_].*$", "", p.title.strip())
    for caption, rows in p.tables:
        if not caption or len(caption) < 5 or caption.startswith(("当前位置", "首页")):
            caption = page_title  # short text before a table is usually a menu or breadcrumb
        g = grid_from_rows(rows)
        if len(g) >= 2 and max(len(r) for r in g) >= 2:
            out.append((caption, g))
    return out


# ----- XLSX (standard library) ------------------------------------------------

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def _col_index(ref):
    letters = re.match(r"([A-Z]+)", ref).group(1)
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def xlsx_tables(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    out = []
    for sheet in wb.find("m:sheets", NS):
        name = sheet.get("name")
        t = target.get(sheet.get(REL_NS), "")
        t = t.lstrip("/")
        part = t if t.startswith("xl/") else "xl/" + t
        root = ET.fromstring(z.read(part))
        rows = []
        for row in root.iter("{%s}row" % NS["m"]):
            vals = {}
            for c in row.findall("m:c", NS):
                ref = c.get("r")
                typ = c.get("t")
                v = c.find("m:v", NS)
                if typ == "s" and v is not None:
                    val = shared[int(v.text)]
                elif typ == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                else:
                    val = v.text if v is not None else ""
                if ref:
                    vals[_col_index(ref)] = (val or "").strip()
            if vals:
                width = max(vals) + 1
                rows.append([vals.get(i, "") for i in range(width)])
        # merged cells: copy the top-left value into the merged range
        merges = root.find("m:mergeCells", NS)
        if merges is not None and rows:
            for mc in merges:
                a, _, b = mc.get("ref").partition(":")
                if not b:
                    continue
                r1, c1 = int(re.sub(r"[A-Z]", "", a)) - 1, _col_index(a)
                r2, c2 = int(re.sub(r"[A-Z]", "", b)) - 1, _col_index(b)
                if r1 >= len(rows):
                    continue
                v = rows[r1][c1] if c1 < len(rows[r1]) else ""
                for r in range(r1, min(r2, len(rows) - 1) + 1):
                    while len(rows[r]) <= c2:
                        rows[r].append("")
                    for c in range(c1, c2 + 1):
                        if not rows[r][c]:
                            rows[r][c] = v
        width = max([len(r) for r in rows] or [0])
        rows = [r + [""] * (width - len(r)) for r in rows if any(x for x in r)]
        if rows:
            out.append((name, rows))
    return out


def xls_tables(path):
    try:
        import xlrd  # type: ignore
    except ImportError:
        raise SystemExit("Old .xls file: run `python -m pip install xlrd`, or open it in Excel and save as .xlsx.")
    book = xlrd.open_workbook(str(path))
    out = []
    for sh in book.sheets():
        rows = [[str(sh.cell_value(r, c)).strip() for c in range(sh.ncols)] for r in range(sh.nrows)]
        rows = [r for r in rows if any(r)]
        if rows:
            out.append((sh.name, rows))
    return out


def pdf_tables(path, text_dir):
    try:
        import pdfplumber  # type: ignore
        out = []
        with pdfplumber.open(str(path)) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                for j, t in enumerate(page.extract_tables() or [], 1):
                    rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in t]
                    if len(rows) >= 2:
                        out.append(("page %d table %d" % (i, j), rows))
        return out
    except ImportError:
        pass
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        raise SystemExit("PDF: run `python -m pip install pdfplumber` (tables) or `python -m pip install pypdf` (text), "
                         "or read the PDF with your own PDF tool.")
    reader = PdfReader(str(path))
    text = "\n\n".join("--- page %d ---\n%s" % (i, p.extract_text() or "") for i, p in enumerate(reader.pages, 1))
    out_txt = Path(text_dir) / (Path(path).stem + ".txt")
    out_txt.write_text(text, encoding="utf-8")
    print("No table extractor installed; wrote PDF text to %s" % out_txt)
    if len(text.strip()) < 50 * max(1, len(reader.pages)):
        print("Little or no text: this is probably a scanned PDF. Read the page images and transcribe, "
              "marking figures 'transcribed from image'.")
    return []


def csv_tables(path):
    raw = Path(path).read_bytes()
    text, _ = decode(raw)
    rows = list(csv.reader(text.lstrip("\ufeff").splitlines()))
    return [(Path(path).stem, rows)] if rows else []


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", help="folder for CSV files (default: a 'tables' folder next to the file's run)")
    ap.add_argument("--match", nargs="*", default=None, help="keep only tables whose text contains all these words")
    ap.add_argument("--list", action="store_true", help="preview tables only")
    ap.add_argument("--rows", type=int, default=6, help="rows to preview per table")
    a = ap.parse_args()

    path = Path(a.file)
    if not path.exists():
        raise SystemExit("File not found: %s" % path)
    ext = path.suffix.lower()
    out_dir = Path(a.out) if a.out else (path.parent.parent / "tables" if path.parent.name == "raw" else path.parent / "tables")

    if ext in (".html", ".htm", ".shtml"):
        tables = html_tables(path)
    elif ext == ".xlsx":
        tables = xlsx_tables(path)
    elif ext == ".xls":
        tables = xls_tables(path)
    elif ext == ".pdf":
        out_dir.mkdir(parents=True, exist_ok=True)
        tables = pdf_tables(path, out_dir)
    elif ext == ".csv":
        tables = csv_tables(path)
    else:
        head = path.read_bytes()[:512].lower()
        if b"<table" in path.read_bytes().lower() or b"<html" in head:
            tables = html_tables(path)
        else:
            raise SystemExit("Unsupported file type: %s" % ext)

    if a.match:
        words = [w.lower() for w in a.match]
        tables = [t for t in tables
                  if all(w in (t[0] + " " + " ".join(" ".join(r) for r in t[1])).lower() for w in words)]

    if not tables:
        print("No tables found in %s." % path)
        print("If the page shows a table in the browser, it may be an image or load by JavaScript.")
        return

    if not a.list:
        out_dir.mkdir(parents=True, exist_ok=True)
    for i, (caption, rows) in enumerate(tables, 1):
        label = caption or "table"
        print("\n[%d] %s  (%d rows x %d cols)" % (i, label[:80], len(rows), max(len(r) for r in rows)))
        for r in rows[:a.rows]:
            print("   " + " | ".join(c[:18] for c in r))
        if not a.list:
            name = safe_name("%02d_%s_%s" % (i, label[:40], path.stem[-24:]), 100) + ".csv"
            dest = out_dir / name
            with open(dest, "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerows(rows)
            print("   -> %s" % dest)
    print("\nCheck units (单位) and notes (注/说明) in the source text before using these numbers.")


if __name__ == "__main__":
    main()
