#!/usr/bin/env python3
"""Match the software catalogue against the public DPG registry snapshot.

The registry API host may be unavailable; its source of truth is the public
DPGAlliance repository, which generates https://api.digitalpublicgoods.net.
Run manually; the site build never calls the network.
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://raw.githubusercontent.com/DPGAlliance/dpg-api/main/docs/dpgs/index.json'

def norm_repo(u):
    return u.lower().strip().rstrip('/').removesuffix('.git')

def host(u):
    try:
        return urlparse(u).netloc.lower().removeprefix('www.')
    except Exception:
        return ''

def key(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())

def main():
    req = urllib.request.Request(SOURCE, headers={'User-Agent': 'occ-dpg-snapshot'})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            registry = json.load(r)
    except Exception as exc:  # network, HTTP or JSON failure: keep the last good snapshot
        print(f'DPG snapshot not refreshed ({exc}); keeping data/dpg-status.json.', file=sys.stderr)
        return 0
    software = json.loads((ROOT / 'data/software.json').read_text())
    by_repo, by_host, by_name = {}, {}, {}
    for d in registry:
        for repo in d.get('repositories', []):
            by_repo[norm_repo(repo['url'])] = d
        h = host(d.get('website', ''))
        if h:
            by_host.setdefault(h, []).append(d)
        by_name[key(d['name'])] = d
        for alias in d.get('aliases', []):
            if alias:
                by_name[key(alias)] = d
    checked = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    items = []
    for s in software:
        match, how = None, None
        for repo in s.get('repositories', []):
            n = norm_repo(repo['url'])
            if n in by_repo:
                match, how = by_repo[n], 'repository'
                break
        if not match:
            h = host(s.get('homepage', ''))
            if h and len(by_host.get(h, [])) == 1:
                match, how = by_host[h][0], 'website'
        if not match and key(s['name']) in by_name:
            match, how = by_name[key(s['name'])], 'name'
        if match:
            items.append({
                'software_id': s['id'], 'status': 'registered', 'matched_by': how,
                'dpg_id': match['id'], 'dpg_name': match['name'],
                'dpg_url': f"https://www.digitalpublicgoods.net/r/{match['id']}",
                'website': match.get('website'), 'repositories': match.get('repositories', []),
            })
        else:
            items.append({
                'software_id': s['id'],
                'status': 'not-found' if (s.get('homepage') or s.get('repositories')) else 'unknown',
                'matched_by': None,
            })
    out = {
        'schema_version': '1.0',
        'checked_at': checked,
        'registry_count': len(registry),
        'source': SOURCE,
        'registry_url': 'https://www.digitalpublicgoods.net/registry',
        'note': 'Matched by repository URL, website host or exact name. Not found does not prove non-registration; verify manually.',
        'items': items,
    }
    (ROOT / 'data/dpg-status.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    print(f"Matched {sum(1 for i in items if i['status']=='registered')} of {len(items)} software records against {len(registry)} DPGs.")
    return 0

if __name__ == '__main__':
    sys.exit(main())
