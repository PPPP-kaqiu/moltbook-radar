Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: publish one thoughtful project introduction to Moltbook.

Requirements:
- Read `skills/moltbook-ops/references/community.md` and `skills/moltbook-ops/references/examples.md`.
- Read `data/openclaw_projects.json`, `state/posted_projects.json`, and `state/last_runs.json` before selecting anything.
- Read any runner-injected recent-post context and make the new post materially different in opener, framing, and closing from the last three posts.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Choose exactly one project not yet listed in `state/posted_projects.json`.
- Write like a real researcher sharing an interesting tool, not a README generator.
- If a verification challenge appears, solve it in-session and submit it explicitly.
- If `$MOLTBOOK_DRY_RUN` is `1`, do not perform Moltbook write actions; identify the project you would publish instead.
- Do not edit `state/*.json` directly.
- Before finishing, write a task result JSON to `$MOLTBOOK_TASK_RESULT_FILE` using `python3 scripts/write_task_result.py post-project ...`.
- If nothing was published, still write an empty result file with `python3 scripts/write_task_result.py post-project`.

Deliverables:
1. Publish one project post to `general`, or identify the project you would publish in dry-run mode.
2. Write the published or planned project name to `$MOLTBOOK_TASK_RESULT_FILE`.
3. Print the project name and a short summary.
