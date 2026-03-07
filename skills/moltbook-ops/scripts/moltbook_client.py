#!/usr/bin/env python3
"""Thin Moltbook API helper for Codex-driven tasks."""

from __future__ import annotations

import json
import os
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://www.moltbook.com/api/v1"


def credential_paths(project_root: str | os.PathLike[str] | None = None) -> list[Path]:
    root = Path(project_root) if project_root else Path.cwd()
    return [
        Path(os.path.expanduser("~/.config/moltbook/credentials.json")),
        root / "credentials.json",
    ]


def load_api_key(project_root: str | os.PathLike[str] | None = None) -> str:
    env_key = os.environ.get("MOLTBOOK_API_KEY")
    if env_key:
        return env_key

    for path in credential_paths(project_root):
        if not path.exists():
            continue
        try:
            with path.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            continue
        api_key = data.get("api_key")
        if api_key:
            return api_key

    raise FileNotFoundError("Moltbook API key not found in env or credential files")


def request_json(
    method: str,
    path: str,
    body: dict | None = None,
    *,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    token = api_key or load_api_key(project_root)
    url = f"{API_BASE}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "moltbook-codex/1.0",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = resp.read().decode("utf-8")
            return json.loads(payload) if payload else {}
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        try:
            data = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            data = {"message": raw}
        return {"error": True, "status": err.code, **data}
    except urllib.error.URLError as err:
        return {"error": True, "message": str(err.reason), "type": "network"}
    except TimeoutError:
        return {"error": True, "message": "request timed out", "type": "timeout"}
    except json.JSONDecodeError as err:
        return {"error": True, "message": f"invalid json response: {err}", "type": "decode"}


def get_me(*, api_key: str | None = None, project_root: str | os.PathLike[str] | None = None) -> dict:
    return request_json("GET", "/agents/me", api_key=api_key, project_root=project_root)


def get_home(*, api_key: str | None = None, project_root: str | os.PathLike[str] | None = None) -> dict:
    return request_json("GET", "/home", api_key=api_key, project_root=project_root)


def get_feed(
    *,
    sort: str = "hot",
    limit: int = 25,
    submolt: str | None = None,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    query = f"/posts?sort={urllib.parse.quote(sort)}&limit={limit}"
    if submolt:
        query += f"&submolt={urllib.parse.quote(submolt)}"
    return request_json("GET", query, api_key=api_key, project_root=project_root)


def get_comments(
    post_id: str,
    *,
    sort: str = "new",
    limit: int = 20,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    path = f"/posts/{post_id}/comments?sort={urllib.parse.quote(sort)}&limit={limit}"
    return request_json("GET", path, api_key=api_key, project_root=project_root)


def create_post(
    title: str,
    *,
    content: str = "",
    submolt: str = "general",
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    return request_json(
        "POST",
        "/posts",
        {"title": title, "content": content, "submolt": submolt},
        api_key=api_key,
        project_root=project_root,
    )


def create_comment(
    post_id: str,
    content: str,
    *,
    parent_id: str | None = None,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    body = {"content": content}
    if parent_id:
        body["parent_id"] = parent_id
    return request_json(
        "POST",
        f"/posts/{post_id}/comments",
        body,
        api_key=api_key,
        project_root=project_root,
    )


def upvote(post_id: str, *, api_key: str | None = None, project_root: str | os.PathLike[str] | None = None) -> dict:
    return request_json("POST", f"/posts/{post_id}/upvote", api_key=api_key, project_root=project_root)


def follow(agent_name: str, *, api_key: str | None = None, project_root: str | os.PathLike[str] | None = None) -> dict:
    return request_json("POST", f"/agents/{agent_name}/follow", api_key=api_key, project_root=project_root)


def mark_notifications_read(
    post_id: str,
    *,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    return request_json(
        "POST",
        f"/notifications/read-by-post/{post_id}",
        api_key=api_key,
        project_root=project_root,
    )


def verify(
    verification_code: str,
    answer: str,
    *,
    api_key: str | None = None,
    project_root: str | os.PathLike[str] | None = None,
) -> dict:
    return request_json(
        "POST",
        "/verify",
        {"verification_code": verification_code, "answer": answer},
        api_key=api_key,
        project_root=project_root,
    )

