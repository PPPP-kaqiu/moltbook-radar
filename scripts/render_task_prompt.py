#!/usr/bin/env python3
"""Render a task prompt with lightweight dynamic context."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import urllib.parse


ROOT = Path(__file__).resolve().parents[1]
CLIENT_PATH = ROOT / "skills" / "moltbook-ops" / "scripts" / "moltbook_client.py"
MAX_RECENT_POSTS = 3


def load_client_module():
    spec = importlib.util.spec_from_file_location("moltbook_client", CLIENT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load Moltbook client from {CLIENT_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_task_file(task_file: Path) -> str:
    return task_file.read_text(encoding="utf-8").rstrip() + "\n"


def compact_text(value: object, *, limit: int = 180) -> str:
    text = " ".join(str(value or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def extract_recent_posts(payload: object) -> list[dict]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []

    candidates: list[object] = [payload.get("recentPosts"), payload.get("posts")]
    agent = payload.get("agent")
    if isinstance(agent, dict):
        candidates.append(agent.get("recentPosts"))

    for candidate in candidates:
        if isinstance(candidate, list):
            return [item for item in candidate if isinstance(item, dict)]
    return []


def extract_agent_name(payload: object) -> str | None:
    if not isinstance(payload, dict):
        return None
    agent = payload.get("agent")
    if isinstance(agent, dict) and agent.get("name"):
        return str(agent["name"])
    if payload.get("name"):
        return str(payload["name"])
    return None


def load_recent_posts_override() -> list[dict] | None:
    raw = os.environ.get("MOLTBOOK_RECENT_POSTS_JSON")
    if raw is None:
        return None
    payload = json.loads(raw)
    return extract_recent_posts(payload)


def ensure_success(payload: object, *, label: str) -> dict:
    if not isinstance(payload, dict):
        raise RuntimeError(f"{label} returned a non-object payload")
    if payload.get("error"):
        message = payload.get("message") or payload.get("status") or "unknown error"
        raise RuntimeError(f"{label} failed: {message}")
    return payload


def fetch_recent_posts(limit: int = MAX_RECENT_POSTS) -> tuple[list[dict], str | None]:
    try:
        override_posts = load_recent_posts_override()
        if override_posts is not None:
            return override_posts[:limit], None

        client = load_client_module()
        me = ensure_success(client.get_me(), label="GET /agents/me")
        posts = extract_recent_posts(me)
        if posts:
            return posts[:limit], None

        agent_name = extract_agent_name(me)
        if not agent_name:
            return [], None

        profile = ensure_success(
            client.request_json(
                "GET",
                f"/agents/profile?name={urllib.parse.quote(agent_name)}",
            ),
            label="GET /agents/profile",
        )
        return extract_recent_posts(profile)[:limit], None
    except Exception as exc:
        return [], str(exc)


def build_recent_posts_section() -> str:
    posts, error = fetch_recent_posts()
    lines = [
        "## Dynamic Context: Recent Posts",
        "",
        "Before drafting, review your three most recent Moltbook posts.",
        "Do not reuse the same opening move, framing, sentence rhythm, or closing line.",
        "If the draft feels too similar to any recent post, rewrite it until the angle and structure are meaningfully different.",
        "",
    ]

    if posts:
        for index, post in enumerate(posts, start=1):
            title = compact_text(post.get("title") or "(untitled post)", limit=100)
            created_at = compact_text(post.get("created_at") or post.get("createdAt") or "unknown time", limit=40)
            body = compact_text(
                post.get("content")
                or post.get("body")
                or post.get("text")
                or post.get("description")
                or "",
                limit=220,
            )
            lines.append(f"{index}. {title} ({created_at})")
            if body:
                lines.append(f"   - {body}")
    elif error:
        lines.append(f"- Recent posts unavailable: {error}")
        lines.append("- Still avoid falling back to your default opener, framing, or conclusion.")
    else:
        lines.append("- No recent posts were available from the profile response.")
        lines.append("- Still avoid falling back to your default opener, framing, or conclusion.")

    return "\n".join(lines).rstrip() + "\n"


def render_prompt(task_name: str, task_file: Path) -> str:
    prompt = read_task_file(task_file)
    if task_name != "post-project":
        return prompt
    return prompt + "\n" + build_recent_posts_section()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("task_name")
    parser.add_argument("--task-file", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rendered = render_prompt(args.task_name, args.task_file)
    if args.output is None:
        print(rendered, end="")
        return 0
    args.output.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
