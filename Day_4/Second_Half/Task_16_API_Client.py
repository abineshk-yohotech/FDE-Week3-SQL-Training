# FDE Week 3 - Day 4
# Task 16 Bonus: Reusable API Client

import math
import time
import requests


class ApiClient:

    def __init__(self, logger=print):

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "FDE-Training-API-Client"
        })

        self.log = logger

    def safe_get(self, url, **params):

        # Allow a maximum of one rate-limit retry
        for attempt in range(2):

            response = self.session.get(
                url,
                params=params,
                timeout=20
            )

            remaining = response.headers.get(
                "X-RateLimit-Remaining"
            )

            reset = response.headers.get(
                "X-RateLimit-Reset"
            )

            retry_after = response.headers.get(
                "Retry-After"
            )

            wait_seconds = 0

            # Wait until the rate-limit window resets
            if remaining == "0":

                if reset is None:
                    raise RuntimeError(
                        "Rate limit reached without reset time"
                    )

                wait_seconds = max(
                    1,
                    math.ceil(int(reset) - time.time()) + 1
                )

            if retry_after and retry_after.isdigit():
                wait_seconds = max(
                    wait_seconds, int(retry_after)
                )

            if response.status_code == 429:
                wait_seconds = max(wait_seconds, 1)

                if not reset and not retry_after:
                    wait_seconds = 60

            # Retry once after waiting
            if response.status_code in (403, 429):

                if wait_seconds and attempt == 0:

                    self.log(
                        f"Rate limited. Waiting {wait_seconds}s"
                    )

                    time.sleep(wait_seconds)
                    continue

            response.raise_for_status()

            if remaining == "0":

                self.log(
                    f"Rate limit remaining: 0. "
                    f"Waiting {wait_seconds}s until reset"
                )

                time.sleep(wait_seconds)

            return response

        raise RuntimeError("API retry unsuccessful")

    # Offset pagination
    def offset_paginate(self, url, page_size=20):

        records = []
        page = 1
        seen_ids = set()

        while page <= 1000:

            response = self.safe_get(
                url,
                _page=page,
                _limit=page_size
            )

            items = response.json()

            if not items:
                self.log(f"Page {page}: Empty, stopping")
                return records, page - 1

            for item in items:

                if item["id"] in seen_ids:
                    raise RuntimeError(
                        "Duplicate record detected in pagination"
                    )

                seen_ids.add(item["id"])

            records.extend(items)

            self.log(
                f"Page {page}: {len(items)} posts"
            )

            page += 1

        raise RuntimeError("Pagination limit exceeded")

    # Cursor pagination
    def cursor_paginate(self, url):

        records = []
        cursor = 0
        calls = 0
        seen_cursors = set()

        while calls < 1000:

            if cursor in seen_cursors:
                raise RuntimeError("Repeated cursor detected")

            seen_cursors.add(cursor)

            response = self.safe_get(
                url,
                cursor=cursor
            )

            data = response.json()

            records.extend(data["items"])
            calls += 1

            cursor = data.get("next_cursor")

            self.log(
                f"Call {calls}: "
                f"{len(data['items'])} items, "
                f"next cursor: {cursor}"
            )

            if cursor is None:
                return records, calls

        raise RuntimeError("Cursor pagination limit exceeded")

    def close(self):
        self.session.close()