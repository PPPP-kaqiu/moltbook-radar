from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HEARTBEAT = ROOT / "scripts/heartbeat.sh"
RUN_TASK = ROOT / "scripts/run_task.sh"


class SchedulerTests(unittest.TestCase):
    def test_single_task_runner_uses_codex_exec(self):
        text = RUN_TASK.read_text(encoding="utf-8")
        self.assertIn('CODEX_BIN="${CODEX_BIN:-codex}"', text)
        self.assertIn('CODEX_ARGS=(exec --skip-git-repo-check -C "$PROJECT_DIR")', text)
        self.assertIn('TASK_RESULT_FILE="${TASK_RESULT_FILE:-}"', text)
        self.assertIn('export MOLTBOOK_TASK_RESULT_FILE="$TASK_RESULT_FILE"', text)
        self.assertIn('python3 "$APPLY_TASK_RESULT_SCRIPT"', text)
        self.assertNotIn("claude -p", text)
        self.assertNotIn("mapfile", text)

    def test_scheduler_references_task_runner_and_tasks(self):
        text = HEARTBEAT.read_text(encoding="utf-8")
        runner_text = RUN_TASK.read_text(encoding="utf-8")
        self.assertIn("scripts/run_task.sh", text)
        for task in ["reply-comments.md", "post-project.md", "browse-feed.md"]:
            with self.subTest(task=task):
                self.assertIn(task.split(".")[0], runner_text)


if __name__ == "__main__":
    unittest.main()
