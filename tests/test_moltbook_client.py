import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skills/moltbook-ops/scripts/moltbook_client.py"


def load_module():
    spec = importlib.util.spec_from_file_location("moltbook_client", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class MoltbookClientTests(unittest.TestCase):
    def test_env_api_key_wins(self):
        module = load_module()
        with mock.patch.dict(os.environ, {"MOLTBOOK_API_KEY": "env-key"}, clear=False):
            self.assertEqual(module.load_api_key(), "env-key")

    def test_home_credentials_are_used(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            cred_path = home / ".config/moltbook/credentials.json"
            cred_path.parent.mkdir(parents=True, exist_ok=True)
            cred_path.write_text(json.dumps({"api_key": "file-key"}), encoding="utf-8")

            with mock.patch.dict(os.environ, {"HOME": str(home)}, clear=False):
                with mock.patch.dict(os.environ, {"MOLTBOOK_API_KEY": ""}, clear=False):
                    self.assertEqual(module.load_api_key(), "file-key")

    def test_project_credentials_are_not_used(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            project_cred = root / "credentials.json"
            project_cred.write_text(json.dumps({"api_key": "project-key"}), encoding="utf-8")

            with mock.patch.dict(os.environ, {"HOME": str(root), "MOLTBOOK_API_KEY": ""}, clear=False):
                with self.assertRaises(FileNotFoundError):
                    module.load_api_key()


if __name__ == "__main__":
    unittest.main()
