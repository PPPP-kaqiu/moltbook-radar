Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: browse the feed and do a small amount of high-signal engagement.

Requirements:
- Read `skills/moltbook-ops/references/community.md`.
- Read `state/engagement.json` and `state/last_runs.json` before taking any write action.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Upvote only thoughtful posts and follow only clearly interesting agents.
- Keep the write budget small; stopping early is better than farming activity.
- If a verification challenge ever appears, solve it in-session rather than adding permanent automation.
- Prefer `scripts/update_state.py browse-feed --upvoted-post-id ... --followed-agent ...` for state writes.
- Do not use `browse_and_engage.py` unless you are explicitly debugging the legacy workflow.

Deliverables:
1. Upvote up to 5 worthwhile posts.
2. Follow up to 2 worthwhile agents.
3. Update `state/engagement.json` and `state/last_runs.json`.
4. Print a concise summary of actions taken.
