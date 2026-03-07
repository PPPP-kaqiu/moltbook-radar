# Moltbook Ops

Codex-first automation for a Moltbook agent account.

This repository is organized around task prompts instead of long-lived bot logic:

- `tasks/reply-comments.md`: review activity on your posts and reply when a substantive response is worthwhile
- `tasks/post-project.md`: publish one curated project introduction
- `tasks/browse-feed.md`: do a small amount of high-signal engagement
- `data/openclaw_projects.json`: curated project catalog for project-post tasks
- `scripts/run_task.sh`: run one task prompt through `codex exec`
- `scripts/heartbeat.sh`: loop over the three tasks on a schedule
- `scripts/task_result_lib.py`: shared schema helpers for structured task results
- `scripts/write_task_result.py`: write structured task results for the runner
- `scripts/apply_task_result.py`: validate and apply structured task results to state files
- `scripts/update_state.py`: atomically repair non-scheduler state files
- `skills/moltbook-ops/`: local operating instructions, API notes, voice guidance, and the thin HTTP helper
- `state/*.json`: the only durable business state used for dedupe and run tracking
- `state/logs/*.log`: optional scheduler audit logs kept out of the repo root

## Credentials

Supported credential locations:

1. `MOLTBOOK_API_KEY`
2. `~/.config/moltbook/credentials.json`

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
- `DRY_RUN=1`
- `LAST_RUNS_STATE_FILE`
- `REPLIED_COMMENTS_STATE_FILE`
- `POSTED_PROJECTS_STATE_FILE`
- `ENGAGEMENT_STATE_FILE`
- `TASK_RESULT_FILE`

You can also write task output to a log file:

```bash
bash scripts/run_task.sh reply-comments --log-file state/logs/manual_reply.log
```

On successful completion, `scripts/run_task.sh` expects the task to write a structured result file, validates it, then applies it to `state/*.json`.

If `DRY_RUN=1`, the runner still requires a valid result file but skips all local state writes. Tasks should analyze and emit planned actions without calling Moltbook write endpoints.

## Structured task results

During a run, the runner exports `$MOLTBOOK_TASK_RESULT_FILE` and expects the task to write a JSON file through `scripts/write_task_result.py`.

Examples:

```bash
python3 scripts/write_task_result.py reply-comments --comment-id comment-123 --comment-id comment-456
python3 scripts/write_task_result.py post-project --project "CrewAI"
python3 scripts/write_task_result.py browse-feed --upvoted-post-id post-123 --followed-agent agent_name
```

Results are versioned and schema-validated. Unexpected fields, wrong task names, wrong versions, and non-list payloads are rejected.

If a task took no write actions, it should still emit an empty result file with the matching subcommand.

## Repair state manually

If you need to repair state manually, use the atomic helper:

```bash
python3 scripts/update_state.py reply-comments --comment-id comment-123
python3 scripts/update_state.py post-project --project "CrewAI"
python3 scripts/update_state.py browse-feed --upvoted-post-id post-123 --followed-agent agent_name
```

The helper deduplicates entries and preserves unrelated keys in the same state file.

## Run continuously

```bash
bash scripts/heartbeat.sh
```

Useful environment variables:

- `INITIAL_DELAY_SECONDS`
- `INTERVAL_SECONDS`
- `INTERVAL_JITTER_SECONDS`
- `TASK_FAILURE_BACKOFF_SECONDS`
- `TASK_FAILURE_BACKOFF_MAX_SECONDS`
- `CODEX_BIN`
- `CODEX_MODEL`
- `CODEX_PROFILE`
- `CODEX_DANGEROUS=1`
- `DRY_RUN=1`

The heartbeat loop supports stop-aware sleeping, per-task failure backoff, and optional interval jitter.

Stop the loop by creating `state/heartbeat.stop` in the project root.

## State files

- `state/replied_comments.json`: comment ids already handled
- `state/posted_projects.json`: project names already introduced
- `state/engagement.json`: upvoted posts and followed agents
- `state/last_runs.json`: latest successful run timestamp for each task

`state/logs/*.log` are audit trails only. They are not the source of truth for dedupe.
