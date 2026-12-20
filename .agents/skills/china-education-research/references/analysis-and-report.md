# Analysis and output formats

## Pick the analysis from the question

| The user wants to know… | Do this |
|---|---|
| How big is it now? | Latest value, unit and year, with a cross-check source. |
| How has it changed? | First and last value, absolute and % change, CAGR, and any definition breaks. `analyze.py` gives these. |
| Who is ahead or behind? (provinces, levels) | Rank at the latest common year; give the spread (max ÷ min) and the national figure for reference. |
| What share? | Part ÷ whole, with both numbers from the same table and year. |
| Is it enough? (teachers, places, funding) | Ratio to a benchmark: national standard, policy target, or the national average. Name the benchmark's source. |
| What caused it / does a policy work? | Summarise peer-reviewed findings; keep descriptive statistics separate; don't claim causation from a trend. |
| What happens next? | Only official targets and projections, attributed. Do not make your own forecast unless asked; if asked, show the method and assumptions. |

Always state the measure's definition once, and keep 口径 consistent across a comparison.

## Output formats

Choose the format in the brief. All formats share these rules:
- the direct answer comes first;
- figures carry unit, year and a citation `[S#]`;
- Chinese terms keep an English gloss when writing in English;
- the body is organised by the categories in the data map;
- the output ends with **Limitations / 局限** and **Sources / 来源**.

### Quick answer (chat)
3–6 sentences or a short table, with citations, then the sources list. Use when the user asks one narrow question.

### Data brief (1–2 pages, default)
1. Answer (2–4 sentences)
2. Key figures table: category | measure | value | unit | year | geography | source
3. One short section per category: what the data shows, with citations
4. What it means for the user's purpose
5. Limitations / 局限
6. Sources / 来源, plus a link to `data-map.md`

### Full report (Deep depth)
Executive summary; parameters and scope; data and method (including how income or age cuts were made); one section per category (data available, findings, comparisons, gaps); synthesis across categories; implications for the user's decision; limitations; sources; appendices: the data map, tables and download dates.

### Data map only
`data-map.md` and `data-map.csv` from `catalog.py`, introduced by a short summary: how many sources in each category, the strongest source for each, the geography and years covered, what is missing, and what to analyse next.

### Teaching pack
Answer; 5–8 key figures, each as one slide-ready sentence with a source; one or two charts; discussion questions; sources. Keep it light enough for one lesson.

### Data file
The tidy data as CSV or Excel, plus a README listing each column, unit, source ID and definition, and the data map.

When the user names a file type (Word, PDF, slides, Excel), produce the content in that structure and use whatever document tools are available to create the file: the `xlsx`, `docx` and `pdf` companion skills if installed (`references/companion-skills.md`), otherwise `openpyxl` / `python-docx` directly. Keep every link live in the file.

## Links: every source is an embedded link

Every resource named in any output (report, data map, chat answer, Excel, Word, PDF, slides) is a clickable link with readable text. Never paste a bare URL.

- **Citations:** `[S5](url)`, several as `[[S4](url), [S5](url)]`. Write `[S5]` while drafting, then run `python scripts/link_report.py --run <run> <report.md>`, which turns every citation into a link to that source's URL, turns any bare URL into `[publisher](url)`, and rebuilds the Sources section. `check_report.py` fails if a citation or URL is left unlinked.
- **Names in the text:** when the text names a document, website or data set, link the name: `[2025年增城区国民经济和社会发展统计公报](url)`.
- **Sources list:** the ID and the title are links:
  `- [S3](url) 中华人民共和国教育部 (Ministry of Education). [2025年全国教育事业发展统计公报 (2025 National Education Statistical Bulletin)](url). Published 2026-07-06. Retrieved 2026-12-20.`
  `python scripts/add_source.py --run <run> --list --markdown` prints this format.
- **Chat answers:** link the citations and source names the same way.
- **Word / PDF:** citations, source titles and the sources list are real hyperlinks (in python-docx, add a `w:hyperlink` element with a relationship to the URL; blue, underlined). A PDF made from Word keeps them.
- **Excel:** in the sources sheet the ID and title cells are hyperlinks (`cell.hyperlink = url`, style "Hyperlink"); in data sheets the `source_id` cell links to its source URL. Keep a plain URL column only as well as the links, never instead of them.
- **Charts and images:** a source line under each chart with linked `[S#]` in the report caption.
- **Data map:** `catalog.py` links each ID and title.

## Charts

Follow `references/charts.md`: one axis, gaps shown not filled, direct labels, colour-blind-safe colours, CJK font, a linked source line.

## Before delivering

- Every number in the output has a `[S#]` in the same sentence or table row.
- Units converted correctly (万人, 亿元), and the original unit is shown.
- No 民办 + total double counting; no mixing 普通高校 with all institutions.
- School year vs calendar year stated where it matters.
- Conflicting sources shown side by side, not silently resolved.
- Every citation, source name and URL is an embedded link (`link_report.py`), in every file format.
- `check_report.py` passes with no errors.
