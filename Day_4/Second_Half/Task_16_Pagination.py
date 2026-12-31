# FDE Week 3 - Day 4
# Task 16: Pagination and Rate Limits

import time

from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from Task_16_API_Client import ApiClient

app = FastAPI(title="FDE Pagination API")

# Sample dataset containing 45 items
items = [
    {"id": i, "name": f"Product {i}"}
    for i in range(1, 46)
]

report = []


def show(message):
    print(message)
    report.append(message)


# Mock cursor pagination endpoint
@app.get("/items")
def get_items(cursor: int = Query(default=0, ge=0)):

    page_size = 15
    end = cursor + page_size

    page_items = items[cursor:end]

    next_cursor = end if end < len(items) else None

    return {
        "items": page_items,
        "next_cursor": next_cursor
    }


# Mock exhausted rate limit for testing
@app.get("/rate-limit-demo")
def rate_limit_demo():

    return JSONResponse(
        content={
            "message": "Mock rate-limit response"
        },
        headers={
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": str(int(time.time()) + 2)
        }
    )


def main():

    client = ApiClient(logger=show)

    try:

        # Test 1: Offset pagination
        show("OFFSET PAGINATION")
        show("-----------------")

        posts, pages = client.offset_paginate(
            "https://jsonplaceholder.typicode.com/posts",
            page_size=20
        )

        show(
            f"Offset: fetched {len(posts)} posts "
            f"in {pages} pages"
        )

        # Test 2: Cursor pagination
        show("\nCURSOR PAGINATION")
        show("-----------------")

        records, calls = client.cursor_paginate(
            "http://127.0.0.1:8002/items"
        )

        show(
            f"Cursor: fetched {len(records)} items "
            f"in {calls} calls"
        )

        # Test 3: Actual GitHub rate limit
        show("\nGITHUB RATE LIMIT")
        show("-----------------")

        response = client.safe_get(
            "https://api.github.com/rate_limit"
        )

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        show(f"Rate limit remaining: {remaining}")

        show(
            "Rate limit reset: "
            + str(response.headers.get("X-RateLimit-Reset"))
        )

        # Test 4: Verify automatic waiting
        show("\nMOCK RATE LIMIT TEST")
        show("--------------------")

        start = time.monotonic()

        client.safe_get(
            "http://127.0.0.1:8002/rate-limit-demo"
        )

        elapsed = time.monotonic() - start

        show(f"Actual waiting time: {elapsed:.2f} seconds")
        show("Rate-limit waiting demonstrated successfully")

        # Required three-line explanation
        show("\nCURSOR VS OFFSET")
        show("Cursor pagination is useful for large, ordered datasets.")
        show("It reduces deep-offset scanning when properly implemented.")
        show("Stable cursors can reduce skipped or duplicate records.")

        show("\nBonus: Reusable ApiClient class demonstrated.")

    finally:

        client.close()

        root = Path(__file__).resolve().parents[2]

        output = (
            root / "reports" / "Day_4" / "16_pagination.txt"
        )

        output.parent.mkdir(parents=True, exist_ok=True)

        output.write_text(
            "\n".join(report),
            encoding="utf-8"
        )


if __name__ == "__main__":
    main()