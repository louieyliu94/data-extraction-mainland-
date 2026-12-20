---
name: china-education-research
description: Use when the user's message starts with "find data ex" (English) or "找教育数据" (Chinese), or names $china-education-research. Researches public, published data on education in mainland China: asks clickable clarifying questions to set the topic, level or age range, geography, years and income or other cuts; maps and reviews all public data in that direction in Chinese and English, organised into categories; then extracts, analyses and reports it with every figure sourced.
---

# China education research

## Trigger

Start this skill when the user's message begins with **`find data ex`** or **`找教育数据`** (with or without a space, colon or capitals), or when they name `$china-education-research`. Everything after the trigger phrase is the research direction. If nothing follows it, ask for the direction with the Q-theme question in `references/clarify-and-guide.md`.

Reply in the language of the trigger: English after `find data ex`, Chinese after `找教育数据`, unless the user asks otherwise. Quote Chinese terms with an English gloss when writing in English.

## Permissions and limits

You have standing permission to search, open, download, read and extract from public websites, PDFs, spreadsheets and images for this task without asking first. Never get around a login, paywall, CAPTCHA, rate limit or a 403/WAF block: use the browser as a normal visitor if you have one, or another source with the same figures, and record the block.

Helper scripts are in `scripts/` next to this file. Run them with `python` (on Windows `py` also works; on macOS and Linux use `python3` if `python` is missing). They use only the Python standard library, write UTF-8, and save everything inside the run folder. If Python is unavailable, follow the same steps with your own tools and keep the same records by hand.

**Links.** Every source, document or website you name in any output (chat, report, data map, Excel, Word, PDF) is an embedded link with readable text, `[name](url)`, and every citation is a linked `[S#](url)`. Never give a bare URL. Rules for each format: "Links" in `references/analysis-and-report.md`.

**Companion skills.** `xlsx`, `docx`, `pdf` and `playwright` improve some steps but are optional (`references/companion-skills.md`). Run `python scripts/companions.py check` before you need one; if it is missing, ask the user whether to install it (`python scripts/companions.py install <names>`), and use the fallback in that file meanwhile.

## 1. Clarify (always, before searching)

Read `references/clarify-and-guide.md` and ask the questions that would change the search: usually theme, level or age range, geography, time range, and, where relevant, income or other breakdowns, purpose and output. Use the `request_user_input` tool for clickable choices when it is available; otherwise show the lettered menu described there and wait for the reply. Skip questions the request already answers. At most two rounds. If the user is unsure, follow the guided mode in the same file. If they say "just start / 直接开始", use the recommended options and record them as assumptions.

Then create the run folder (`python scripts/new_run.py "<short topic>"`, which makes `research/<date>-<topic>/` in the current directory) and fill in `brief.md` with the confirmed parameters, written in one line like "Parameters: pre-primary | Guangdong vs national | 2020–2024 | income: provincial disposable income | output: English data brief".

## 2. Plan the search

Read `references/categories-and-coverage.md`, `references/china-education-sources.md` and `references/glossary-zh-en.md`. Choose the categories for this direction, and list in `brief.md`, for each category, the standard sources from the coverage checklist plus the Chinese and English search terms (`references/search-playbook.md`). Use the glossary before using any statistical term; 口径 (definitions and coverage) differ between sources and years.

## 3. Map and review all public data in the direction

Search systematically, category by category, in Chinese and English, until the coverage checklist is done for the user's parameters: national and provincial official statistics, policy documents, international data, research and surveys, and secondary sources only to locate primaries or fill real gaps.

- Open and log each source: `python scripts/fetch_page.py --run <run> <url> --category "<category>"` (add `--links <words>` to list a page's links). It handles GBK/GB2312 pages and the redirects moe.gov.cn uses. If a page comes back empty because it needs JavaScript, use the `playwright` companion skill if installed, as a normal visitor. For local government sites pass `--publisher` (e.g. 广州市增城区统计局) to `add_source.py`; the host name alone does not say which body published it.
- Pull API data with `python scripts/fetch_api.py --run <run> uis|worldbank|openalex ...` (search codes with `uis-search` / `wb-search`).
- For each source you keep, record what it covers: `python scripts/add_source.py --run <run> --url <url> --category ... --subcategory ... --geo ... --years ... --format ... --access ... --indicators ...`. Log sources read in the browser the same way.
- Build the categorised map: `python scripts/catalog.py --run <run>`. This writes `data-map.md` and `data-map.csv` and warns about categories with no official source, uncategorised sources and missing coverage details. Fix the warnings, or explain them in the brief.

**Checkpoint.** Show the user the map's overview (categories, number of sources, geography and years covered, notable gaps), and ask which categories to analyse in depth. Use the same clickable or lettered format. If the user chose "data map only" as the output, deliver the map now (step 7) instead.

## 4. Extract and check the numbers

For the chosen categories, extract the figures. Convert tables with `python scripts/extract_tables.py <file> --out <run>/tables` (HTML tables with merged cells, .xlsx, PDF text if `pypdf` or `pdfplumber` is installed). Some key tables are published only as images (the NBS yearbook's tables are all JPG): download the image, view it, type the values into a tidy CSV in `data/` (columns `source_id,entity,entity_code,indicator_code,indicator,year,value,unit,note`), put `transcribed from image` in the note, then view the image again and check every value. Do the same for scanned PDFs.

For every figure keep the value, unit (人, 万人, 所, %, 亿元), year (calendar year or school year), geography, definition and source ID. Check that units and definitions match before comparing or summing. When sources disagree, report both and explain the likely reason (revision, 口径, school year vs calendar year, 普通高校 vs all institutions, MoE vs UNESCO population base).

## 5. Analyse for the need

Choose the analysis that answers the brief (`references/analysis-and-report.md`). Run tidy data through `python scripts/analyze.py <csv>` for change, CAGR, year-on-year change, rankings and an optional chart (`--chart out.png`, with Chinese font support). For trends across years, follow `references/charts.md`: one axis, missing years shown as gaps, definition changes marked. Apply the user's cuts: by province or region, urban/rural, age band (with population-by-age tables), income (by province or quintile, from household-survey tables or survey reports; state the method), gender, public/private. Keep what the data shows, what you infer from it and what is unknown separate. No invented forecasts, scores or probabilities.

## 6. Write the output, organised by category

Follow the output format chosen in step 1 (`references/analysis-and-report.md`). Open with the direct answer, then one section per category, each giving what data exists, the key figures with `[S#]` citations, trends and comparisons, and gaps. End with **Limitations / 局限** (口径, data years, gaps, blocked sources) and **Sources / 来源**. Then run `python scripts/link_report.py --run <run> <report.md>` to embed every citation and URL as a link and rebuild the sources list. Link the data map (`[data-map.md](data-map.md)`, `data-map.csv`). For Excel, Word or PDF, use the companion skills if installed and keep every link live as a real hyperlink in the file.

## 7. Verify before delivering

Run `python scripts/check_report.py --run <run> <report.md>`. It fails on unlinked citations or bare URLs as well as missing sources. Fix every error, re-check flagged numbers against the saved source files, and re-run until it passes. Then tell the user the direct answer (with linked citations), where the report, data map and data files are, which sources were blocked or unavailable, and what would most improve the answer. Offer a next step as choices (e.g. go deeper on a category, add a province, export to Excel).
