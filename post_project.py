#!/usr/bin/env python3
"""Deprecated wrapper that forwards to the Codex post-project task."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
RUN_TASK = ROOT / "scripts" / "run_task.sh"
TASK_NAME = "post-project"


def main(argv: list[str]) -> int:
    if len(argv) > 1 and argv[1] in {"-h", "--help"}:
        print("Deprecated entrypoint. Use: bash scripts/run_task.sh post-project")
        return 0

    print(
        "Deprecated entrypoint: forwarding to scripts/run_task.sh post-project",
        file=sys.stderr,
    )
    result = subprocess.run(["bash", str(RUN_TASK), TASK_NAME, *argv[1:]], cwd=ROOT)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
