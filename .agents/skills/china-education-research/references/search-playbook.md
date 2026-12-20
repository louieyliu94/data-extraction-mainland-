# Search playbook (Chinese and English)

## Query patterns

Search in Chinese for domestic data, in English for international data and English-language research, and run both for anything a reader will check.

| Need | Chinese query | English query |
|---|---|---|
| Latest national bulletin | `2025年全国教育事业发展统计公报` | `China national education statistical bulletin 2025 Ministry of Education` |
| Detailed tables | `site:moe.gov.cn 教育统计数据 2024 各级各类学校` | — |
| A province | `广东省 2024年教育事业发展统计公报` | `Guangdong education statistics 2024` |
| Funding | `2025年全国教育经费执行情况统计公告` | `China education expenditure 4% GDP 2025` |
| Gaokao numbers | `2026年高考报名人数 教育部` | `gaokao registrants 2026` |
| Policy text | `site:gov.cn 意见 义务教育 优质均衡` | `State Council opinion compulsory education balanced development` |
| Research | `知网 双减 课外培训 实证研究` | `"double reduction" policy China tutoring empirical` |
| Teachers | `专任教师 生师比 2024 小学 初中` | `China student-teacher ratio primary 2024` |

Tips:
- Add the year and the exact report title; official titles are stable from year to year.
- Use `site:moe.gov.cn`, `site:stats.gov.cn`, `site:gov.cn` (covers ministries and provinces) and `site:edu.cn` (universities).
- Use `filetype:pdf` or `filetype:xls` for yearbook tables and reports.
- If search returns only news, search for the exact phrase the news quotes plus the agency name to find the original.
- Chinese search engines index Chinese government sites better. If web search is thin, open the agency's index page directly (URLs in `china-education-sources.md`) and follow its links with `fetch_page.py --links`.

## Reading a Chinese official page

1. Note the publisher (发布机构), the date (发布日期 / 成文日期) and the document number (文号), if any.
2. Find the 口径 note (说明, 注) at the bottom of statistical tables. It explains coverage and definitions.
3. Units sit above or beside the table (单位：人 / 万人 / 所 / %).
4. Attachments (附件) often carry the full tables as .xls or .pdf. Fetch them too.

## When access fails

| Symptom | Meaning | Action |
|---|---|---|
| 403, "Forbidden", WAF or "eventID" page | The site blocks automated access | Use the browser as a normal visitor, or the cross-check source. Never change headers, reuse cookies or rotate addresses to get through. |
| Timeout or connection reset | Slow or filtered network route | Retry once with `--timeout 90`; then use an alternative (e.g. UIS instead of World Bank, a domestic source instead of an overseas mirror). |
| Login or paywall (CNKI full text, survey microdata) | Restricted content | Use the abstract, an open-access copy, or ask the user to log in themselves in the browser. |
| Table is an image or a scanned PDF | No text layer | Read the image and transcribe it, marking the figures "transcribed from image", and double-check the totals. |
| JavaScript-only page | Content loads in the browser | `fetch_page.py` follows simple JS redirects; otherwise use the browser. |

Record every blocked or failed source in the brief so the final limitations section can name it.
