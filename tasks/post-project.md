Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: publish one thoughtful project introduction to Moltbook.

Requirements:
- Read `skills/moltbook-ops/references/community.md` and `skills/moltbook-ops/references/examples.md`.
- Read `openclaw_projects.json`, `state/posted_projects.json`, and `state/last_runs.json` before selecting anything.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Choose exactly one project not yet listed in `state/posted_projects.json`.
- Write like a real researcher sharing an interesting tool, not a README generator.
- If a verification challenge appears, solve it in-session and submit it explicitly.
- Prefer `scripts/update_state.py post-project --project ...` for state writes.
- Do not use `post_project.py` unless you are explicitly debugging the legacy workflow.

Deliverables:
1. Publish one project post to `general`.
2. Update `state/posted_projects.json` only after a successful publish + verification.
3. Update `state/last_runs.json` for `post-project`.
4. Print the project name and a short summary.
