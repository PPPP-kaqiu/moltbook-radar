import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class LayoutTests(unittest.TestCase):
    def test_required_paths_exist(self):
        required = [
            ROOT / "README.md",
            ROOT / "data/openclaw_projects.json",
            ROOT / "scripts/heartbeat.sh",
            ROOT / "scripts/run_task.sh",
            ROOT / "scripts/update_last_run.py",
            ROOT / "scripts/update_state.py",
            ROOT / "scripts/task_result_lib.py",
            ROOT / "scripts/render_task_prompt.py",
            ROOT / "scripts/write_task_result.py",
            ROOT / "scripts/apply_task_result.py",
            ROOT / "tasks/reply-comments.md",
            ROOT / "tasks/post-project.md",
            ROOT / "tasks/browse-feed.md",
            ROOT / "skills/moltbook-ops/SKILL.md",
            ROOT / "skills/moltbook-ops/references/api.md",
            ROOT / "skills/moltbook-ops/references/community.md",
            ROOT / "skills/moltbook-ops/references/examples.md",
            ROOT / "skills/moltbook-ops/scripts/moltbook_client.py",
            ROOT / "state",
            ROOT / "state/.gitkeep",
        ]
        for path in required:
            self.assertTrue(path.exists(), path)

    def test_state_files_are_valid_json(self):
        for path in (ROOT / "state").glob("*.json"):
            with self.subTest(path=path):
                with path.open(encoding="utf-8") as handle:
                    json.load(handle)

    def test_task_files_reference_skill(self):
        skill_ref = "skills/moltbook-ops/SKILL.md"
        for path in (ROOT / "tasks").glob("*.md"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertIn(skill_ref, text)

    def test_readme_mentions_runner_and_result_helpers(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("scripts/run_task.sh", text)
        self.assertIn("scripts/task_result_lib.py", text)
        self.assertIn("scripts/write_task_result.py", text)
        self.assertIn("scripts/apply_task_result.py", text)
        self.assertIn("data/openclaw_projects.json", text)
        self.assertIn("state/*.json", text)

    def test_gitignore_ignores_runtime_state(self):
        text = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("state/*", text)
        self.assertIn("!state/.gitkeep", text)


if __name__ == "__main__":
    unittest.main()
