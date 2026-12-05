#!/usr/bin/env python3
"""Build an offline open-source health snapshot from GitHub metadata.

Run manually (network required) and commit the generated JSON. The site build
never calls GitHub. Metrics are a transparent heuristic, not a quality,
security or sustainability rating.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = os.environ.get('GITHUB_TOKEN')
API = 'https://api.github.com'
HEADERS = {'Accept': 'application/vnd.github+json', 'User-Agent': 'occ-health-snapshot'}
RATE_LIMITED = False
if TOKEN:
    HEADERS['Authorization'] = 'Bearer ' + TOKEN

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r), r.headers
    except urllib.error.HTTPError as e:
        global RATE_LIMITED
        if e.code in (403, 429) and (e.headers.get('X-RateLimit-Remaining') == '0'):
            RATE_LIMITED = True
        return None, e.headers
    except Exception:
        return None, {}

def repo_from(software):
    for r in software.get('repositories', []):
        m = re.search(r'github\.com/([^/]+)/([^/#?]+)', r['url'])
        if m:
            return (m.group(1) + '/' + m.group(2)).removesuffix('.git')
    return None

def contributors_count(repo):
    data, hdrs = get(f'{API}/repos/{repo}/contributors?per_page=1&anon=1')
    if data is None:
        return None
    link = hdrs.get('Link') if hdrs else None
    if link:
        m = re.search(r'[?&]page=(\d+)>; rel="last"', link)
        if m:
            return int(m.group(1))
    return len(data)

def last_commit(repo):
    data, _ = get(f'{API}/repos/{repo}/commits?per_page=1')
    if not data:
        return None
    return (data[0].get('commit', {}).get('committer', {}) or {}).get('date')

def root_names(repo):
    data, _ = get(f'{API}/repos/{repo}/contents')
    if not isinstance(data, list):
        return []
    return [x.get('name') for x in data if x.get('name')]

def community(repo):
    data, _ = get(f'{API}/repos/{repo}/community/profile')
    if not isinstance(data, dict):
        return None
    coc = (data.get('files') or {}).get('code_of_conduct') or {}
    return coc.get('html_url') or coc.get('name')

def project_files(repo):
    names = set(n.lower() for n in root_names(repo))
    dot, _ = get(f'{API}/repos/{repo}/contents/.github')
    if isinstance(dot, list):
        names.update(n.lower() for n in (x.get('name') for x in dot) if n)
    return names

def release_downloads(repo):
    data, _ = get(f'{API}/repos/{repo}/releases?per_page=10')
    if not isinstance(data, list):
        return None
    return sum(int(a.get('download_count') or 0) for r in data for a in (r.get('assets') or []))

def score_parts(m):
    parts = {}
    parts['licence'] = 15 if m.get('license') else 0
    parts['code_of_conduct'] = 5 if m.get('code_of_conduct') else 0
    parts['accessibility'] = 10 if m.get('has_accessibility') else 0
    parts['security'] = 10 if m.get('has_security') else 0
    c = m.get('contributors')
    parts['contributors'] = (15 if c >= 10 else 9 if c >= 3 else 4 if c >= 1 else 0) if c is not None else 0
    parts['recency'] = 0
    d = m.get('last_commit')
    if d:
        try:
            days = (datetime.now(timezone.utc) - datetime.fromisoformat(d.replace('Z', '+00:00'))).days
            parts['recency'] = 15 if days <= 90 else 9 if days <= 365 else 3
        except ValueError:
            pass
    parts['docs'] = 8 if m.get('has_docs') else 0
    parts['homepage'] = 4 if m.get('homepage') else 0
    stars = m.get('stars') or 0
    parts['stars'] = 5 if stars >= 500 else 3 if stars >= 50 else 1 if stars >= 5 else 0
    forks = m.get('forks') or 0
    parts['forks'] = 5 if forks >= 100 else 3 if forks >= 10 else 1 if forks >= 1 else 0
    parts['archived'] = 3 if m.get('archived') is False else 0
    downloads = m.get('release_downloads') or 0
    parts['downloads'] = 5 if downloads >= 1000 else 3 if downloads >= 100 else 1 if downloads >= 1 else 0
    return parts

def score(m):
    return sum(score_parts(m).values())

def band(s):
    if s is None: return 'unknown'
    if s >= 75: return 'strong'
    if s >= 50: return 'moderate'
    if s >= 25: return 'limited'
    return 'weak'

def collect(s, checked):
    repo = repo_from(s)
    entry = {'software_id': s['id'], 'repo': repo, 'checked_at': checked,
             'metrics': {}, 'score': None, 'band': 'unknown'}
    if repo:
        meta, _ = get(f'{API}/repos/{repo}')
        if isinstance(meta, dict):
            names = root_names(repo)
            docs_url = (s.get('deployment') or {}).get('documentation_url')
            has_docs = any(n.lower() in ('docs', 'documentation') for n in names) or bool(docs_url)
            files = project_files(repo)
            m = {
                'contributors': contributors_count(repo),
                'last_commit': last_commit(repo),
                'license': ((meta.get('license') or {}).get('spdx_id') or None),
                'code_of_conduct': community(repo),
                'has_accessibility': 'accessibility.md' in files,
                'has_security': 'security.md' in files,
                'stars': meta.get('stargazers_count'),
                'forks': meta.get('forks_count'),
                'release_downloads': release_downloads(repo),
                'has_docs': has_docs,
                'docs_url': docs_url,
                'homepage': meta.get('homepage') or s.get('homepage'),
                'archived': meta.get('archived'),
                'default_branch': meta.get('default_branch'),
            }
            if not m['license'] or m['license'] == 'NOASSERTION':
                fallback = s['licensing'].get('spdx_expression')
                m['license'] = fallback if fallback and fallback != 'NOASSERTION' else None
            entry['metrics'] = m
            entry['score'] = score(m)
            entry['score_parts'] = score_parts(m)
            entry['band'] = band(entry['score'])
        else:
            entry['error'] = 'repository metadata unavailable'
    if not repo:
        entry['reason'] = ('specification-resource' if s.get('kind') == 'specification-resource'
                           else 'no-public-repository')
    elif entry.get('score') is None:
        entry['reason'] = 'metadata-unavailable'
    return entry

def main():
    ap = argparse.ArgumentParser(description='GitHub health snapshot, resumable and parallel.')
    ap.add_argument('--limit', type=int, default=0, help='process at most N unchecked records this run')
    ap.add_argument('--resume', action='store_true', help='keep previously checked records')
    ap.add_argument('--workers', type=int, default=6, help='parallel repository requests')
    args = ap.parse_args()
    software = json.loads((ROOT / 'data/software.json').read_text())
    checked = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    previous = {}
    if args.resume and (ROOT / 'data/software-health.json').exists():
        for h in json.loads((ROOT / 'data/software-health.json').read_text()).get('items', []):
            if h.get('score') is not None:
                previous[h['software_id']] = h
    pending = [s for s in software if s['id'] not in previous]
    if args.limit:
        pending = pending[:args.limit]
    items = [previous[s['id']] for s in software if s['id'] in previous]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(collect, s, checked): s for s in pending}
        for future in as_completed(futures):
            s = futures[future]
            try:
                entry = future.result()
            except Exception as exc:
                entry = {'software_id': s['id'], 'repo': repo_from(s), 'checked_at': checked,
                         'metrics': {}, 'score': None, 'band': 'unknown',
                         'reason': 'metadata-unavailable', 'error': type(exc).__name__}
            items.append(entry)
            print(f"checked {s['id']}: {entry.get('score')}", file=sys.stderr)
    order = {s['id']: i for i, s in enumerate(software)}
    items.sort(key=lambda i: order[i['software_id']])
    complete = len(items) == len(software)
    out = {
        'schema_version': '1.0',
        'generated_at': checked,
        'complete': complete,
        'method': 'GitHub metadata snapshot: licence, code of conduct, ACCESSIBILITY.md, SECURITY.md, contributors, last commit, docs, homepage, stars, forks, release asset downloads, archived. Heuristic score 0-100; release downloads are GitHub assets only, not package installs; not quality or security certification.',
        'items': items,
    }
    (ROOT / 'data/software-health.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    checked_n = sum(1 for i in items if i['score'] is not None)
    print(f'Wrote {len(items)} of {len(software)} records; {checked_n} checked; complete={complete}.')
    if RATE_LIMITED:
        print('GitHub rate limit reached. Results are partial; rerun with --resume later, or set GITHUB_TOKEN.')

if __name__ == '__main__':
    main()
