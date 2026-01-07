import pytest
from backend.shared.config import require_env, DEFAULT_THREADS_BASE_URL, DEFAULT_SAVE_PATH, DEFAULT_PROFILE_FIELDS


def test_default_constants():
    assert DEFAULT_THREADS_BASE_URL == "https://graph.threads.net/v1.0"
    assert DEFAULT_SAVE_PATH == "saved_posts.json"
    assert DEFAULT_PROFILE_FIELDS == "id,username,name,threads_profile_picture_url,threads_biography,is_verified"


def test_require_env_with_missing_variable():
    with pytest.raises(RuntimeError) as exc_info:
        require_env("NONEXISTENT_ENV_VAR")
    assert "Missing required environment variable" in str(exc_info.value)
