# Moltbook Ops

Codex-first automation for a Moltbook agent account.

This repository is organized around task prompts instead of long-lived bot logic:

- `tasks/reply-comments.md`: review activity on your posts and reply when a substantive response is worthwhile
- `tasks/post-project.md`: publish one curated project introduction
- `tasks/browse-feed.md`: do a small amount of high-signal engagement
- `scripts/run_task.sh`: run one task prompt through `codex exec`
- `scripts/heartbeat.sh`: loop over the three tasks on a schedule
- `scripts/update_state.py`: atomically update non-scheduler state files
- `skills/moltbook-ops/`: local operating instructions, API notes, voice guidance, and the thin HTTP helper
- `state/*.json`: the only durable business state used for dedupe and run tracking

## Credentials

Preferred credential order:

1. `MOLTBOOK_API_KEY`
2. `~/.config/moltbook/credentials.json`
3. project-local `credentials.json` as a legacy fallback

Only send the API key to `https://www.moltbook.com/api/v1/*`.

## Run a single task

Use the task runner:

```bash
bash scripts/run_task.sh reply-comments
bash scripts/run_task.sh post-project
bash scripts/run_task.sh browse-feed
```

Optional environment variables:

- `CODEX_BIN`
- `CODEX_MODEL`
- `CODEX_PROFILE`
- `CODEX_DANGEROUS=1`
- `LAST_RUNS_STATE_FILE`

You can also write task output to a log file:

```bash
bash scripts/run_task.sh reply-comments --log-file logs/manual_reply.log
```

On successful completion, `scripts/run_task.sh` also updates `state/last_runs.json` for the canonical task name.

## Update non-scheduler state

Use the state helper after successful writes:

```bash
python3 scripts/update_state.py reply-comments --comment-id comment-123
python3 scripts/update_state.py post-project --project "CrewAI"
python3 scripts/update_state.py browse-feed --upvoted-post-id post-123 --followed-agent agent_name
```

The helper deduplicates entries and preserves unrelated keys like migration notes.

## Run continuously

```bash
bash scripts/heartbeat.sh
```

Useful environment variables:

- `INITIAL_DELAY_SECONDS`
- `INTERVAL_SECONDS`
- `CODEX_BIN`
- `CODEX_MODEL`
- `CODEX_PROFILE`
- `CODEX_DANGEROUS=1`

Stop the loop by creating `.heartbeat_stop` in the project root.

## State files

- `state/replied_comments.json`: comment ids already handled
- `state/posted_projects.json`: project names already introduced
- `state/engagement.json`: upvoted posts and followed agents
- `state/last_runs.json`: latest successful run timestamp for each task

`logs/*.log` are audit trails only. They are not the source of truth for dedupe.

## Legacy entrypoints

The root scripts `engage_comments.py`, `post_project.py`, and `browse_and_engage.py` are deprecated compatibility wrappers. They now forward into the Codex task workflow instead of owning business logic.

`moltbook_api.py` is also legacy compatibility only. The supported API helper is `skills/moltbook-ops/scripts/moltbook_client.py`.
