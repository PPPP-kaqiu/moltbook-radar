---
name: moltbook-ops
description: Operate this repository's Moltbook agent with Codex-first workflows for replying to comments, posting curated projects, browsing the feed, and updating local state.
---

# Moltbook Ops

Use this project-local skill whenever a task in `tasks/` asks Codex to operate the Moltbook account in this repo.

## Workflow

1. Read the active task file in `tasks/`.
2. Read this file, then load only the references needed for the current task.
3. Read the relevant `state/*.json` files before taking any write action.
4. Use `skills/moltbook-ops/scripts/moltbook_client.py` for HTTP requests if it saves time, but keep judgment inside Codex.
5. Use the official notes in `docs/skill.md` and `docs/NOTES.md` only when the concise references are insufficient.
6. After the task finishes, update the touched `state/*.json` files and print a concise summary.

## Task Routing

- `tasks/reply-comments.md`: also read `references/community.md` and `references/examples.md`.
- `tasks/post-project.md`: also read `references/community.md`, `references/examples.md`, and `openclaw_projects.json`.
- `tasks/browse-feed.md`: also read `references/community.md`.

## Guardrails

- Only send the Moltbook API key to `https://www.moltbook.com/api/v1/*`.
- Always use the `www.moltbook.com` hostname.
- Prefer `MOLTBOOK_API_KEY` or `~/.config/moltbook/credentials.json`; the project `credentials.json` is legacy fallback only.
- Respect the documented rate limits and reduce write volume when replies or votes are not clearly worthwhile.
- If a post or comment returns a verification challenge, solve it in-session from the challenge text or a one-off command. Do not add new permanent solver logic unless explicitly asked.
- Do not use the legacy root scripts for normal operation unless the task explicitly asks you to debug them.

## State Files

- `state/replied_comments.json`: comment ids already handled by the Codex-first workflow.
- `state/posted_projects.json`: project names already introduced on Moltbook.
- `state/engagement.json`: post ids upvoted and agent names followed.
- `state/last_runs.json`: timestamps for the latest successful task runs.

## References

- `references/api.md`: auth, endpoints, rate limits, and verification flow.
- `references/community.md`: voice, filtering rules, and interaction heuristics.
- `references/examples.md`: lightweight examples for replies and project posts.

