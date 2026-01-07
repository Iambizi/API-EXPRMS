import os
from dotenv import load_dotenv

load_dotenv()


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


DEFAULT_THREADS_BASE_URL = "https://graph.threads.net/v1.0"
DEFAULT_SAVE_PATH = "saved_posts.json"
DEFAULT_PROFILE_FIELDS = "id,username,name,threads_profile_picture_url,threads_biography,is_verified"
