#!/usr/bin/env python3
"""Optional source monitor. Never modifies canonical records or promotes claims.

Collects upstream URLs from the catalogue, checks availability and change
markers, and writes a reviewable report. Run it manually or on a schedule;
the site build never performs network calls.
"""
import argparse, json, ssl, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = 'OCC-source-monitor/1.0 (+https://github.com/mgifford/occ)'

def urls():
    found = set()
    def take(value):
        if isinstance(value, str) and value.startswith('https://'):
            found.add(value)
    for b in json.loads((ROOT/'data/blocks.json').read_text()):
        for s in b.get('specifications', []): take(s.get('url'))
        for s in b.get('sources', []): take(s.get('url'))
    who_sources = ROOT/'data/who-dpi-h-sources.json'
    if who_sources.exists():
        for s in json.loads(who_sources.read_text()).get('sources', []): take(s.get('url'))
    for s in json.loads((ROOT/'data/software.json').read_text()):
        take(s.get('homepage'))
        for r in s.get('repositories', []): take(r.get('url'))
        for src in s.get('sources', []): take(src.get('url'))
    return sorted(found)

def check(url):
    ctx = ssl.create_default_context()
    for method in ('HEAD', 'GET'):
        try:
            req = urllib.request.Request(url, method=method, headers={'User-Agent': UA, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
                return {'url': url, 'status': r.status, 'final': r.geturl(),
                        'etag': r.headers.get('ETag'), 'last_modified': r.headers.get('Last-Modified')}
        except urllib.error.HTTPError as e:
            if method == 'GET' or e.code not in (405, 403):
                return {'url': url, 'status': e.code, 'final': url, 'error': str(e.reason)[:120]}
        except Exception as e:
            last = f'{type(e).__name__}: {str(e)[:120]}'
    return {'url': url, 'status': 0, 'final': url, 'error': last}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', help='Write the report here; prints a summary otherwise.')
    parser.add_argument('--limit', type=int, default=0, help='Check only the first N URLs.')
    args = parser.parse_args()
    targets = urls()
    if args.limit:
        targets = targets[:args.limit]
    started = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, targets))
    problems = [r for r in results if r['status'] == 0 or r['status'] >= 400]
    report = {'checked_at': started, 'total': len(results), 'problems': len(problems), 'results': results}
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2) + '\n')
    print(f"checked {len(results)} sources: {len(problems)} problem(s)")
    for r in problems:
        print(f"  {r['status']:>3} {r['url']} {r.get('error','')}")
    return 1 if problems else 0

if __name__ == '__main__':
    sys.exit(main())
