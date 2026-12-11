#!/usr/bin/env python3
"""Verify the three-lecture PPTX; optionally publish real screenshot evidence to MkDocs."""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECK = ROOT / 'demo/results/Cloud_Computing_Privacy_Networking_Demo.pptx'
SCREEN_DIR = ROOT / 'docs/assets/demo'
SCREENSHOTS = (
    ('01_three_lectures_selected.png', 'Three lecture files selected in Generate from Documents'),
    ('02_combined_outline.png', 'Qwen-generated outline using all three sources'),
    ('03_powerpoint_result.png', 'Generated combined PowerPoint opened in PowerPoint'),
)
SOURCES = ('Cloud_Computing_Introduction.md', 'Cloud_Privacy.md', 'Cloud_Networking.md')
START = '<!-- THREE_LECTURE_EVIDENCE_START -->'
END = '<!-- THREE_LECTURE_EVIDENCE_END -->'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-slides', type=int, default=12)
    parser.add_argument('--publish-evidence', action='store_true', help='Insert evidence links only after successful validation')
    args = parser.parse_args()
    if not DECK.is_file():
        raise SystemExit(f'MISSING: {DECK}. First generate and save the REAL combined PPTX.')
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise SystemExit('python-pptx is required in your lecture-generator venv.') from exc

    prs = Presentation(str(DECK))
    all_text = '\n'.join(shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame)
    print(f'Slides: {len(prs.slides)} (expected {args.expected_slides})')
    if len(prs.slides) != args.expected_slides:
        raise SystemExit('FAIL: PowerPoint does not contain the requested slide count.')
    aliases = {
        'Cloud_Computing_Introduction.md': (
            'Cloud_Computing_Introduction.md',
            'Cloud_Introduction.md',
        ),
    }
    missing = [
        name for name in SOURCES
        if not any(alias in all_text for alias in aliases.get(name, (name,)))
    ]
    for name in SOURCES:
        print(('MISSING' if name in missing else 'CITED  ') + ': ' + name)
    if missing:
        raise SystemExit('FAIL: Export must cite all three lecture sources. Do not publish yet.')

    print('PASS: PPTX has the expected slide count and refers to all three original lectures.')
    print('NOTE: Still inspect content, design, and factual correctness visually.')
    if not args.publish_evidence:
        return

    missing_png = [p.name for p in (SCREEN_DIR / n for n, _ in SCREENSHOTS) if not p.is_file()]
    if missing_png:
        raise SystemExit('Screenshots missing from docs/assets/demo/: ' + ', '.join(missing_png))

    page = ROOT / 'docs/demo.md'
    content = page.read_text(encoding='utf-8')
    if content.count(START) != 1 or content.count(END) != 1:
        raise SystemExit('Expected screenshot markers not found exactly once in docs/demo.md')
    middle = '\n\n' + '\n\n'.join(
        f'**{i}. {caption}**\n\n![{caption}](assets/demo/{filename})'
        for i, (filename, caption) in enumerate(SCREENSHOTS, 1)
    ) + '\n\n'
    middle += ('**Verified PowerPoint:** '
               '[Cloud Computing, Privacy and Networking demo]('
               'https://github.com/cloudmesh-ai-luc/ale3665/blob/main/'
               'demo/results/Cloud_Computing_Privacy_Networking_Demo.pptx)\n\n')
    a = content.index(START) + len(START)
    b = content.index(END)
    content = content[:a] + middle + content[b:]
    page.write_text(content, encoding='utf-8')
    print('PUBLISHED EVIDENCE LOCALLY in docs/demo.md (no Git commit/push).')


if __name__ == '__main__':
    main()
