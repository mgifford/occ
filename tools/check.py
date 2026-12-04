#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
ROOT = Path(__file__).resolve().parents[1]
class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.links=[]; self.count={}; self.duplicates=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs); self.count[tag]=self.count.get(tag,0)+1
        if 'id' in attrs:
            if attrs['id'] in self.ids: self.duplicates.append(attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href','src'):
            if key in attrs: self.links.append(attrs[key])
        if tag=='label' and 'for' in attrs: self.links.append('#'+attrs['for'])
pages={}
for p in sorted(ROOT.glob('*.html')):
    parser=Check(); parser.feed(p.read_text()); pages[p]=parser
    assert parser.count.get('h1')==1, p
    assert parser.count.get('main')==1, p
    assert 'main-content' in parser.ids, p
    assert not parser.duplicates, (p,parser.duplicates)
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
print(f'{len(pages)} pages checked; {len(ids)} unique capabilities; {len(gaps["items"])} linked gaps. All local targets resolve.')
