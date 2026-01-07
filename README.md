# API-EXPRMS

API experimentation platform with backend (Python) and frontend (React/Next.js) support.

Currently features a Meta Threads API module with CLI tools.

## Project Structure
```
API-EXPRMS/
├── backend/                    # Python backend code
│   ├── threads/               # Threads API module
│   │   ├── client.py          # API client methods
│   │   └── cli.py             # CLI command handlers
│   ├── shared/                # Shared utilities
│   │   ├── config.py          # Configuration & env handling
│   │   └── storage.py         # Local storage utilities
│   └── main.py                # CLI entry point
├── frontend/                  # React/Next.js frontend (future)
├── tests/                     # Test suite
└── README.md
```

## Threads API Module

### What it does
- Fetch the app-scoped Threads profile for the access token user.
- Publish a basic text post (create container -> publish).
- Check container status.
- Save and manage posts locally.

## Prereqs from the Threads docs
- Create a Meta app with the Threads use case.
- Use a Threads app ID + secret (the Threads use case creates two app IDs).
- Use the Authorization Window to get a Threads user access token.
- Required permissions:
  - threads_basic (required for all endpoints)
  - threads_content_publish (required for publishing)

Notes from the docs:
- Threads user access tokens can be short-lived (1 hour) or long-lived (60 days).
- Long-lived tokens can be refreshed with GET /refresh_access_token.
- Non-test users need App Review approval + your app published to grant permissions.

## Setup
1) Create and activate a virtualenv
2) Install deps

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3) Create your env file

```bash
cp .env.example .env
```

Fill in:
- `THREADS_ACCESS_TOKEN`
- (optional) `THREADS_USER_ID` (the script can fetch it via /me)

## Run examples

### Threads CLI

Fetch profile:

```bash
python -m backend.main profile
```

Publish a text post:

```bash
python -m backend.main post --text "Hello from the Threads API"
```

Check container status:

```bash
python -m backend.main status --container-id <CONTAINER_ID>
```

### Local Saves

You can save posts locally to `saved_posts.json` for later tinkering.

Save by media id (fetches metadata):

```bash
python -m backend.main save --id <MEDIA_ID> --note "cool UI idea" --group inspiration
```

Save by URL only (stores the URL as-is):

```bash
python -m backend.main save --url "https://www.threads.net/@user/post/xyz"
```

List saved posts:

```bash
python -m backend.main list-saves
```

Filter saved posts:

```bash
python -m backend.main list-saves --group inspiration
python -m backend.main list-saves --query "auth flow"
```

Set or change a group:

```bash
python -m backend.main set-group --id <MEDIA_ID> --group tutorials
```

List groups:

```bash
python -m backend.main list-groups
```

## API endpoints used
Base URL can be `https://graph.threads.net/v1.0` or `https://graph.threads.com/v1.0`.

- `GET /me?fields=...` (profile)
- `POST /{threads-user-id}/threads` (create media container)
- `POST /{threads-user-id}/threads_publish` (publish container)
- `GET /{threads-container-id}?fields=status,error_message` (status)
- `GET /{threads-media-id}?fields=...` (fetch post metadata)

## References
- https://developers.facebook.com/docs/threads/
- https://developers.facebook.com/docs/threads/get-started
- https://developers.facebook.com/docs/threads/reference/publishing
- https://developers.facebook.com/docs/threads/threads-profiles
