#!/usr/bin/env python3
"""Check that the deployed Worker matches the deployed static knowledge API.

Run manually or from the scheduled live-check workflow. Reads only public
endpoints; no credentials and no writes.

  python3 tools/check_live.py
  python3 tools/check_live.py --base http://127.0.0.1:8000 --worker http://127.0.0.1:8787
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

BASE = 'https://mgifford.github.io/occ'
WORKER = 'https://occ-mcp.mike-gifford.workers.dev'
TIMEOUT = 25


def json_request(url, payload=None, headers=None):
    data = None
    request_headers = {'Accept': 'application/json',
                       'User-Agent': 'occ-live-check/1.0 (+https://mgifford.github.io/occ/)'}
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


def check(base, worker):
    failures = []

    def expect(condition, message):
        if not condition:
            failures.append(message)

    site, _ = json_request(base + '/api/summary.json')
    manifest = site.get('manifest') or {}
    site_fingerprint = manifest.get('data_fingerprint')
    expect(bool(site_fingerprint), 'site api/summary.json has no data_fingerprint')
    expect(bool(manifest.get('snapshot')), 'site api/summary.json has no snapshot')

    health, _ = json_request(worker + '/health')
    knowledge = health.get('knowledge') or {}
    expect(health.get('status') == 'ok', 'Worker /health is not ok')
    expect(knowledge.get('data_fingerprint') == site_fingerprint,
           f"Worker fingerprint {knowledge.get('data_fingerprint')!r} != site {site_fingerprint!r}")
    expect(knowledge.get('snapshot') == manifest.get('snapshot'),
           f"Worker snapshot {knowledge.get('snapshot')!r} != site {manifest.get('snapshot')!r}")

    init, session = rpc(worker, None, {
        'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
        'params': {'protocolVersion': '2025-06-18', 'capabilities': {},
                   'clientInfo': {'name': 'occ-live-check', 'version': '1'}},
    })
    expect(bool(session), 'Worker did not return Mcp-Session-Id')
    expect(bool((init.get('result') or {}).get('serverInfo', {}).get('name')),
           'Worker initialize returned no serverInfo')

    tools, _ = rpc(worker, session, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
    tool_list = (tools.get('result') or {}).get('tools') or []
    expect(len(tool_list) == 19, f'expected 19 tools, got {len(tool_list)}')

    resources, _ = rpc(worker, session, {'jsonrpc': '2.0', 'id': 3, 'method': 'resources/list'})
    uris = [r.get('uri') for r in (resources.get('result') or {}).get('resources') or []]
    for uri in ('occ://ohs-status', 'occ://software-technical', 'occ://technologies', 'occ://collection-status'):
        expect(uri in uris, f'{uri} resource is missing')
    expect(len(uris) == 15, f'expected 15 resources, got {len(uris)}')

    software, _ = rpc(worker, session, {
        'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call',
        'params': {'name': 'get_software', 'arguments': {'id': 'ohs-player'}},
    })
    structured = ((software.get('result') or {}).get('structuredContent') or {})
    expect(bool(structured.get('ohs')), 'get_software did not return OHS status')

    print(f"site snapshot {manifest.get('snapshot')} fingerprint {site_fingerprint}")
    print(f"Worker {health.get('service', {}).get('name')} {health.get('service', {}).get('version')} · "
          f"{len(tool_list)} tools · {len(uris)} resources · fingerprint {knowledge.get('data_fingerprint')}")
    return failures


def main():
    parser = argparse.ArgumentParser(description='Check the deployed OCC Worker against the static API.')
    parser.add_argument('--base', default=BASE, help='static site base URL')
    parser.add_argument('--worker', default=WORKER, help='Worker base URL')
    parser.add_argument('--retries', type=int, default=2, help='retries for a transient cache mismatch')
    args = parser.parse_args()
    for attempt in range(args.retries + 1):
        try:
            failures = check(args.base.rstrip('/'), args.worker.rstrip('/'))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
            failures = [f'request failed: {exc}']
        if not failures:
            print('Live check passed.')
            return 0
        if attempt < args.retries:
            print('Live check retry after transient mismatch…', file=sys.stderr)
            time.sleep(10)
    print('Live check FAILED:', file=sys.stderr)
    for failure in failures:
        print(' -', failure, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
