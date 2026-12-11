#!/usr/bin/env python3
"""Download the professor's original Markdown lecture for reproducible demo use."""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

URL = (
    "https://raw.githubusercontent.com/cloudmesh-ai/cloudmesh-ai-lecture/"
    "main/docs/section/cloud/fundamentals/introduction.md"
)
TARGET = Path(__file__).resolve().parent / "inputs" / "Cloud_Computing_Introduction.md"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Replace an existing local download")
    args = parser.parse_args()
    if TARGET.exists() and not args.force:
        print(f"Already downloaded: {TARGET} ({TARGET.stat().st_size:,} bytes)")
        return
    req = Request(URL, headers={"User-Agent": "lecture-slide-generator-course-demo/1.0"})
    try:
        with urlopen(req, timeout=45) as response:
            data = response.read(1_000_001)
    except (URLError, TimeoutError, OSError) as exc:
        raise SystemExit(f"Cannot retrieve the lecture right now: {exc}") from exc
    if len(data) > 1_000_000:
        raise SystemExit("Unexpectedly large Markdown file; source needs review")
    text = data.decode("utf-8-sig")
    if "#" not in text or "cloud" not in text.casefold():
        raise SystemExit("Source content did not match the expected lecture")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"Downloaded {TARGET} ({len(data):,} bytes) from\n{URL}")


if __name__ == "__main__":
    main()
