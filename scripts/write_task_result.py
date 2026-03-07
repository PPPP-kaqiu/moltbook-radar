#!/usr/bin/env python3
"""Write structured task results for the runner to apply."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile


TASK_ALIASES = {
    "reply": "reply-comments",
    "reply-comments": "reply-comments",
    "post": "post-project",
    "post-project": "post-project",
    "browse": "browse-feed",
    "browse-feed": "browse-feed",
}


def canonical_task_name(task_name: str) -> str:
    try:
        return TASK_ALIASES[task_name]
    except KeyError as err:
        raise SystemExit(f"Unknown task name: {task_name}") from err


def dedupe(values: list[str]) -> list[str]:
    seen = set()
    result: list[str] = []
    for value in values:
        if not value or value in seen:
            continue
        result.append(value)
        seen.add(value)
    return result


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
    task_name = canonical_task_name(args.command)
    payload = {"version": 1, "task": task_name}

    if task_name == "reply-comments":
        payload["comment_ids"] = dedupe(args.comment_id)
    elif task_name == "post-project":
        payload["projects"] = dedupe(args.project)
    elif task_name == "browse-feed":
        payload["upvoted_post_ids"] = dedupe(args.upvoted_post_id)
        payload["followed_agents"] = dedupe(args.followed_agent)
    else:
        raise SystemExit(f"Unsupported task: {task_name}")

    write_result(resolve_result_file(args.result_file), payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
