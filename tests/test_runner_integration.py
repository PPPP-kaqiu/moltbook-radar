import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
RUN_TASK = ROOT / "scripts/run_task.sh"


class RunnerIntegrationTests(unittest.TestCase):
    def write_fake_codex(self, path: Path, exit_code: int) -> None:
        path.write_text(
            f"#!/bin/bash\ncat >/dev/null\nexit {exit_code}\n",
            encoding="utf-8",
        )
        path.chmod(0o755)

    def create_last_runs_file(self, directory: str) -> Path:
        state_file = Path(directory) / "last_runs.json"
        state_file.write_text(
            json.dumps(
                {
                    "reply-comments": None,
                    "post-project": None,
                    "browse-feed": None,
                }
            )
            + "\n",
            encoding="utf-8",
        )
        return state_file

    def test_run_task_updates_last_runs_on_success(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(fake_codex, 0)
            state_file = self.create_last_runs_file(temp_dir)

            env = os.environ.copy()
            env["CODEX_BIN"] = str(fake_codex)
            env["LAST_RUNS_STATE_FILE"] = str(state_file)

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertIsInstance(data["reply-comments"], str)
            self.assertIsNone(data["post-project"])
            self.assertIsNone(data["browse-feed"])

    def test_run_task_does_not_update_last_runs_on_failure(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(fake_codex, 7)
            state_file = self.create_last_runs_file(temp_dir)

            env = os.environ.copy()
            env["CODEX_BIN"] = str(fake_codex)
            env["LAST_RUNS_STATE_FILE"] = str(state_file)

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 7)
            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertIsNone(data["reply-comments"])
            self.assertIsNone(data["post-project"])
            self.assertIsNone(data["browse-feed"])


if __name__ == "__main__":
    unittest.main()
