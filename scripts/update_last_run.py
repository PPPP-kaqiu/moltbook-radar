#!/usr/bin/env python3
"""Update state/last_runs.json after a successful task run."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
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


def default_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def update_last_run(state_file: Path, task_name: str, timestamp: str) -> None:
    with state_file.open(encoding="utf-8") as handle:
        data = json.load(handle)

    data[canonical_task_name(task_name)] = timestamp

    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=state_file.parent,
        delete=False,
    ) as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)

    temp_path.replace(state_file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("task_name")
    parser.add_argument(
        "--state-file",
        default=Path(__file__).resolve().parents[1] / "state" / "last_runs.json",
        type=Path,
    )
    parser.add_argument("--timestamp", default=default_timestamp())
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    update_last_run(args.state_file, args.task_name, args.timestamp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
