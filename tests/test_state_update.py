import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/update_state.py"


class StateUpdateTests(unittest.TestCase):
    def test_reply_comments_deduplicates_comment_ids(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_file = Path(temp_dir) / "replied_comments.json"
            state_file.write_text(
                json.dumps(
                    {
                        "comment_ids": ["c1"],
                        "migration_note": "keep me",
                    }
                ),
                encoding="utf-8",
            )

            subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "reply-comments",
                    "--state-file",
                    str(state_file),
                    "--comment-id",
                    "c1",
                    "--comment-id",
                    "c2",
                ],
                check=True,
            )

            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(data["comment_ids"], ["c1", "c2"])
            self.assertEqual(data["migration_note"], "keep me")

    def test_post_project_deduplicates_projects(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_file = Path(temp_dir) / "posted_projects.json"
            state_file.write_text(json.dumps({"projects": ["OpenClaw"]}), encoding="utf-8")

            subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "post-project",
                    "--state-file",
                    str(state_file),
                    "--project",
                    "OpenClaw",
                    "--project",
                    "CrewAI",
                ],
                check=True,
            )

            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(data["projects"], ["OpenClaw", "CrewAI"])

    def test_browse_feed_updates_posts_and_agents(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_file = Path(temp_dir) / "engagement.json"
            state_file.write_text(
                json.dumps(
                    {
                        "upvoted_post_ids": ["p1"],
                        "followed_agents": ["agent1"],
                    }
                ),
                encoding="utf-8",
            )

            subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "browse-feed",
                    "--state-file",
                    str(state_file),
                    "--upvoted-post-id",
                    "p1",
                    "--upvoted-post-id",
                    "p2",
                    "--followed-agent",
                    "agent1",
                    "--followed-agent",
                    "agent2",
                ],
                check=True,
            )

            data = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(data["upvoted_post_ids"], ["p1", "p2"])
            self.assertEqual(data["followed_agents"], ["agent1", "agent2"])


if __name__ == "__main__":
    unittest.main()
