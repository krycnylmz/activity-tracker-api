import os

import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

redis_client = redis.from_url(REDIS_URL, decode_responses=True)


def user_scoped_cache_key(resource: str, user_id: int) -> str:
    return f"{resource}:user:{user_id}"
