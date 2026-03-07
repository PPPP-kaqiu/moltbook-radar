from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PythonSourceTests(unittest.TestCase):
    def test_python_files_compile(self):
        paths = [
            ROOT / "moltbook_api.py",
            ROOT / "engage_comments.py",
            ROOT / "post_project.py",
            ROOT / "browse_and_engage.py",
            ROOT / "scripts/update_last_run.py",
            ROOT / "scripts/update_state.py",
            ROOT / "scripts/task_result_lib.py",
            ROOT / "scripts/write_task_result.py",
            ROOT / "scripts/apply_task_result.py",
            ROOT / "skills/moltbook-ops/scripts/moltbook_client.py",
        ]
        for path in paths:
            with self.subTest(path=path):
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")


if __name__ == "__main__":
    unittest.main()
