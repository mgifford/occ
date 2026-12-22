#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib, json, re
ROOT = Path(__file__).resolve().parents[1]
class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.links=[]; self.count={}; self.duplicates=[]; self.images=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs); self.count[tag]=self.count.get(tag,0)+1
        if tag=='img': self.images.append(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids: self.duplicates.append(attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href','src'):
            if key in attrs: self.links.append(attrs[key])
        if tag=='label' and 'for' in attrs: self.links.append('#'+attrs['for'])
pages={}
GENERATED = sorted(ROOT.glob('*.html')) + sorted((ROOT/'journeys').glob('*.html'))
for p in GENERATED:
    text=p.read_text()
    parser=Check(); parser.feed(text); pages[p]=parser
    assert parser.count.get('h1')==1, p
    assert parser.count.get('main')==1, p
    assert 'main-content' in parser.ids, p
    assert not parser.duplicates, (p,parser.duplicates)
    assert ('data-pagefind-body' in text) == (p.name not in ('search.html','404.html')), (
        p, 'only generated content pages should carry data-pagefind-body (search and 404 are excluded)')
    if p.name != '404.html':
        nav_match = re.search(r'<nav class="nav" aria-label="Main navigation"[^>]*>(.*?)</nav>', text, re.S)
        assert nav_match, (p, 'missing main navigation')
        search_link = re.search(
            r'<a\b[^>]*href="([^"]*search\.html)"[^>]*>Search</a>',
            nav_match.group(1),
        )
        assert search_link, (p, 'missing Search link in main navigation')
        assert ('aria-current="page"' in search_link.group(0)) == (p.name == 'search.html'), (
            p, 'Search navigation item must be aria-current only on search.html')
    for img in parser.images:
        assert 'alt' in img, (p.name,img.get('src'))
        # The brand mark sits beside the visible wordmark, so it is decorative.
        if not img.get('src','').endswith('assets/mark.svg'):
            assert img['alt'].strip(), (p.name,img.get('src'))
for p,parser in pages.items():
    for href in parser.links:
        parts=urlsplit(href)
        if parts.scheme or parts.netloc: continue
        target=(p.parent / unquote(parts.path)).resolve() if parts.path else p
        assert target.exists(), (p.name,href)
        if parts.fragment and target in pages: assert unquote(parts.fragment) in pages[target].ids, (p.name,href)
cat=json.loads((ROOT/'data/catalogue.json').read_text())
gaps=json.loads((ROOT/'data/gaps.json').read_text())
ids={b['id'] for b in cat['blocks']}
assert len(ids)==len(cat['blocks'])
assert all(set(g['blocks'])<=ids for g in gaps['items'])
art={f.name for f in (ROOT/'assets/illustrations').glob('*.svg')}
used_list=[Path(img['src']).name for parser in pages.values() for img in parser.images
      if img.get('src','').startswith('assets/illustrations/')]
used=set(used_list)
assert art==used, (sorted(art-used), sorted(used-art))
meta={i['file'] for i in json.loads((ROOT/'data/illustrations.json').read_text())}
assert meta==art, (sorted(meta-art), sorted(art-meta))
import json as _json
for _name in pages:
    if Path(_name).name == '404.html':
        continue
    _rel = Path(_name).relative_to(ROOT).as_posix()
    _want = 'https://mgifford.github.io/occ/' if _rel == 'index.html' else 'https://mgifford.github.io/occ/' + _rel
    _text = (ROOT/_name).read_text()
    assert 'rel="canonical"' in _text, f'{_name}: missing canonical'
    _blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', _text, re.S)
    assert _blocks, f'{_name}: missing JSON-LD'
    for _block in _blocks:
        _data = _json.loads(_block)
        assert _data.get('@context') == 'https://schema.org', f'{_name}: bad JSON-LD context'
        assert _data.get('url') == _want, f'{_name}: JSON-LD url mismatch'

locs={x or 'index.html' for x in re.findall(r'<loc>https://mgifford[.]github[.]io/occ/([^<]*)</loc>', (ROOT/'sitemap.xml').read_text())}
expected={p.relative_to(ROOT).as_posix() for p in pages if p.name!='404.html'}
assert locs==expected, (sorted(expected-locs), sorted(locs-expected))
_robots = (ROOT/'robots.txt').read_text()
assert 'User-agent: *' in _robots and 'Allow: /' in _robots, 'robots.txt must allow all crawlers'
assert 'Disallow:' not in _robots, 'crawler policy is allow-all; remove Disallow rules or update the policy and this check'
assert 'Sitemap: https://mgifford.github.io/occ/sitemap.xml' in _robots, 'robots.txt must point to the sitemap'
skills=json.loads((ROOT/'skills/manifest.json').read_text())['skills']
skill_ids={s['id'] for s in skills}
assert len(skill_ids)==len(skills), 'duplicate skill id'
for s in skills:
    assert (ROOT/s['path']).exists(), s['path']
from skills_manifest import load_manifest as _load_skill_manifest, validate_manifest as _validate_skill_manifest
_skill_errors = _validate_skill_manifest(_load_skill_manifest())
assert not _skill_errors, _skill_errors
svg_assets = sorted((ROOT/'assets/illustrations').glob('*.svg')) + sorted((ROOT/'assets/diagrams').glob('*.svg'))
for f in svg_assets:
    text = f.read_text()
    assert '<title' in text and '<desc' in text, f'{f.name}: missing title or desc'
    assert 'prefers-color-scheme' in text, f'{f.name}: missing dark theme'
    assert 'forced-colors' in text, f'{f.name}: missing forced-colors theme'
    assert (ROOT/'assets'/'theme'/f'{f.stem}-light.svg').exists(), f'{f.name}: missing light variant'
    assert (ROOT/'assets'/'theme'/f'{f.stem}-dark.svg').exists(), f'{f.name}: missing dark variant'

# Journey illustration assets and their canonical manifest.
import xml.etree.ElementTree as _ET
_journey_art = json.loads((ROOT/'data/journey-illustrations.json').read_text())['items']
assert len(_journey_art) == 14, len(_journey_art)
_journey_titles = {j['title'] for j in json.loads((ROOT/'data/journeys.json').read_text())['items']}
assert {x['title'] for x in _journey_art} <= _journey_titles
for _art in _journey_art:
    for _key in ('theme_default', 'theme_light', 'theme_dark'):
        _f = ROOT/_art[_key]
        assert _f.exists(), _f
        _xml = _f.read_text()
        _root = _ET.fromstring(_xml)
        assert _root.find('{http://www.w3.org/2000/svg}title') is not None, _f
        assert _root.find('{http://www.w3.org/2000/svg}desc') is not None, _f
        assert '<script' not in _xml and '<image' not in _xml, f'{_f}: script or raster image'
        assert 'http://' not in _xml.replace('http://www.w3.org/2000/svg','') and 'https://' not in _xml, f'{_f}: external resource'

# Glossary requirement: the architecture page must define AQL at first visible use.
_arch = (ROOT/'architecture.html').read_text()
_gloss = (ROOT/'glossary.html').read_text()
assert 'Archetype Query Language (' in _arch and 'glossary.html#aql' in _arch, 'AQL first-use definition missing'
assert 'id="aql"' in _gloss, 'AQL glossary anchor missing'

from validate_catalogue import validate
from check_handover_fixtures import validate as validate_handover
assert validate()
assert validate_handover()

# From 2026-12-17, every dated handover or wrap-up must make its lessons explicit:
# a level-two Lessons learned section, linked to docs/lessons (or saying none are new).
for _handover in sorted((ROOT/'docs'/'handover').glob('20*.md')):
    if _handover.name < '2026-12-17':
        continue
    _text = _handover.read_text()
    _match = re.search(r'^## .*\blessons learned\b.*$', _text, re.I | re.M)
    assert _match, f'{_handover.name}: missing Lessons learned section'
    _section = _text[_match.end():]
    _next = re.search(r'^## ', _section, re.M)
    if _next:
        _section = _section[:_next.start()]
    assert '../lessons/' in _section or 'No new durable lessons' in _section, (
        f'{_handover.name}: Lessons learned must link to docs/lessons or state that none are new')


# Shared knowledge index, graph and API consistency.
knowledge = json.loads((ROOT/'api/knowledge.json').read_text())
docs = knowledge['documents']
node_ids = {n['id'] for n in knowledge['nodes']}
assert len({d['id'] for d in docs}) == len(docs), 'duplicate knowledge document ids'
assert len({(e['from'], e['to'], e['type']) for e in knowledge['edges']}) == len(knowledge['edges']), 'duplicate knowledge edges'
assert all(e['from'] in node_ids and e['to'] in node_ids for e in knowledge['edges']), 'edge points to missing node'
assert not knowledge['manifest']['orphaned_references'], knowledge['manifest']['orphaned_references']
for d in docs:
    parts = urlsplit(d['url'])
    target = (ROOT / parts.path).resolve()
    assert target.exists(), (d['id'], d['url'])
    if parts.fragment and target in pages:
        assert unquote(parts.fragment) in pages[target].ids, (d['id'], d['url'])
for name in ('search-index.json', 'summary.json', 'journeys.json', 'research.json',
             'requirements.json', 'gaps.json', 'software.json', 'related.json', 'openapi.json', 'tools.json'):
    assert (ROOT/'api'/name).exists(), name
assert len(json.loads((ROOT/'api/search-index.json').read_text())['documents']) == len(docs)
# Generated research output must preserve provenance and uncertainty. In particular, quantitative
# fields stay out of public generated output until a record is reviewed, while review notes and
# limitations remain available.
_research_source = {r['id']: r for r in json.loads((ROOT/'data/research.json').read_text())['items']}
_api_research = {d['key']: d for d in json.loads((ROOT/'api/research.json').read_text())['items']}
_index_research = {d['key']: d for d in json.loads((ROOT/'api/search-index.json').read_text())['documents']
                   if d.get('collection') == 'research'}
assert set(_research_source) == set(_api_research) == set(_index_research), 'research generated output is incomplete'
for _rid, _record in _research_source.items():
    for _generated in (_api_research[_rid], _index_research[_rid]):
        assert _generated.get('review_status') == _record.get('review_status'), _rid
        assert _generated.get('retrieval') == _record.get('retrieval'), _rid
        assert _generated.get('verified_at') == _record.get('verified_at'), _rid
        assert _generated.get('source_url') == _record.get('url'), _rid
        assert _generated['fields'].get('limitations'), _rid
        assert _generated['fields'].get('counterevidence'), _rid
        assert _generated['fields'].get('review_note'), _rid
        if _record.get('review_status') != 'reviewed':
            assert 'quantitative' not in _generated['fields'], (_rid, 'quantitative leaked into generated output')

_pagefind_entry=json.loads((ROOT/'pagefind/pagefind-entry.json').read_text())
assert _pagefind_entry.get('version')=='1.4.0', _pagefind_entry.get('version')
assert (ROOT/'pagefind/pagefind.js').exists()
_indexable=sum(1 for p in pages if 'data-pagefind-body' in p.read_text())
assert _pagefind_entry['languages']['en']['page_count']==_indexable, (
    _pagefind_entry['languages']['en']['page_count'], _indexable)
_manifest=json.loads((ROOT/'pagefind/source-manifest.json').read_text())
_manifest_files=_manifest.get('files', {})
assert _manifest.get('pagefind_version')=='1.4.0'
assert set(_manifest_files)=={p.relative_to(ROOT).as_posix() for p in pages if 'data-pagefind-body' in p.read_text()}, (
    'Pagefind source manifest must list exactly the indexable generated pages')
for _rel,_digest in _manifest_files.items():
    assert hashlib.sha256((ROOT/_rel).read_bytes()).hexdigest()==_digest, (
        _rel, 'Pagefind source manifest is stale; run python3 tools/build_site_search.py')

print(f'{len(pages)} pages checked; {len(ids)} unique capabilities; {len(gaps["items"])} linked gaps; {len(art)} illustrations in {len(used_list)} placements; {len(svg_assets)} SVG assets themed; {_indexable} Pagefind pages indexed. All local targets resolve.')
