# China Education Research: setup for Codex web

A skill for Codex: give it a research direction about education in mainland China, and it finds public data (Ministry of Education, National Bureau of Statistics, provincial bureaus, UNESCO, published research), reads sources in Chinese and English, extracts the figures, analyses them for your purpose, and writes a report in which every figure is cited.

Codex web (chatgpt.com/codex) uses skills only from a GitHub repository that your own Codex can reach. The skill is in `.agents/skills/china-education-research/`, and `AGENTS.md` tells Codex to use it. Set it up once (about 10 minutes); after that, every research task runs from the browser.

## 1. Make your own private copy

You need a free GitHub account (https://github.com).

1. On this repository's page, click **Use this template → Create a new repository**.
2. Choose your account, give it a name, select **Private**, and click **Create repository**.

Use the template rather than **Fork**: a fork of a public repository is always public, and Codex saves your reports and data into the repository. To get a newer version of the skill later, copy `.agents/skills/china-education-research/` from this repository into yours.

**Codex on a laptop instead of the web:** copy `.agents/skills/china-education-research/` into `C:\Users\<you>\.agents\skills\` (Windows) or `~/.agents/skills/` (macOS), then restart Codex. Older Codex versions use `.codex\skills\` instead.

## 2. Connect it to Codex web

1. Go to https://chatgpt.com/codex and connect GitHub if asked, giving access to this repository.
2. Create an **environment** for the repository: Codex settings → **Environments** → **Create environment** → choose the repository.
3. In the environment settings:
   - **Setup script:** paste the contents of `codex-web-setup.sh` (optional; adds charts and PDF table support).
   - **Internet access** (agent internet access is **off by default**, and the skill needs it):
     - **Simplest:** turn on unrestricted internet access ("Enable all public internet access"). The skill opens many different government, university and research sites.
     - **Stricter:** turn on **limited** access with the package-manager preset, and add these **allowed domains**:
       ```
       moe.gov.cn, stats.gov.cn, gov.cn, edu.cn, api.uis.unesco.org, uis.unesco.org, databrowser.uis.unesco.org, api.worldbank.org, api.openalex.org, openalex.org, doi.org, api.crossref.org, cnki.net, wanfangdata.com.cn, ncpssd.cn, eol.cn, jyb.cn, unicef.cn, ceps.ruc.edu.cn, isss.pku.edu.cn
       ```
       Add each provincial site you need, e.g. `jw.beijing.gov.cn` and `edu.gd.gov.cn`. A parent domain may or may not cover its subdomains, so if a site is refused, add its full name.
4. Save.

## 3. Use it

In Codex web, choose this repository and environment, and type a request in **Ask** or **Code** mode. Code mode lets Codex save the report and data into the repository. Examples:

- `Use $china-education-research: how has the higher education gross enrolment ratio changed since 2015, and how does China compare with South Korea? Data brief in English for a leadership meeting.`
- `用 $china-education-research：广东省近五年学前教育学位供给与在园幼儿变化，做一页中文简报。`

When the task finishes, open the changes Codex made (`research/<date>-<topic>/`): the report, `brief.md`, `sources.jsonl` (every source with its retrieval date), and the tables and data as CSVs that open in Excel. Click **Create PR** and merge it to keep the results in the repository, or simply copy the report out.

## Limits in Codex web

- **Overseas servers.** Codex cloud runs outside mainland China. Some Chinese government sites are slow or refuse overseas connections. The skill then uses a cross-check source and lists what it couldn't reach. For work that depends on blocked sites, use Codex on a laptop in mainland China (see the local package `China Education Research Skill.zip`).
- **No browser.** Codex web can't open pages in a browser as a visitor, so sites that refuse scripts (data.stats.gov.cn, the gov.cn policy library, MoE press conferences) stay unavailable. The skill never tries to get around a block.
- **Images.** The National Bureau of Statistics yearbook publishes its education tables as images. Codex web can usually view a downloaded image; spot-check any transcribed numbers.
- **Updating the skill.** Replace `.agents/skills/china-education-research/` in the repository with a newer version and commit.
