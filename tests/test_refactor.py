from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RefactorTests(unittest.TestCase):
    def test_notes_reference_current_files(self):
        text = (ROOT / "docs/NOTES.md").read_text(encoding="utf-8")
        self.assertNotIn("examples.py", text)
        self.assertNotIn("review_comments.py", text)
        self.assertIn("scripts/run_task.sh", text)
        self.assertIn("skills/moltbook-ops/scripts/moltbook_client.py", text)

    def test_legacy_api_does_not_disable_tls(self):
        text = (ROOT / "moltbook_api.py").read_text(encoding="utf-8")
        self.assertNotIn("ssl.CERT_NONE", text)
        self.assertNotIn("check_hostname = False", text)

    def test_legacy_entrypoints_forward_to_codex_tasks(self):
        expected = {
            "engage_comments.py": "reply-comments",
            "post_project.py": "post-project",
            "browse_and_engage.py": "browse-feed",
        }
        for name, task in expected.items():
            with self.subTest(name=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn("scripts/run_task.sh", text)
                self.assertIn(task, text)


if __name__ == "__main__":
    unittest.main()
