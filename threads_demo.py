#!/usr/bin/env python3
import argparse
import json
import os
import sys
from typing import Any, Dict

import requests
from dotenv import load_dotenv

DEFAULT_FIELDS = "id,username,name,threads_profile_picture_url,threads_biography,is_verified"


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

    return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return_code = 1
        raise SystemExit(return_code)
