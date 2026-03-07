#!/usr/bin/env python3
"""Apply a structured task result to state files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import update_last_run
import update_state
from task_result_lib import canonical_task_name, validate_result_payload


ROOT = Path(__file__).resolve().parents[1]


def load_result(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("task_name")
    parser.add_argument("--result-file", type=Path, required=True)
    parser.add_argument(
        "--last-runs-state-file",
        type=Path,
        default=ROOT / "state" / "last_runs.json",
    )
    parser.add_argument(
        "--replied-comments-state-file",
        type=Path,
        default=ROOT / "state" / "replied_comments.json",
    )
    parser.add_argument(
        "--posted-projects-state-file",
        type=Path,
        default=ROOT / "state" / "posted_projects.json",
    )
    parser.add_argument(
        "--engagement-state-file",
        type=Path,
        default=ROOT / "state" / "engagement.json",
    )
    parser.add_argument("--timestamp", default=update_last_run.default_timestamp())
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def apply_result(args: argparse.Namespace, result: dict) -> None:
    task_name = canonical_task_name(args.task_name)

    if args.dry_run:
        return

    if task_name == "reply-comments":
        update_state.update_reply_comments(
            args.replied_comments_state_file,
            result.get("comment_ids", []),
        )
    elif task_name == "post-project":
        update_state.update_post_projects(
            args.posted_projects_state_file,
            result.get("projects", []),
        )
    elif task_name == "browse-feed":
        update_state.update_engagement(
            args.engagement_state_file,
            result.get("upvoted_post_ids", []),
            result.get("followed_agents", []),
        )
    else:
        raise SystemExit(f"Unsupported task: {task_name}")

    update_last_run.update_last_run(args.last_runs_state_file, task_name, args.timestamp)


def main() -> int:
    args = parse_args()
    result = validate_result_payload(args.task_name, load_result(args.result_file))
    apply_result(args, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
