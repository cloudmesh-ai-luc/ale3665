#!/usr/bin/env python3
"""Fetch the three course Markdown lectures for a local, reproducible demo.

Original sources are not redistributed in this repository.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = 'https://raw.githubusercontent.com/cloudmesh-ai/cloudmesh-ai-lecture/main/docs/section/'
SOURCES = (
    ('Cloud_Computing_Introduction.md', BASE + 'cloud/fundamentals/introduction.md', 'cloud computing'),
    ('Cloud_Privacy.md', BASE + 'cloud/topics/privacy.md', 'privacy'),
    ('Cloud_Networking.md', BASE + 'network/network.md', 'network'),
)
DEST = Path(__file__).resolve().parent / 'inputs'
MAX_BYTES_PER_FILE = 1_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true', help='Re-download even if file already exists')
    args = parser.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    total = 0
    for filename, url, expected in SOURCES:
        path = DEST / filename
        if path.exists() and not args.force:
            data = path.read_bytes()
            print(f'EXISTS    {path} ({len(data):,} bytes)')
        else:
            req = Request(url, headers={'User-Agent': 'cloudmesh-ai-course-demo/1.0'})
            try:
                with urlopen(req, timeout=45) as response:
                    data = response.read(MAX_BYTES_PER_FILE + 1)
            except (HTTPError, URLError, TimeoutError, OSError) as exc:
                raise SystemExit(f'Could not download {filename}: {exc}') from exc
            if len(data) > MAX_BYTES_PER_FILE:
                raise SystemExit(f'Unexpectedly large source: {filename}')
            content = data.decode('utf-8-sig')
            if '#' not in content or expected not in content.lower():
                raise SystemExit(f'Source content validation failed: {filename}')
            path.write_bytes(data)
            print(f'DOWNLOADED {path} ({len(data):,} bytes)\n           {url}')
        total += len(data)
    print(f'\nREADY: 3 local Markdown lectures, {total:,} bytes combined.')
    print('Upload all THREE files in one Generate from Documents request.')
    print('These are local originals; do not commit them without redistribution permission.')


if __name__ == '__main__':
    main()
