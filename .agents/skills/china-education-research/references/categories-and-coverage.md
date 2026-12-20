# Categories and coverage: reviewing all public data in a direction

The goal of the data map is completeness within the user's parameters: every public, published source that bears on the direction, found, reviewed and filed under a category. Use this file to choose categories and to check that no standard source was missed.

## Category scheme

Use the user's theme to pick the categories. Name each category bilingually (`中文 English`) and use the same names in `add_source.py --category`, in the data map and in the report. Default categories:

| Category | Typical subcategories |
|---|---|
| 规模与入学 Enrolment and capacity | 学校数, 招生, 在校生, 毕业生, 班额, 学位供给, 毛入学率 |
| 教师 Teachers | 专任教师数, 生师比, 学历结构, 职称, 年龄结构, 乡村教师 |
| 经费与投入 Funding | 财政性教育经费, 占GDP比例, 生均经费, 基建与设施, 家庭教育支出 |
| 公平与群体 Equity | 城乡, 区域/省际, 性别, 随迁子女, 留守儿童, 特殊教育, 民族地区, 收入分组 |
| 质量与结果 Outcomes | 巩固率, 升学率, 高考报名/录取, 毕业去向与就业, 平均受教育年限, 识字率 |
| 政策与规划 Policy | 国家规划与意见, 部门文件, 地方政策, 政策解读与发布会 |
| 民办与校外 Private and tutoring | 民办学校与学生, 校外培训治理 |
| 国际比较 International comparison | UNESCO UIS 指标, PISA (Shanghai/B-S-J-Z only), 留学生 |
| 背景数据 Context | 人口与年龄结构, 出生人口, 收入与消费, 城镇化 |
| 研究文献 Research | 实证研究, 综述, 调查报告 (CFPS, CEPS, CIEFR-HS) |

Add, merge or drop categories to fit the direction. Every source gets exactly one category; use the subcategory for the finer label.

## Coverage checklist

For each chosen category, check each row that applies before calling the map complete, and record in `brief.md` which ones had nothing relevant.

**National official statistics**
- [ ] MoE 全国教育事业发展统计公报 (latest year and the series years needed)
- [ ] MoE 教育统计数据 detailed tables: `quanguo/` (national)
- [ ] MoE 全国教育经费执行情况统计公告 (funding)
- [ ] NBS 中国统计年鉴 chapter 21 (education), chapter 2 (population by age), chapter 6 (income); tables are images in 2023–2025
- [ ] NBS 国民经济和社会发展统计公报 education paragraph
- [ ] Census / 1% sample survey (受教育程度, 文盲率) when attainment or age bands matter
- [ ] MoE 全国高等学校名单 (higher education counts by province)

**Provincial and local**, for every province or city in scope
- [ ] MoE 教育统计数据 `gedi/` tables (by province)
- [ ] Provincial 教育事业发展统计公报
- [ ] Provincial 统计年鉴 education chapter and 统计公报
- [ ] Provincial/city 教育厅/教委 policy and plans (e.g. 学位供给规划)

**Policy**
- [ ] State Council and MoE documents on the topic (gov.cn, moe.gov.cn 文件)
- [ ] MoE press releases and 答记者问 with figures

**International**
- [ ] UNESCO UIS indicators for China (and comparators if asked)
- [ ] World Bank WDI only if UIS lacks the series

**Research and surveys**
- [ ] OpenAlex (English) and CNKI/Wanfang/NCPSSD (Chinese) for the topic, last 5–10 years
- [ ] Survey reports: CFPS (family spending, attainment), CEPS (junior secondary students), CIEFR-HS (household education spending)

**Secondary** (only to locate primaries or fill true gaps)
- [ ] 中国教育在线 annual reports, 教育蓝皮书, reputable press

## Reviewing each source

For every source kept in the map, record with `add_source.py`:
- category and subcategory;
- geography and granularity (e.g. "national; 31 provinces"; "Guangdong; 21 cities");
- years covered and the latest release;
- format (HTML table, Excel, PDF, image, API, text);
- access (open, browser only, login, blocked);
- key indicators, separated by ";".

Then note its reliability (tier, 口径, revisions) in `--note`. Drop sources that only repeat another source's numbers, unless they are the only accessible copy; say so in the note.

## Gaps that are usually real

State these plainly instead of searching endlessly:
- Gaokao admission rates by province are not published as one official national series.
- Education statistics are not published by household income; income cuts come from surveys or from province-level matching.
- County-level data are published unevenly, mostly by local bureaus.
- Detailed tables for the latest year appear months after the bulletin, so the newest year may have headline figures only.
- data.stats.gov.cn, the gov.cn policy library and MoE press conference pages refuse scripted access.
