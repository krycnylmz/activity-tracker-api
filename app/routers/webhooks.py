import hashlib
import hmac
import os

from fastapi import APIRouter, HTTPException, Request, status

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

if not GITHUB_WEBHOOK_SECRET:
    raise RuntimeError("Undefined GITHUB_WEBHOOK_SECRET")


@router.post("/github")
async def github_webhook(request: Request):
    body = await request.body()

    xhub_signature = request.headers.get("X-Hub-Signature-256")

    if not xhub_signature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing signature",
        )
    hash_value = hmac.new(GITHUB_WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    expected_signature = f"sha256={hash_value}"
    is_matched = hmac.compare_digest(xhub_signature, expected_signature)

    if not is_matched:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature",
        )
    else:
        return {"status": "ok"}
