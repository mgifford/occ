#!/usr/bin/env python3
"""Build the Pagefind index for the generated OCC site.

Run this after tools/build.py. It needs Node/npx but is not part of the
standard-library build: the committed pagefind/ bundle is what GitHub Pages
serves. The Pagefind CLI version is pinned so a rebuild is reproducible.
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGEFIND_VERSION = '1.4.0'
OUTPUT = ROOT / 'pagefind'


def main():
    if shutil.which('npx') is None:
        print('npx is required to build the Pagefind index. Install Node.js and retry.', file=sys.stderr)
        return 1
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    command = [
        'npx', '--yes', f'pagefind@{PAGEFIND_VERSION}',
        '--site', str(ROOT),
        '--output-subdir', 'pagefind',
        '--force-language', 'en',
        '--quiet',
    ]
    completed = subprocess.run(command, cwd=ROOT)
    if completed.returncode:
        return completed.returncode
    entry_path = OUTPUT / 'pagefind-entry.json'
    if not entry_path.exists():
        print('Pagefind did not write pagefind-entry.json.', file=sys.stderr)
        return 1
    entry = json.loads(entry_path.read_text())
    if entry.get('version') != PAGEFIND_VERSION:
        print(f'Expected Pagefind {PAGEFIND_VERSION}, got {entry.get("version")!r}.', file=sys.stderr)
        return 1
    pages = entry.get('languages', {}).get('en', {}).get('page_count', 0)
    if not pages:
        print('Pagefind indexed no English pages. Run tools/build.py first.', file=sys.stderr)
        return 1
    print(f'Pagefind {PAGEFIND_VERSION}: indexed {pages} pages into pagefind/.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
