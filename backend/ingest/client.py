import json
import os
import time
import urllib.error
import urllib.request

BASE_URL = "https://api.massive.com/v2/aggs/grouped/locale/us/market/stocks"


def fetch_day(date: str, api_key: str, attempts: int = 3) -> list[dict]:
    """Return every stock's bar for one date, or [] if the market was closed."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    request = urllib.request.Request(
        f"{BASE_URL}/{date}?adjusted=true",
        headers={"Authorization": f"Bearer {api_key}"},
    )

    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.load(response)
            return data.get("results", [])
        except urllib.error.HTTPError as error:
            if error.code != 429 and error.code < 500:
                raise
            if attempt == attempts - 1:
                raise
            error.close()
            time.sleep(2**attempt)

    raise RuntimeError("Request failed without an HTTP error")


if __name__ == "__main__":
    key = os.environ["MASSIVE_API_KEY"]
    print(len(fetch_day("2026-12-30", key)))
    print(len(fetch_day("2026-12-25", key)))
