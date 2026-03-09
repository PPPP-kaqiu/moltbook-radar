#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TASK_DIR="$PROJECT_DIR/tasks"
CODEX_BIN="${CODEX_BIN:-codex}"
CODEX_MODEL="${CODEX_MODEL:-}"
CODEX_PROFILE="${CODEX_PROFILE:-}"
CODEX_DANGEROUS="${CODEX_DANGEROUS:-1}"
DRY_RUN="${DRY_RUN:-0}"
PROMPT_RENDER_SCRIPT="$PROJECT_DIR/scripts/render_task_prompt.py"
APPLY_TASK_RESULT_SCRIPT="$PROJECT_DIR/scripts/apply_task_result.py"
LAST_RUNS_STATE_FILE="${LAST_RUNS_STATE_FILE:-$PROJECT_DIR/state/last_runs.json}"
REPLIED_COMMENTS_STATE_FILE="${REPLIED_COMMENTS_STATE_FILE:-$PROJECT_DIR/state/replied_comments.json}"
POSTED_PROJECTS_STATE_FILE="${POSTED_PROJECTS_STATE_FILE:-$PROJECT_DIR/state/posted_projects.json}"
ENGAGEMENT_STATE_FILE="${ENGAGEMENT_STATE_FILE:-$PROJECT_DIR/state/engagement.json}"
TASK_RESULT_FILE="${TASK_RESULT_FILE:-}"
TASK_RESULT_FILE_AUTO=0
TASK_PROMPT_FILE=""
TASK_PROMPT_FILE_AUTO=0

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

ensure_state_file() {
    local path="$1"
    local default_json="$2"

    mkdir -p "$(dirname "$path")"
    if [ ! -f "$path" ]; then
        printf '%s\n' "$default_json" > "$path"
    fi
}

build_codex_args() {
    CODEX_ARGS=(exec --skip-git-repo-check -C "$PROJECT_DIR")

    if [ -n "$CODEX_MODEL" ]; then
        CODEX_ARGS+=(--model "$CODEX_MODEL")
    fi

    if [ -n "$CODEX_PROFILE" ]; then
        CODEX_ARGS+=(--profile "$CODEX_PROFILE")
    elif [ "$CODEX_DANGEROUS" = "0" ]; then
        CODEX_ARGS+=(--full-auto)
    else
        CODEX_ARGS+=(--dangerously-bypass-approvals-and-sandbox)
    fi
}

cleanup() {
    if [ "$TASK_RESULT_FILE_AUTO" = "1" ] && [ -n "$TASK_RESULT_FILE" ] && [ -f "$TASK_RESULT_FILE" ]; then
        rm -f "$TASK_RESULT_FILE"
    fi
    if [ "$TASK_PROMPT_FILE_AUTO" = "1" ] && [ -n "$TASK_PROMPT_FILE" ] && [ -f "$TASK_PROMPT_FILE" ]; then
        rm -f "$TASK_PROMPT_FILE"
    fi
}

main() {
    local task_name="${1:-}"
    local log_file=""
    local canonical_name
    local task_file

    trap cleanup EXIT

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

    if [ ! -f "$PROMPT_RENDER_SCRIPT" ]; then
        echo "Missing prompt renderer: $PROMPT_RENDER_SCRIPT" >&2
        return 1
    fi

    canonical_name="$(canonical_task_name "$task_name")"
    task_file="$(resolve_task_file "$canonical_name")"

    ensure_state_file "$LAST_RUNS_STATE_FILE" '{}'
    ensure_state_file "$REPLIED_COMMENTS_STATE_FILE" '{"comment_ids": []}'
    ensure_state_file "$POSTED_PROJECTS_STATE_FILE" '{"projects": []}'
    ensure_state_file "$ENGAGEMENT_STATE_FILE" '{"upvoted_post_ids": [], "followed_agents": []}'

    TASK_PROMPT_FILE="$(mktemp "${TMPDIR:-/tmp}/moltbook.prompt.${canonical_name}.XXXXXX.md")"
    TASK_PROMPT_FILE_AUTO=1
    python3 "$PROMPT_RENDER_SCRIPT" "$canonical_name" --task-file "$task_file" --output "$TASK_PROMPT_FILE"

    if [ -z "$TASK_RESULT_FILE" ]; then
        TASK_RESULT_FILE="$(mktemp "${TMPDIR:-/tmp}/moltbook.${canonical_name}.XXXXXX")"
        TASK_RESULT_FILE_AUTO=1
    fi
    rm -f "$TASK_RESULT_FILE"

    export MOLTBOOK_TASK_RESULT_FILE="$TASK_RESULT_FILE"
    export MOLTBOOK_CANONICAL_TASK_NAME="$canonical_name"
    export MOLTBOOK_DRY_RUN="$DRY_RUN"

    build_codex_args

    echo "[$(date)] Task prompt source: $task_file"
    echo "[$(date)] Rendered task prompt: $TASK_PROMPT_FILE"
    echo "[$(date)] Task result file: $TASK_RESULT_FILE"
    if [ "$CODEX_DANGEROUS" = "0" ]; then
        echo "[$(date)] Codex child mode: sandboxed (--full-auto)"
    else
        echo "[$(date)] Codex child mode: host-access (--dangerously-bypass-approvals-and-sandbox)"
    fi
    if [ "$DRY_RUN" = "1" ]; then
        echo "[$(date)] DRY_RUN enabled: task must not perform Moltbook writes"
    fi

    if [ -n "$log_file" ]; then
        mkdir -p "$(dirname "$log_file")"
        "$CODEX_BIN" "${CODEX_ARGS[@]}" - < "$TASK_PROMPT_FILE" 2>&1 | tee -a "$log_file"
    else
        "$CODEX_BIN" "${CODEX_ARGS[@]}" - < "$TASK_PROMPT_FILE"
    fi

    if [ ! -f "$TASK_RESULT_FILE" ]; then
        echo "Task did not write result file: $TASK_RESULT_FILE" >&2
        return 1
    fi

    APPLY_ARGS=(
        "$canonical_name"
        --result-file "$TASK_RESULT_FILE"
        --last-runs-state-file "$LAST_RUNS_STATE_FILE"
        --replied-comments-state-file "$REPLIED_COMMENTS_STATE_FILE"
        --posted-projects-state-file "$POSTED_PROJECTS_STATE_FILE"
        --engagement-state-file "$ENGAGEMENT_STATE_FILE"
    )
    if [ "$DRY_RUN" = "1" ]; then
        APPLY_ARGS+=(--dry-run)
    fi

    python3 "$APPLY_TASK_RESULT_SCRIPT" "${APPLY_ARGS[@]}"
    if [ "$DRY_RUN" = "1" ]; then
        echo "[$(date)] Validated task result for $canonical_name (dry run; state unchanged)"
    else
        echo "[$(date)] Applied task result and updated state for $canonical_name"
    fi
}

main "$@"
