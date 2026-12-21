#!/usr/bin/env python3
"""OCC-EXCHANGE-R001 test kit for HAPI FHIR R4.

The kit declares the HL7 R4 blood-pressure profile, validates a synthetic
transaction Bundle with HAPI's validator, posts the valid Bundle, then verifies
that a profile-invalid Bundle is rejected with a resource/path error and is
not persisted. It also records the mapping's limits.

This is a bounded automated API test, not clinical validation or independent
verification. Run it against a local HAPI FHIR server with request validation:
    python3 tools/exchange_assessment.py --wait 120 \
        --out demo/exchange-assessment/evidence/hapi-run.json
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
PROTOCOL_PATH = ROOT / 'demo/exchange-assessment/protocol.json'
DEFAULT_BASE = 'http://127.0.0.1:8081/fhir'
DEFAULT_SOFTWARE_VERSION = '9.0.0'
DEFAULT_IMAGE = ('hapiproject/hapi:v9.0.0-1@'
                 'sha256:08afec00897a5813b165ff2e8b03ca075986493518bd7a279b9f7c0b89de152f')
FHIR_JSON = 'application/fhir+json'


def _write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def _sha256(path: Path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(body):
    try:
        return json.loads(body) if body else {}
    except (TypeError, ValueError):
        return {}


def http(method, url, data=None, content_type=FHIR_JSON, accept=FHIR_JSON, timeout=120):
    body = data if isinstance(data, (bytes, type(None))) else json.dumps(data).encode()
    request = urllib.request.Request(url, data=body, method=method)
    if data is not None:
        request.add_header('Content-Type', content_type)
    request.add_header('Accept', accept)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read(), dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)


def _check(report, check_id, ok, expected, observed, detail=''):
    report['checks'].append({
        'id': check_id,
        'result': 'pass' if ok else 'fail',
        'expected': expected,
        'observed': observed,
        'detail': detail,
    })


def _issues(body):
    payload = _json(body)
    return payload.get('issue', []) if isinstance(payload, dict) else []


def _errors(issues):
    return [issue for issue in issues if issue.get('severity') in ('error', 'fatal')]


def _severity_counts(issues):
    counts = {}
    for issue in issues:
        severity = issue.get('severity', 'unknown')
        counts[severity] = counts.get(severity, 0) + 1
    return counts


def _error_summary(issue):
    diagnostics = issue.get('diagnostics') or ''
    path = diagnostics.split(':', 1)[0] if ':' in diagnostics else ''
    return {
        'diagnostics': diagnostics,
        'path': path.strip(),
        'expression': issue.get('expression') or [],
        'location': issue.get('location') or [],
        'details': issue.get('details') or {},
    }


def _quantity(observation, loinc_code):
    for component in observation.get('component', []):
        for coding in (component.get('code') or {}).get('coding', []):
            if coding.get('system') == 'http://loinc.org' and coding.get('code') == loinc_code:
                return (component.get('valueQuantity') or {}).get('value')
    return None


def _observation_ids(bundle):
    return [entry['resource']['id'] for entry in bundle.get('entry', [])
            if (entry.get('resource') or {}).get('resourceType') == 'Observation']


def _observation_resource(bundle):
    return next(entry['resource'] for entry in bundle.get('entry', [])
                if (entry.get('resource') or {}).get('resourceType') == 'Observation')


def _transaction_statuses(body):
    payload = _json(body)
    entries = payload.get('entry', []) if isinstance(payload, dict) else []
    return [((entry.get('response') or {}).get('status') or '') for entry in entries]


def _ready(base_url, wait, sleep=time.sleep):
    started = time.time()
    attempts = 0
    last = None
    while True:
        attempts += 1
        try:
            last, _, _ = http('GET', base_url.rstrip('/') + '/metadata', timeout=5)
        except (urllib.error.URLError, OSError, TimeoutError):
            last = None
        if last == 200:
            return {'status': last, 'attempts': attempts,
                    'waited_seconds': round(time.time() - started, 1)}
        if time.time() - started >= max(0, wait):
            raise TimeoutError(f'HAPI FHIR did not return metadata within {wait}s (last {last})')
        sleep(1)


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
        _write(Path(out), report)
    return report


def execute(base_url=DEFAULT_BASE, software_version=DEFAULT_SOFTWARE_VERSION,
            image=DEFAULT_IMAGE, wait=0, out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    profile_path = ROOT / protocol['profile']['path']
    valid_path = ROOT / protocol['fixtures']['valid_bundle']['path']
    invalid_path = ROOT / protocol['fixtures']['invalid_bundle']['path']
    valid_bundle = json.loads(valid_path.read_text())
    invalid_bundle = json.loads(invalid_path.read_text())
    valid_obs_id = _observation_ids(valid_bundle)[0]
    invalid_obs_id = _observation_ids(invalid_bundle)[0]

    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': {'name': 'HAPI FHIR', 'version': software_version,
                     'base_url': base_url.rstrip('/'), 'image': image},
        'profile': {
            'canonical': protocol['profile']['canonical'],
            'version': protocol['profile']['version'],
            'source': protocol['profile']['source'],
            'retrieved_at': protocol['profile']['retrieved_at'],
            'sha256': _sha256(profile_path),
        },
        'fixtures': {
            'valid_bundle': {'path': protocol['fixtures']['valid_bundle']['path'],
                             'sha256': _sha256(valid_path)},
            'invalid_bundle': {'path': protocol['fixtures']['invalid_bundle']['path'],
                               'sha256': _sha256(invalid_path)},
        },
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'mapping_limitations': list(protocol['mapping']['limitations']),
        'rejected_resources': [],
        'limitations': [
            'Local automated API test only; no independent assessor or external reproduction.',
            'Scope is OCC-EXCHANGE-R001 and one synthetic blood-pressure Bundle. This is not clinical validation, security or accessibility review, or product-wide conformance.',
            'The declared HL7 R4 blood-pressure profile is a draft standard profile, not a national or OCC conformance profile.',
            'No external terminology server was configured: LOINC code systems were reported as unknown warnings, so structural validation did not verify code meaning or currency.',
            'The mapping is a one-way partial projection, not a lossless or round-trip equivalence claim.',
        ],
    }

    _check(report, 'profile_sha256', report['profile']['sha256'] == protocol['profile']['sha256'],
           protocol['profile']['sha256'], report['profile']['sha256'])
    _check(report, 'valid_bundle_sha256',
           report['fixtures']['valid_bundle']['sha256'] == protocol['fixtures']['valid_bundle']['sha256'],
           protocol['fixtures']['valid_bundle']['sha256'],
           report['fixtures']['valid_bundle']['sha256'])
    _check(report, 'invalid_bundle_sha256',
           report['fixtures']['invalid_bundle']['sha256'] == protocol['fixtures']['invalid_bundle']['sha256'],
           protocol['fixtures']['invalid_bundle']['sha256'],
           report['fixtures']['invalid_bundle']['sha256'])
    if any(c['result'] == 'fail' for c in report['checks']):
        return _finish(report, out)

    if wait:
        try:
            report['readiness'] = _ready(base_url, wait)
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            _check(report, 'readiness', False, 'HAPI FHIR metadata returns 200', str(error)[:300])
            return _finish(report, out)

    status, body, _ = http('GET', base_url.rstrip('/') + '/metadata')
    metadata = _json(body)
    report['server_metadata'] = {
        'http_status': status,
        'fhirVersion': metadata.get('fhirVersion'),
        'software': metadata.get('software'),
    }
    _check(report, 'server_fhir_version', status == 200 and metadata.get('fhirVersion') == '4.0.1',
           '4.0.1', {'status': status, 'fhirVersion': metadata.get('fhirVersion')})
    _check(report, 'server_software_version',
           status == 200 and (metadata.get('software') or {}).get('version') == software_version,
           software_version, {'status': status, 'software': metadata.get('software')})
    if status != 200 or metadata.get('fhirVersion') != '4.0.1':
        return _finish(report, out)

    # Validation of the positive Bundle. Warnings are recorded, not converted into a pass/fail result.
    valid_xml = valid_path.read_bytes()
    status, body, _ = http('POST', base_url.rstrip('/') + '/Bundle/$validate', valid_xml)
    valid_issues = _issues(body)
    report['valid_validation'] = {
        'http_status': status, 'severity_counts': _severity_counts(valid_issues),
        'warnings': [x.get('diagnostics') for x in valid_issues
                     if x.get('severity') == 'warning'],
    }
    report.setdefault('responses', {})['valid_bundle_validation'] = _json(body)
    _check(report, 'valid_bundle_validation',
           status == 200 and not _errors(valid_issues), 'no error or fatal issue',
           {'status': status, 'severity_counts': _severity_counts(valid_issues)})
    if status != 200 or _errors(valid_issues):
        return _finish(report, out)

    # Post the valid transaction. A clean run should return 201 for both entries.
    status, body, _ = http('POST', base_url.rstrip('/'), valid_xml)
    valid_transaction = _json(body)
    entry_statuses = _transaction_statuses(body)
    report['valid_transaction'] = {'http_status': status, 'entry_statuses': entry_statuses}
    report.setdefault('responses', {})['valid_transaction'] = valid_transaction
    _check(report, 'valid_bundle_accepted',
           status == 200 and len(entry_statuses) == len(valid_bundle.get('entry', []))
           and all(item.startswith('201') for item in entry_statuses),
           'HTTP 200 transaction-response with 201 Created for each entry',
           {'status': status, 'entry_statuses': entry_statuses})
    if status != 200:
        return _finish(report, out)

    status, body, _ = http('GET', base_url.rstrip('/') + '/Observation/' + valid_obs_id)
    observation = _json(body)
    report.setdefault('responses', {})['valid_observation'] = observation
    read_values = {'systolic': _quantity(observation, '8480-6'),
                   'diastolic': _quantity(observation, '8462-4'),
                   'effectiveDateTime': observation.get('effectiveDateTime'),
                   'meta_profile': (observation.get('meta') or {}).get('profile')}
    _check(report, 'valid_bundle_persisted',
           status == 200 and read_values['systolic'] == 118.0
           and read_values['diastolic'] == 76.0,
           {'status': 200, 'systolic': 118.0, 'diastolic': 76.0},
           {'status': status, **read_values})
    _check(report, 'persisted_resource_declares_profile',
           status == 200 and protocol['profile']['canonical'] in (read_values['meta_profile'] or []),
           protocol['profile']['canonical'], read_values['meta_profile'])
    if status != 200:
        return _finish(report, out)

    # Validate the negative Bundle, then submit it as a transaction.
    invalid_xml = invalid_path.read_bytes()
    status, body, _ = http('POST', base_url.rstrip('/') + '/Bundle/$validate', invalid_xml)
    invalid_issues = _issues(body)
    invalid_errors = _errors(invalid_issues)
    report['invalid_validation'] = {
        'http_status': status, 'severity_counts': _severity_counts(invalid_issues),
        'errors': [_error_summary(x) for x in invalid_errors],
    }
    report.setdefault('responses', {})['invalid_bundle_validation'] = _json(body)
    _check(report, 'invalid_bundle_validation_fails',
           status in (200, 422) and bool(invalid_errors), 'at least one error or fatal issue',
           {'status': status, 'severity_counts': _severity_counts(invalid_issues)})
    expected_path = protocol['expected_invalid_error']['path']
    expected_fragment = protocol['expected_invalid_error']['diagnostic_contains']
    path_reported = bool(invalid_errors) and any(
        summary['path'] == expected_path and expected_fragment in summary['diagnostics']
        for summary in (_error_summary(issue) for issue in invalid_errors))
    expression_reported = bool(invalid_errors) and any(
        any('Bundle.entry[1].resource' in expression for expression in (issue.get('expression') or []))
        for issue in invalid_errors)
    report['invalid_path_observation'] = {
        'expected_path': expected_path,
        'diagnostic_fragment': expected_fragment,
        'path_reported': path_reported,
        'bundle_expression_reported': expression_reported,
    }
    _check(report, 'validation_reports_resource_and_path',
           path_reported and expression_reported,
           {'path': expected_path, 'bundle_expression_contains': 'Bundle.entry[1].resource'},
           report['invalid_path_observation'])
    if not invalid_errors:
        return _finish(report, out)

    status, body, _ = http('POST', base_url.rstrip('/'), invalid_xml)
    invalid_transaction = _json(body)
    invalid_transaction_errors = _errors(invalid_transaction.get('issue', []))
    report['invalid_transaction'] = {
        'http_status': status,
        'severity_counts': _severity_counts(invalid_transaction.get('issue', [])),
        'error_messages': [x.get('diagnostics') for x in invalid_transaction_errors],
    }
    report.setdefault('responses', {})['invalid_transaction'] = invalid_transaction
    _check(report, 'invalid_bundle_rejected',
           status == 422 and bool(invalid_transaction_errors),
           'HTTP 422 with at least one error issue',
           {'status': status, 'error_count': len(invalid_transaction_errors)})

    status, body, _ = http('GET', base_url.rstrip('/') + '/Observation/' + invalid_obs_id)
    report.setdefault('responses', {})['invalid_observation_read'] = _json(body)
    report['rejected_resources'].append({
        'bundle': protocol['fixtures']['invalid_bundle']['path'],
        'resource': 'Observation/' + invalid_obs_id,
        'http_status': 422,
        'validation_errors': [
            {'path': _error_summary(issue)['path'],
             'diagnostics': issue.get('diagnostics'),
             'expression': issue.get('expression')}
            for issue in invalid_errors],
        'persisted_after_rejection': status != 404,
    })
    _check(report, 'invalid_resource_not_persisted', status == 404,
           '404 for the rejected observation', {'status': status})
    _check(report, 'mapping_limitations_recorded',
           bool(report['mapping_limitations']) and bool(report['rejected_resources']),
           'a non-empty mapping-limitations list and rejected-resources record',
           {'mapping_limitation_count': len(report['mapping_limitations']),
            'rejected_resource_count': len(report['rejected_resources'])})

    return _finish(report, out)


def dry_run(out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    paths = [protocol['profile']['path'], protocol['fixtures']['valid_bundle']['path'],
             protocol['fixtures']['invalid_bundle']['path']]
    report = {
        'schema_version': '1.0', 'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan', 'status': 'dry-run', 'executed': False,
        'fixture_checks': {
            'profile_sha256_matches': _sha256(ROOT / paths[0]) == protocol['profile']['sha256'],
            'valid_bundle_sha256_matches': _sha256(ROOT / paths[1]) == protocol['fixtures']['valid_bundle']['sha256'],
            'invalid_bundle_sha256_matches': _sha256(ROOT / paths[2]) == protocol['fixtures']['invalid_bundle']['sha256'],
        },
        'planned_checks': [
            'profile_sha256', 'valid_bundle_sha256', 'invalid_bundle_sha256',
            'server_fhir_version', 'server_software_version',
            'valid_bundle_validation', 'valid_bundle_accepted', 'valid_bundle_persisted',
            'persisted_resource_declares_profile', 'invalid_bundle_validation_fails',
            'validation_reports_resource_and_path', 'invalid_bundle_rejected',
            'invalid_resource_not_persisted', 'mapping_limitations_recorded',
        ],
    }
    if out:
        _write(Path(out), report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('OCC_FHIR_BASE', DEFAULT_BASE))
    parser.add_argument('--software-version', default=DEFAULT_SOFTWARE_VERSION)
    parser.add_argument('--image', default=DEFAULT_IMAGE)
    parser.add_argument('--wait', type=int, default=0)
    parser.add_argument('--out', default=None)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    report = dry_run(args.out) if args.dry_run else execute(
        args.base_url, args.software_version, args.image, args.wait, args.out)
    print(json.dumps({
        'kit_id': report['kit_id'], 'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'findings': report.get('findings', []), 'out': args.out,
    }, indent=2))
    return 0 if report['status'] in ('passed', 'dry-run', 'completed-with-findings') else 1


if __name__ == '__main__':
    sys.exit(main())
