from datetime import datetime, timezone
from typing import Any, Dict

import backend.shared.config as config
import backend.shared.storage as storage
import backend.threads.client as client


def handle_profile(base_url: str, access_token: str, fields: str) -> Dict[str, Any]:
    return client.get_profile(base_url, access_token, fields)


def handle_post(base_url: str, access_token: str, text: str) -> Dict[str, Any]:
    user_id = config.require_env("THREADS_USER_ID")
    if not user_id:
        profile = client.get_profile(base_url, access_token, config.DEFAULT_PROFILE_FIELDS)
        user_id = profile.get("id")
    if not user_id:
        raise RuntimeError("Unable to determine threads user id. Set THREADS_USER_ID.")

    container_id = client.create_text_container(base_url, access_token, user_id, text)
    publish_result = client.publish_container(base_url, access_token, user_id, container_id)
    return {"container_id": container_id, "publish_result": publish_result}


def handle_status(base_url: str, access_token: str, container_id: str) -> Dict[str, Any]:
    return client.get_container_status(base_url, access_token, container_id)


def handle_save(
    base_url: str,
    access_token: str,
    save_path: str,
    media_id: str | None,
    url: str | None,
    note: str | None,
    group: str | None,
) -> Dict[str, Any]:
    if not media_id and not url:
        raise RuntimeError("Provide --id, --url, or both.")

    entry: Dict[str, Any] = {
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }
    if media_id:
        entry["media_id"] = media_id
        entry["metadata"] = client.get_media(base_url, access_token, media_id)
    if url:
        entry["url"] = url
    if note:
        entry["note"] = note
    if group:
        entry["group"] = group

    saves = storage.load_saves(save_path)
    saves.append(entry)
    storage.write_saves(save_path, saves)
    return entry


def handle_list_saves(
    save_path: str, group: str | None, query: str | None
) -> list[Dict[str, Any]]:
    saves = storage.load_saves(save_path)
    if group:
        saves = [s for s in saves if s.get("group") == group]
    if query:
        query = query.lower()
        filtered = []
        for s in saves:
            haystack = [
                str(s.get("note", "")),
                str(s.get("url", "")),
                str(s.get("media_id", "")),
                str(s.get("group", "")),
            ]
            metadata = s.get("metadata") or {}
            haystack.extend(
                [
                    str(metadata.get("text", "")),
                    str(metadata.get("username", "")),
                    str(metadata.get("permalink", "")),
                ]
            )
            if any(query in item.lower() for item in haystack if item):
                filtered.append(s)
        saves = filtered
    return saves


def handle_set_group(
    save_path: str, media_id: str | None, url: str | None, group: str
) -> Dict[str, Any]:
    if not media_id and not url:
        raise RuntimeError("Provide --id or --url to identify the save.")

    saves = storage.load_saves(save_path)
    updated = 0
    for s in saves:
        if media_id and s.get("media_id") == media_id:
            s["group"] = group
            updated += 1
        if url and s.get("url") == url:
            s["group"] = group
            updated += 1
    if updated == 0:
        raise RuntimeError("No matching save found.")
    storage.write_saves(save_path, saves)
    return {"updated": updated, "group": group}


def handle_list_groups(save_path: str) -> list[str]:
    saves = storage.load_saves(save_path)
    groups = sorted({s.get("group") for s in saves if s.get("group")})
    return groups
