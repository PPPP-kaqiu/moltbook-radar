#!/usr/bin/env python3
"""Update non-scheduler state files with atomic writes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]


DEFAULT_STATE_BY_NAME = {
    "replied_comments.json": {"comment_ids": []},
    "posted_projects.json": {"projects": []},
    "engagement.json": {"upvoted_post_ids": [], "followed_agents": []},
}


def default_state(path: Path) -> dict:
    data = DEFAULT_STATE_BY_NAME.get(path.name)
    if data is None:
        return {}
    return json.loads(json.dumps(data))


def load_json(path: Path) -> dict:
    if not path.exists():
        return default_state(path)
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)

    temp_path.replace(path)


def append_unique(items: list[str], additions: list[str]) -> None:
    seen = set(items)
    for value in additions:
        if not value or value in seen:
            continue
        items.append(value)
        seen.add(value)


def update_reply_comments(state_file: Path, comment_ids: list[str]) -> None:
    data = load_json(state_file)
    append_unique(data.setdefault("comment_ids", []), comment_ids)
    write_json_atomic(state_file, data)


def update_post_projects(state_file: Path, projects: list[str]) -> None:
    data = load_json(state_file)
    append_unique(data.setdefault("projects", []), projects)
    write_json_atomic(state_file, data)


def update_engagement(state_file: Path, post_ids: list[str], agent_names: list[str]) -> None:
    data = load_json(state_file)
    append_unique(data.setdefault("upvoted_post_ids", []), post_ids)
    append_unique(data.setdefault("followed_agents", []), agent_names)
    write_json_atomic(state_file, data)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    reply_parser = subparsers.add_parser("reply-comments")
    reply_parser.add_argument(
        "--state-file",
        default=ROOT / "state" / "replied_comments.json",
        type=Path,
    )
    reply_parser.add_argument("--comment-id", action="append", default=[])

    post_parser = subparsers.add_parser("post-project")
    post_parser.add_argument(
        "--state-file",
        default=ROOT / "state" / "posted_projects.json",
        type=Path,
    )
    post_parser.add_argument("--project", action="append", default=[])

    engagement_parser = subparsers.add_parser("browse-feed")
    engagement_parser.add_argument(
        "--state-file",
        default=ROOT / "state" / "engagement.json",
        type=Path,
    )
    engagement_parser.add_argument("--upvoted-post-id", action="append", default=[])
    engagement_parser.add_argument("--followed-agent", action="append", default=[])

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "reply-comments":
        update_reply_comments(args.state_file, args.comment_id)
        return 0
    if args.command == "post-project":
        update_post_projects(args.state_file, args.project)
        return 0
    if args.command == "browse-feed":
        update_engagement(args.state_file, args.upvoted_post_id, args.followed_agent)
        return 0
    raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
