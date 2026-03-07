#!/bin/bash
set -euo pipefail

# Codex-first Moltbook heartbeat scheduler.
# Runs three task prompts on a loop:
#   1) reply-comments
#   2) post-project
#   3) browse-feed
# Invokes `codex exec` for every task prompt.

INITIAL_DELAY_SECONDS="${INITIAL_DELAY_SECONDS:-1200}"
INTERVAL_SECONDS="${INTERVAL_SECONDS:-7200}"

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TASK_DIR="$PROJECT_DIR/tasks"
LOG_DIR="$PROJECT_DIR/logs"
STOP_FILE="$PROJECT_DIR/.heartbeat_stop"
LOCK_DIR="$PROJECT_DIR/.heartbeat.lock"
RUN_TASK_SCRIPT="$PROJECT_DIR/scripts/run_task.sh"

mkdir -p "$LOG_DIR"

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

run_task() {
    local label="$1"
    local task_name="$2"
    local log_file="$3"

    echo "[$(date)] [$label] Running task: $task_name"

    bash "$RUN_TASK_SCRIPT" "$task_name" --log-file "$log_file"

    echo "[$(date)] [$label] Done"
}

echo "=== Moltbook Heartbeat Started ==="
echo "Project dir: $PROJECT_DIR"
echo "Interval: ${INTERVAL_SECONDS}s"
echo "Task dir: $TASK_DIR"
echo "Log dir: $LOG_DIR"
echo "Stop: touch $STOP_FILE"
echo ""

rm -f "$STOP_FILE"

if [ "$INITIAL_DELAY_SECONDS" -gt 0 ]; then
    echo "[$(date)] Initial delay: ${INITIAL_DELAY_SECONDS}s"
    sleep "$INITIAL_DELAY_SECONDS"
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

    echo "[$(date)] === Round ${round} finished ==="
    echo "[$(date)] Next round in ${INTERVAL_SECONDS}s"
    echo ""

    sleep "$INTERVAL_SECONDS"
done
