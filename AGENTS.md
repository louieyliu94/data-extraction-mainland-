# Instructions for Codex

This repository is a workspace for research on education in mainland China.

- For any research request in this repository, use the `china-education-research` skill in `.agents/skills/china-education-research/`. Read its `SKILL.md` first and follow it.
- Run the helper scripts with `python3 .agents/skills/china-education-research/scripts/<script>.py` from the repository root.
- Save each piece of work in `research/<date>-<topic>/`, as the skill's `new_run.py` creates it. Commit the run folder with the report, the brief, `sources.jsonl`, the extracted tables and data, and any charts. Keep `raw/` too, unless a single file is over 20 MB.
- Reply in the language the user writes in. At the end of each task, give the direct answer, then the path of the report, then any sources that were blocked or unreachable.
- If a site cannot be reached from this cloud environment, record it in the brief's access log, use the cross-check source in the skill's source map, and tell the user that this site may only open from a mainland China network.
