#!/usr/bin/env python3
"""Build an offline open-source health snapshot from GitHub metadata.

Run manually (network required) and commit the generated JSON. The site build
never calls GitHub. Metrics are a transparent heuristic, not a quality,
security or sustainability rating.
"""
import argparse, base64, json, os, re, sys, time, urllib.error, urllib.request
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

def readme_text(repo):
    data, _ = get(f'{API}/repos/{repo}/readme')
    if isinstance(data, dict) and data.get('content'):
        try:
            return base64.b64decode(data['content']).decode('utf-8', 'ignore')
        except Exception:
            return ''
    return ''

def community(repo):
    data, _ = get(f'{API}/repos/{repo}/community/profile')
    if not isinstance(data, dict):
        return None
    coc = (data.get('files') or {}).get('code_of_conduct') or {}
    return coc.get('html_url') or coc.get('name')

def score(m):
    pts = 0
    if m.get('license'): pts += 20
    if m.get('code_of_conduct'): pts += 10
    c = m.get('contributors')
    if c is not None:
        pts += 20 if c >= 10 else 12 if c >= 3 else 6 if c >= 1 else 0
    d = m.get('last_commit')
    if d:
        try:
            days = (datetime.now(timezone.utc) - datetime.fromisoformat(d.replace('Z', '+00:00'))).days
            pts += 20 if days <= 90 else 12 if days <= 365 else 4
        except ValueError:
            pass
    if m.get('has_docs'): pts += 15
    if m.get('homepage'): pts += 10
    if m.get('archived') is False: pts += 5
    return pts

def band(s):
    if s is None: return 'unknown'
    if s >= 75: return 'strong'
    if s >= 50: return 'moderate'
    if s >= 25: return 'limited'
    return 'weak'

def main():
    ap = argparse.ArgumentParser(description='GitHub health snapshot, resumable and paced.')
    ap.add_argument('--limit', type=int, default=0, help='process at most N unchecked records this run')
    ap.add_argument('--resume', action='store_true', help='keep previously checked records')
    args = ap.parse_args()
    software = json.loads((ROOT / 'data/software.json').read_text())
    checked = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    previous = {}
    if args.resume and (ROOT / 'data/software-health.json').exists():
        for h in json.loads((ROOT / 'data/software-health.json').read_text()).get('items', []):
            if h.get('score') is not None:
                previous[h['software_id']] = h
    items = []
    processed = 0
    for s in software:
        if s['id'] in previous:
            items.append(previous[s['id']])
            continue
        if args.limit and processed >= args.limit:
            break
        processed += 1
        repo = repo_from(s)
        entry = {'software_id': s['id'], 'repo': repo, 'checked_at': checked,
                 'metrics': {}, 'score': None, 'band': 'unknown'}
        if repo:
            meta, _ = get(f'{API}/repos/{repo}')
            if isinstance(meta, dict):
                names = root_names(repo)
                docs_url = (s.get('deployment') or {}).get('documentation_url')
                has_docs = any(n.lower() in ('docs', 'documentation') for n in names) or bool(docs_url)
                if not has_docs:
                    text = readme_text(repo)
                    found = re.search(r'https?://[^\s)\]"\']*(?:docs\.|/docs|documentation)[^\s)\]"\']*', text, re.I)
                    if found:
                        docs_url = found.group(0).rstrip('.,')
                        has_docs = True
                m = {
                    'contributors': contributors_count(repo),
                    'last_commit': last_commit(repo),
                    'license': ((meta.get('license') or {}).get('spdx_id') or None),
                    'code_of_conduct': community(repo),
                    'has_docs': has_docs,
                    'docs_url': docs_url,
                    'homepage': s.get('homepage') or meta.get('homepage'),
                    'archived': meta.get('archived'),
                    'default_branch': meta.get('default_branch'),
                }
                if not m['license'] or m['license'] == 'NOASSERTION':
                    fallback = s['licensing'].get('spdx_expression')
                    m['license'] = fallback if fallback and fallback != 'NOASSERTION' else None
                entry['metrics'] = m
                entry['score'] = score(m)
                entry['band'] = band(entry['score'])
            else:
                entry['error'] = 'repository metadata unavailable'
        items.append(entry)
        if RATE_LIMITED:
            break
        time.sleep(0.15)
    complete = len(items) == len(software)
    out = {
        'schema_version': '1.0',
        'generated_at': checked,
        'complete': complete,
        'method': 'GitHub metadata snapshot: contributors, last commit, licence, code of conduct, docs, homepage, archived. Heuristic score 0-100; not quality or security certification.',
        'items': items,
    }
    (ROOT / 'data/software-health.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    checked_n = sum(1 for i in items if i['score'] is not None)
    print(f'Wrote {len(items)} of {len(software)} records; {checked_n} checked; complete={complete}.')
    if RATE_LIMITED:
        print('GitHub rate limit reached. Results are partial; rerun with --resume later, or set GITHUB_TOKEN.')

if __name__ == '__main__':
    main()
