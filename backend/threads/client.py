import json
import requests
from typing import Any, Dict

from backend.shared.config import require_env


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


def get_profile(base_url: str, access_token: str, fields: str) -> Dict[str, Any]:
    url = f"{base_url}/me"
    params = {"fields": fields}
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
