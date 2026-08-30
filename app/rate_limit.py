import time

from app.cache import redis_client

BUCKET_CAPACITY = 12  # max tokens a bucket can hold
REFILL_RATE_SECONDS = 5  # 1 new token every 5 seconds


def check_rate_limit(identifier: str) -> bool:
    """
    Returns True if the request is allowed, False if rate-limited.
    Uses the token bucket algorithm, backed by Redis.
    """
    key = f"rate_limit:{identifier}"
    now = time.time()

    bucket = redis_client.hgetall(key)

    if bucket:
        tokens = float(bucket["tokens"])
        last_refill = float(bucket["last_refill"])
    else:
        # first request ever for this identifier - start with a full bucket
        tokens = BUCKET_CAPACITY
        last_refill = now

    elapsed = now - last_refill
    deserved_tokens = elapsed / REFILL_RATE_SECONDS
    tokens = min(tokens + deserved_tokens, BUCKET_CAPACITY)

    if tokens >= 1:
        tokens -= 1  # spend 1 token
        allowed = True
    else:
        allowed = False

    redis_client.hset(key, mapping={"tokens": str(tokens), "last_refill": str(now)})

    return allowed
