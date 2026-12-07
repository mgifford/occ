#!/usr/bin/env python3
"""Check external links in the published OCC HTML. Standard library only.

Internal links are checked by tools/check.py. This script reports external
broken links, server errors and bot-blocked responses; it does not modify files.
"""
import argparse, html, json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = 'OCC-link-check/1.0 (+https://mgifford.github.io/occ/)'
BLOCKED = {401, 403, 405, 406, 429, 451, 501}
BROKEN = {404, 410}

def external_links():
    links = {}
    pages = sorted(ROOT.glob('*.html')) + sorted((ROOT / 'journeys').glob('*.html'))
    for page in pages:
        text = page.read_text(encoding='utf-8')
        for url in re.findall(r'(?:href|src)="(https?://[^"]+)"', text):
            links.setdefault(html.unescape(url), set()).add(page.name)
    return links

def request(url, method):
    """Use curl for TLS/HTTP compatibility; return status and final URL."""
    cmd = ['curl', '-sS', '-L', '--http1.1', '--max-time', '20', '--connect-timeout', '10',
           '--max-redirs', '5', '-A', UA, '-H',
           'Accept: text/html,application/xhtml+xml,*/*;q=0.8',
           '-o', '/dev/null', '-w', '%{http_code}\t%{url_effective}']
    if method == 'HEAD':
        cmd.append('-I')
    cmd.append(url)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = proc.stdout.strip()
    code, _, final = out.partition('\t')
    try:
        return int(code), final or url
    except ValueError:
        return 0, url

def check(url):
    last = None
    for attempt in range(3):
        for method in ('HEAD', 'GET'):
            status, final = request(url, method)
            if 200 <= status < 400:
                return 'ok', status, final
            if status in BLOCKED:
                return 'blocked', status, final
            if status in BROKEN:
                return 'broken', status, final
            if 500 <= status < 600:
                last = ('server-error', status, final)
                break
            if method == 'HEAD' and status in (0, 400, 405, 406, 501):
                continue
            last = ('broken', status, final)
            break
        time.sleep(1.2 * (attempt + 1))
    return last or ('error', 'unknown', url)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', default='link-report.md')
    ap.add_argument('--json', default='link-report.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--limit', type=int, default=0, help='limit links for a smoke test')
    args = ap.parse_args()
    links = external_links()
    urls = sorted(links)
    if args.limit:
        urls = urls[:args.limit]
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check, u): u for u in urls}
        for i, fut in enumerate(as_completed(futures), 1):
            url = futures[fut]
            status, code, final = fut.result()
            results.append({'url': url, 'status': status, 'code': code,
                            'final': final, 'pages': sorted(links[url])})
            print(f'[{i}/{len(urls)}] {status:12} {code} {url}', file=sys.stderr)
    order = {'broken': 0, 'server-error': 1, 'error': 2, 'blocked': 3, 'ok': 4}
    results.sort(key=lambda r: (order.get(r['status'], 9), r['url']))
    broken = [r for r in results if r['status'] in ('broken', 'server-error', 'error')]
    blocked = [r for r in results if r['status'] == 'blocked']
    ok = [r for r in results if r['status'] == 'ok']
    lines = ['# Weekly OCC link check', '',
             f'Checked {len(results)} external links across {len({p for r in results for p in r["pages"]})} pages.', '',
             f'- OK: {len(ok)}', f'- Blocked or rate-limited: {len(blocked)}',
             f'- Broken/server/network: {len(broken)}', '']
    if broken:
        lines += ['## Broken links', '']
        for r in broken:
            lines.append(f'- `{r["code"]}` {r["url"]} — cited by {", ".join(r["pages"])}')
        lines.append('')
    if blocked:
        lines += ['## Blocked or rate-limited (not counted as broken)', '']
        for r in blocked:
            lines.append(f'- `{r["code"]}` {r["url"]}')
        lines.append('')
    lines += ['## Notes', '',
              'Internal links are checked separately by `tools/check.py`.',
              'Blocked responses often come from bot protection; verify manually before changing a URL.',
              'This report is an automated check, not a guarantee that a source still supports its quoted claim.']
    Path(args.report).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    Path(args.json).write_text(json.dumps({'checked': len(results), 'results': results}, indent=2) + '\n', encoding='utf-8')
    print(f'{len(broken)} broken/server/network, {len(blocked)} blocked, {len(ok)} OK.')
    return 1 if broken else 0

if __name__ == '__main__':
    sys.exit(main())
