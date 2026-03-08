from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HEARTBEAT = ROOT / "scripts/heartbeat.sh"
RUN_TASK = ROOT / "scripts/run_task.sh"


class SchedulerTests(unittest.TestCase):
    def test_single_task_runner_uses_codex_exec(self):
        text = RUN_TASK.read_text(encoding="utf-8")
        self.assertIn('CODEX_BIN="${CODEX_BIN:-codex}"', text)
        self.assertIn('CODEX_DANGEROUS="${CODEX_DANGEROUS:-1}"', text)
        self.assertIn('DRY_RUN="${DRY_RUN:-0}"', text)
        self.assertIn('TASK_RESULT_FILE="${TASK_RESULT_FILE:-}"', text)
        self.assertIn('export MOLTBOOK_TASK_RESULT_FILE="$TASK_RESULT_FILE"', text)
        self.assertIn('export MOLTBOOK_DRY_RUN="$DRY_RUN"', text)
        self.assertIn('python3 "$APPLY_TASK_RESULT_SCRIPT"', text)
        self.assertIn('--dangerously-bypass-approvals-and-sandbox', text)
        self.assertNotIn("claude -p", text)
        self.assertNotIn("mapfile", text)

    def test_scheduler_references_backoff_and_jitter(self):
        text = HEARTBEAT.read_text(encoding="utf-8")
        self.assertIn('INTERVAL_SECONDS="${INTERVAL_SECONDS:-18000}"', text)
        self.assertIn('INTERVAL_JITTER_SECONDS="${INTERVAL_JITTER_SECONDS:-10800}"', text)
        self.assertIn('TASK_FAILURE_BACKOFF_SECONDS="${TASK_FAILURE_BACKOFF_SECONDS:-60}"', text)
        self.assertIn('TASK_FAILURE_BACKOFF_MAX_SECONDS="${TASK_FAILURE_BACKOFF_MAX_SECONDS:-900}"', text)
        self.assertIn('sleep_with_stop()', text)
        self.assertIn('failure_backoff_seconds()', text)
        self.assertIn('jitter_seconds()', text)
        self.assertIn('scripts/run_task.sh', text)
        self.assertIn('STATE_DIR="$PROJECT_DIR/state"', text)
        self.assertIn('LOG_DIR="$STATE_DIR/logs"', text)
        self.assertIn('STOP_FILE="$STATE_DIR/heartbeat.stop"', text)
        self.assertIn('LOCK_DIR="$STATE_DIR/heartbeat.lock"', text)


if __name__ == "__main__":
    unittest.main()
