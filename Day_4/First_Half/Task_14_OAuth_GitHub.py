# FDE Week 3 - Day 4
# Task 14: GitHub OAuth 2.0 Authorization Code Flow

import secrets
import hashlib
import base64
import time
import requests

from pathlib import Path
from urllib.parse import urlencode
from dotenv import dotenv_values
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse

# Load credentials securely
config = dotenv_values(Path(__file__).with_name(".env"))

CLIENT_ID = config.get("GITHUB_CLIENT_ID")
CLIENT_SECRET = config.get("GITHUB_CLIENT_SECRET")
REDIRECT_URI = config.get("GITHUB_REDIRECT_URI")

if not all([CLIENT_ID, CLIENT_SECRET, REDIRECT_URI]):
    raise RuntimeError("GitHub OAuth credentials are missing")

if CLIENT_ID == "your_client_id" or CLIENT_SECRET == "your_client_secret":
    raise RuntimeError("Replace placeholder credentials in .env")

app = FastAPI(title="FDE GitHub OAuth")

# Temporary login sessions for our local application
pending_logins = {}

report_path = (
    Path(__file__).resolve().parents[2]
    / "reports"
    / "Day_4"
    / "14_github_oauth.txt"
)


@app.get("/")
def home():
    return {"message": "Open /login to authenticate with GitHub"}


# Step 1: Redirect the user to GitHub
@app.get("/login")
def login(request: Request):

    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    flow_id = secrets.token_urlsafe(32)

    # PKCE code challenge
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=").decode()

    pending_logins.pop(
        request.cookies.get("oauth_flow", ""), None
    )

    pending_logins[flow_id] = {
        "state": state,
        "verifier": verifier,
        "expires": time.time() + 600
    }

    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "read:user",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256"
    }

    url = "https://github.com/login/oauth/authorize?"
    response = RedirectResponse(url + urlencode(params))

    response.set_cookie(
        key="oauth_flow",
        value=flow_id,
        httponly=True,
        samesite="lax",
        max_age=600
    )

    print("Redirecting user to GitHub")

    return response


def callback_response(data, status_code=200):
    response = JSONResponse(
        content=data,
        status_code=status_code,
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer"
        }
    )
    response.delete_cookie("oauth_flow")
    return response


# Step 2: Receive authorization code
@app.get("/callback")
def callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None
):

    flow = pending_logins.pop(
        request.cookies.get("oauth_flow", ""), None
    )

    # Bonus: Validate state to prevent CSRF
    if (
        not flow
        or not state
        or time.time() > flow["expires"]
        or not secrets.compare_digest(
            state.encode(),
            flow["state"].encode()
        )
    ):
        print("Invalid OAuth state rejected")

        return callback_response(
            {"detail": "Invalid OAuth state"},
            400
        )

    if error or not code:
        return callback_response(
            {"detail": "Authorization unsuccessful"},
            400
        )

    print("OAuth state successfully verified")
    print("Authorization code received")

    try:
        # Step 3: Exchange code for access token
        token_response = requests.post(
            "https://github.com/login/oauth/access_token",
            data={
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "code_verifier": flow["verifier"]
            },
            headers={"Accept": "application/json"},
            timeout=15
        )

        token_response.raise_for_status()
        token_data = token_response.json()

        access_token = token_data.get("access_token")

        if not access_token:
            return callback_response(
                {"detail": "Token exchange failed"},
                400
            )

        # Step 4: Retrieve GitHub user information
        user_response = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json"
            },
            timeout=15
        )

        user_response.raise_for_status()

        username = user_response.json()["login"]

    except (requests.RequestException, ValueError, KeyError):
        return callback_response(
            {"detail": "GitHub API request failed"},
            502
        )

    # Mask the access token before displaying it
    masked_token = access_token[:4] + "****"

    result = [
        "GitHub OAuth authentication successful",
        "Authorization code received",
        "OAuth state verification: Passed",
        "PKCE code exchange: Passed",
        f"Token received (masked): {masked_token}",
        f"Logged in as: {username}"
    ]

    output = "\n".join(result)

    print(output)

    # Save actual execution results
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(output, encoding="utf-8")

    return callback_response({
        "message": "GitHub authentication successful",
        "username": username,
        "token": masked_token,
        "state_verified": True
    })