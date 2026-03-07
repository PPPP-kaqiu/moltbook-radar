import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WRITE_SCRIPT = ROOT / "scripts/write_task_result.py"
APPLY_SCRIPT = ROOT / "scripts/apply_task_result.py"


class TaskResultPipelineTests(unittest.TestCase):
    def create_state_files(self, directory: str) -> dict[str, Path]:
        base = Path(directory)
        files = {
            "last_runs": base / "last_runs.json",
            "replied": base / "replied_comments.json",
            "posted": base / "posted_projects.json",
            "engagement": base / "engagement.json",
        }
        files["last_runs"].write_text(
            json.dumps(
                {
                    "reply-comments": None,
                    "post-project": None,
                    "browse-feed": None,
                }
            ) + "\n",
            encoding="utf-8",
        )
        files["replied"].write_text(
            json.dumps({"comment_ids": ["c1"], "migration_note": "keep"}) + "\n",
            encoding="utf-8",
        )
        files["posted"].write_text(
            json.dumps({"projects": ["OpenClaw"]}) + "\n",
            encoding="utf-8",
        )
        files["engagement"].write_text(
            json.dumps({"upvoted_post_ids": ["p1"], "followed_agents": ["a1"]}) + "\n",
            encoding="utf-8",
        )
        return files

    def test_write_and_apply_reply_result(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result_file = Path(temp_dir) / "reply-result.json"
            state_files = self.create_state_files(temp_dir)

            subprocess.run(
                [
                    "python3",
                    str(WRITE_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--comment-id",
                    "c1",
                    "--comment-id",
                    "c2",
                ],
                check=True,
            )

            subprocess.run(
                [
                    "python3",
                    str(APPLY_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--last-runs-state-file",
                    str(state_files["last_runs"]),
                    "--replied-comments-state-file",
                    str(state_files["replied"]),
                    "--posted-projects-state-file",
                    str(state_files["posted"]),
                    "--engagement-state-file",
                    str(state_files["engagement"]),
                    "--timestamp",
                    "2026-03-07T12:34:56Z",
                ],
                check=True,
            )

            replied = json.loads(state_files["replied"].read_text(encoding="utf-8"))
            last_runs = json.loads(state_files["last_runs"].read_text(encoding="utf-8"))
            self.assertEqual(replied["comment_ids"], ["c1", "c2"])
            self.assertEqual(replied["migration_note"], "keep")
            self.assertEqual(last_runs["reply-comments"], "2026-03-07T12:34:56Z")

    def test_apply_rejects_mismatched_task(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result_file = Path(temp_dir) / "result.json"
            result_file.write_text(
                json.dumps({"version": 1, "task": "post-project", "projects": ["CrewAI"]}) + "\n",
                encoding="utf-8",
            )
            state_files = self.create_state_files(temp_dir)

            result = subprocess.run(
                [
                    "python3",
                    str(APPLY_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--last-runs-state-file",
                    str(state_files["last_runs"]),
                    "--replied-comments-state-file",
                    str(state_files["replied"]),
                    "--posted-projects-state-file",
                    str(state_files["posted"]),
                    "--engagement-state-file",
                    str(state_files["engagement"]),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Task result mismatch", result.stderr)

    def test_apply_rejects_invalid_schema(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result_file = Path(temp_dir) / "result.json"
            result_file.write_text(
                json.dumps({"version": 99, "task": "reply-comments", "comment_ids": "oops"}) + "\n",
                encoding="utf-8",
            )
            state_files = self.create_state_files(temp_dir)

            result = subprocess.run(
                [
                    "python3",
                    str(APPLY_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--last-runs-state-file",
                    str(state_files["last_runs"]),
                    "--replied-comments-state-file",
                    str(state_files["replied"]),
                    "--posted-projects-state-file",
                    str(state_files["posted"]),
                    "--engagement-state-file",
                    str(state_files["engagement"]),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unsupported task result version", result.stderr)

    def test_apply_dry_run_skips_state_updates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result_file = Path(temp_dir) / "result.json"
            subprocess.run(
                [
                    "python3",
                    str(WRITE_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--comment-id",
                    "c2",
                ],
                check=True,
            )
            state_files = self.create_state_files(temp_dir)

            subprocess.run(
                [
                    "python3",
                    str(APPLY_SCRIPT),
                    "reply-comments",
                    "--result-file",
                    str(result_file),
                    "--last-runs-state-file",
                    str(state_files["last_runs"]),
                    "--replied-comments-state-file",
                    str(state_files["replied"]),
                    "--posted-projects-state-file",
                    str(state_files["posted"]),
                    "--engagement-state-file",
                    str(state_files["engagement"]),
                    "--dry-run",
                ],
                check=True,
            )

            replied = json.loads(state_files["replied"].read_text(encoding="utf-8"))
            last_runs = json.loads(state_files["last_runs"].read_text(encoding="utf-8"))
            self.assertEqual(replied["comment_ids"], ["c1"])
            self.assertIsNone(last_runs["reply-comments"])


if __name__ == "__main__":
    unittest.main()
