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
- the output ends with **Limitations / 局限** and **Sources / 来源**.

### A. Quick answer (chat)
3–6 sentences or a short table, with citations, then the sources list.

### B. Data brief (1–2 pages, default)
1. Answer (2–4 sentences)
2. Key figures table: measure | value | unit | year | source
3. What the data shows (short paragraphs or bullets)
4. What it means for the user's purpose
5. Limitations / 局限
6. Sources / 来源

### C. Full report (Deep mode)
Executive summary; question and scope; data and method; findings (one section per measure); synthesis; implications for the user's decision; limitations; sources; appendix with tables and download dates.

### D. Teaching or presentation pack
Answer; 5–8 key figures, each written as one slide-ready sentence with a source; one or two charts; discussion questions; sources. Keep it light enough for one lesson.

### E. Data file
CSV or Excel of the tidy data, plus a README listing each column, unit, source ID and definition.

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
