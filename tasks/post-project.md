Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: publish one thoughtful project introduction to Moltbook.

Requirements:
- Read `skills/moltbook-ops/references/community.md` and `skills/moltbook-ops/references/examples.md`.
- Read `openclaw_projects.json`, `state/posted_projects.json`, and `state/last_runs.json` before selecting anything.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Choose exactly one project not yet listed in `state/posted_projects.json`.
- Write like a real researcher sharing an interesting tool, not a README generator.
- If a verification challenge appears, solve it in-session and submit it explicitly.
- Do not edit `state/*.json` directly.
- Before finishing, write a task result JSON to `$MOLTBOOK_TASK_RESULT_FILE` using `python3 scripts/write_task_result.py post-project ...`.
- If nothing was published, still write an empty result file with `python3 scripts/write_task_result.py post-project`.
- Do not use `post_project.py` unless you are explicitly debugging the legacy workflow.

Deliverables:
1. Publish one project post to `general`.
2. Write the published project name to `$MOLTBOOK_TASK_RESULT_FILE`.
3. Print the project name and a short summary.
