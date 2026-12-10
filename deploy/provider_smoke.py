#!/usr/bin/env python3
"""Provider-neutral lecture-generator smoke test using Python stdlib only.

Run locally or through an SSH tunnel to a VM. Does not create or modify cloud
resources. Only --full uploads PDFs and asks the deployed app to generate/export.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
import re
import zipfile
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PROVIDERS = ('multipass', 'jetstream2', 'aws', 'google-cloud')


def request(url: str, method: str = 'GET', *, body: bytes | None = None,
            content_type: str | None = None, timeout: int = 30) -> tuple[int, bytes, str, float]:
    headers = {}
    if content_type:
        headers['Content-Type'] = content_type
    req = Request(url, data=body, method=method, headers=headers)
    start = time.monotonic()
    try:
        with urlopen(req, timeout=timeout) as response:
            return response.status, response.read(), response.headers.get('Content-Type', ''), round(time.monotonic()-start, 3)
    except HTTPError as exc:
        return exc.code, exc.read(2500), exc.headers.get('Content-Type', ''), round(time.monotonic()-start, 3)


def multipart(fields: dict[str, str], paths: list[Path]) -> tuple[bytes, str]:
    """Build a bounded multipart body without requiring requests/httpx."""
    boundary = 'lsg_' + uuid.uuid4().hex
    data = bytearray()
    for name, value in fields.items():
        data.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    for path in paths:
        raw = path.read_bytes()
        if len(raw) > 10*1024*1024:
            raise ValueError(f'{path.name}: exceeds 10 MB limit')
        if not raw.startswith(b'%PDF-'):
            raise ValueError(f'{path.name}: not a PDF file')
        safe_name = path.name.replace('"', '_').replace('\r', '_').replace('\n', '_')
        data.extend((f'--{boundary}\r\nContent-Disposition: form-data; name="files"; '
                     f'filename="{safe_name}"\r\nContent-Type: application/pdf\r\n\r\n').encode())
        data.extend(raw)
        data.extend(b'\r\n')
    data.extend(f'--{boundary}--\r\n'.encode())
    return bytes(data), f'multipart/form-data; boundary={boundary}'


def powerpoint_slide_count(blob: bytes) -> int:
    """Validate OOXML PowerPoint structure and count slides without pptx deps."""
    try:
        with zipfile.ZipFile(BytesIO(blob)) as archive:
            names = archive.namelist()
            if '[Content_Types].xml' not in names or 'ppt/presentation.xml' not in names:
                raise ValueError('Missing PowerPoint OOXML structures')
            slide_xml = [name for name in names
                         if re.fullmatch(r'ppt/slides/slide[0-9]+\.xml', name)]
            if not slide_xml:
                raise ValueError('No PowerPoint slides found')
            return len(slide_xml)
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError('Export is not a valid PowerPoint ZIP archive') from exc


def check(provider: str, base_url: str, *, full: bool = False,
          pdfs: list[Path] | None = None, count: int = 12,
          audience: str = 'advanced') -> dict:
    """Run comparable checks against any of the four providers."""
    if provider not in PROVIDERS:
        raise ValueError('Unknown provider')
    base_url = base_url.rstrip('/')
    result = {'provider': provider, 'url': base_url,
              'checked_at_utc': datetime.now(timezone.utc).isoformat(),
              'checks': {}, 'success': False}
    try:
        for path in ('/health', '/lecture-workspace'):
            status, raw, content_type, latency = request(base_url + path)
            result['checks'][path] = {'status': status, 'seconds': latency,
                                      'bytes': len(raw), 'ok': status == 200}
            if status != 200:
                raise RuntimeError(f'{path}: returned HTTP {status}')
        if full:
            pdfs = pdfs or []
            if not pdfs:
                raise ValueError('At least one --pdf is required with --full')
            if not 1 <= len(pdfs) <= 20:
                raise ValueError('Full test supports 1–20 PDFs')
            if not len(pdfs) + 1 <= count <= 60:
                raise ValueError('Slide count must cover all PDFs')
            body, content_type = multipart(
                {'title': 'Multicloud Lecture Smoke Test',
                 'skill_level': audience, 'slide_count': str(count)}, pdfs)
            status, raw, _, latency = request(base_url + '/api/lecture/outline',
                    'POST', body=body, content_type=content_type, timeout=900)
            result['checks']['outline'] = {'status': status, 'seconds': latency,
                                           'ok': status == 200}
            if status != 200:
                raise RuntimeError(f'outline returned HTTP {status}; '
                                   f'body: {raw.decode(errors="replace")[:350]}')
            plan = json.loads(raw)
            outline = plan.get('outline', [])
            if len(outline) + 1 != count:
                raise RuntimeError('Outline slide count does not match request')
            source_ids = {src['source_id'] for src in plan.get('sources', [])}
            used = {sid for slide in outline for sid in slide.get('source_ids', [])}
            if len(source_ids) != len(pdfs) or used != source_ids:
                raise RuntimeError('Outline is missing document coverage')
            result['checks']['outline'].update({'slides': count, 'sources': len(source_ids)})
            payload = json.dumps(plan).encode('utf-8')
            status, output, pptx_type, latency = request(base_url + '/api/lecture/export',
                'POST', body=payload, content_type='application/json', timeout=900)
            slide_total = None
            if status == 200:
                slide_total = powerpoint_slide_count(output)
            good = status == 200 and slide_total == count
            result['checks']['export'] = {'status': status, 'seconds': latency,
                                          'pptx_bytes': len(output),
                                          'slides': slide_total, 'ok': good}
            if not good:
                raise RuntimeError(f'PowerPoint export failed or slide count differed: HTTP {status}')
        result['success'] = True
    except (ValueError, KeyError, TypeError, OSError, URLError, RuntimeError, TimeoutError, json.JSONDecodeError) as exc:
        result['error'] = str(exc)
    return result


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider', required=True, choices=PROVIDERS)
    p.add_argument('--url', default='http://127.0.0.1:8000')
    p.add_argument('--output', type=Path)
    p.add_argument('--full', action='store_true', help='Run PDF outline and PPTX export as well')
    p.add_argument('--pdf', type=Path, action='append', default=[])
    p.add_argument('--slides', type=int, default=12)
    p.add_argument('--audience', choices=['beginner', 'intermediate', 'advanced'], default='advanced')
    args = p.parse_args()
    result = check(args.provider, args.url, full=args.full,
                   pdfs=args.pdf, count=args.slides, audience=args.audience)
    payload = json.dumps(result, indent=2)
    print(payload)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + '\n', encoding='utf-8')
        print(f'Saved report: {args.output}')
    return 0 if result['success'] else 1


if __name__ == '__main__':
    sys.exit(main())
