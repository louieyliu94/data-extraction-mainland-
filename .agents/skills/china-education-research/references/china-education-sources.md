# Where to look: mainland China education data

Every source below is an embedded link: click it, or read the URL from the Markdown. URLs were checked on 2026-12-20. "Scripts: OK" means `fetch_page.py` could open it from a mainland network; "Scripts: blocked" means use the browser or a cross-check source. Sites change paths: if a URL fails, search `site:<domain> <title>`.

## Tier 1: official statistics (use first)

### 教育部 Ministry of Education (MoE), [www.moe.gov.cn](http://www.moe.gov.cn/)

| Source (linked) | Notes |
|---|---|
| [文献 / 数据资料 data hub](http://www.moe.gov.cn/jyb_sjzl/) | Links to everything below. Scripts: OK. |
| [全国教育事业发展统计公报 national education statistical bulletin (annual)](http://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/) | Headline counts and rates for every level: schools, 在校生, 招生, 毕业生, 专任教师, 毛入学率, 巩固率. 2025 bulletin published 2026-07-06. Fastest national source. |
| [教育统计数据 detailed statistical tables (annual, 1998 onward)](http://www.moe.gov.cn/jyb_sjzl/moe_560/) | Redirects to the latest year (2024 as of Dec 2026, posted March 2026). Each year has `quanguo/` (national tables) and `gedi/` (by province). HTML tables, sometimes with Excel attachments. Older years use paths such as `jytjsj_2019/`, `s8492/` (2013); follow the year links on the page. |
| [全国教育经费执行情况统计公告 education funding notice (annual, MoE + NBS + MoF)](http://www.moe.gov.cn/jyb_sjzl/sjzl_jfzxgg/) | 国家财政性教育经费, its share of GDP (the 4% target), spending per student by level. The 2025 notice was published 2026-12-10. |
| [全国高等学校名单 list of higher education institutions](http://www.moe.gov.cn/jyb_xxgk/s5743/s5744/) | Annual list of 普通高校 and 成人高校 by province. |
| [政府信息公开 / 文件 policy documents](http://www.moe.gov.cn/jyb_xxgk/) | 通知, 意见, 规划 (plans). |
| [新闻发布会 press conferences](http://www.moe.gov.cn/fbh/) | Scripts: blocked (403). Often the first release of 高考报名人数, graduate numbers and new policy figures; open in the browser or find the same figures reported on moe.gov.cn news pages or by 新华社 / 人民网. |

### 国家统计局 National Bureau of Statistics (NBS), [www.stats.gov.cn](https://www.stats.gov.cn/)

| Source (linked) | Notes |
|---|---|
| [中国统计年鉴 China Statistical Yearbook](https://www.stats.gov.cn/sj/ndsj/) | The 2025 edition is the latest online. The table of contents is `https://www.stats.gov.cn/sj/ndsj/<year>/left.htm` (GB2312; list education tables with `fetch_page.py ... --links 教育`). Education is chapter 21, e.g. `html/C21-13.jpg` 义务教育巩固率、高中阶段和高等教育毛入学率 (series from 1995), C21-21 生师比, C21-23 教育经费. **In the 2023–2025 editions every table is a JPG image, with no Excel or HTML copy**: download it, read it, transcribe it, and check it. Best for long national series; for the same year's detail prefer MoE's HTML tables. Chapter 2 and 26 have educational attainment of the population. |
| [统计公报 statistical communiqués](https://www.stats.gov.cn/sj/tjgb/) | 国民经济和社会发展统计公报 has a short education paragraph each year (enrolment, graduates). Also lists census communiqués. |
| [最新发布 latest releases](https://www.stats.gov.cn/sj/zxfb/) | Newest NBS releases. |
| [国家数据 NBS online database](https://data.stats.gov.cn/) | Scripts: blocked (WAF). Open in the browser only; do not script around the block. The same series are in the yearbook. |
| 人口普查 census (2020 7th census) | Search `site:stats.gov.cn 第七次全国人口普查 受教育程度`. Educational attainment and literacy by province. |

### Provincial and city sources

Each province has a 教育厅 / 教育委员会 (education department) and a 统计局 (statistics bureau). Look for 教育事业发展统计公报 and the provincial 统计年鉴 (education chapter). Examples that open: [北京市教育委员会](https://jw.beijing.gov.cn/) and [广东省教育厅](https://edu.gd.gov.cn/). Find others with `<省名> 教育事业发展统计公报 <年份>` or `site:gov.cn <省名> 教育统计`. Some provincial statistics sites (for example [广东省统计局](http://stats.gd.gov.cn/)) refuse scripted connections; use the browser.

## Tier 2: official policy, plans and reports

- [中国政府网 政策](https://www.gov.cn/zhengce/) policy library (scripts: OK) and [政策文件库](https://www.gov.cn/zhengce/zhengceku/) (scripts: blocked, browser only). State Council 意见 and 规划, e.g. 《教育强国建设规划纲要（2024—2035年）》.
- MoE [新闻 news](http://www.moe.gov.cn/jyb_xwfb/) and 答记者问 (Q&A on new policies) on moe.gov.cn.
- [中国教育科学研究院 National Institute of Education Sciences](https://www.nies.edu.cn/) (refused scripted connections in testing; browser).
- [中国教育报 / 中国教育新闻网](https://www.jyb.cn/) (MoE newspaper; refused scripted connections in testing; browser).
- [新华社 Xinhua](http://www.xinhuanet.com/), [人民网 People's Daily Online](http://www.people.com.cn/): often reprint official figures with dates; cite the original if it can be found.

## Tier 3: international official data (English, for comparison)

- **[UNESCO Institute for Statistics (UIS)](https://databrowser.uis.unesco.org/)**: API with no key, `python scripts/fetch_api.py uis ...`; browse in the [UIS Data Browser](https://databrowser.uis.unesco.org/). Codes checked against the UIS list (Nov 2026 release): `GER.1` primary, `GER.2` lower secondary, `GER.3` upper secondary, `GER.5T8` tertiary gross enrolment ratio (add `.F` for female, `.GPIA` for the gender parity index); `CR.1` / `CR.2` / `CR.3` completion rates; `PTRHC.1` / `PTRHC.2` / `PTRHC.3` pupil–teacher ratios; `XGDP.FSGOV` government education spending as % of GDP; `ROFST.1.CP` out-of-school rate. For pre-primary and anything else, search the codes with `uis-search`. UIS figures can differ from MoE figures because of age-group and population estimates; say so when both are shown.
- **[World Bank WDI](https://databank.worldbank.org/source/world-development-indicators)**: `python scripts/fetch_api.py worldbank ...` (slow from the mainland; one country per request). Codes such as `SE.TER.ENRR`, `SE.XPD.TOTL.GD.ZS`, `SE.PRM.ENRL.TC.ZS`. Mostly UIS data republished.
- **[OECD](https://www.oecd.org/en/topics/education.html)**: China is not an OECD member. PISA 2009 and 2012 covered Shanghai, 2015 Beijing-Shanghai-Jiangsu-Guangdong, 2018 Beijing-Shanghai-Jiangsu-Zhejiang; mainland China did not take part in [PISA 2022](https://www.oecd.org/en/about/programmes/pisa.html). Never present these as national results. Education at a Glance covers China only in some partner tables.
- **[UNICEF China](https://www.unicef.cn/)**: children's data, left-behind and migrant children reports (often with NBS).

## Tier 4: research and survey data

- **[中国知网 CNKI](https://kns.cnki.net/kns8s/search)** (Chinese), [CNKI Overseas](https://oversea.cnki.net/) (English interface): search and read abstracts freely; full text needs an institutional login. Do not get around it; cite from the abstract or find an open-access copy.
- **[万方 Wanfang](https://www.wanfangdata.com.cn/)**: same rule.
- **[国家哲学社会科学文献中心 NCPSSD](https://www.ncpssd.cn/)**: free full text for many Chinese social-science journals after free registration; ask the user to log in in the browser if needed.
- **[OpenAlex](https://openalex.org/)** (English and some Chinese journals): `python scripts/fetch_api.py openalex --query ...`. Use for peer-reviewed English literature on Chinese education.
- **Survey data sets** (microdata need registration; cite published statistics and papers instead):
  - [中国教育追踪调查 CEPS](http://ceps.ruc.edu.cn/) (Renmin University, junior secondary students)
  - [中国家庭追踪调查 CFPS](https://www.isss.pku.edu.cn/cfps/) (Peking University ISSS, household education spending, attainment)
  - [中国健康与养老追踪调查 CHARLS](https://charls.pku.edu.cn/): only for adult education attainment.

## Context data: age, population and income (for age-range and income cuts)

- **Population by age:** [NBS yearbook](https://www.stats.gov.cn/sj/ndsj/) tables 2-4 人口年龄结构和抚养比, 2-8 按年龄和性别分人口数 (single years of age, national), 2-11 分地区人口年龄构成 (by province). The census and 1% sample surveys are on the [NBS census data page](https://www.stats.gov.cn/sj/pcsj/) (受教育程度 by age, province, urban/rural). Use these when the user's age band doesn't match an education level, or to compute rates per age group.
- **Income:** [NBS yearbook](https://www.stats.gov.cn/sj/ndsj/) chapter 6 (人民生活): 6-2 全国居民按收入五等份分组的人均可支配收入, 6-7 urban quintiles, 6-12 rural quintiles, 6-3/6-8/6-13 by East/Central/West/Northeast, 6-18 分地区居民人均可支配收入 (by province). The household consumption tables in the same chapter include 教育文化娱乐 spending (education, culture and recreation, which is more than education alone; say so).
- **Household education spending by income:** [北京大学中国教育财政科学研究所 (China Institute for Educational Finance Research, Peking University)](https://ciefr.pku.edu.cn/) publishes reports from its household survey (CIEFR-HS) on family education spending, including by income group and urban/rural. CFPS papers give similar breakdowns.
- **Matching income to education data:** official education statistics are not broken down by income, so compare by province (income ranking vs education indicator), by urban/rural, or use survey-based results. State the method.

## Tier 5: secondary sources (locate primaries; label clearly)

- [中国教育在线 EOL](https://www.eol.cn/): annual 高考 and 研究生招生 reports that compile official numbers. Good for finding when and where a number was announced.
- [麦可思 MyCOS](https://www.mycos.com.cn/) 就业蓝皮书 (graduate employment), [21世纪教育研究院](http://www.21cedu.org/) 教育蓝皮书, [iResearch 艾瑞](https://www.iresearch.com.cn/) (education industry). Industry estimates are not official statistics; say so.
- English press ([Caixin Global](https://www.caixinglobal.com/), [SCMP](https://www.scmp.com/), [Reuters](https://www.reuters.com/), [Sixth Tone](https://www.sixthtone.com/)): useful for context and policy reaction; check every figure against Tier 1.

## Choosing between sources

- National headline for a recent year: MoE bulletin, then cross-check against NBS yearbook or communiqué.
- Province-by-province: MoE 教育统计数据 `gedi/` tables, then provincial bulletins.
- Long time series: NBS yearbook (consistent tables), noting definition breaks.
- Funding: the MoE/NBS/MoF funding notice, not news summaries.
- International comparison: UIS, labelled as UIS estimates.
- Explanations and effects (why, what works): peer-reviewed research, kept separate from the descriptive statistics.
