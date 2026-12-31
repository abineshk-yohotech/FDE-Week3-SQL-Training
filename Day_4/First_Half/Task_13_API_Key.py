# FDE Week 3 - Day 4
# Task 13: API Key Authentication

import secrets
from pathlib import Path
from dotenv import dotenv_values
from fastapi import FastAPI, Header, Depends, HTTPException

# Load API key from the environment file
env_path = Path(__file__).with_name(".env")
config = dotenv_values(env_path)

API_KEY = config.get("API_KEY")

if not API_KEY:
    raise RuntimeError("API_KEY is missing in the .env file")

app = FastAPI(title="FDE API Key Authentication")


# Reusable authentication dependency
def verify_api_key(
    api_key: str | None = Header(
        default=None,
        alias="X-API-Key"
    )
):
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key missing"
        )

    if not secrets.compare_digest(
        api_key.encode(),
        API_KEY.encode()
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )


# First protected endpoint
@app.get(
    "/secure-data",
    dependencies=[Depends(verify_api_key)]
)
def secure_data():
    return {"data": "secret"}


# Second protected endpoint
@app.get(
    "/secure-profile",
    dependencies=[Depends(verify_api_key)]
)
def secure_profile():
    return {"message": "Access granted"}