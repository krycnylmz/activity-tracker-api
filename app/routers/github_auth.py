import os
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/auth/github", tags=["github-auth"])

GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_REDIRECT_URI = "http://localhost:8000/auth/github/callback"


@router.get("/login")
def github_login():
    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": GITHUB_REDIRECT_URI,
        "scope": "read:user user:email",
    }
    github_authorize_url = f"https://github.com/login/oauth/authorize?{urlencode(params)}"
    return RedirectResponse(url=github_authorize_url)


@router.get("/callback")
async def github_callback(code: str):
    async with httpx.AsyncClient() as Client:

        data = {
            "client_id": GITHUB_CLIENT_ID,
            "client_secret": GITHUB_CLIENT_SECRET,
            "code": code,
        }

        headers = {"Accept": "application/json"}
        response = await Client.post(
            "https://github.com/login/oauth/access_token", data=data, headers=headers
        )
        token_data = response.json()
        access_token = token_data.get("access_token")

        user_headers = {"Authorization": f"Bearer {access_token}"}
        get_user = await Client.get("https://api.github.com/user", headers=user_headers)
        return get_user.json()
