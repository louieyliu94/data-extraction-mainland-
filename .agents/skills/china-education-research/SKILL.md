---
name: china-education-research
description: Use when the user gives a research direction about education in mainland China (中国教育, 教育数据, 教育统计, 教育政策, 高考, 义务教育, 职业教育, 高等教育, 学前教育, 教育经费, 教师, 招生, 在校生, 毛入学率, 双减, 民办教育, provincial or national comparisons) and wants public, published data found, read in Chinese and English, extracted, analysed and reported for a stated need.
---

# China education research

Turn a research direction into a sourced, needs-shaped analysis of public data on education in mainland China. Read sources in Chinese and English. Reply in the user's language; quote Chinese terms with an English gloss when writing in English.

You have standing permission to search, open, download, read and extract from public websites, PDFs and spreadsheets for this task without asking first. Ask the user only when a missing detail would change what you look for. Never get around a login, paywall, CAPTCHA, rate limit or a 403/WAF block: switch to the browser as a normal visitor or to another source that publishes the same figures, and say which you did.

Helper scripts are in `scripts/` next to this file. Run them with `python` (on Windows `py` also works; on macOS and Linux use `python3` if `python` is missing). They use only the Python standard library, write UTF-8, and save everything inside the run folder. If Python is unavailable, do the same steps with your own web and file tools and keep the same records by hand.

## 1. Pin down the need

Before searching, write `brief.md` in a new run folder (`python scripts/new_run.py "<short topic>"` creates `research/<date>-<topic>/` in the current directory with the template). Fill in:

- the question in one sentence, and the decision or product it feeds (lesson, proposal, grant, board paper, article, slide);
- the audience and the language of the output;
- scope: level of education, region (national / province / city), years, public vs 民办, urban vs rural;
- the measures that would answer it (count, rate, ratio, spending, trend, ranking, policy change);
- depth: **Quick** (one table and a short answer), **Standard** (default), or **Deep** (several sources per key figure, provincial detail, literature);
- the output format (see `references/analysis-and-report.md`).

Infer what the request makes clear, record assumptions in the brief, and ask in one short message only about gaps that would change the search.

## 2. Plan sources

Read `references/china-education-sources.md` and pick sources by tier: official statistics first (教育部, 国家统计局, provincial 教育厅 and 统计局), then official policy and press releases, then international official data (UNESCO UIS, World Bank), then peer-reviewed research, and secondary sources last, only to locate a primary source or when none exists. Read `references/glossary-zh-en.md` before using any statistical term, because 口径 (definitions and coverage) differ between sources and years.

Write the source plan into `brief.md`: for each measure, the first-choice source, a cross-check, and the Chinese and English search terms (`references/search-playbook.md`).

## 3. Find and retrieve

Search in Chinese first for domestic data and in English for international comparisons and research. Use `site:` searches on official domains. Prefer the newest release, and check whether a figure was revised later.

- Open any page or file and log it: `python scripts/fetch_page.py --run <run> <url>`. It handles GBK/GB2312 pages, follows the JavaScript redirects that moe.gov.cn uses, saves the raw file and a text copy, and prints links; add `--links 2024 统计` to list only links containing those words.
- Pull API data into tidy CSVs: `python scripts/fetch_api.py --run <run> uis|worldbank ...`; search indicator codes with `uis-search` or `wb-search`; search scholarly works with `openalex`.
- For a page or paper you read in the browser or by other means, log it: `python scripts/add_source.py --run <run> --url ... --title ... --publisher ... --tier ...`.

Each logged source gets an ID such as `S7`. Every figure you use must trace to one.

If a site returns 403 to scripts, it is blocking automated access. Open it in the browser if you have one, read it as a visitor, and log it with `add_source.py`; otherwise use the cross-check source. If a site is slow from the current network (international sites from the mainland, or Chinese government sites from abroad), retry once with a longer timeout, then use an alternative.

## 4. Extract and check the numbers

Convert tables to CSV with `python scripts/extract_tables.py <file> --out <run>/tables`. It reads HTML tables (with merged cells), .xlsx, and PDF text if `pypdf` or `pdfplumber` is installed. Some key tables are published only as images (the NBS yearbook's education chapter is all JPG). Download the image with `fetch_page.py`, view it, type the values into a tidy CSV in `data/` (columns `source_id,entity,entity_code,indicator_code,indicator,year,value,unit,note`), put `transcribed from image` in the note column, then view the image again and check every value. Do the same for scanned PDFs.

For every figure keep: value, unit (人, 万人, 所, %, 亿元), year and whether it is a calendar year or school year, geography, the definition used, and the source ID. Check that units and definitions match before comparing or summing. When two sources disagree, report both and explain the likely reason (revision, 口径, school year vs calendar year, 普通高校 vs all higher education institutions).

## 5. Analyse for the need

Choose the analysis that answers the brief, not every analysis available. Put tidy data through `python scripts/analyze.py <csv>`, which gives first/last values, change, percentage change, CAGR, latest year-on-year change, a ranking at the latest common year, and an optional chart (`--chart out.png`, with Chinese font support). Compute shares, ratios and per-capita figures explicitly and show the formula once. Separate what the data shows, what you infer from it, and what remains unknown. Do not invent forecasts, scores or probabilities.

## 6. Write the output

Follow the format chosen in the brief (`references/analysis-and-report.md`). Every output starts with the direct answer, and ends with a sources list and a short limitations section covering 口径, data year, gaps and blocked sources. Cite figures inline as `[S3]`. Give each source's publisher, title, year, URL and retrieval date in the list.

## 7. Verify before delivering

Run `python scripts/check_report.py --run <run> <report.md>`. It flags citations without a logged source, numbers without a citation, missing sources or limitations sections, and cited URLs that no longer open. Fix every error, re-check flagged numbers against the saved source files, then deliver. Tell the user where the run folder is, which sources were blocked or unavailable, and what would most improve the answer.
