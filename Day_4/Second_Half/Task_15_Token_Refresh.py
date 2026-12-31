# FDE Week 3 - Day 4
# Task 15: Client Credentials and Token Refresh

import time
import requests

from pathlib import Path
from dotenv import dotenv_values

config = dotenv_values(Path(__file__).with_name(".env"))

BASE_URL = "http://127.0.0.1:8001"

CLIENT_ID = config["CLIENT_ID"]
CLIENT_SECRET = config["CLIENT_SECRET"]

access_token = None
report = []


def show(message):
    print(message)
    report.append(message)


# Acquire a new access token
def get_token():

    response = requests.post(
        f"{BASE_URL}/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "client_credentials"
        },
        timeout=10
    )

    response.raise_for_status()

    data = response.json()
    token = data["access_token"]

    show(f"Token acquired: {token[:4]}****")
    show(f"Token lifetime: {data['expires_in']} seconds")

    return token


# Make an API request with automatic retry
def call_api(url):

    global access_token

    if not url.startswith(BASE_URL + "/"):
        raise ValueError("Only local training API URLs are allowed")

    if access_token is None:
        access_token = get_token()

    response = requests.get(
        url,
        headers={
            "Authorization": f"Bearer {access_token}"
        },
        timeout=10
    )

    show(f"GET /data -> {response.status_code}")

    # Refresh token and retry only once
    if response.status_code == 401:

        show("Token expired or invalid, acquiring new token")

        access_token = get_token()

        response = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=10
        )

        show(f"Retry GET /data -> {response.status_code}")

    response.raise_for_status()

    show(f"Response: {response.json()}")

    return response.json()


def main():

    show("Client Credentials Flow")
    show("-----------------------")

    start_time = time.monotonic()

    call_api(f"{BASE_URL}/data")

    # Continue making requests beyond token expiration
    for delay in [10, 10, 11]:

        show(f"\nWaiting {delay} seconds...")
        time.sleep(delay)

        elapsed = time.monotonic() - start_time
        show(f"Elapsed time: {elapsed:.1f} seconds")

        call_api(f"{BASE_URL}/data")

    show("\nAutomatic token refresh demonstrated successfully")

    root = Path(__file__).resolve().parents[2]

    output = root / "reports" / "Day_4" / "15_token_refresh.txt"

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(report), encoding="utf-8")

    print(f"\nResults saved to: {output}")


if __name__ == "__main__":
    main()