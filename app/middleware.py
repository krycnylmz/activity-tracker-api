import os

from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.auth import decode_token_user_id
from app.rate_limit import check_rate_limit


async def rate_limit_middleware(request: Request, call_next):
    # If it's "TESTING", skip to check rate limitting
    if os.getenv("TESTING") == "true":
        return await call_next(request)

    # Get the auth header(Bearer a3da...) and client ip address
    auth_header = request.headers.get("Authorization")
    client_ip = request.client.host

    identifier = f"ip:{client_ip}"

    if auth_header:

        token = auth_header.split(" ")[1]
        user_id = decode_token_user_id(token)
        identifier = f"user:{user_id}" if user_id else f"ip:{client_ip}"

    if not check_rate_limit(identifier):

        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "You have reached the limit, please wait a few second"},
        )

    else:
        response = await call_next(request)
        return response
