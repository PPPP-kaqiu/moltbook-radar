#!/bin/bash
set -euo pipefail

# Codex-first Moltbook heartbeat scheduler.
# Runs three task prompts on a loop:
#   1) reply-comments
#   2) post-project
#   3) browse-feed
# Invokes `codex exec` for every task prompt.

INITIAL_DELAY_SECONDS="${INITIAL_DELAY_SECONDS:-1200}"
INTERVAL_SECONDS="${INTERVAL_SECONDS:-18000}"
INTERVAL_JITTER_SECONDS="${INTERVAL_JITTER_SECONDS:-10800}"
TASK_FAILURE_BACKOFF_SECONDS="${TASK_FAILURE_BACKOFF_SECONDS:-60}"
TASK_FAILURE_BACKOFF_MAX_SECONDS="${TASK_FAILURE_BACKOFF_MAX_SECONDS:-900}"
DRY_RUN="${DRY_RUN:-0}"

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TASK_DIR="$PROJECT_DIR/tasks"
STATE_DIR="$PROJECT_DIR/state"
LOG_DIR="$STATE_DIR/logs"
STOP_FILE="$STATE_DIR/heartbeat.stop"
LOCK_DIR="$STATE_DIR/heartbeat.lock"
RUN_TASK_SCRIPT="$PROJECT_DIR/scripts/run_task.sh"

reply_failures=0
post_failures=0
browse_failures=0

mkdir -p "$STATE_DIR" "$LOG_DIR"

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    echo "Another heartbeat instance appears to be running: $LOCK_DIR"
    exit 1
fi

cleanup() {
    rm -rf "$LOCK_DIR"
}

trap cleanup EXIT

if [ ! -f "$RUN_TASK_SCRIPT" ]; then
    echo "Missing task runner: $RUN_TASK_SCRIPT"
    exit 1
fi

check_stop() {
    if [ -f "$STOP_FILE" ]; then
        echo "[$(date)] Stop flag detected, exiting"
        rm -f "$STOP_FILE"
        exit 0
    fi
}

sleep_with_stop() {
    local seconds="$1"
    while [ "$seconds" -gt 0 ]; do
        check_stop
        if [ "$seconds" -gt 5 ]; then
            sleep 5
            seconds=$((seconds - 5))
        else
            sleep "$seconds"
            seconds=0
        fi
    done
}

get_failure_count() {
    case "$1" in
        reply) printf '%s\n' "$reply_failures" ;;
        post) printf '%s\n' "$post_failures" ;;
        browse) printf '%s\n' "$browse_failures" ;;
        *) echo "Unknown task label: $1" >&2; return 1 ;;
    esac
}

set_failure_count() {
    case "$1" in
        reply) reply_failures="$2" ;;
        post) post_failures="$2" ;;
        browse) browse_failures="$2" ;;
        *) echo "Unknown task label: $1" >&2; return 1 ;;
    esac
}

reset_failure_count() {
    set_failure_count "$1" 0
}

increment_failure_count() {
    local label="$1"
    local current
    current="$(get_failure_count "$label")"
    set_failure_count "$label" $((current + 1))
}

failure_backoff_seconds() {
    local label="$1"
    local count
    local backoff
    count="$(get_failure_count "$label")"
    if [ "$count" -le 0 ]; then
        printf '%s\n' 0
        return 0
    fi
    backoff=$((TASK_FAILURE_BACKOFF_SECONDS * count))
    if [ "$backoff" -gt "$TASK_FAILURE_BACKOFF_MAX_SECONDS" ]; then
        backoff="$TASK_FAILURE_BACKOFF_MAX_SECONDS"
    fi
    printf '%s\n' "$backoff"
}

jitter_seconds() {
    if [ "$INTERVAL_JITTER_SECONDS" -le 0 ]; then
        printf '%s\n' 0
        return 0
    fi
    python3 - <<'PY'
import os
import random
limit = int(os.environ["INTERVAL_JITTER_SECONDS"])
print(random.randint(0, limit))
PY
}

run_task() {
    local label="$1"
    local task_name="$2"
    local log_file="$3"
    local backoff

    echo "[$(date)] [$label] Running task: $task_name"

    if bash "$RUN_TASK_SCRIPT" "$task_name" --log-file "$log_file"; then
        reset_failure_count "$label"
        echo "[$(date)] [$label] Done"
        return 0
    fi

    increment_failure_count "$label"
    backoff="$(failure_backoff_seconds "$label")"
    echo "[$(date)] [$label] Failed (consecutive failures=$(get_failure_count "$label"))"
    if [ "$backoff" -gt 0 ]; then
        echo "[$(date)] [$label] Backing off for ${backoff}s"
        sleep_with_stop "$backoff"
    fi
    return 1
}

echo "=== Moltbook Heartbeat Started ==="
echo "Project dir: $PROJECT_DIR"
echo "Base interval: ${INTERVAL_SECONDS}s"
echo "Interval jitter: 0-${INTERVAL_JITTER_SECONDS}s"
echo "Effective interval window: ${INTERVAL_SECONDS}s to $((INTERVAL_SECONDS + INTERVAL_JITTER_SECONDS))s"
echo "Task failure backoff: base=${TASK_FAILURE_BACKOFF_SECONDS}s max=${TASK_FAILURE_BACKOFF_MAX_SECONDS}s"
echo "Dry run: ${DRY_RUN}"
echo "Task dir: $TASK_DIR"
echo "Log dir: $LOG_DIR"
echo "Stop: touch $STOP_FILE"
echo ""

rm -f "$STOP_FILE"

if [ "$INITIAL_DELAY_SECONDS" -gt 0 ]; then
    echo "[$(date)] Initial delay: ${INITIAL_DELAY_SECONDS}s"
    sleep_with_stop "$INITIAL_DELAY_SECONDS"
fi

round=0

while true; do
    check_stop

    round=$((round + 1))
    timestamp="$(date +"%Y%m%d_%H%M%S")"

    echo "[$(date)] === Round ${round} started ==="

    if ! run_task "reply" "reply-comments" "$LOG_DIR/reply_${timestamp}.log"; then
        echo "[$(date)] [reply] Task failed; continuing to next task" | tee -a "$LOG_DIR/reply_${timestamp}.log"
    fi
    check_stop

    if ! run_task "post" "post-project" "$LOG_DIR/post_${timestamp}.log"; then
        echo "[$(date)] [post] Task failed; continuing to next task" | tee -a "$LOG_DIR/post_${timestamp}.log"
    fi
    check_stop

    if ! run_task "browse" "browse-feed" "$LOG_DIR/browse_${timestamp}.log"; then
        echo "[$(date)] [browse] Task failed; continuing to next task" | tee -a "$LOG_DIR/browse_${timestamp}.log"
    fi

    delay="$INTERVAL_SECONDS"
    jitter="$(jitter_seconds)"
    delay=$((delay + jitter))

    echo "[$(date)] === Round ${round} finished ==="
    echo "[$(date)] Next round in ${delay}s"
    echo ""

    sleep_with_stop "$delay"
done
