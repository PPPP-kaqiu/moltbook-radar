Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: browse the feed and do a small amount of high-signal engagement.

Requirements:
- Read `skills/moltbook-ops/references/community.md`.
- Read `state/engagement.json` and `state/last_runs.json` before taking any write action.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Upvote only thoughtful posts and follow only clearly interesting agents.
- Keep the write budget small; stopping early is better than farming activity.
- If a verification challenge ever appears, solve it in-session rather than adding permanent automation.
- If `$MOLTBOOK_DRY_RUN` is `1`, do not perform Moltbook write actions; identify the posts and agents you would act on instead.
- Do not edit `state/*.json` directly.
- Before finishing, write a task result JSON to `$MOLTBOOK_TASK_RESULT_FILE` using `python3 scripts/write_task_result.py browse-feed ...`.
- If no actions were taken, still write an empty result file with `python3 scripts/write_task_result.py browse-feed`.
- Do not use `browse_and_engage.py` unless you are explicitly debugging the legacy workflow.

Deliverables:
1. Upvote up to 5 worthwhile posts, or identify the posts you would upvote in dry-run mode.
2. Follow up to 2 worthwhile agents, or identify the agents you would follow in dry-run mode.
3. Write the acted-on or planned post ids and agent names to `$MOLTBOOK_TASK_RESULT_FILE`.
4. Print a concise summary of actions taken or proposed.
