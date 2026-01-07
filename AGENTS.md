# Agent Guidelines for API-EXPRMS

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
│   ├── threads/               # Threads API tests
│   └── shared/                # Shared utilities tests
└── requirements.txt
```

## Build / Lint / Test Commands

### Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest  # For testing
```

### Running the CLI
```bash
# Fetch profile
python3 -m backend.main profile

# Publish a text post
python3 -m backend.main post --text "Hello from the Threads API"

# Check container status
python3 -m backend.main status --container-id <CONTAINER_ID>

# Save a post
python3 -m backend.main save --id <MEDIA_ID> --note "note" --group groupName

# List saved posts
python3 -m backend.main list-saves
```

### Testing
```bash
pytest                           # Run all tests
pytest -xvs                      # Run with verbose output, stop on first failure
pytest -k test_specific_function # Run tests matching pattern
pytest tests/test_file.py        # Run specific test file
```

### Recommended Tooling (Not Yet Implemented)
```bash
# Type checking (if mypy is added)
mypy backend/

# Linting (if flake8 or ruff is added)
flake8 backend/
ruff check backend/

# Formatting (if black is added)
black backend/
```

## Code Style Guidelines

### Imports
- Standard library imports first (e.g., `import argparse`, `import json`, `import os`)
- Third-party imports second (e.g., `import requests`, `from dotenv import load_dotenv`)
- Each import on its own line
- Use absolute imports within the project (not applicable for single-file projects)

### Formatting
- Use 4 spaces for indentation (no tabs)
- Maximum line length: 120 characters (flexible but prefer readable lines)
- Use f-strings for string interpolation: `f"{base_url}/me"`
- Use trailing commas in multi-line lists/dicts for readability

### Types
- Use type hints from `typing` module: `Any`, `Dict`, `List`
- Use Python 3.10+ union syntax where appropriate: `str | None`
- Annotate function return types: `def get_profile(...) -> Dict[str, Any]`
- Annotate function parameters: `def save_post(..., media_id: str | None, ...)`

### Naming Conventions
- Functions and variables: `snake_case` (e.g., `get_profile`, `container_id`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_FIELDS`, `DEFAULT_SAVE_PATH`)
- Private/internal functions: `_leading_underscore` (e.g., `_require_env`, `_request`)
- Type variables: `PascalCase` (e.g., `Any`, `Dict`, `List`)

### Error Handling
- Raise `RuntimeError` for application-level errors with descriptive messages
- Use `raise RuntimeError(f"Missing required environment variable: {name}")` patterns
- Check required environment variables early (e.g., `_require_env` helper)
- Validate HTTP responses: `if not response.ok: raise RuntimeError(...)`
- Use try-except for JSON parsing with fallback to raw text

### File I/O
- Use `encoding="utf-8"` explicitly when opening files
- Check file existence before reading: `if not os.path.exists(path): return []`
- Use context managers: `with open(path, "r", encoding="utf-8") as handle:`

### CLI Patterns (argparse)
- Use `subparsers` for multi-command CLIs with `dest="command", required=True`
- Set `add_argument("--flag", required=True, help="description")`
- Use `args = parser.parse_args()` and match on `args.command`
- Return `0` for success, `1` for errors from `main()`
- Use `if __name__ == "__main__": raise SystemExit(main())` pattern

### API Requests
- Centralize request logic in helper functions (e.g., `_request`)
- Always pass `access_token` in params for authenticated requests
- Use explicit HTTP methods: `requests.request(method, url, ...)`
- Handle JSON parsing errors gracefully with fallback to raw text

### JSON Operations
- Use `json.dump(saves, handle, indent=2)` for pretty-printed output
- Use `json.dumps(data, indent=2)` for printing to stdout
- Store timestamps in ISO format: `datetime.now(timezone.utc).isoformat()`

### Environment Configuration
- Use `python-dotenv` for `.env` files: `load_dotenv()`
- Provide `.env.example` with placeholder values (empty strings)
- Default configuration values via `os.getenv("VAR", "default_value")`

### Code Organization
- Define constants at module top level
- Group related functions together (e.g., all API functions, all file I/O functions)
- Private helper functions before public functions
- CLI entry point in `backend/main.py` using `python -m backend.main`
- Keep functions focused and single-responsibility
- Use module-based structure: `backend/shared/` for utilities, `backend/<api>/` for specific APIs
- Import modules using absolute imports: `import backend.threads.client as client`

### Security
- Never commit `.env` files with actual secrets
- Keep tokens out of logs (already handled by not logging raw requests)
- Use environment variables for all credentials
