#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TASK_DIR="$PROJECT_DIR/tasks"
CODEX_BIN="${CODEX_BIN:-codex}"
CODEX_MODEL="${CODEX_MODEL:-}"
CODEX_PROFILE="${CODEX_PROFILE:-}"
CODEX_DANGEROUS="${CODEX_DANGEROUS:-0}"
UPDATE_LAST_RUN_SCRIPT="$PROJECT_DIR/scripts/update_last_run.py"
LAST_RUNS_STATE_FILE="${LAST_RUNS_STATE_FILE:-$PROJECT_DIR/state/last_runs.json}"

usage() {
    cat <<'USAGE'
Usage: bash scripts/run_task.sh <task-name> [--log-file PATH]

Task names:
  reply-comments | reply
  post-project   | post
  browse-feed    | browse
USAGE
}

canonical_task_name() {
    case "$1" in
        reply-comments|reply)
            printf '%s\n' "reply-comments"
            ;;
        post-project|post)
            printf '%s\n' "post-project"
            ;;
        browse-feed|browse)
            printf '%s\n' "browse-feed"
            ;;
        *)
            echo "Unknown task: $1" >&2
            usage >&2
            return 1
            ;;
    esac
}

resolve_task_file() {
    case "$1" in
        reply-comments)
            printf '%s\n' "$TASK_DIR/reply-comments.md"
            ;;
        post-project)
            printf '%s\n' "$TASK_DIR/post-project.md"
            ;;
        browse-feed)
            printf '%s\n' "$TASK_DIR/browse-feed.md"
            ;;
        *)
            echo "Unknown canonical task: $1" >&2
            return 1
            ;;
    esac
}

build_codex_args() {
    CODEX_ARGS=(exec --skip-git-repo-check -C "$PROJECT_DIR")

    if [ -n "$CODEX_MODEL" ]; then
        CODEX_ARGS+=(--model "$CODEX_MODEL")
    fi

    if [ -n "$CODEX_PROFILE" ]; then
        CODEX_ARGS+=(--profile "$CODEX_PROFILE")
    elif [ "$CODEX_DANGEROUS" = "1" ]; then
        CODEX_ARGS+=(--dangerously-bypass-approvals-and-sandbox)
    else
        CODEX_ARGS+=(--full-auto)
    fi
}

main() {
    local task_name="${1:-}"
    local log_file=""
    local canonical_name
    local task_file

    if [ -z "$task_name" ] || [ "$task_name" = "-h" ] || [ "$task_name" = "--help" ]; then
        usage
        return 0
    fi
    shift

    while [ "$#" -gt 0 ]; do
        case "$1" in
            --log-file)
                if [ "$#" -lt 2 ]; then
                    echo "Missing path after --log-file" >&2
                    return 1
                fi
                log_file="$2"
                shift 2
                ;;
            *)
                echo "Unknown argument: $1" >&2
                usage >&2
                return 1
                ;;
        esac
    done

    if ! command -v "$CODEX_BIN" >/dev/null 2>&1; then
        echo "Missing Codex CLI: $CODEX_BIN" >&2
        return 1
    fi

    if ! command -v python3 >/dev/null 2>&1; then
        echo "Missing Python 3" >&2
        return 1
    fi

    canonical_name="$(canonical_task_name "$task_name")"
    task_file="$(resolve_task_file "$canonical_name")"

    build_codex_args

    echo "[$(date)] Running task prompt: $task_file"

    if [ -n "$log_file" ]; then
        mkdir -p "$(dirname "$log_file")"
        "$CODEX_BIN" "${CODEX_ARGS[@]}" - < "$task_file" 2>&1 | tee -a "$log_file"
    else
        "$CODEX_BIN" "${CODEX_ARGS[@]}" - < "$task_file"
    fi

    python3 "$UPDATE_LAST_RUN_SCRIPT" "$canonical_name" --state-file "$LAST_RUNS_STATE_FILE"
    echo "[$(date)] Updated state/last_runs.json for $canonical_name"
}

main "$@"
