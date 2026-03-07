#!/usr/bin/env python3
"""Apply a structured task result to state files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import update_last_run
import update_state


ROOT = Path(__file__).resolve().parents[1]


TASK_FIELD_MAP = {
    "reply-comments": ("comment_ids",),
    "post-project": ("projects",),
    "browse-feed": ("upvoted_post_ids", "followed_agents"),
}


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
    return parser.parse_args()


def ensure_result_matches_task(task_name: str, result: dict) -> None:
    canonical_name = update_last_run.canonical_task_name(task_name)
    result_task = result.get("task")
    if result_task != canonical_name:
        raise SystemExit(
            f"Task result mismatch: expected {canonical_name}, got {result_task!r}"
        )


def apply_result(args: argparse.Namespace, result: dict) -> None:
    task_name = update_last_run.canonical_task_name(args.task_name)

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
    result = load_result(args.result_file)
    ensure_result_matches_task(args.task_name, result)
    apply_result(args, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
