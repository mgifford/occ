#!/usr/bin/env python3
"""Flag software from the Open Health Stack Software Foundation: OHS, and AIC for its AI Commons.

Reads the foundation's own list of tools (https://ohs.foundation/projects) and its GitHub
organisation, then matches each OCC software record by repository URL (following repositories
that moved into the organisation) or by an ohs.foundation website. Writes data/ohs-status.json.

Like tools/dpg_snapshot.py this runs monthly or by hand; the site build never calls the network.
If a source cannot be read, the previous snapshot is kept and the script exits 0, so the monthly
refresh of the other snapshots still runs.

  python3 tools/ohs_snapshot.py
  python3 tools/ohs_snapshot.py --page-html saved.html --github-json saved.json   # saved copies

GITHUB_TOKEN, when set, raises the GitHub API rate limit. Method: docs/software/ohs-status.md.
"""
import argparse, html, json, os, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/ohs-status.json'
PAGE = 'https://ohs.foundation/projects'
ORG = 'ohs-foundation'
SEARCH = f'https://api.github.com/search/repositories?q=org:{ORG}&per_page=100'

# Pillars as the foundation names them on its projects page, the section each sits in, and the
# GitHub topics it puts on their repositories. AI Commons code is also flagged AIC.
PILLARS = [
    {'id': 'fhir-foundations', 'name': 'FHIR Foundations', 'section': 'core',
     'topics': ['ohs-fhir-foundations', 'kmp-fhir-sdk'], 'flags': ['OHS']},
    {'id': 'ohs-player', 'name': 'OHS Player', 'section': 'toolkit',
     'topics': ['ohs-player'], 'flags': ['OHS']},
    {'id': 'ai-commons', 'name': 'AI Commons', 'section': 'ai',
     'topics': ['ai-commons'], 'flags': ['OHS', 'AIC']},
    {'id': 'labs', 'name': 'OHS Labs', 'section': None,
     'topics': ['ohs-labs'], 'flags': ['OHS']},
]
# Repositories in the organisation that are not software.
EXCLUDE = {'.github', 'ohs-sf-website'}
# Repositories that moved into the organisation or were renamed in it. Checked 2026-12-06: both
# names return the same HEAD commit, and the old name is no longer listed in the organisation.
ALIASES = {
    'google/android-fhir': 'ohs-foundation/android-fhir',
    'google/fhir-gateway': 'ohs-foundation/fhir-gateway',
    'google/fhir-data-pipes': 'ohs-foundation/fhir-data-pipes',
    'ohs-foundation/ohs-player-reference-client-app': 'ohs-foundation/player-reference',
}
# Foundation websites. A record whose homepage is on one of these is OHS software; a path segment
# naming a pillar (docs.ohs.foundation/fhir-foundations/) gives the pillar.
HOSTS = {'ohs.foundation', 'docs.ohs.foundation', 'labs.ohs.foundation'}
FLAG_ORDER = ['OHS', 'AIC']


def repo_key(url):
    """owner/name in lower case for a github.com repository URL, else None."""
    try:
        p = urlparse(url)
    except ValueError:
        return None
    if p.netloc.lower().removeprefix('www.') != 'github.com':
        return None
    parts = [x for x in p.path.split('/') if x]
    if len(parts) < 2 or parts[0] == 'orgs':
        return None
    key = f'{parts[0]}/{parts[1].removesuffix(".git")}'.lower()
    return ALIASES.get(key, key)


def topic_of(url):
    p = urlparse(url)
    if p.netloc.lower() != 'github.com':
        return ''
    m = re.search(r'topic:([a-z0-9-]+)', ' '.join(parse_qs(p.query).get('q', [])), re.I)
    return m.group(1).lower() if m else ''


def text(fragment):
    fragment = re.sub(r'<svg\b.*?</svg>', ' ', fragment, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def attr(tag, name):
    m = re.search(rf'\s{name}\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))', tag, re.I)
    return html.unescape(next(g for g in m.groups()[1:] if g is not None)) if m else ''


def classes(tag):
    return attr(tag, 'class').split()


def parse_page(page_html):
    """One tool per card: name, kind, status, pillar, link, and repositories or a topic."""
    tools = []
    for sm in re.finditer(r'<section\b([^>]*)>(.*?)</section>', page_html, re.S | re.I):
        section_id = attr('<section ' + sm.group(1) + '>', 'id')
        body = sm.group(2)
        heading = re.search(r'Pillar\s*\d+\s*·\s*([^·]+?)\s*·', text(body), re.I)
        pillar = next((p for p in PILLARS if heading and p['name'].lower() == heading.group(1).lower()), None) \
            or next((p for p in PILLARS if p['section'] and p['section'] == section_id), None)
        if not pillar:
            continue
        for am in re.finditer(r'<article\b([^>]*)>(.*?)</article>', body, re.S | re.I):
            card = am.group(2)
            h3 = re.search(r'<h3\b[^>]*>(.*?)</h3>', card, re.S | re.I)
            if not h3:
                continue
            anchors = re.findall(r'<a\b[^>]*>', card, re.I)
            anchor = next((a for a in anchors if 'repo' in classes(a)), anchors[0] if anchors else '')
            href = attr(anchor, 'href')
            link = urljoin(PAGE, href) if href else ''
            # A card that only offers an email or phone link is a call for contact, not a tool;
            # contact addresses are not kept.
            if href and not link.startswith(('http://', 'https://')):
                continue
            kind = re.search(r'<span\b[^>]*class\s*=\s*["\']?[^"\'>]*\btag\b[^>]*>(.*?)</span>', card, re.S | re.I)
            status = re.search(r'<span\b[^>]*class\s*=\s*["\']?[^"\'>]*\bstatus\b[^>]*>.*?</span>(.*?)</span>', card, re.S | re.I)
            topic = topic_of(link)
            key = None if topic else repo_key(link)
            tools.append({
                'name': text(h3.group(1)),
                'kind': text(kind.group(1)) if kind else '',
                'status': text(status.group(1)) if status else '',
                'pillar': pillar['id'],
                'url': f'{PAGE}#{section_id}' if section_id else PAGE,
                'topic': topic,
                'repositories': [key] if key else [],
            })
    return tools


def parse_org(pages):
    repos = {}
    for page in pages:
        for item in page.get('items', []):
            key = item['full_name'].lower()
            owner, name = key.split('/')
            if owner != ORG or name in EXCLUDE or item.get('fork'):
                continue
            repos[key] = {'repository': key, 'url': item['html_url'],
                          'topics': sorted(t.lower() for t in item.get('topics') or []),
                          'archived': bool(item.get('archived'))}
    return repos


def order(flags):
    return sorted(set(flags), key=lambda f: FLAG_ORDER.index(f) if f in FLAG_ORDER else 99)


def build(tools, repos, software, checked):
    by_pillar = {p['id']: p for p in PILLARS}
    linked = {k for t in tools if not t['topic'] for k in t['repositories']}
    for t in tools:
        if t['topic']:
            t['repositories'] = sorted(k for k, r in repos.items() if t['topic'] in r['topics'] and k not in linked)
        del t['topic']
    for key, r in repos.items():
        pillars = {p['id'] for p in PILLARS if set(p['topics']) & set(r['topics'])}
        pillars |= {t['pillar'] for t in tools if key in t['repositories']}
        r['pillars'] = sorted(pillars)
        r['flags'] = order(['OHS'] + [f for p in pillars for f in by_pillar[p]['flags']])
    # A card whose repository is not in the organisation list still carries its pillar's flags.
    for t in tools:
        for key in t['repositories']:
            repos.setdefault(key, {'repository': key, 'url': f'https://github.com/{key}', 'topics': [],
                                   'archived': False, 'pillars': [t['pillar']],
                                   'flags': order(['OHS'] + by_pillar[t['pillar']]['flags'])})
    tool_url = {k: t['url'] for t in tools for k in t['repositories']}

    # covered: repository -> records that link it. pillar_records: pillar -> records that describe the
    # whole pillar through a foundation website (OCC's "OHS FHIR foundations" links the docs site).
    items, covered, pillar_records = [], {}, {}
    for s in software:
        keys = [k for k in (repo_key(r['url']) for r in s.get('repositories', [])) if k in repos]
        matched_by, pillars, flags, url = None, set(), [], None
        if keys:
            matched_by = 'repository'
            pillars = {p for k in keys for p in repos[k]['pillars']}
            flags = order(f for k in keys for f in repos[k]['flags'])
            url = next((tool_url[k] for k in keys if k in tool_url), repos[keys[0]]['url'])
        else:
            home = urlparse(s.get('homepage') or '')
            if home.netloc.lower().removeprefix('www.') in HOSTS:
                matched_by = 'website'
                segments = set(home.path.lower().split('/'))
                pillars = {p['id'] for p in PILLARS if p['id'] in segments}
                if home.netloc.lower().startswith('labs.'):
                    pillars.add('labs')
                flags = order(['OHS'] + [f for p in pillars for f in by_pillar[p]['flags']])
                section = next((by_pillar[p]['section'] for p in sorted(pillars) if by_pillar[p]['section']), None)
                url = f'{PAGE}#{section}' if section else PAGE
                for p in pillars:
                    pillar_records.setdefault(p, []).append(s['id'])
        for k in keys:
            covered.setdefault(k, []).append(s['id'])
        if matched_by:
            items.append({'software_id': s['id'], 'status': 'ohs', 'matched_by': matched_by,
                          'flags': flags, 'pillars': sorted(pillars), 'ohs_url': url,
                          'repositories': sorted(keys)})
        else:
            items.append({'software_id': s['id'], 'status': 'not-found', 'matched_by': None})

    for t in tools:
        t['in_catalogue'] = sorted({sid for k in t['repositories'] for sid in covered.get(k, [])}
                                   | set(pillar_records.get(t['pillar'], [])))
    wanted = {k for t in tools for k in t['repositories']} | {k for k, r in repos.items() if 'AIC' in r['flags']}
    uncovered = sorted(k for k in wanted if k not in covered
                       and not any(p in pillar_records for p in repos[k]['pillars']))
    return {
        'schema_version': '1.0',
        'checked_at': checked,
        'source': PAGE,
        'github_org': f'https://github.com/{ORG}',
        'note': ('Matched by repository URL (moved repositories followed) or an ohs.foundation website. '
                 'OHS is affiliation with the foundation, not an assessment; AIC marks its AI Commons pillar. '
                 'Not found does not prove the project has no OHS components.'),
        'pillars': [{'id': p['id'], 'name': p['name'], 'flags': p['flags']} for p in PILLARS],
        'items': items,
        'foundation_tools': tools,
        'repositories': sorted(repos.values(), key=lambda r: r['repository']),
        'not_in_catalogue': uncovered,
    }


def fetch(url, accept=None):
    headers = {'User-Agent': 'occ-ohs-snapshot'}
    if accept:
        headers['Accept'] = accept
    if 'api.github.com' in url and os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as r:
        return r.read().decode('utf-8')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--page-html', help='read a saved copy of the projects page instead of fetching it')
    ap.add_argument('--github-json', help='read a saved GitHub search response instead of fetching it')
    args = ap.parse_args(argv)
    try:
        page = Path(args.page_html).read_text() if args.page_html else fetch(PAGE)
        if args.github_json:
            pages = [json.loads(Path(args.github_json).read_text())]
        else:
            pages = []
            for n in range(1, 11):
                data = json.loads(fetch(f'{SEARCH}&page={n}', 'application/vnd.github+json'))
                pages.append(data)
                if len(data.get('items', [])) < 100:
                    break
    except Exception as exc:  # network, HTTP or JSON failure: keep the last good snapshot
        print(f'OHS snapshot not refreshed ({exc}); keeping {OUT.relative_to(ROOT)}.', file=sys.stderr)
        return 0
    tools = parse_page(page)
    repos = parse_org(pages)
    if not any(t['repositories'] or t['topic'] for t in tools) or not repos:
        print('OHS snapshot not refreshed: no tools with code on the projects page, or no repositories '
              f'listed (layout change?); keeping {OUT.relative_to(ROOT)}.', file=sys.stderr)
        return 0
    software = json.loads((ROOT / 'data/software.json').read_text())
    checked = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    out = build(tools, repos, software, checked)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    flagged = [i for i in out['items'] if i['status'] == 'ohs']
    aic = [i for i in flagged if 'AIC' in i['flags']]
    print(f"Flagged {len(flagged)} of {len(out['items'])} software records OHS ({len(aic)} AIC) from "
          f"{len(tools)} tools and {len(repos)} repositories; {len(out['not_in_catalogue'])} foundation "
          + ('repository with code is' if len(out['not_in_catalogue']) == 1 else 'repositories with code are')
          + ' not in the catalogue.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
