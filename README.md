# China Education Research: setup for Codex web

A skill for Codex: give it a research direction about education in mainland China, and it finds public data (Ministry of Education, National Bureau of Statistics, provincial bureaus, UNESCO, published research), reads sources in Chinese and English, extracts the figures, analyses them for your purpose, and writes a report in which every figure is cited.

Codex web (chatgpt.com/codex) uses skills only from a GitHub repository that your own Codex can reach. The skill is in `.agents/skills/china-education-research/`, and `AGENTS.md` tells Codex to use it. Set it up once (about 10 minutes); after that, every research task runs from the browser.

## 1. Make your own private copy

You need a free [GitHub](https://github.com) account.

1. On this repository's page, click **Use this template → Create a new repository**.
2. Choose your account, give it a name, select **Private**, and click **Create repository**.

Use the template rather than **Fork**: a fork of a public repository is always public, and Codex saves your reports and data into the repository. To get a newer version of the skill later, copy `.agents/skills/china-education-research/` from this repository into yours.

**Codex on a laptop instead of the web:** copy `.agents/skills/china-education-research/` into `C:\Users\<you>\.agents\skills\` (Windows) or `~/.agents/skills/` (macOS), then restart Codex. Older Codex versions use `.codex\skills\` instead.

## 2. Connect it to Codex web

1. Go to [Codex web](https://chatgpt.com/codex) and connect GitHub if asked, giving access to this repository.
2. Create an **environment** for the repository: Codex settings → **Environments** → **Create environment** → choose the repository.
3. In the environment settings:
   - **Setup script:** paste the contents of `codex-web-setup.sh` (optional; adds charts and PDF table support).
   - **Internet access** (agent internet access is **off by default**, and the skill needs it):
     - **Simplest:** turn on unrestricted internet access ("Enable all public internet access"). The skill opens many different government, university and research sites.
     - **Stricter:** turn on **limited** access with the package-manager preset, and add these **allowed domains**:
       ```
       moe.gov.cn, stats.gov.cn, gov.cn, edu.cn, api.uis.unesco.org, uis.unesco.org, databrowser.uis.unesco.org, api.worldbank.org, api.openalex.org, openalex.org, doi.org, api.crossref.org, cnki.net, wanfangdata.com.cn, ncpssd.cn, eol.cn, jyb.cn, unicef.cn, ceps.ruc.edu.cn, isss.pku.edu.cn
       ```
       For the companion-skill install, also allow `github.com` and `codeload.github.com`. Add each provincial site you need, e.g. `jw.beijing.gov.cn` and `edu.gd.gov.cn`. A parent domain may or may not cover its subdomains, so if a site is refused, add its full name.
4. Save.

## 3. Use it

In Codex web, choose your repository and environment, and start your message with **`find data ex`** (English) or **`找教育数据`** (Chinese), followed by your research direction. Use **Code** mode so Codex can save the results.

```
find data ex higher education access by province since 2015
找教育数据 广东省学前教育学位供给
```

1. **Questions first.** Codex asks about topic, level or age range, geography, years, income or other breakdowns, purpose and output. In Codex web they usually appear as a lettered menu: reply in the same task with your letters, e.g. `1B 2A 3C`, or in your own words. If you're not sure, choose "show me what data exists first".
2. **Data map.** It searches all public data in that direction in Chinese and English and files every source into categories (`data-map.md`, plus `data-map.csv` for Excel). It shows you the categories and asks which to analyse in depth; reply with letters again.
3. **Report.** It writes the report organised by category, with every figure cited, and checks it. Every citation and source name is a clickable link.

The results are in `research/<date>-<topic>/`: the report, `brief.md`, the data map, `sources.jsonl`, and the tables and data. Click **Create PR** and merge to keep them in your repository, or copy the report out.

## Companion skills (optional)

The skill works on its own. These skills make some outputs better; Codex checks for them and asks before installing any.

| Skill | What it adds | Source |
|---|---|---|
| `xlsx` | Formatted Excel workbooks with clickable source links | [anthropics/skills · xlsx](https://github.com/anthropics/skills/tree/main/skills/xlsx) (Apache-2.0) |
| `docx` | Word reports with tables, charts and real hyperlinks | [anthropics/skills · docx](https://github.com/anthropics/skills/tree/main/skills/docx) (Apache-2.0) |
| `pdf` | Reading tables in statistical bulletin PDFs | [openai/skills · pdf](https://github.com/openai/skills/tree/main/skills/.curated/pdf) (Apache-2.0) |
| `playwright` | A real browser for pages that need JavaScript (needs Node.js) | [openai/skills · playwright](https://github.com/openai/skills/tree/main/skills/.curated/playwright) (Apache-2.0) |

**Add them to your copy of this repository (once):** start a Codex web task in **Code** mode with:
```
Run python3 .agents/skills/china-education-research/scripts/companions.py install all --dest repo
```
then click **Create PR** and merge. They are saved in `.agents/skills/` next to this skill, so every later task has them. The environment needs internet access to `github.com` and `codeload.github.com` for this step.

**Codex on a laptop:** run `python scripts/companions.py check` and `python scripts/companions.py install all` from the skill folder (they install to `~/.codex/skills`).

## Limits in Codex web

- **Overseas servers.** Codex cloud runs outside mainland China. Some Chinese government sites are slow or refuse overseas connections. The skill then uses a cross-check source and lists what it couldn't reach. For work that depends on blocked sites, use Codex on a laptop in mainland China (see the local package `China Education Research Skill.zip`).
- **No browser.** Codex web can't open pages in a browser as a visitor, so sites that refuse scripts (data.stats.gov.cn, the gov.cn policy library, MoE press conferences) stay unavailable. The skill never tries to get around a block.
- **Images.** The National Bureau of Statistics yearbook publishes its education tables as images. Codex web can usually view a downloaded image; spot-check any transcribed numbers.
- **Updating the skill.** Replace `.agents/skills/china-education-research/` in the repository with a newer version and commit. Companion skills are updated the same way: delete their folders and run the install task again.
