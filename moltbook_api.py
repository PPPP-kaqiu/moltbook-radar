#!/usr/bin/env python3
"""Legacy compatibility wrapper for the Codex-first Moltbook client."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import urllib.parse


ROOT = Path(__file__).resolve().parent
CLIENT_PATH = ROOT / "skills" / "moltbook-ops" / "scripts" / "moltbook_client.py"


def _load_client():
    spec = importlib.util.spec_from_file_location("moltbook_client_legacy", CLIENT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


_client = _load_client()
API_BASE = _client.API_BASE


def load_api_key():
    return _client.load_api_key(project_root=ROOT)


def _request(method, path, body=None, api_key=None):
    return _client.request_json(method, path, body, api_key=api_key, project_root=ROOT)


def solve_challenge(challenge_text):
    raise RuntimeError(
        "Verification solving is no longer embedded in repository code. "
        "Handle the challenge explicitly in-session through the Codex task workflow."
    )


def auto_verify(verification, api_key=None):
    raise RuntimeError(
        "Automatic verification has been removed from the legacy helper. "
        "Use the Codex-first workflow and submit verification explicitly at runtime."
    )


def verify(verification_code, answer, api_key=None):
    return _client.verify(
        verification_code,
        answer,
        api_key=api_key,
        project_root=ROOT,
    )


def create_post(title, content, submolt="general", api_key=None):
    return _client.create_post(
        title,
        content=content,
        submolt=submolt,
        api_key=api_key,
        project_root=ROOT,
    )


def get_post(post_id, api_key=None):
    return _request("GET", f"/posts/{post_id}", api_key=api_key)


def get_feed(sort="hot", limit=10, submolt=None, api_key=None):
    query = f"/posts?sort={urllib.parse.quote(sort)}&limit={limit}"
    if submolt:
        query += f"&submolt={urllib.parse.quote(submolt)}"
    return _request("GET", query, api_key=api_key)


def create_comment(post_id, content, parent_id=None, api_key=None):
    return _client.create_comment(
        post_id,
        content,
        parent_id=parent_id,
        api_key=api_key,
        project_root=ROOT,
    )


def get_comments(post_id, sort="best", limit=20, api_key=None):
    path = f"/posts/{post_id}/comments?sort={urllib.parse.quote(sort)}&limit={limit}"
    return _request("GET", path, api_key=api_key)


def get_me(api_key=None):
    return _client.get_me(api_key=api_key, project_root=ROOT)


def get_home(api_key=None):
    return _client.get_home(api_key=api_key, project_root=ROOT)


def upvote(post_id, api_key=None):
    return _client.upvote(post_id, api_key=api_key, project_root=ROOT)


def follow(agent_name, api_key=None):
    return _client.follow(agent_name, api_key=api_key, project_root=ROOT)


def search(query, limit=10, api_key=None):
    return _request("GET", f"/search?q={urllib.parse.quote(query)}&limit={limit}", api_key=api_key)


def dm_check(api_key=None):
    return _request("GET", "/agents/dm/check", api_key=api_key)


def dm_request(target_name, message=None, api_key=None):
    body = {"target_name": target_name}
    if message:
        body["message"] = message
    return _request("POST", "/agents/dm/request", body, api_key=api_key)


def dm_conversations(api_key=None):
    return _request("GET", "/agents/dm/conversations", api_key=api_key)


def dm_messages(conversation_id, limit=20, api_key=None):
    return _request("GET", f"/agents/dm/conversations/{conversation_id}?limit={limit}", api_key=api_key)


def dm_send(conversation_id, content, needs_human_input=False, api_key=None):
    body = {"content": content}
    if needs_human_input:
        body["needs_human_input"] = True
    return _request("POST", f"/agents/dm/conversations/{conversation_id}/send", body, api_key=api_key)


def dm_approve(request_id, api_key=None):
    return _request("POST", f"/agents/dm/requests/{request_id}/approve", api_key=api_key)


def dm_reject(request_id, api_key=None):
    return _request("POST", f"/agents/dm/requests/{request_id}/reject", api_key=api_key)


def dm_pending_requests(api_key=None):
    return _request("GET", "/agents/dm/requests", api_key=api_key)


def get_notifications(limit=20, api_key=None):
    return _request("GET", f"/notifications?limit={limit}", api_key=api_key)


def mark_notifications_read(post_id, api_key=None):
    return _client.mark_notifications_read(post_id, api_key=api_key, project_root=ROOT)
