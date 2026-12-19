#!/usr/bin/env python3
"""Bounded EHRbase preflight for the ANC blood-pressure pilot.

Standard-library only. Builds flat compositions from the synthetic ANC cases,
uploads the candidate ANC blood-pressure template to a local EHRbase, creates
one EHR per synthetic woman, commits one composition per valid-measurement
contact, and runs two AQL checks.

This is a plumbing preflight, not a clinical or WHO-conformance test. The
template is a trimmed derivative of a public MIT-licensed vital-signs template
(see demo/anc-pilot/ehrbase/README.md); it is not the full ANC clinical model.

Run (with Docker started):
    python3 tools/anc_ehrbase_check.py
Dry run without a server:
    python3 tools/anc_ehrbase_check.py --dry-run --out /tmp/anc-ehrbase-plan.json
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'tools') not in sys.path:
    sys.path.insert(0, str(ROOT / 'tools'))

import anc_pilot  # noqa: E402

DEMO = ROOT / 'demo' / 'anc-pilot'
TEMPLATE_PATH = DEMO / 'ehrbase' / 'template' / 'occ-anc-blood-pressure.v0.1.0.opt'
TEMPLATE_ID = 'occ-anc-blood-pressure.v0.1.0'
DRAFT_AQL_PATH = DEMO / 'indicator-ind7.aql'
DEFAULT_OUT = DEMO / 'evidence' / 'ehrbase-run.json'
DEFAULT_EHRBASE = 'http://127.0.0.1:8080'
DEFAULT_AUTH = 'ehrbase-user:SuperSecretPassword'
FLAT_MEDIA = 'application/openehr.wt.flat.schema+json'


def _write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def template_id_from_opt(path: Path = TEMPLATE_PATH):
    ns = '{http://schemas.openehr.org/v1}'
    root = ET.parse(path).getroot()
    value = root.find(ns + 'template_id/' + ns + 'value')
    if value is None or not value.text:
        raise ValueError(f'{path}: no template_id')
    return value.text


def load_draft_aql():
    """Return the draft AQL without its comment lines."""
    lines = [line for line in DRAFT_AQL_PATH.read_text(encoding='utf-8').splitlines()
             if not line.lstrip().startswith('--')]
    return '\n'.join(lines).strip()


def flat_composition(contact, template_id=TEMPLATE_ID):
    """Build one flat JSON ANC blood-pressure composition for a valid contact.

    Only the initial reading is emitted in this preflight. The repeat event is
    represented in the synthetic check, but the public harness template has a
    single-event flat path; repeat-event AQL semantics remain untested here.
    """
    measurement = next((m for m in contact['measurements'] if m['role'] == 'initial'), None)
    if measurement is None:
        raise ValueError(f'{contact.get("contact_id")}: no initial measurement')
    stamp = f"{contact['contact_date']}T09:00:00Z"
    t = template_id
    return {
        f'{t}/category|code': '433',
        f'{t}/category|value': 'event',
        f'{t}/category|terminology': 'openehr',
        f'{t}/context/start_time': stamp,
        f'{t}/context/setting|code': '225',
        f'{t}/context/setting|value': 'home',
        f'{t}/context/setting|terminology': 'openehr',
        f'{t}/blood_pressure/systolic|magnitude': float(measurement['systolic_mmhg']),
        f'{t}/blood_pressure/systolic|unit': 'mm[Hg]',
        f'{t}/blood_pressure/diastolic|magnitude': float(measurement['diastolic_mmhg']),
        f'{t}/blood_pressure/diastolic|unit': 'mm[Hg]',
        f'{t}/blood_pressure/time': stamp,
        f'{t}/blood_pressure/language|code': 'en',
        f'{t}/blood_pressure/language|terminology': 'ISO_639-1',
        f'{t}/blood_pressure/encoding|code': 'UTF-8',
        f'{t}/blood_pressure/encoding|terminology': 'IANA_character-sets',
        f'{t}/language|code': 'en',
        f'{t}/language|terminology': 'ISO_639-1',
        f'{t}/territory|code': 'US',
        f'{t}/territory|terminology': 'ISO_3166-1',
        f'{t}/composer|name': 'OCC synthetic ANC pilot',
    }


def build_plan(report=None, template_id=TEMPLATE_ID):
    """Build the deterministic EHRbase preflight plan from the synthetic check."""
    if report is None:
        report, _ = anc_pilot.run_pilot(write=False)
    women = report['women']
    composed = [c for c in report['contacts'] if c['outcome'] == 'valid-measurement']
    compositions = [
        {
            'woman_id': c['woman_id'],
            'contact_id': c['contact_id'],
            'flat': flat_composition(c, template_id),
        }
        for c in composed
    ]
    with_composition = {c['woman_id'] for c in compositions}
    expected = {
        'ehrs_created': len(women),
        'compositions_created': len(compositions),
        'woman_ehrs_with_composition': len(with_composition),
        'aql_row_count': len(compositions),
        'aql_distinct_ehrs': len(with_composition),
        'draft_aql_count': len(with_composition),
    }
    return {
        'template_id': template_id,
        'ehrs': [{'woman_id': w['woman_id']} for w in women],
        'compositions': compositions,
        'expected': expected,
    }


def queries(template_id=TEMPLATE_ID):
    row_query = (
        'SELECT e/ehr_id/value AS ehr_id, c/uid/value AS composition_uid '
        'FROM EHR e '
        'CONTAINS COMPOSITION c[openEHR-EHR-COMPOSITION.encounter.v1] '
        'CONTAINS OBSERVATION bp[openEHR-EHR-OBSERVATION.blood_pressure.v2] '
        f"WHERE c/archetype_details/template_id/value = '{template_id}'"
    )
    return {'row_query': row_query, 'draft_aql': load_draft_aql()}


def composition_path(ehr_id, template_id=TEMPLATE_ID):
    """EHRbase needs templateId as a query parameter for flat-JSON POSTs."""
    return f'/ehr/{ehr_id}/composition?templateId={urllib.parse.quote(template_id)}'


def _request(method, url, data=None, ctype='application/json', auth=None,
             headers=None, accept='application/json', timeout=120):
    body = data if isinstance(data, (bytes, type(None))) else json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, method=method)
    if data is not None:
        req.add_header('Content-Type', ctype)
    req.add_header('Accept', accept)
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    if auth:
        req.add_header('Authorization', 'Basic ' + base64.b64encode(auth.encode()).decode())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status, response.read(), dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)


class Ehrbase:
    def __init__(self, url, auth):
        self.base = url.rstrip('/') + '/ehrbase/rest/openehr/v1'
        self.auth = auth

    def post(self, path, data, ctype='application/json', headers=None, accept='application/json'):
        return _request('POST', self.base + path, data, ctype, self.auth, headers, accept)

    def get(self, path):
        return _request('GET', self.base + path, None, auth=self.auth)

    def delete(self, path):
        return _request('DELETE', self.base + path, None, auth=self.auth)


def wait_for_ehrbase(client, wait, sleep=time.sleep):
    """Wait until the EHRbase REST API answers before any other request.

    `docker compose up -d` returns when the container starts; the Spring app
    may still refuse or reset connections for several seconds.
    """
    started = time.time()
    deadline = started + max(0, wait)
    attempts = 0
    while True:
        attempts += 1
        status = None
        try:
            status, _, _ = client.get('/definition/template/adl1.4')
        except (urllib.error.URLError, OSError, TimeoutError):
            pass
        if status is not None and status < 500:
            return {'status': status, 'attempts': attempts,
                    'waited_seconds': round(time.time() - started, 1)}
        if time.time() >= deadline:
            raise TimeoutError(f'EHRbase did not become ready within {wait}s (last status {status})')
        sleep(1)


def _ehr_status():
    return {
        '_type': 'EHR_STATUS',
        'archetype_node_id': 'openEHR-EHR-EHR_STATUS.generic.v1',
        'name': {'_type': 'DV_TEXT', 'value': 'EHR Status'},
        'subject': {'_type': 'PARTY_SELF'},
        'is_queryable': True,
        'is_modifiable': True,
    }


def _header(headers, name):
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


def _composition_uid(body, headers, template_id):
    try:
        parsed = json.loads(body)
        if isinstance(parsed, dict):
            for key, raw in parsed.items():
                if key.endswith('/_uid'):
                    if isinstance(raw, dict):
                        raw = raw.get('value')
                    if raw:
                        return raw
    except Exception:
        pass
    etag = _header(headers, 'ETag')
    return etag.strip('"') if etag else None


def execute(ehrbase=DEFAULT_EHRBASE, auth=DEFAULT_AUTH, dry_run=False, out=None,
            wait=0, template_path=TEMPLATE_PATH):
    """Run or plan the EHRbase preflight. Return the evidence dictionary."""
    report, _ = anc_pilot.run_pilot(write=False)
    template_bytes = template_path.read_bytes()
    template_id = template_id_from_opt(template_path)
    if template_id != TEMPLATE_ID:
        raise ValueError(f'template id mismatch: {template_id!r} != {TEMPLATE_ID!r}')
    plan = build_plan(report, template_id)
    query = queries(template_id)
    run = {
        'schema_version': '1.0',
        'ehrbase': ehrbase,
        'template': {
            'id': template_id,
            'file': str(template_path.relative_to(ROOT)),
            'sha256': hashlib.sha256(template_bytes).hexdigest(),
        },
        'expected': plan['expected'],
        'queries': query,
        'notes': [
            'Synthetic fixtures only; no real patient data.',
            'The fixture has 6 women, of whom 3 have a valid BP measurement and 2 are closed in the period.',
            'This preflight counts EHRs with a BP composition (3), not the cohort-restricted ANC.IND.7 numerator (2); the denominator/cohort is not modelled.',
            'Only initial readings are emitted in the flat compositions; repeat-event AQL semantics remain untested.',
        ],
    }
    if dry_run:
        run.update({
            'status': 'dry-run-not-executed',
            'passed': None,
            'plan': {
                'ehrs': plan['ehrs'],
                'compositions': [
                    {'woman_id': c['woman_id'], 'contact_id': c['contact_id'], 'flat': c['flat']}
                    for c in plan['compositions']
                ],
            },
        })
        if out:
            _write(Path(out), run)
        return run

    client = Ehrbase(ehrbase, auth)
    run['started_at'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    steps = {}

    steps['readiness'] = wait_for_ehrbase(client, wait)

    try:
        status, body, _ = client.delete(f'/definition/template/adl1.4/{template_id}')
        steps['template_delete'] = {'status': status}
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        steps['template_delete'] = {'status': None, 'error': str(error)[:200]}

    deadline = time.time() + max(0, wait)
    while True:
        try:
            status, body, headers = client.post('/definition/template/adl1.4', template_bytes,
                                                'application/xml', accept='application/xml')
            break
        except (urllib.error.URLError, OSError, TimeoutError):
            if time.time() >= deadline:
                raise
            time.sleep(2)
    steps['template_upload'] = {'status': status,
                                'body_excerpt': body.decode(errors='replace')[:300]}
    if not (200 <= status < 300):
        run.update({'status': 'failed-template-upload', 'passed': False, 'steps': steps})
        if out:
            _write(Path(out), run)
        return run

    wt_status, wt_body, _ = client.get(f'/definition/template/adl1.4/{template_id}')
    tree_id = None
    try:
        tree_id = json.loads(wt_body)['tree']['id']
    except Exception:
        pass
    steps['web_template'] = {'status': wt_status, 'tree_id': tree_id,
                             'matches_template_id': tree_id == template_id}

    ehrs = {}
    ehr_results = []
    for woman in plan['ehrs']:
        status, body, _ = client.post('/ehr', _ehr_status(),
                                      headers={'Prefer': 'return=representation'})
        ehr_id = None
        try:
            ehr_id = json.loads(body)['ehr_id']['value']
        except Exception:
            pass
        ehr_results.append({'woman_id': woman['woman_id'], 'status': status, 'ehr_id': ehr_id})
        if 200 <= status < 300 and ehr_id:
            ehrs[woman['woman_id']] = ehr_id
    steps['ehr_create'] = {'results': ehr_results,
                           'created': len(ehrs),
                           'expected': len(plan['ehrs'])}

    composition_results = []
    for comp in plan['compositions']:
        ehr_id = ehrs.get(comp['woman_id'])
        if not ehr_id:
            composition_results.append({'woman_id': comp['woman_id'],
                                        'contact_id': comp['contact_id'],
                                        'status': None, 'error': 'no EHR'})
            continue
        status, body, headers = client.post(
            composition_path(ehr_id, template_id), comp['flat'], FLAT_MEDIA,
            headers={'Prefer': 'return=representation'}, accept=FLAT_MEDIA)
        result = {
            'woman_id': comp['woman_id'],
            'contact_id': comp['contact_id'],
            'status': status,
            'uid': _composition_uid(body, headers, template_id),
        }
        if not (200 <= status < 300):
            result['body_excerpt'] = body.decode(errors='replace')[:400]
        composition_results.append(result)
    steps['composition_create'] = {
        'results': composition_results,
        'created': sum(1 for r in composition_results if r.get('status') and 200 <= r['status'] < 300),
        'expected': len(plan['compositions']),
    }

    q = query['row_query']
    status, body, _ = client.post('/query/aql', {'q': q})
    try:
        parsed = json.loads(body) if body else {}
    except Exception:
        parsed = {}
    rows = parsed.get('rows', []) if isinstance(parsed, dict) else []
    distinct = len({row[0] for row in rows if isinstance(row, list) and row}) if rows else 0
    steps['row_query'] = {
        'status': status,
        'q': q,
        'rows': rows,
        'row_count': len(rows),
        'distinct_ehrs': distinct,
        'error': None if 200 <= status < 300 else body.decode(errors='replace')[:300],
    }

    q2 = query['draft_aql']
    status2, body2, _ = client.post('/query/aql', {'q': q2})
    try:
        parsed2 = json.loads(body2) if body2 else {}
    except Exception:
        parsed2 = {}
    rows2 = parsed2.get('rows', []) if isinstance(parsed2, dict) else []
    draft_count = None
    if rows2 and isinstance(rows2[0], list) and rows2[0]:
        draft_count = rows2[0][0]
    steps['draft_aql'] = {
        'status': status2,
        'rows': rows2,
        'count': draft_count,
        'error': None if 200 <= status2 < 300 else body2.decode(errors='replace')[:300],
    }

    expected = plan['expected']
    passed = (
        200 <= steps['template_upload']['status'] < 300
        and steps.get('web_template', {}).get('matches_template_id') is True
        and steps['ehr_create']['created'] == expected['ehrs_created']
        and steps['composition_create']['created'] == expected['compositions_created']
        and 200 <= status < 300
        and len(rows) == expected['aql_row_count']
        and distinct == expected['aql_distinct_ehrs']
        and 200 <= status2 < 300
        and draft_count == expected['draft_aql_count']
    )
    run.update({
        'status': 'executed-preflight' if passed else 'failed-preflight',
        'finished_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'passed': bool(passed),
        'steps': steps,
    })
    if out:
        _write(Path(out), run)
    return run


def main(argv=None):
    parser = argparse.ArgumentParser(description='ANC blood-pressure EHRbase preflight')
    parser.add_argument('--ehrbase', default=DEFAULT_EHRBASE)
    parser.add_argument('--auth', default=DEFAULT_AUTH)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--out', default=None)
    parser.add_argument('--wait', type=int, default=120,
                        help='seconds to wait for EHRbase to accept connections')
    args = parser.parse_args(argv)

    out = args.out
    if out is None and not args.dry_run:
        out = str(DEFAULT_OUT)
    try:
        run = execute(args.ehrbase, args.auth, args.dry_run, out, args.wait)
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        print(f'Could not reach EHRbase at {args.ehrbase}: {error}', file=sys.stderr)
        return 2
    if args.dry_run:
        expected = run['expected']
        print('Dry run: 6 EHRs, '
              f"{expected['compositions_created']} compositions, "
              f"{expected['aql_distinct_ehrs']} EHRs with blood pressure expected")
        return 0
    print(f"EHRbase preflight: passed={run['passed']} status={run['status']}")
    steps = run.get('steps', {})
    if 'row_query' in steps:
        print(f"  row query: {steps['row_query']['row_count']} rows, {steps['row_query']['distinct_ehrs']} distinct EHRs")
    if 'draft_aql' in steps:
        print(f"  draft AQL: count={steps['draft_aql']['count']}, status={steps['draft_aql']['status']}")
    if out:
        print(f'Evidence: {out}')
    return 0 if run.get('passed') else 1


if __name__ == '__main__':
    sys.exit(main())
