from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from statistics import mean

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

CASES = [
    "Nike",
    "Samsung",
    "Yoga Mat",
    "wireles",
    "laptop bag",
    "run",
    "nik shose",
    "samsng phone",
    "wireles hedphone",
    "Sony",
    "Smartphones",
    "JBL speaker",
    "something to carry my laptop",
    "device for listening to music",
    "shoes for morning running",
    "quantum spaceship hull plating",
    "zzzzqwerty",
]


def search(query: str) -> dict:
    url = f"{BASE}/search?q={urllib.parse.quote(query)}&limit=10"
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    times = []
    for query in CASES:
        payload = search(query)
        times.append(payload["took_ms"])
        names = [item["name"] for item in payload["results"][:3]]
        print(f"{payload['took_ms']:7.1f} ms | {query!r:40} | {names}")
    print(f"\nAverage search-response time: {mean(times):.1f} ms over {len(times)} queries")


if __name__ == "__main__":
    main()
