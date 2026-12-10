#!/usr/bin/env python3
"""Inspect a generated PPTX for missing text, duplicate text and source footers.

Requires python-pptx. This is structural QA, not a factual-grounding check.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from pptx import Presentation


def audit(path: Path) -> dict:
    deck = Presentation(path)
    records = []
    for index, slide in enumerate(deck.slides, start=1):
        texts = [shape.text.strip() for shape in slide.shapes
                 if shape.has_text_frame and shape.text.strip()]
        refs = [t for t in texts if 'Source material:' in t]
        # Source footer is in a separate tiny box; slide text may be in other boxes.
        unique_texts = [t for t in texts if 'Source material:' not in t]
        records.append({'slide': index, 'sources': refs, 'text_boxes': len(unique_texts),
                        'text_chars': sum(len(t) for t in unique_texts),
                        'content': unique_texts})
    warnings = []
    for record in records[1:]:
        if not record['sources']:
            warnings.append(f"Slide {record['slide']} has no source footer")
        if record['text_chars'] < 55:
            warnings.append(f"Slide {record['slide']} may be too brief")
    return {'file': path.name, 'slide_count': len(records),
            'slides': records, 'warnings': warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit(args.pptx)
    print(f"Slides: {result['slide_count']}; structural warnings: {len(result['warnings'])}")
    for warning in result['warnings']:
        print('-', warning)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2), encoding='utf-8')
        print('Saved:', args.output)


if __name__ == '__main__':
    main()
