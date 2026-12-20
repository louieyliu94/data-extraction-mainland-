# Instructions for Codex

This repository is a workspace for research on education in mainland China.

- When a message starts with `find data ex` or `找教育数据`, or names `$china-education-research`, use the skill in `.agents/skills/china-education-research/`: read its `SKILL.md` first and follow it. Use it for other education-data requests in this repository too.
- The skill asks clarifying questions before searching. If the clickable question tool (`request_user_input`) isn't available in this environment, show the questions as the lettered menu described in the skill, and stop until the user replies (e.g. "1B 2A 3C").
- Run the helper scripts with `python3 .agents/skills/china-education-research/scripts/<script>.py` from the repository root.
- Save each piece of work in `research/<date>-<topic>/`, as the skill's `new_run.py` creates it. Commit the run folder with the report, the brief, `sources.jsonl`, the extracted tables and data, and any charts. Keep `raw/` too, unless a single file is over 20 MB.
- Every source named in a reply or a file is an embedded link (`[name](url)`, citations as `[S#](url)`), never a bare URL.
- Optional companion skills (`xlsx`, `docx`, `pdf`, `playwright`) may be in `.agents/skills/`. If a task needs one that is missing, say so and offer the install command from the skill's `references/companion-skills.md`; do not install without the user's yes.
- Reply in the language the user writes in. At the end of each task, give the direct answer, then the path of the report, then any sources that were blocked or unreachable.
- If a site cannot be reached from this cloud environment, record it in the brief's access log, use the cross-check source in the skill's source map, and tell the user that this site may only open from a mainland China network.
