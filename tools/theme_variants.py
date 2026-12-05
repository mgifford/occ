#!/usr/bin/env python3
"""Generate forced light/dark SVG variants so a manual theme choice also changes figures."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'theme'

def media_block(text):
    needle = '@media (prefers-color-scheme: dark)'
    start = text.find(needle)
    if start == -1:
        return None
    brace = text.find('{', start)
    depth = 1
    i = brace + 1
    while depth:
        if text[i] == '{': depth += 1
        elif text[i] == '}': depth -= 1
        i += 1
    return start, i

def main():
    OUT.mkdir(exist_ok=True)
    count = 0
    for folder in ('illustrations', 'diagrams'):
        for path in sorted((ROOT / 'assets' / folder).glob('*.svg')):
            text = path.read_text()
            block = media_block(text)
            if not block:
                print('skip (no theme):', path.name)
                continue
            start, end = block
            light = text[:start] + text[end:]
            dark = text[:start] + text[start:end].replace(
                '@media (prefers-color-scheme: dark)', '@media all', 1) + text[end:]
            stem = path.stem
            (OUT / f'{stem}-light.svg').write_text(light)
            (OUT / f'{stem}-dark.svg').write_text(dark)
            count += 1
    print(f'wrote {count*2} variants to assets/theme/')

if __name__ == '__main__':
    main()
