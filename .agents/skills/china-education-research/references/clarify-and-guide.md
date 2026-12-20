# Clarifying questions and guided mode

Ask before searching, so that the search parameters are set by the user, not guessed. Ask in the user's language; the options below are bilingual so either half can be used.

## How to ask

**If the `request_user_input` tool is available, use it.** It shows the options as clickable choices. Ask at most 3 questions per call; give each 2–4 mutually exclusive options; put the recommended option first and add "(推荐)" or "(Recommended)" to its label; give each option a one-line description. The user can always type their own answer, so do not add an "Other" option.

**If the tool is not available** (for example in Codex web, in `codex exec`, or in Default mode without the feature enabled), show the same questions as a numbered menu with lettered options, then stop and wait for the reply:

```
请选择（回复如 "1B 2A 3C"，或直接写下你的要求）：
Please choose (reply e.g. "1B 2A 3C", or type your own answer):

1. 教育阶段 / Level
   A. 学前教育 3–6岁 Pre-primary (推荐 Recommended)
   B. 义务教育 6–15岁 Compulsory
   C. 高中阶段 15–18岁 Senior secondary
   D. 高等教育 18岁以上 Higher education
...
```

Do not start the research in the same turn as a menu. When the reply comes, read letters and free text together, restate the parameters in one line, and continue.

**Rounds.** Ask at most 2 rounds before searching (up to 3 questions each, or up to 6 in one menu). Skip any question the request already answers. If the user writes "直接开始 / just start / 你决定", use the recommended options, list them as assumptions in `brief.md`, and go.

**Checkpoint after mapping.** After the data map is built (SKILL.md step 3), show the categories found and ask one question: which categories to analyse in depth (multi-select if the tool allows it; otherwise "reply with the letters, e.g. A C D").

## Question bank

Choose the 3–6 questions that matter most for this request. Recommended defaults are marked ★.

### Q-theme 研究主题 What is the focus? (ask when the direction is broad)
- A. 规模与入学 Enrolment, schools and capacity (招生, 在校生, 学校数, 学位供给) ★ for broad requests
- B. 教师 Teachers (专任教师, 生师比, 学历, 职称, 编制)
- C. 经费与投入 Funding and spending (财政性教育经费, 生均经费, 家庭教育支出)
- D. 公平与群体 Equity and groups (城乡, 区域, 性别, 随迁子女, 留守儿童, 特殊教育, 民族地区)
- E. 质量与结果 Outcomes (巩固率, 毛入学率, 升学率, 高考, 毕业去向, 受教育年限)
- F. 政策与改革 Policy and reform (双减, 新高考, 职教改革, 教育强国规划)
- G. 民办与校外 Private schools and off-campus tutoring (民办教育, 校外培训)
- H. 国际化 International (留学生, 中外合作办学, international comparison)

### Q-level 教育阶段 / 年龄段 Level or age range
- A. 托育 0–3岁 Infant and toddler care
- B. 学前 3–6岁 Pre-primary
- C. 小学 6–12岁 Primary
- D. 初中 12–15岁 Junior secondary
- E. 高中阶段 15–18岁 Senior secondary (普通高中 + 中职)
- F. 高等教育 18–22岁 Undergraduate and vocational higher education
- G. 研究生与成人 22岁以上 Postgraduate and adult education
- H. 全学段 All levels ★ when the theme spans levels

Age ranges map to levels approximately. When the user gives an exact age band (e.g. "15–24岁"), record it, note that official education statistics are reported by level, and use population-by-age tables (NBS yearbook 2-8, census) when the age band itself matters.

### Q-geo 地理范围 Geography
- A. 全国 National ★
- B. 四大区域 Regions: 东部 / 中部 / 西部 / 东北 East, Central, West, Northeast
- C. 指定省份 Specific province(s) → ask which, or offer the user's likely provinces
- D. 指定城市或区县 City or county → ask which; warn that city/county data are patchier
- E. 城乡对比 Urban vs rural
- F. 全部31个省份对比 All 31 provinces compared
- G. 与其他国家对比 Compared with other countries (UNESCO data)

### Q-time 时间范围 Time range
- A. 最新一年 Latest available year
- B. 近5年 Last 5 years ★
- C. 近10年 Last 10 years
- D. 长期趋势 Long-run trend (since 1995/2000, where series exist)

### Q-ses 收入与社会经济 Income and socio-economic cut (ask when equity, spending or families are involved)
- A. 不需要 Not needed ★ unless the topic is equity or family spending
- B. 收入五等份 Household income quintiles (全国 / 城镇 / 农村)
- C. 按地区收入水平 Provinces grouped by per-capita disposable income
- D. 城乡 Urban vs rural households
- E. 家庭教育支出 Household spending on education

Explain once, briefly: official education statistics are not published by household income. Income cuts come from NBS household-survey tables (yearbook chapter 6: 6-2 national quintiles, 6-7 urban, 6-12 rural, 6-18 by province), from survey reports (CFPS, the Peking University China Institute for Educational Finance Research household survey CIEFR-HS), and from research papers. These are matched to education data by province or by survey, not person by person.

### Q-group 其他维度 Other breakdowns (multi-select if possible)
- A. 性别 Gender
- B. 公办/民办 Public vs private (民办)
- C. 随迁子女/留守儿童 Migrant and left-behind children
- D. 特殊教育 Special education
- E. 民族地区 Ethnic minority areas
- F. 学校类型 School type (e.g. 普通高中 vs 中职, 本科 vs 高职)
- G. 无 None ★

### Q-purpose 用途与读者 Purpose and audience
- A. 教学/课堂 Teaching or a class activity
- B. 内部汇报/决策 Internal briefing or decision ★
- C. 研究/论文 Research or academic writing
- D. 申请/提案 Proposal, grant or business case
- E. 对外发布 Public article or social media

### Q-output 输出形式 Output
- A. 数据简报 1–2页 Data brief ★
- B. 完整报告 Full report
- C. 数据地图（只列出有哪些数据）Data map only: what data exists, where, for which years
- D. 教学包 Teaching pack
- E. 数据表 Excel/CSV data file

### Q-lang 语言 Output language (ask only if unclear)
- A. 中文 ★ when the request is in Chinese
- B. English ★ when the request is in English
- C. 中英双语 Bilingual

## Guided mode: when the user is not sure

Trigger: the user writes "不确定 / 不知道 / 帮我选 / not sure / help me choose", or gives only a broad topic (e.g. "找教育数据 农村教育").

1. Ask **Q-theme**, **Q-level** and **Q-geo** in the first round. Offer as the first option "先帮我看看有哪些数据 Show me what data exists first".
2. If they choose "show me what exists": run a quick landscape scan (SKILL.md step 3, Quick depth: the standard sources for the theme), build the data map, and show its overview table. Then ask the second round using **real options taken from the map** (for example, the provinces or years that actually have data, and the indicators that were found).
3. Otherwise ask the second round: **Q-time**, plus **Q-ses** or **Q-group** if relevant, plus **Q-output**.
4. Restate the final parameters in one line, in the user's language, e.g. "参数：学前教育｜广东 vs 全国｜近5年｜收入：省级人均可支配收入｜输出：中文数据简报". Then start.
