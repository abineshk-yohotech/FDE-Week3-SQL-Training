# FDE Week 3 - Day 4
# Task 15: Mock Authentication Server

import secrets
import time

from pathlib import Path
from dotenv import dotenv_values
from fastapi import FastAPI, Form, Header, HTTPException
from fastapi.responses import JSONResponse

config = dotenv_values(Path(__file__).with_name(".env"))

CLIENT_ID = config["CLIENT_ID"]
CLIENT_SECRET = config["CLIENT_SECRET"]

TOKEN_LIFETIME = 30

app = FastAPI(title="Mock OAuth Authentication Server")

# Store issued tokens and their expiry times
tokens = {}


@app.post("/token")
def issue_token(
    client_id: str = Form(...),
    client_secret: str = Form(...),
    grant_type: str = Form(...)
):

    if grant_type != "client_credentials":
        raise HTTPException(
            status_code=400,
            detail="Unsupported grant type"
        )

    if (
        not secrets.compare_digest(
            client_id.encode(), CLIENT_ID.encode()
        )
        or not secrets.compare_digest(
            client_secret.encode(), CLIENT_SECRET.encode()
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid client credentials"
        )

    # Generate a random access token
    access_token = secrets.token_urlsafe(32)

    tokens[access_token] = (
        time.monotonic() + TOKEN_LIFETIME
    )

    return JSONResponse(
        content={
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": TOKEN_LIFETIME
        },
        headers={"Cache-Control": "no-store"}
    )


@app.get("/data")
def protected_data(
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Access token missing",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = authorization.split(" ", 1)[1]
    expiry = tokens.get(token)

    if expiry is None or time.monotonic() >= expiry:
        tokens.pop(token, None)

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "data": "FDE protected data",
        "status": "Access granted"
    }