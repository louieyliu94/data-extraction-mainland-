# Companion skills (optional)

This skill runs on its own: every script uses only the Python standard library. The skills below make some outputs better. They were used, or their job was done by hand, in real runs of this skill (for example the 增城区 kindergarten run: an Excel workbook, a Word brief, PDF bulletins and trend charts).

Check what is installed at the start of step 6, or earlier if a step needs one:

```
python scripts/companions.py check
```

If one the task needs is missing, tell the user what it adds and ask whether to install it. Use the clickable `request_user_input` choice when available (options: install the missing ones (recommended) / continue without them). Never install without a yes. Then run `python scripts/companions.py install <names>` and tell the user to start a new Codex session so it loads; carry on with the fallback in this session.

| Skill | Source (licence) | What it adds | When | Without it |
|---|---|---|---|---|
| `xlsx` | [anthropics/skills · xlsx](https://github.com/anthropics/skills/tree/main/skills/xlsx) (Apache-2.0) | Formatted Excel workbooks: frozen headers, number formats, formulas, embedded charts, clickable source links. | Output is Excel. | Write the workbook with `openpyxl` directly, following the Excel rules in `analysis-and-report.md`. |
| `docx` | [anthropics/skills · docx](https://github.com/anthropics/skills/tree/main/skills/docx) (Apache-2.0) | Word reports with headings, tables, images and real hyperlinks; checks the result. | Output is Word. | Use `python-docx`, following the Word rules in `analysis-and-report.md`. |
| `pdf` | [openai/skills · pdf](https://github.com/openai/skills/tree/main/skills/.curated/pdf) (Apache-2.0) | Reading tables from 统计公报, 统计年鉴 and 收费公示 PDFs; rendering pages to check layout. | Step 4, PDF sources; PDF output. | `extract_tables.py` with `pdfplumber` or `pypdf` installed; view scanned pages as images. |
| `playwright` | [openai/skills · playwright](https://github.com/openai/skills/tree/main/skills/.curated/playwright) (Apache-2.0) | A real browser for pages that only show their data after JavaScript runs. Needs Node.js; the wrapper is a shell script (macOS/Linux, or Git Bash/WSL on Windows). | Step 3, when `fetch_page.py` returns an empty or "please enable JavaScript" page. | Use another source with the same figures, or ask the user to open the page and paste the table. |

Charts have no companion to install here: follow `references/charts.md`.

Rules that apply whichever skill does the work:
- A companion never overrides this skill's limits. No skill may be used to get around a login, CAPTCHA, rate limit or 403/WAF block.
- Every source in a file a companion produces is an embedded link (see "Links" in `analysis-and-report.md`).
- Chinese text in Word and Excel uses a font that exists on Windows and Mac: 微软雅黑 Microsoft YaHei (set the East Asian font too, not only the Latin one). Check the file by exporting it to PDF and looking at a page.

Manual install, if the script cannot reach GitHub (common on some mainland networks): download the repo zip in a browser ([anthropics/skills zip](https://github.com/anthropics/skills/archive/refs/heads/main.zip), [openai/skills zip](https://github.com/openai/skills/archive/refs/heads/main.zip)), then run `python scripts/companions.py install <name> --zip <file>`. In Codex you can also ask `$skill-installer` to install a GitHub folder URL from the table.
