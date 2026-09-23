import os
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import auth, models, schemas
from app.database import get_db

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
async def github_callback(code: str, db: Session = Depends(get_db)):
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
        user_data = get_user.json()

        if not user_data.get("email"):
            user_email = ""
            emails_response = await Client.get(
                "https://api.github.com/user/emails", headers=user_headers
            )
            emails = emails_response.json()

            for email_info in emails:
                if email_info.get("primary") is True:
                    user_email = email_info.get("email")

            user_data["email"] = user_email

        existing_user = (
            db.query(models.User).filter(models.User.email == user_data["email"]).first()
        )
        if existing_user:
            user = existing_user
        else:
            user = models.User(
                email=user_data["email"],
                name=user_data.get("name"),
                hashed_password=None,
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        token = auth.create_access_token({"user_id": user.id})
        return schemas.Token(access_token=token, token_type="bearer")
