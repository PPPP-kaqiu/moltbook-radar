#!/usr/bin/env python3
"""Shared helpers for structured Moltbook task results."""

from __future__ import annotations

RESULT_VERSION = 1
TASK_ALIASES = {
    "reply": "reply-comments",
    "reply-comments": "reply-comments",
    "post": "post-project",
    "post-project": "post-project",
    "browse": "browse-feed",
    "browse-feed": "browse-feed",
}
TASK_FIELDS = {
    "reply-comments": ("comment_ids",),
    "post-project": ("projects",),
    "browse-feed": ("upvoted_post_ids", "followed_agents"),
}


def canonical_task_name(task_name: str) -> str:
    try:
        return TASK_ALIASES[task_name]
    except KeyError as err:
        raise ValueError(f"Unknown task name: {task_name}") from err


def dedupe_strings(values: list[str]) -> list[str]:
    seen = set()
    result: list[str] = []
    for value in values:
        if not isinstance(value, str):
            raise ValueError(f"Expected string list item, got {type(value).__name__}")
        normalized = value.strip()
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result


def build_result_payload(task_name: str, **field_values: list[str]) -> dict:
    canonical_name = canonical_task_name(task_name)
    payload = {
        "version": RESULT_VERSION,
        "task": canonical_name,
    }
    for field in TASK_FIELDS[canonical_name]:
        payload[field] = dedupe_strings(list(field_values.get(field, [])))
    return payload


def validate_result_payload(task_name: str, payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError(f"Task result must be an object, got {type(payload).__name__}")

    canonical_name = canonical_task_name(task_name)
    version = payload.get("version")
    if version != RESULT_VERSION:
        raise ValueError(f"Unsupported task result version: {version!r}")

    result_task = payload.get("task")
    if result_task != canonical_name:
        raise ValueError(
            f"Task result mismatch: expected {canonical_name}, got {result_task!r}"
        )

    allowed = {"version", "task", *TASK_FIELDS[canonical_name]}
    unexpected = sorted(set(payload) - allowed)
    if unexpected:
        raise ValueError(f"Unexpected task result fields: {', '.join(unexpected)}")

    normalized = {
        "version": RESULT_VERSION,
        "task": canonical_name,
    }
    for field in TASK_FIELDS[canonical_name]:
        value = payload.get(field, [])
        if not isinstance(value, list):
            raise ValueError(f"Field {field!r} must be a list")
        normalized[field] = dedupe_strings(value)

    return normalized
