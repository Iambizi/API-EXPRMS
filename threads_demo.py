#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv

DEFAULT_FIELDS = "id,username,name,threads_profile_picture_url,threads_biography,is_verified"
DEFAULT_SAVE_PATH = "saved_posts.json"


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _request(method: str, url: str, access_token: str, **kwargs: Any) -> Dict[str, Any]:
    params = kwargs.pop("params", {})
    params["access_token"] = access_token
    response = requests.request(method, url, params=params, **kwargs)
    try:
        data = response.json()
    except ValueError:
        data = {"raw": response.text}

    if not response.ok:
        raise RuntimeError(f"HTTP {response.status_code}: {json.dumps(data, indent=2)}")
    return data


def get_profile(base_url: str, access_token: str) -> Dict[str, Any]:
    url = f"{base_url}/me"
    params = {"fields": DEFAULT_FIELDS}
    return _request("GET", url, access_token, params=params)


def create_text_container(base_url: str, access_token: str, user_id: str, text: str) -> str:
    url = f"{base_url}/{user_id}/threads"
    payload = {"media_type": "TEXT", "text": text}
    data = _request("POST", url, access_token, data=payload)
    container_id = data.get("id") or data.get("creation_id")
    if not container_id:
        raise RuntimeError(f"Unexpected response, missing container id: {data}")
    return container_id


def publish_container(base_url: str, access_token: str, user_id: str, creation_id: str) -> Dict[str, Any]:
    url = f"{base_url}/{user_id}/threads_publish"
    payload = {"creation_id": creation_id}
    return _request("POST", url, access_token, data=payload)


def get_container_status(base_url: str, access_token: str, container_id: str) -> Dict[str, Any]:
    url = f"{base_url}/{container_id}"
    params = {"fields": "id,status,error_message"}
    return _request("GET", url, access_token, params=params)


def get_media(base_url: str, access_token: str, media_id: str) -> Dict[str, Any]:
    url = f"{base_url}/{media_id}"
    params = {
        "fields": (
            "id,media_type,media_url,permalink,username,text,timestamp,shortcode,"
            "thumbnail_url,children,is_quote_post,link_attachment_url,has_replies"
        )
    }
    return _request("GET", url, access_token, params=params)


def _load_saves(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_saves(path: str, saves: List[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(saves, handle, indent=2)


def save_post(
    base_url: str,
    access_token: str,
    save_path: str,
    media_id: str | None,
    url: str | None,
    note: str | None,
    group: str | None,
) -> Dict[str, Any]:
    entry: Dict[str, Any] = {
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }
    if media_id:
        entry["media_id"] = media_id
        entry["metadata"] = get_media(base_url, access_token, media_id)
    if url:
        entry["url"] = url
    if note:
        entry["note"] = note
    if group:
        entry["group"] = group

    saves = _load_saves(save_path)
    saves.append(entry)
    _write_saves(save_path, saves)
    return entry


def main() -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Meta Threads API quickstart")
    subparsers = parser.add_subparsers(dest="command", required=True)

    profile_parser = subparsers.add_parser("profile", help="Fetch the app-scoped profile")
    profile_parser.add_argument("--fields", default=DEFAULT_FIELDS, help="Comma-separated fields")

    post_parser = subparsers.add_parser("post", help="Publish a text post")
    post_parser.add_argument("--text", required=True, help="Text for the post")

    status_parser = subparsers.add_parser("status", help="Check container status")
    status_parser.add_argument("--container-id", required=True, help="Container id from create call")

    save_parser = subparsers.add_parser("save", help="Save a post locally (id and/or URL)")
    save_parser.add_argument("--id", dest="media_id", help="Threads media id")
    save_parser.add_argument("--url", help="Threads post URL")
    save_parser.add_argument("--note", help="Optional note to keep with the save")
    save_parser.add_argument("--group", help="Optional group name for organization")
    save_parser.add_argument("--save-path", default=DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    list_parser = subparsers.add_parser("list-saves", help="List locally saved posts")
    list_parser.add_argument("--save-path", default=DEFAULT_SAVE_PATH, help="Path to saved posts JSON")
    list_parser.add_argument("--group", help="Filter by group name")
    list_parser.add_argument("--query", help="Filter by keyword in note, text, username, or URL")

    group_parser = subparsers.add_parser("set-group", help="Assign or change a save's group")
    group_parser.add_argument("--id", dest="media_id", help="Threads media id")
    group_parser.add_argument("--url", help="Threads post URL")
    group_parser.add_argument("--group", required=True, help="Group name to set")
    group_parser.add_argument("--save-path", default=DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    groups_parser = subparsers.add_parser("list-groups", help="List existing group names")
    groups_parser.add_argument("--save-path", default=DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    args = parser.parse_args()

    base_url = os.getenv("THREADS_BASE_URL", "https://graph.threads.net/v1.0")
    access_token = _require_env("THREADS_ACCESS_TOKEN")

    if args.command == "profile":
        url = f"{base_url}/me"
        data = _request("GET", url, access_token, params={"fields": args.fields})
        print(json.dumps(data, indent=2))
        return 0

    if args.command == "post":
        user_id = os.getenv("THREADS_USER_ID")
        if not user_id:
            profile = get_profile(base_url, access_token)
            user_id = profile.get("id")
        if not user_id:
            raise RuntimeError("Unable to determine threads user id. Set THREADS_USER_ID.")

        container_id = create_text_container(base_url, access_token, user_id, args.text)
        print(json.dumps({"container_id": container_id}, indent=2))

        publish_result = publish_container(base_url, access_token, user_id, container_id)
        print(json.dumps({"publish_result": publish_result}, indent=2))
        return 0

    if args.command == "status":
        data = get_container_status(base_url, access_token, args.container_id)
        print(json.dumps(data, indent=2))
        return 0

    if args.command == "save":
        if not args.media_id and not args.url:
            raise RuntimeError("Provide --id, --url, or both.")
        entry = save_post(
            base_url=base_url,
            access_token=access_token,
            save_path=args.save_path,
            media_id=args.media_id,
            url=args.url,
            note=args.note,
            group=args.group,
        )
        print(json.dumps(entry, indent=2))
        return 0

    if args.command == "list-saves":
        saves = _load_saves(args.save_path)
        if args.group:
            saves = [s for s in saves if s.get("group") == args.group]
        if args.query:
            query = args.query.lower()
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
        print(json.dumps(saves, indent=2))
        return 0

    if args.command == "set-group":
        if not args.media_id and not args.url:
            raise RuntimeError("Provide --id or --url to identify the save.")
        saves = _load_saves(args.save_path)
        updated = 0
        for s in saves:
            if args.media_id and s.get("media_id") == args.media_id:
                s["group"] = args.group
                updated += 1
            if args.url and s.get("url") == args.url:
                s["group"] = args.group
                updated += 1
        if updated == 0:
            raise RuntimeError("No matching save found.")
        _write_saves(args.save_path, saves)
        print(json.dumps({"updated": updated, "group": args.group}, indent=2))
        return 0

    if args.command == "list-groups":
        saves = _load_saves(args.save_path)
        groups = sorted({s.get("group") for s in saves if s.get("group")})
        print(json.dumps(groups, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return_code = 1
        raise SystemExit(return_code)
