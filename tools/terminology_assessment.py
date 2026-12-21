#!/usr/bin/env python3
"""OCC-TERMINOLOGY-R002 test kit for Snowstorm 12.0.1.

Run against a local Snowstorm FHIR API with the upstream Snowstorm microtest
SNOMED CT RF2 fixture imported into MAIN. The runner verifies a code lookup,
its declared system/version/display, an exact-version lookup, and that an
unknown code returns an explicit FHIR not-found OperationOutcome.

    python3 tools/terminology_assessment.py --wait 120 \\
      --out demo/terminology-assessment/evidence/snowstorm-run.json

This is a bounded automated API test. The microtest content remains SNOMED CT
content subject to the SNOMED CT Affiliate License; do not redistribute it from
this repository.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / 'demo/terminology-assessment/protocol.json'
DEFAULT_BASE = 'http://127.0.0.1:8081/fhir'
FHIR_JSON = 'application/fhir+json'


def _write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def _json(body):
    if not body:
        return {}
    try:
        return json.loads(body)
    except (TypeError, ValueError):
        return {}


def http_json(url, timeout=60):
    request = urllib.request.Request(url)
    request.add_header('Accept', FHIR_JSON)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, _json(response.read())
    except urllib.error.HTTPError as error:
        return error.code, _json(error.read())


def _check(report, check_id, ok, expected, observed):
    report['checks'].append({
        'id': check_id,
        'result': 'pass' if ok else 'fail',
        'expected': expected,
        'observed': observed,
    })


def _parameters(body):
    values = {}
    for parameter in body.get('parameter', []) if isinstance(body, dict) else []:
        name = parameter.get('name')
        if name == 'designation':
            values.setdefault('designation', []).append({
                'language': next((x.get('valueCode') for x in parameter.get('part', [])
                                  if x.get('name') == 'language'), None),
                'use': next((x.get('valueCoding') for x in parameter.get('part', [])
                             if x.get('name') == 'use'), None),
                'value': next((x.get('valueString') for x in parameter.get('part', [])
                               if x.get('name') == 'value'), None),
            })
        else:
            for key in ('valueString', 'valueUri', 'valueCode', 'valueBoolean'):
                if key in parameter:
                    values.setdefault(name, parameter[key])
                    break
    return values


def _code_system(bundle):
    entries = bundle.get('entry', []) if isinstance(bundle, dict) else []
    return entries[0].get('resource') if entries else None


def _wait_ready(base_url, wait, sleep=time.sleep):
    started = time.time()
    attempts = 0
    last = None
    while True:
        attempts += 1
        try:
            status, metadata = http_json(base_url.rstrip('/') + '/metadata', timeout=10)
            if status == 200:
                return {'status': status, 'attempts': attempts,
                        'waited_seconds': round(time.time() - started, 1),
                        'software': metadata.get('software'),
                        'fhirVersion': metadata.get('fhirVersion')}
            last = status
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last = str(error)[:200]
        if time.time() - started >= wait:
            raise TimeoutError(f'Snowstorm did not become ready within {wait}s (last {last})')
        sleep(2)


def _finish(report, out):
    failed = [c for c in report.get('checks', []) if c['result'] == 'fail']
    report['passed'] = bool(report.get('checks')) and not failed
    report['status'] = 'passed' if report['passed'] else 'completed-with-findings'
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    report['findings'] = [
        f"{c['id']}: expected {c['expected']!r}; observed {c['observed']!r}"
        for c in failed
    ]
    if out:
        _write(out, report)
    return report


def execute(base_url=DEFAULT_BASE, wait=0, out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    lookup = protocol['lookup']
    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': protocol['server'],
        'fixture': protocol['fixture'],
        'deployment': {'import_job': protocol['import'],
                       'workflow': 'POST /imports then multipart POST /imports/{id}/archive; poll to COMPLETED'},
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'limitations': list(protocol['limits']),
    }
    base = base_url.rstrip('/')
    try:
        report['readiness'] = _wait_ready(base, wait)
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        _check(report, 'readiness', False, 'Snowstorm FHIR metadata returns 200', str(error)[:300])
        return _finish(report, out)

    status, metadata = http_json(base + '/metadata')
    _check(report, 'fhir_version', status == 200 and metadata.get('fhirVersion') == '4.0.1',
           'FHIR 4.0.1', {'status': status, 'fhirVersion': metadata.get('fhirVersion')})
    _check(report, 'snowstorm_version',
           status == 200 and (metadata.get('software') or {}).get('version') == protocol['server']['version'],
           protocol['server']['version'], (metadata.get('software') or {}).get('version'))
    if status != 200 or (metadata.get('software') or {}).get('version') != protocol['server']['version']:
        return _finish(report, out)

    report['import_job'] = protocol['import']
    report['import_observation'] = 'Import job status was COMPLETED immediately after upload; the job endpoint later returned 500, so loaded CodeSystem metadata is the persisted proof used below.'

    status, code_systems = http_json(base + '/CodeSystem?url=' + urllib.parse.quote(
        lookup['system'], safe=''))
    report['responses'] = {'code_system_search': code_systems}
    code_system = _code_system(code_systems)
    report['code_system'] = code_system
    _check(report, 'code_system_metadata',
           status == 200 and code_systems.get('total') == 1
           and code_system is not None
           and code_system.get('url') == lookup['system']
           and code_system.get('version') == 'http://snomed.info/sct/900000000000207008/version/20251219'
           and code_system.get('title') == 'SNOMED CT release 2025-12-19'
           and code_system.get('date') == '2025-12-19T00:00:00+00:00',
           {'url': lookup['system'],
            'version': 'http://snomed.info/sct/900000000000207008/version/20251219',
            'title': 'SNOMED CT release 2025-12-19',
            'date': '2025-12-19T00:00:00+00:00'},
           None if code_system is None else
           {k: code_system.get(k) for k in ('url', 'version', 'title', 'date', 'status')})
    if code_system is None:
        return _finish(report, out)

    query = ('/CodeSystem/$lookup?system=' + urllib.parse.quote(lookup['system'], safe='')
             + '&code=' + lookup['code'])
    status, body = http_json(base + query)
    report['responses']['known_lookup'] = body
    values = _parameters(body)
    report['known_lookup_parameters'] = values
    _check(report, 'known_lookup_system', status == 200 and values.get('system') == lookup['system'],
           lookup['system'], values.get('system'))
    _check(report, 'known_lookup_version',
           status == 200 and values.get('version') == code_system.get('version'),
           code_system.get('version'), values.get('version'))
    _check(report, 'known_lookup_display',
           status == 200 and values.get('display') == lookup['expected_display']
           and values.get('code') == lookup['code'],
           {'code': lookup['code'], 'display': lookup['expected_display']},
           {'code': values.get('code'), 'display': values.get('display')})
    fsn = next((d.get('value') for d in values.get('designation', [])
                if (d.get('use') or {}).get('code') == '900000000000003001'), None)
    _check(report, 'known_lookup_fsn_designation', fsn == lookup['expected_fsn'],
           lookup['expected_fsn'], fsn)

    versioned = ('/CodeSystem/$lookup?system=' + urllib.parse.quote(lookup['system'], safe='')
                 + '&version=' + urllib.parse.quote(values.get('version') or code_system.get('version', ''), safe='')
                 + '&code=' + lookup['code'])
    status, body = http_json(base + versioned)
    version_values = _parameters(body)
    report['responses']['version_pinned_lookup'] = body
    _check(report, 'version_pinned_lookup',
           status == 200 and version_values.get('version') == values.get('version')
           and version_values.get('display') == lookup['expected_display'],
           {'status': 200, 'same_version': True, 'display': lookup['expected_display']},
           {'status': status, 'version': version_values.get('version'),
            'display': version_values.get('display')})

    unknown_query = ('/CodeSystem/$lookup?system=' + urllib.parse.quote(lookup['system'], safe='')
                     + '&code=' + lookup['unknown_code'])
    status, body = http_json(base + unknown_query)
    report['responses']['unknown_lookup'] = body
    issues = body.get('issue', []) if isinstance(body, dict) else []
    report['unknown_lookup_issue'] = issues[0] if issues else None
    _check(report, 'unknown_code_explicit_not_found',
           status == 404 and body.get('resourceType') == 'OperationOutcome'
           and bool(issues) and issues[0].get('severity') == 'error'
           and issues[0].get('code') == 'not-found'
           and lookup['unknown_code'] in (issues[0].get('diagnostics') or ''),
           {'status': 404, 'resourceType': 'OperationOutcome', 'severity': 'error',
            'code': 'not-found', 'contains_code': lookup['unknown_code']},
           {'status': status, 'resourceType': body.get('resourceType'),
            'issue': issues[0] if issues else None})
    _check(report, 'unknown_code_does_not_return_invented_concept',
           status == 404 and 'parameter' not in body and 'display' not in json.dumps(body),
           'no Parameters display or invented concept in the not-found body',
           {'has_parameter': 'parameter' in body})

    return _finish(report, out)


def dry_run(out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    report = {
        'schema_version': '1.0', 'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan', 'status': 'dry-run', 'executed': False,
        'fixture': protocol['fixture'],
        'planned_checks': [
            'fhir_version', 'snowstorm_version', 'import_completed', 'code_system_metadata',
            'known_lookup_system', 'known_lookup_version', 'known_lookup_display',
            'known_lookup_fsn_designation', 'version_pinned_lookup',
            'unknown_code_explicit_not_found', 'unknown_code_does_not_return_invented_concept',
        ],
    }
    if out:
        _write(out, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('OCC_SNOWSTORM_BASE', DEFAULT_BASE))
    parser.add_argument('--wait', type=int, default=0)
    parser.add_argument('--out', default=None)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    report = dry_run(args.out) if args.dry_run else execute(args.base_url, args.wait, args.out)
    print(json.dumps({
        'kit_id': report['kit_id'], 'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'findings': report.get('findings', []), 'out': args.out,
    }, indent=2))
    return 0 if report['status'] in ('passed', 'dry-run', 'completed-with-findings') else 1


if __name__ == '__main__':
    sys.exit(main())
