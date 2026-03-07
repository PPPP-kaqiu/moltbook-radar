import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
RUN_TASK = ROOT / "scripts/run_task.sh"


class RunnerIntegrationTests(unittest.TestCase):
    def write_fake_codex(self, path: Path, script_body: str) -> None:
        path.write_text(script_body, encoding="utf-8")
        path.chmod(0o755)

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
            )
            + "\n",
            encoding="utf-8",
        )
        files["replied"].write_text(json.dumps({"comment_ids": []}) + "\n", encoding="utf-8")
        files["posted"].write_text(json.dumps({"projects": []}) + "\n", encoding="utf-8")
        files["engagement"].write_text(
            json.dumps({"upvoted_post_ids": [], "followed_agents": []}) + "\n",
            encoding="utf-8",
        )
        return files

    def runner_env(self, fake_codex: Path, state_files: dict[str, Path]) -> dict[str, str]:
        env = os.environ.copy()
        env["CODEX_BIN"] = str(fake_codex)
        env["LAST_RUNS_STATE_FILE"] = str(state_files["last_runs"])
        env["REPLIED_COMMENTS_STATE_FILE"] = str(state_files["replied"])
        env["POSTED_PROJECTS_STATE_FILE"] = str(state_files["posted"])
        env["ENGAGEMENT_STATE_FILE"] = str(state_files["engagement"])
        return env

    def test_run_task_applies_structured_result_on_success(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(
                fake_codex,
                "#!/bin/bash\ncat >/dev/null\npython3 \"$PWD/scripts/write_task_result.py\" reply-comments --comment-id c42\n",
            )
            state_files = self.create_state_files(temp_dir)

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=self.runner_env(fake_codex, state_files),
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            replied = json.loads(state_files["replied"].read_text(encoding="utf-8"))
            last_runs = json.loads(state_files["last_runs"].read_text(encoding="utf-8"))
            self.assertEqual(replied["comment_ids"], ["c42"])
            self.assertIsInstance(last_runs["reply-comments"], str)

    def test_run_task_injects_recent_posts_for_post_project(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            captured_prompt = Path(temp_dir) / "captured-prompt.md"
            self.write_fake_codex(
                fake_codex,
                f"#!/bin/bash\ncat >\"{captured_prompt}\"\npython3 \"$PWD/scripts/write_task_result.py\" post-project --project CrewAI\n",
            )
            state_files = self.create_state_files(temp_dir)
            env = self.runner_env(fake_codex, state_files)
            env["MOLTBOOK_RECENT_POSTS_JSON"] = json.dumps(
                {
                    "recentPosts": [
                        {
                            "title": "Post One",
                            "content": "A post about tool orchestration and evaluation loops.",
                            "created_at": "2026-03-01T00:00:00Z",
                        },
                        {
                            "title": "Post Two",
                            "content": "A post about agent memory design tradeoffs.",
                            "created_at": "2026-03-02T00:00:00Z",
                        },
                        {
                            "title": "Post Three",
                            "content": "A post about multi-agent planning failure modes.",
                            "created_at": "2026-03-03T00:00:00Z",
                        },
                    ]
                }
            )

            result = subprocess.run(
                ["bash", str(RUN_TASK), "post-project"],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            prompt_text = captured_prompt.read_text(encoding="utf-8")
            posted = json.loads(state_files["posted"].read_text(encoding="utf-8"))
            self.assertIn("## Dynamic Context: Recent Posts", prompt_text)
            self.assertIn("Post One", prompt_text)
            self.assertIn("Post Two", prompt_text)
            self.assertIn("Do not reuse the same opening move", prompt_text)
            self.assertEqual(posted["projects"], ["CrewAI"])

    def test_run_task_does_not_update_state_on_failure(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(fake_codex, "#!/bin/bash\ncat >/dev/null\nexit 7\n")
            state_files = self.create_state_files(temp_dir)

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=self.runner_env(fake_codex, state_files),
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 7)
            replied = json.loads(state_files["replied"].read_text(encoding="utf-8"))
            last_runs = json.loads(state_files["last_runs"].read_text(encoding="utf-8"))
            self.assertEqual(replied["comment_ids"], [])
            self.assertIsNone(last_runs["reply-comments"])

    def test_run_task_fails_if_result_file_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(fake_codex, "#!/bin/bash\ncat >/dev/null\nexit 0\n")
            state_files = self.create_state_files(temp_dir)

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=self.runner_env(fake_codex, state_files),
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("Task did not write result file", result.stderr)

    def test_run_task_dry_run_validates_but_skips_state_updates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_codex = Path(temp_dir) / "fake-codex"
            self.write_fake_codex(
                fake_codex,
                "#!/bin/bash\ncat >/dev/null\npython3 \"$PWD/scripts/write_task_result.py\" reply-comments --comment-id c99\n",
            )
            state_files = self.create_state_files(temp_dir)
            env = self.runner_env(fake_codex, state_files)
            env["DRY_RUN"] = "1"

            result = subprocess.run(
                ["bash", str(RUN_TASK), "reply-comments"],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("state unchanged", result.stdout)
            replied = json.loads(state_files["replied"].read_text(encoding="utf-8"))
            last_runs = json.loads(state_files["last_runs"].read_text(encoding="utf-8"))
            self.assertEqual(replied["comment_ids"], [])
            self.assertIsNone(last_runs["reply-comments"])


if __name__ == "__main__":
    unittest.main()
