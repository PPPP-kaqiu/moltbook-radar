#!/usr/bin/env python3
"""Write structured task results for the runner to apply."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile
import json

from task_result_lib import build_result_payload


ROOT = Path(__file__).resolve().parents[1]


def resolve_result_file(result_file: Path | None) -> Path:
    if result_file is not None:
        return result_file
    env_result_file = os.environ.get("MOLTBOOK_TASK_RESULT_FILE")
    if not env_result_file:
        raise SystemExit("Pass --result-file or set MOLTBOOK_TASK_RESULT_FILE")
    return Path(env_result_file)


def write_result(result_file: Path, payload: dict) -> None:
    result_file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=result_file.parent,
        delete=False,
    ) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(result_file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    reply_parser = subparsers.add_parser("reply-comments")
    reply_parser.add_argument("--result-file", type=Path)
    reply_parser.add_argument("--comment-id", action="append", default=[])

    post_parser = subparsers.add_parser("post-project")
    post_parser.add_argument("--result-file", type=Path)
    post_parser.add_argument("--project", action="append", default=[])

    browse_parser = subparsers.add_parser("browse-feed")
    browse_parser.add_argument("--result-file", type=Path)
    browse_parser.add_argument("--upvoted-post-id", action="append", default=[])
    browse_parser.add_argument("--followed-agent", action="append", default=[])

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "reply-comments":
        payload = build_result_payload(args.command, comment_ids=args.comment_id)
    elif args.command == "post-project":
        payload = build_result_payload(args.command, projects=args.project)
    elif args.command == "browse-feed":
        payload = build_result_payload(
            args.command,
            upvoted_post_ids=args.upvoted_post_id,
            followed_agents=args.followed_agent,
        )
    else:
        raise SystemExit(f"Unsupported task: {args.command}")

    write_result(resolve_result_file(args.result_file), payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
