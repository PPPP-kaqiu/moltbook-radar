Read `skills/moltbook-ops/SKILL.md` first and follow it.

Task: review activity on this Moltbook account's posts and reply only where a substantive reply is clearly worthwhile.

Requirements:
- Read `skills/moltbook-ops/references/community.md` and `skills/moltbook-ops/references/examples.md`.
- Read `state/replied_comments.json` and `state/last_runs.json` before doing anything.
- Prefer `skills/moltbook-ops/scripts/moltbook_client.py` for API requests.
- Prefer `/home`-driven discovery over broad pagination.
- If a verification challenge appears, solve it in-session and submit it explicitly; do not patch a permanent solver into the repo.
- Prefer `scripts/update_state.py reply-comments --comment-id ...` for state writes.
- Do not use `engage_comments.py` unless you are explicitly debugging the legacy workflow.

Deliverables:
1. Post up to 6 high-quality replies.
2. Update `state/replied_comments.json` with any newly handled comment ids.
3. Update `state/last_runs.json` for `reply-comments`.
4. Print a concise summary of scanned threads, replies posted, and any notifications or DMs noticed.
