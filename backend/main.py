import argparse
import json
import os
import sys

import backend.shared.config as config
import backend.threads.cli as threads_cli


def main() -> int:
    parser = argparse.ArgumentParser(description="Meta Threads API quickstart")
    subparsers = parser.add_subparsers(dest="command", required=True)

    profile_parser = subparsers.add_parser("profile", help="Fetch the app-scoped profile")
    profile_parser.add_argument("--fields", default=config.DEFAULT_PROFILE_FIELDS, help="Comma-separated fields")

    post_parser = subparsers.add_parser("post", help="Publish a text post")
    post_parser.add_argument("--text", required=True, help="Text for the post")

    status_parser = subparsers.add_parser("status", help="Check container status")
    status_parser.add_argument("--container-id", required=True, help="Container id from create call")

    save_parser = subparsers.add_parser("save", help="Save a post locally (id and/or URL)")
    save_parser.add_argument("--id", dest="media_id", help="Threads media id")
    save_parser.add_argument("--url", help="Threads post URL")
    save_parser.add_argument("--note", help="Optional note to keep with the save")
    save_parser.add_argument("--group", help="Optional group name for organization")
    save_parser.add_argument("--save-path", default=config.DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    list_parser = subparsers.add_parser("list-saves", help="List locally saved posts")
    list_parser.add_argument("--save-path", default=config.DEFAULT_SAVE_PATH, help="Path to saved posts JSON")
    list_parser.add_argument("--group", help="Filter by group name")
    list_parser.add_argument("--query", help="Filter by keyword in note, text, username, or URL")

    group_parser = subparsers.add_parser("set-group", help="Assign or change a save's group")
    group_parser.add_argument("--id", dest="media_id", help="Threads media id")
    group_parser.add_argument("--url", help="Threads post URL")
    group_parser.add_argument("--group", required=True, help="Group name to set")
    group_parser.add_argument("--save-path", default=config.DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    groups_parser = subparsers.add_parser("list-groups", help="List existing group names")
    groups_parser.add_argument("--save-path", default=config.DEFAULT_SAVE_PATH, help="Path to saved posts JSON")

    args = parser.parse_args()

    base_url = os.getenv("THREADS_BASE_URL", config.DEFAULT_THREADS_BASE_URL)
    access_token = config.require_env("THREADS_ACCESS_TOKEN")

    if args.command == "profile":
        data = threads_cli.handle_profile(base_url, access_token, args.fields)
        print(json.dumps(data, indent=2))
        return 0

    if args.command == "post":
        result = threads_cli.handle_post(base_url, access_token, args.text)
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "status":
        data = threads_cli.handle_status(base_url, access_token, args.container_id)
        print(json.dumps(data, indent=2))
        return 0

    if args.command == "save":
        entry = threads_cli.handle_save(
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
        saves = threads_cli.handle_list_saves(args.save_path, args.group, args.query)
        print(json.dumps(saves, indent=2))
        return 0

    if args.command == "set-group":
        result = threads_cli.handle_set_group(args.save_path, args.media_id, args.url, args.group)
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "list-groups":
        groups = threads_cli.handle_list_groups(args.save_path)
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
