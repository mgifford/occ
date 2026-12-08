#!/usr/bin/env python3
"""Legacy local stdio MCP server over the published JSON. No writes, no network.

The maintained server is workers/occ-mcp (Streamable HTTP, version 0.2.0); this
file is kept for offline local use and is not the deployed implementation.

Run: python3 tools/occ_mcp.py
Inspector: npx -y @modelcontextprotocol/inspector python3 tools/occ_mcp.py
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
PROTOCOL = '2025-06-18'
SERVER = {'name': 'occ-knowledge', 'version': '0.1.0'}

def load(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))

CATALOGUE = load('catalogue.json')
SOFTWARE = CATALOGUE.get('software', [])
BLOCKS = CATALOGUE.get('blocks', [])
REQUIREMENTS = CATALOGUE.get('requirements', [])
GAPS = load('gaps.json').get('items', [])
RESEARCH = load('research.json').get('items', [])
HEALTH = load('software-health.json').get('items', [])
DPG = load('dpg-status.json').get('items', [])
OHS = load('ohs-status.json').get('items', [])
TECHNICAL = load('software-technical.json').get('items', [])
TECHNOLOGIES = json.loads((ROOT / 'api' / 'technologies.json').read_text()).get('technologies', [])
COLLECTION = json.loads((ROOT / 'api' / 'collection-status.json').read_text())

TOOLS = [
    {'name': 'search', 'description': 'Search OCC blocks, software, requirements, gaps and research. Use for discovery; then call a get_* tool for detail.',
     'inputSchema': {'type': 'object', 'properties': {
         'query': {'type': 'string', 'description': 'Words to find in titles, summaries or statements.'},
         'kind': {'type': 'string', 'enum': ['blocks', 'software', 'requirements', 'gaps', 'research'], 'description': 'Optional collection to search.'},
         'limit': {'type': 'integer', 'minimum': 1, 'maximum': 25, 'description': 'Maximum results (default 8).'}},
         'required': ['query']}},
    {'name': 'get_block', 'description': 'Get one OCC building block by id, including purpose, contract, requirements and software.',
     'inputSchema': {'type': 'object', 'properties': {'id': {'type': 'string'}}, 'required': ['id']}},
    {'name': 'get_software', 'description': 'Get one software record by id, including licence, repositories, standards, limitations and DPG, Open Health Stack (OHS/AIC) and health status.',
     'inputSchema': {'type': 'object', 'properties': {'id': {'type': 'string'}}, 'required': ['id']}},
    {'name': 'list_requirements', 'description': 'List normative/informative requirements, optionally filtered by block id. Use when checking what OCC requires.',
     'inputSchema': {'type': 'object', 'properties': {'block_id': {'type': 'string'}}}},
    {'name': 'list_gaps', 'description': 'List open research and investment gaps, optionally filtered by priority. A gap is not evidence that no solution exists.',
     'inputSchema': {'type': 'object', 'properties': {'priority': {'type': 'string'}}}},
    {'name': 'get_research', 'description': 'Get one or all patient-experience research records, including method, limits and review status.',
     'inputSchema': {'type': 'object', 'properties': {'id': {'type': 'string'}}}},
    {'name': 'get_health', 'description': 'Get the open-source health snapshot for one or all software records: contributors, last commit, licence, code of conduct, docs, DPG. Heuristic, not certification.',
     'inputSchema': {'type': 'object', 'properties': {'software_id': {'type': 'string'}}}},
    {'name': 'list_dpg', 'description': 'List DPG registry matches, optionally filtered by status. Not found does not prove non-registration.',
     'inputSchema': {'type': 'object', 'properties': {'status': {'type': 'string', 'enum': ['registered', 'not-found', 'unknown']}}}},
    {'name': 'get_technical_profile', 'description': 'Get bounded language, manifest, build and deployment observations for one software record. Not a runtime or conformance assessment.',
     'inputSchema': {'type': 'object', 'properties': {'software_id': {'type': 'string'}}, 'required': ['software_id']}},
    {'name': 'list_technologies', 'description': 'List technology identifiers detected in measured Technical Profiles, optionally filtered by category.',
     'inputSchema': {'type': 'object', 'properties': {'category': {'type': 'string'}}}},
    {'name': 'find_software_by_technology', 'description': 'Find software records whose measured Technical Profile includes a technology id.',
     'inputSchema': {'type': 'object', 'properties': {'technology': {'type': 'string'}}, 'required': ['technology']}},
    {'name': 'compare_software', 'description': 'Compare two to five software records across licence, health, DPG/OHS status, capabilities and Technical Profile coverage.',
     'inputSchema': {'type': 'object', 'properties': {'ids': {'type': 'array', 'items': {'type': 'string'}, 'minItems': 2, 'maxItems': 5}}, 'required': ['ids']}},
    {'name': 'get_collection_status', 'description': 'Get coverage, snapshot dates and last collection attempt for the health, technical and repository datasets.',
     'inputSchema': {'type': 'object', 'properties': {}}},
]

RESOURCES = {
    'occ://catalogue': ('catalogue.json', 'OCC catalogue', 'application/json'),
    'occ://software': ('software.json', 'Software records', 'application/json'),
    'occ://requirements': ('requirements.json', 'Requirements', 'application/json'),
    'occ://gaps': ('gaps.json', 'Gap register', 'application/json'),
    'occ://research': ('research.json', 'Patient-experience research', 'application/json'),
    'occ://software-health': ('software-health.json', 'Health snapshot', 'application/json'),
    'occ://dpg-status': ('dpg-status.json', 'DPG registry status', 'application/json'),
    'occ://ohs-status': ('ohs-status.json', 'Open Health Stack Foundation status (OHS, AIC)', 'application/json'),
    'occ://software-technical': ('software-technical.json', 'Technical Profiles', 'application/json'),
    'occ://technologies': ('../api/technologies.json', 'Technology index', 'application/json'),
    'occ://collection-status': ('../api/collection-status.json', 'Collection status', 'application/json'),
    'occ://summary': (None, 'OCC summary', 'application/json'),
}

def summary():
    return {'name': 'Open Care Commons', 'url': 'https://mgifford.github.io/occ/',
            'counts': {'blocks': len(BLOCKS), 'software': len(SOFTWARE), 'requirements': len(REQUIREMENTS),
                       'gaps': len(GAPS), 'research': len(RESEARCH)},
            'foundation': 'openEHR clinical record; FHIR exchange; SNOMED CT terminology',
            'note': 'Independent discussion draft. No conformance, clinical or deployment claim.'}

def flatten():
    out = []
    for b in BLOCKS: out.append(('blocks', b, b.get('id'), b.get('name'), b.get('purpose', '')))
    for s in SOFTWARE: out.append(('software', s, s.get('id'), s.get('name'), s.get('summary', '')))
    for r in REQUIREMENTS: out.append(('requirements', r, r.get('id'), r.get('id'), r.get('statement', '')))
    for g in GAPS: out.append(('gaps', g, g.get('id'), g.get('name'), g.get('why', '')))
    for r in RESEARCH: out.append(('research', r, r.get('id'), r.get('title'), ' '.join(r.get('findings', []))))
    return out

def search(args):
    q = str(args.get('query', '')).strip().lower()
    kind = args.get('kind')
    limit = min(int(args.get('limit', 8)), 25)
    if not q: return []
    hits = []
    for collection, item, ident, title, text in flatten():
        if kind and collection != kind: continue
        hay = f'{ident} {title} {text}'.lower()
        if q in hay:
            score = 2 if q in str(title).lower() else 1
            hits.append((score, {'collection': collection, 'id': ident, 'title': title,
                                 'snippet': str(text)[:220]}))
    hits.sort(key=lambda x: (-x[0], str(x[1]['title'])))
    return [h[1] for h in hits[:limit]]

def find(items, ident):
    return next((x for x in items if x.get('id') == ident), None)

def call(name, args):
    if name == 'search': return search(args)
    if name == 'get_block':
        item = find(BLOCKS, args.get('id'))
        if not item: raise ValueError('unknown block id')
        return item
    if name == 'get_software':
        item = find(SOFTWARE, args.get('id'))
        if not item: raise ValueError('unknown software id')
        return {'software': item, 'health': find(HEALTH, item['id']) and next((h for h in HEALTH if h['software_id'] == item['id']), None),
                'dpg': next((d for d in DPG if d['software_id'] == item['id']), None),
                'ohs': next((o for o in OHS if o['software_id'] == item['id']), None)}
    if name == 'list_requirements':
        return [r for r in REQUIREMENTS if not args.get('block_id') or r.get('block_id') == args['block_id']]
    if name == 'list_gaps':
        return [g for g in GAPS if not args.get('priority') or g.get('priority') == args['priority']]
    if name == 'get_research':
        ident = args.get('id')
        return find(RESEARCH, ident) if ident else RESEARCH
    if name == 'get_health':
        ident = args.get('software_id')
        return next((h for h in HEALTH if h['software_id'] == ident), None) if ident else HEALTH
    if name == 'list_dpg':
        status = args.get('status')
        return [d for d in DPG if not status or d.get('status') == status]
    if name == 'get_technical_profile':
        return next((x for x in TECHNICAL if x['software_id'] == args.get('software_id')), None)
    if name == 'list_technologies':
        return {'technologies': [x for x in TECHNOLOGIES if not args.get('category') or x.get('category') == args['category']]}
    if name == 'find_software_by_technology':
        technology = str(args.get('technology', '')).strip()
        if not technology: raise ValueError('technology is required')
        results = [{'software_id': x['software_id'],
                    'matching': [t for t in x.get('technologies', []) if t.get('id') == technology]}
                   for x in TECHNICAL
                   if any(t.get('id') == technology for t in x.get('technologies', []))]
        return {'technology': technology, 'results': results}
    if name == 'compare_software':
        ids = list(dict.fromkeys(args.get('ids') or []))
        if not 2 <= len(ids) <= 5: raise ValueError('ids must contain 2 to 5 software ids')
        records = []
        for ident in ids:
            software = find(SOFTWARE, ident)
            if not software: raise ValueError(f'unknown software id: {ident}')
            records.append({'software_id': ident, 'name': software.get('name'),
                            'health': next((h for h in HEALTH if h['software_id'] == ident), None),
                            'technical': next((x for x in TECHNICAL if x['software_id'] == ident), None),
                            'dpg': next((d for d in DPG if d['software_id'] == ident), None),
                            'ohs': next((o for o in OHS if o['software_id'] == ident), None)})
        return {'ids': ids, 'records': records}
    if name == 'get_collection_status':
        return COLLECTION
    raise ValueError(f'unknown tool {name}')

def resource_text(uri):
    if uri == 'occ://summary':
        return json.dumps(summary(), indent=2, ensure_ascii=False)
    entry = RESOURCES.get(uri)
    if not entry or not entry[0]:
        raise ValueError('unknown resource')
    return (DATA / entry[0]).read_text(encoding='utf-8')

def respond(msg):
    method = msg.get('method'); mid = msg.get('id')
    if method == 'initialize':
        return {'jsonrpc': '2.0', 'id': mid, 'result': {
            'protocolVersion': PROTOCOL,
            'capabilities': {'tools': {'listChanged': False}, 'resources': {'subscribe': False, 'listChanged': False}},
            'serverInfo': SERVER}}
    if method == 'notifications/initialized': return None
    if method == 'ping': return {'jsonrpc': '2.0', 'id': mid, 'result': {}}
    if method == 'tools/list':
        return {'jsonrpc': '2.0', 'id': mid, 'result': {'tools': TOOLS}}
    if method == 'tools/call':
        params = msg.get('params') or {}
        try:
            result = call(params.get('name'), params.get('arguments') or {})
            text = json.dumps(result, indent=2, ensure_ascii=False)
            return {'jsonrpc': '2.0', 'id': mid, 'result': {'content': [{'type': 'text', 'text': text}], 'isError': False}}
        except Exception as e:
            return {'jsonrpc': '2.0', 'id': mid, 'result': {'content': [{'type': 'text', 'text': str(e)}], 'isError': True}}
    if method == 'resources/list':
        return {'jsonrpc': '2.0', 'id': mid, 'result': {'resources': [
            {'uri': uri, 'name': name, 'mimeType': mime} for uri, (_f, name, mime) in RESOURCES.items()]}}
    if method == 'resources/read':
        uri = (msg.get('params') or {}).get('uri')
        try:
            return {'jsonrpc': '2.0', 'id': mid, 'result': {'contents': [
                {'uri': uri, 'mimeType': 'application/json', 'text': resource_text(uri)}]}}
        except Exception as e:
            return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32602, 'message': str(e)}}
    if mid is None: return None
    return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32601, 'message': f'method not found: {method}'}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'parse error'}}), flush=True)
            continue
        if isinstance(msg, list):
            replies = [r for r in (respond(m) for m in msg) if r]
            if replies: print(json.dumps(replies, ensure_ascii=False), flush=True)
            continue
        out = respond(msg)
        if out: print(json.dumps(out, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    main()
