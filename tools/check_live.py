#!/usr/bin/env python3
"""Check that the deployed OCC MCP Worker matches the published site and its card.

Reads only public endpoints plus the repository's own discovery card. No
credentials and no writes.

  python3 tools/check_live.py
  python3 tools/check_live.py --base http://127.0.0.1:8000 --worker http://127.0.0.1:8787

Exit codes: 0 all checks passed (warnings allowed), 1 a failure was found.

A *failure* means the deployment contradicts a public claim: a different data
fingerprint, missing tools or resources, a different server version, a card that
does not describe the running server, or a behaviour that the contract says must
hold. A *warning* means the source contract is ahead of the deployment, which is
expected between a commit and a redeploy; the check says so instead of hiding it.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = 'https://mgifford.github.io/occ'
WORKER = 'https://occ-mcp.mike-gifford.workers.dev'
TIMEOUT = 25
ROOT = Path(__file__).resolve().parents[1]


def json_request(url, payload=None, headers=None):
    data = None
    request_headers = {'Accept': 'application/json',
                       'User-Agent': 'occ-live-check/1.1 (+https://mgifford.github.io/occ/)'}
    if payload is not None:
        data = json.dumps(payload).encode('utf-8')
        request_headers['Content-Type'] = 'application/json'
    request_headers.update(headers or {})
    request = urllib.request.Request(url, data=data, headers=request_headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response), response.headers


def rpc(worker, session, payload):
    headers = {'Mcp-Session-Id': session} if session else {}
    body, response_headers = json_request(worker + '/mcp', payload, headers)
    return body, response_headers.get('Mcp-Session-Id')


def call(worker, session, ident, name, arguments):
    body, _ = rpc(worker, session, {
        'jsonrpc': '2.0', 'id': ident, 'method': 'tools/call',
        'params': {'name': name, 'arguments': arguments},
    })
    return (body.get('result') or {})


def check(base, worker):
    failures, warnings = [], []

    def expect(condition, message):
        if not condition:
            failures.append(message)

    def warn(condition, message):
        if not condition:
            warnings.append(message)

    site, _ = json_request(base + '/api/summary.json')
    manifest = site.get('manifest') or {}
    site_fingerprint = manifest.get('data_fingerprint')
    expect(bool(site_fingerprint), 'site api/summary.json has no data_fingerprint')
    expect(bool(manifest.get('snapshot')), 'site api/summary.json has no snapshot')

    try:
        health, _ = json_request(worker + '/health')
    except urllib.error.HTTPError as exc:
        # The Worker answers 503 with status "degraded" when it cannot read the published data.
        return [f'Worker /health returned HTTP {exc.code}: it is degraded or unavailable']
    knowledge = health.get('knowledge') or {}
    expect(health.get('status') == 'ok', 'Worker /health is not ok')
    expect(bool(knowledge), 'Worker /health reports no knowledge')
    expect(knowledge.get('data_fingerprint') == site_fingerprint,
           f"Worker fingerprint {knowledge.get('data_fingerprint')!r} != site {site_fingerprint!r}")
    expect(knowledge.get('snapshot') == manifest.get('snapshot'),
           f"Worker snapshot {knowledge.get('snapshot')!r} != site {manifest.get('snapshot')!r}")

    # The repository's card is the derived description of the source contract.
    card_path = ROOT / '.well-known' / 'mcp.json'
    card = json.loads(card_path.read_text(encoding='utf-8'))
    card_tools = sorted(t['name'] for t in card.get('tools') or [])
    card_uris = sorted(r['uri'] for r in card.get('resources') or [])
    expect(bool(card_tools) and bool(card_uris), 'local discovery card lists no tools or resources')

    init, session = rpc(worker, None, {
        'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
        'params': {'protocolVersion': '2025-06-18', 'capabilities': {},
                   'clientInfo': {'name': 'occ-live-check', 'version': '1.1'}},
    })
    init_result = init.get('result') or {}
    expect(bool(session), 'Worker did not return Mcp-Session-Id')
    expect(bool((init_result.get('serverInfo') or {}).get('name')), 'Worker initialize returned no serverInfo')
    expect(init_result.get('serverInfo', {}).get('version') == card['serverInfo']['version'],
           f"Worker version {init_result.get('serverInfo', {}).get('version')!r} != card {card['serverInfo']['version']!r}")
    expect(init_result.get('protocolVersion') == card.get('protocolVersion'),
           f"Worker protocol {init_result.get('protocolVersion')!r} != card {card.get('protocolVersion')!r}")

    tools, _ = rpc(worker, session, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
    live_tools = sorted(t.get('name') for t in (tools.get('result') or {}).get('tools') or [])
    expect(len(live_tools) == len(card_tools), f'expected {len(card_tools)} tools, got {len(live_tools)}')
    expect(live_tools == card_tools,
           f'tool names differ from the card: missing {sorted(set(card_tools) - set(live_tools))}, '
           f'extra {sorted(set(live_tools) - set(card_tools))}')

    resources, _ = rpc(worker, session, {'jsonrpc': '2.0', 'id': 3, 'method': 'resources/list'})
    live_uris = sorted(r.get('uri') for r in (resources.get('result') or {}).get('resources') or [])
    expect(len(live_uris) == len(card_uris), f'expected {len(card_uris)} resources, got {len(live_uris)}')
    expect(live_uris == card_uris,
           f'resource URIs differ from the card: missing {sorted(set(card_uris) - set(live_uris))}, '
           f'extra {sorted(set(live_uris) - set(card_uris))}')

    # Behaviour the public documentation relies on. These catch the class of defect
    # where counts match but a tool silently returns the wrong shape.
    software = call(worker, session, 4, 'get_software', {'id': 'apache-kafka'})
    structured = software.get('structuredContent') or {}
    expect(bool((structured.get('software') or {}).get('id')), 'get_software did not return the software record')
    expect(bool(structured.get('health')), 'get_software did not return the health record it stores')
    expect(bool((structured.get('related') or {}).get('nodes')), 'get_software did not return related records')

    ohs = call(worker, session, 5, 'get_software', {'id': 'ohs-player'})
    expect(bool((ohs.get('structuredContent') or {}).get('ohs')), 'get_software did not return OHS status')

    search = call(worker, session, 6, 'search', {'query': 'policy-based authorization', 'kind': 'software', 'limit': 3})
    hits = (search.get('structuredContent') or {}).get('results') or []
    expect(bool(hits) and hits[0].get('record_id') in {'software:open-policy-agent', 'software:openfga'},
           f'ranked search did not return a policy candidate first: {[h.get("record_id") for h in hits][:3]}')

    compared = call(worker, session, 7, 'compare_software', {'ids': ['apache-kafka', 'hapi-fhir']})
    records = (compared.get('structuredContent') or {}).get('records') or []
    expect(len(records) == 2, 'compare_software did not return two records')
    for record in records:
        expect('licence' in record, f"compare_software omitted licence for {record.get('software_id')}")
        expect('capabilities' in record, f"compare_software omitted capabilities for {record.get('software_id')}")
        expect('technical' in record, f"compare_software omitted technical coverage for {record.get('software_id')}")

    missing = call(worker, session, 8, 'get_journey', {'id': 'no-such-journey'})
    expect((missing.get('isError') is True),
           'an unknown id must be an in-band error so the model can see the failure')

    governance = call(worker, session, 11, 'get_governance', {'id': 'principle-continuity-is-not-authorization'})
    expect(bool((governance.get('structuredContent') or {}).get('record', {}).get('statement')),
           'get_governance did not return the governance principle (the Worker may not yet serve 0.5.0)')
    research = call(worker, session, 12, 'get_research', {'id': 'OCC-RQ-P01'})
    expect(bool((research.get('structuredContent') or {}).get('question')),
           'get_research did not return the research agenda question (the Worker may not yet serve 0.6.0)')

    # Fixed in source on 2026-12-09 and deployed on 2026-12-15: these returned
    # structuredContent null, which MCP SDK clients reject.
    for ident, tool, arguments in ((9, 'get_health', {'software_id': 'no-such-software'}),
                                   (10, 'get_research', {'id': 'no-such-research'})):
        result = call(worker, session, ident, tool, arguments)
        expect(result.get('isError') is True,
               f'{tool} with an unknown id must be an in-band error (unknown-id fix)')

    # The published card must describe the running server, not a hoped-for one.
    try:
        published_card, _ = json_request(base + '/.well-known/mcp.json')
        expect(published_card.get('serverInfo', {}).get('version') == card['serverInfo']['version'],
               f"published card version {published_card.get('serverInfo', {}).get('version')!r} "
               f"!= repository card {card['serverInfo']['version']!r} (Pages may be stale)")
        expect(sorted(t['name'] for t in published_card.get('tools') or []) == card_tools,
               'published discovery card tools differ from the repository card')
        published_uris = sorted(r.get('uri') for r in published_card.get('resources') or [])
        if published_uris:
            expect(published_uris == card_uris, 'published discovery card resources differ from the repository card')
        else:
            warn(False, 'published card does not list resources yet (Pages predates the current card)')
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError) as exc:
        failures.append(f'published discovery card could not be read: {exc}')

    print(f"site snapshot {manifest.get('snapshot')} fingerprint {site_fingerprint}")
    print(f"Worker {health.get('service', {}).get('name')} {health.get('service', {}).get('version')} · "
          f"{len(live_tools)} tools · {len(live_uris)} resources · fingerprint {knowledge.get('data_fingerprint')}")
    for message in warnings:
        print(f'WARNING: {message}', file=sys.stderr)
    return failures


def main():
    parser = argparse.ArgumentParser(description='Check the deployed OCC Worker against the static API and discovery card.')
    parser.add_argument('--base', default=BASE, help='static site base URL')
    parser.add_argument('--worker', default=WORKER, help='Worker base URL')
    parser.add_argument('--retries', type=int, default=2, help='retries for a transient cache mismatch')
    args = parser.parse_args()
    for attempt in range(args.retries + 1):
        try:
            failures = check(args.base.rstrip('/'), args.worker.rstrip('/'))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, KeyError) as exc:
            failures = [f'request failed: {exc}']
        if not failures:
            print('Live check passed.')
            return 0
        if attempt < args.retries:
            print('Live check retry after a mismatch…', file=sys.stderr)
            time.sleep(10)
    print('Live check FAILED:', file=sys.stderr)
    for failure in failures:
        print(' -', failure, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
