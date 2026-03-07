from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RefactorTests(unittest.TestCase):
    def test_notes_reference_current_files(self):
        text = (ROOT / "docs/NOTES.md").read_text(encoding="utf-8")
        self.assertNotIn("examples.py", text)
        self.assertNotIn("review_comments.py", text)
        self.assertIn("MOLTBOOK_API_KEY", text)
        self.assertIn("~/.config/moltbook/credentials.json", text)
        self.assertIn("data/openclaw_projects.json", text)
        self.assertIn("skills/moltbook-ops/scripts/moltbook_client.py", text)

    def test_clean_root_has_no_legacy_entrypoints(self):
        for name in [
            "engage_comments.py",
            "post_project.py",
            "browse_and_engage.py",
            "moltbook_api.py",
        ]:
            with self.subTest(name=name):
                self.assertFalse((ROOT / name).exists())


if __name__ == "__main__":
    unittest.main()
