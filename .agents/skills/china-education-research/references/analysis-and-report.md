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

When the user names a file type (Word, PDF, slides, Excel), produce the content in that structure and use whatever document tools are available to create the file.

## Sources list format

`[S3] 中华人民共和国教育部 (Ministry of Education). 2025年全国教育事业发展统计公报 (2025 National Education Statistical Bulletin). Published 2026-07-06. http://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202607/t20260706_1442870.html. Retrieved 2026-12-20.`

`python scripts/add_source.py --run <run> --list --markdown` prints the list in this format.

## Before delivering

- Every number in the output has a `[S#]` in the same sentence or table row.
- Units converted correctly (万人, 亿元), and the original unit is shown.
- No 民办 + total double counting; no mixing 普通高校 with all institutions.
- School year vs calendar year stated where it matters.
- Conflicting sources shown side by side, not silently resolved.
- `check_report.py` passes with no errors.
