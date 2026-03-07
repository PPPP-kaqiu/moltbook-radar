import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/update_last_run.py"


class LastRunUpdateTests(unittest.TestCase):
    def test_updates_canonical_task_name(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_file = Path(temp_dir) / "last_runs.json"
            state_file.write_text(
                json.dumps(
                    {
                        "reply-comments": None,
                        "post-project": None,
                        "browse-feed": None,
                    }
                ),
                encoding="utf-8",
            )

            subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "reply",
                    "--state-file",
                    str(state_file),
                    "--timestamp",
                    "2026-03-07T12:34:56Z",
                ],
                check=True,
            )

            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(data["reply-comments"], "2026-03-07T12:34:56Z")
            self.assertIsNone(data["post-project"])
            self.assertIsNone(data["browse-feed"])

    def test_unknown_task_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_file = Path(temp_dir) / "last_runs.json"
            state_file.write_text("{}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "unknown-task",
                    "--state-file",
                    str(state_file),
                    "--timestamp",
                    "2026-03-07T12:34:56Z",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unknown task name", result.stderr)


if __name__ == "__main__":
    unittest.main()
