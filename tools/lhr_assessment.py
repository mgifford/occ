#!/usr/bin/env python3
"""Bounded OCC-LHR-R001 test kit for an openEHR repository.

The kit stores one synthetic composition, reads it back, corrects it, and
checks that both versions remain retrievable with provenance and audit data.
It uses the EHRbase openEHR REST adapter in the first run. It is a scoped,
technical evidence run, not a certification or clinical assessment.

Run with a local EHRbase started from demo/ehrbase-dhis2:
    python3 tools/lhr_assessment.py --software-version 2.39.0 \
        --out demo/lhr-assessment/evidence/ehrbase-run.json

Use --dry-run to check the protocol and fixture without a server.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT_PATH = ROOT / 'demo/lhr-assessment/protocol.json'
FLAT_MEDIA = 'application/openehr.wt.flat.schema+json'
DEFAULT_EHRBASE = 'http://127.0.0.1:8080'
DEFAULT_AUTH = 'ehrbase-user:SuperSecretPassword'


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_kit() -> dict:
    return json.loads(KIT_PATH.read_text(encoding='utf-8'))


def _header(headers: dict, name: str):
    for key, value in (headers or {}).items():
        if key.lower() == name.lower():
            return value
    return None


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
    """The small part of the EHRbase openEHR REST API this kit needs."""

    def __init__(self, url, auth):
        base = url.rstrip('/')
        self.base = (base if base.endswith('/rest/openehr/v1')
                     else base + '/ehrbase/rest/openehr/v1')
        self.auth = auth

    def post(self, path, data, ctype='application/json', headers=None, accept='application/json'):
        return _request('POST', self.base + path, data, ctype, self.auth, headers, accept)

    def put(self, path, data, headers=None):
        return _request('PUT', self.base + path, data, 'application/json', self.auth, headers)

    def get(self, path, accept='application/json'):
        return _request('GET', self.base + path, None, auth=self.auth, accept=accept)


def wait_for_ehrbase(client: Ehrbase, wait: int, sleep=time.sleep) -> dict:
    started = time.time()
    attempts = 0
    last_status = None
    while True:
        attempts += 1
        try:
            last_status, _, _ = client.get('/definition/template/adl1.4')
        except (urllib.error.URLError, OSError, TimeoutError):
            last_status = None
        if last_status is not None and last_status < 500:
            return {'status': last_status, 'attempts': attempts,
                    'waited_seconds': round(time.time() - started, 1)}
        if time.time() - started >= max(0, wait):
            raise TimeoutError(f'EHRbase did not become ready within {wait}s (last status {last_status})')
        sleep(1)


def ehr_status():
    return {
        '_type': 'EHR_STATUS',
        'archetype_node_id': 'openEHR-EHR-EHR_STATUS.generic.v1',
        'name': {'_type': 'DV_TEXT', 'value': 'EHR Status'},
        'archetype_details': {
            'archetype_id': {'value': 'openEHR-EHR-EHR_STATUS.generic.v1'},
            'rm_version': '1.1.0',
        },
        'subject': {'_type': 'PARTY_SELF'},
        'is_queryable': True,
        'is_modifiable': True,
    }


def composition_uid(body, headers):
    """Get a versioned UID from flat JSON, canonical JSON or the ETag."""
    try:
        parsed = json.loads(body) if body else None
    except (TypeError, ValueError):
        parsed = None
    if isinstance(parsed, dict):
        uid = parsed.get('uid')
        if isinstance(uid, dict) and uid.get('value'):
            return uid['value']
        if isinstance(uid, str):
            return uid
        for key, value in parsed.items():
            if key.endswith('/_uid'):
                if isinstance(value, dict):
                    value = value.get('value')
                if value:
                    return value
    etag = _header(headers, 'ETag')
    return etag.strip('"') if etag else None


def uid_version(uid):
    try:
        return int(str(uid).split('::')[-1])
    except (ValueError, IndexError):
        return None


def _find_quantity(node, label):
    """Find the first openEHR element named label with a DV_QUANTITY value."""
    if isinstance(node, dict):
        name = node.get('name')
        value = node.get('value')
        if (isinstance(name, dict) and name.get('value') == label
                and isinstance(value, dict) and 'magnitude' in value):
            return node
        for child in node.values():
            found = _find_quantity(child, label)
            if found is not None:
                return found
    elif isinstance(node, list):
        for child in node:
            found = _find_quantity(child, label)
            if found is not None:
                return found
    return None


def quantity_magnitude(composition, label):
    node = _find_quantity(composition, label)
    return None if node is None else node['value'].get('magnitude')


def correct_composition(composition, protocol):
    corrected = copy.deepcopy(composition)
    correction = protocol['correction']
    field = correction['field_suffix'].split('|')[0].lstrip('/').rsplit('/', 1)[-1]
    label = {'systolic': 'Systolic', 'diastolic': 'Diastolic'}.get(field, field.title())
    node = _find_quantity(corrected, label)
    if node is None:
        raise ValueError(f'could not find {label!r} in the canonical composition')
    before = node['value'].get('magnitude')
    if before != correction['from']:
        raise ValueError(f'expected {label} magnitude {correction["from"]!r}, found {before!r}')
    node['value']['magnitude'] = correction['to']
    return corrected


def _json(body):
    try:
        return json.loads(body) if body else {}
    except (TypeError, ValueError):
        return {}


def _version_path(ehr_id, uid):
    return f'/ehr/{ehr_id}/versioned_composition/{uid.split("::")[0]}/version/{uid}'


def audit_summary(version):
    """Keep the audit fields the check needs, not the whole VERSION payload."""
    audit = version.get('commit_audit') if isinstance(version, dict) else None
    if not isinstance(audit, dict):
        return None
    contribution = version.get('contribution') if isinstance(version, dict) else None
    return {
        'version_type': version.get('_type'),
        'version_uid': ((version.get('uid') or {}).get('value')
                        if isinstance(version.get('uid'), dict) else version.get('uid')),
        'system_id': audit.get('system_id'),
        'time_committed': (((audit.get('time_committed') or {}).get('value'))
                           if isinstance(audit.get('time_committed'), dict) else audit.get('time_committed')),
        'change_type': (((audit.get('change_type') or {}).get('value'))
                        if isinstance(audit.get('change_type'), dict) else audit.get('change_type')),
        'committer_name': (((audit.get('committer') or {}).get('name'))
                           if isinstance(audit.get('committer'), dict) else None),
        'contribution_id': ((((contribution or {}).get('id') or {}).get('value'))
                            if isinstance((contribution or {}).get('id'), dict) else (contribution or {}).get('id')),
    }


def _add_check(report, check_id, ok, expected, observed, detail=''):
    report['checks'].append({
        'id': check_id,
        'result': 'pass' if ok else 'fail',
        'expected': expected,
        'observed': observed,
        'detail': detail,
    })


def _finish(report, out):
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    report['passed'] = all(c['result'] == 'pass' for c in report.get('checks', []))
    report['status'] = 'passed' if report['passed'] else 'failed'
    if out:
        _write(Path(out), report)
    return report


def execute(ehrbase=DEFAULT_EHRBASE, auth=DEFAULT_AUTH, software_version='2.39.0',
            wait=120, out=None, software_name='EHRbase', flat_media=FLAT_MEDIA,
            adapter='ehrbase'):
    """Run the bounded LHR kit and return its report.

    The report is a test-run artifact, not an accepted OCC assessment result.
    """
    protocol = load_kit()
    template_path = ROOT / protocol['template']['path']
    if adapter == 'ferroehr':
        fixture_spec = protocol['ferroehr']['initial_fixture']
    else:
        fixture_spec = protocol['initial_fixture']
    fixture_path = ROOT / fixture_spec['path']
    flat_fixture = json.loads(fixture_path.read_text(encoding='utf-8'))
    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'adapter': adapter,
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': {
            'name': software_name,
            'version': software_version,
            'base_url': ehrbase.rstrip('/'),
        },
        'fixture': {
            'protocol': 'demo/lhr-assessment/protocol.json',
            'initial_fixture': fixture_spec['path'],
            'initial_fixture_sha256': _sha256(fixture_path),
            'template': protocol['template']['path'],
            'template_sha256': _sha256(template_path),
        },
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'limitations': [
            'A bounded technical test only. It does not establish clinical safety, full OCC conformance, security, accessibility or production readiness.',
            'The run is not independent verification unless a person or party independent of the software supplier reproduces it.',
            'Only OCC-LHR-R001 is scoped here; the report does not assert every LHR requirement.',
            'The fixture is synthetic and not patient data.',
        ],
    }

    _add_check(report, 'fixture_sha256', report['fixture']['initial_fixture_sha256'] == fixture_spec['sha256'],
               fixture_spec['sha256'], report['fixture']['initial_fixture_sha256'])
    _add_check(report, 'template_sha256', report['fixture']['template_sha256'] == protocol['template']['sha256'],
               protocol['template']['sha256'], report['fixture']['template_sha256'])
    if any(c['result'] == 'fail' for c in report['checks']):
        return _finish(report, out)

    client = Ehrbase(ehrbase, auth)
    try:
        report['readiness'] = wait_for_ehrbase(client, wait)
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        _add_check(report, 'readiness', False, 'EHRbase API reachable', str(error)[:300])
        return _finish(report, out)

    template_id = protocol['template']['id']
    status, body, _ = client.post('/definition/template/adl1.4', template_path.read_bytes(),
                                  'application/xml', accept='application/xml')
    _add_check(report, 'template_upload', 200 <= status < 300, '2xx', status,
               body.decode(errors='replace')[:300])
    if not (200 <= status < 300):
        return _finish(report, out)

    status, body, headers = client.post('/ehr', ehr_status(), headers={'Prefer': 'return=representation'})
    ehr = _json(body)
    ehr_id = (ehr.get('ehr_id') or {}).get('value') if isinstance(ehr, dict) else None
    if not ehr_id:
        location = _header(headers, 'Location')
        if location:
            ehr_id = location.rstrip('/').split('/')[-1]
    report['ehr_id'] = ehr_id
    _add_check(report, 'ehr_create', 200 <= status < 300 and bool(ehr_id), '2xx with ehr_id',
               {'status': status, 'ehr_id': ehr_id}, body.decode(errors='replace')[:300])
    if not ehr_id:
        return _finish(report, out)

    status, body, headers = client.post(
        f'/ehr/{ehr_id}/composition?templateId={template_id}', flat_fixture, flat_media,
        headers={'Prefer': 'return=representation', 'openehr-template-id': template_id},
        accept=flat_media)
    v1_uid = composition_uid(body, headers)
    report['version_1_uid'] = v1_uid
    _add_check(report, 'composition_create', 200 <= status < 300 and bool(v1_uid),
               '2xx with a versioned UID', {'status': status, 'uid': v1_uid},
               body.decode(errors='replace')[:300])
    if status is None or not (200 <= status < 300) or not v1_uid:
        return _finish(report, out)

    status, body, _ = client.get(f'/ehr/{ehr_id}/composition/{v1_uid}')
    canonical_v1 = _json(body)
    report['version_1_canonical_sha256'] = hashlib.sha256(body).hexdigest()
    flat_composer = next((value for key, value in flat_fixture.items()
                          if key.endswith('/composer|name')), None)
    flat_systolic = next((value for key, value in flat_fixture.items()
                          if key.endswith('/systolic|magnitude')), None)
    flat_diastolic = next((value for key, value in flat_fixture.items()
                           if key.endswith('/diastolic|magnitude')), None)
    observed = {
        'uid': (canonical_v1.get('uid') or {}).get('value') if isinstance(canonical_v1.get('uid'), dict) else canonical_v1.get('uid'),
        'systolic': quantity_magnitude(canonical_v1, 'Systolic'),
        'diastolic': quantity_magnitude(canonical_v1, 'Diastolic'),
        'composer': (canonical_v1.get('composer') or {}).get('name')
        if isinstance(canonical_v1.get('composer'), dict) else canonical_v1.get('composer'),
    }
    _add_check(report, 'read_back_content',
               status == 200 and observed['uid'] == v1_uid
               and observed['systolic'] == flat_systolic and observed['diastolic'] == flat_diastolic
               and observed['composer'] == flat_composer,
               {'uid': v1_uid, 'systolic': flat_systolic, 'diastolic': flat_diastolic,
                'composer': flat_composer},
               {'status': status, **observed})

    status, body, _ = client.get(_version_path(ehr_id, v1_uid))
    version_1 = _json(body)
    audit_v1 = audit_summary(version_1)
    _add_check(report, 'provenance_and_audit_present',
               status == 200 and audit_v1 is not None
               and bool(audit_v1.get('time_committed'))
               and bool(audit_v1.get('system_id'))
               and bool(audit_v1.get('contribution_id')),
               'the VERSION wrapper has time, system and contribution audit data',
               {'status': status, 'audit': audit_v1})
    if audit_v1 is None:
        return _finish(report, out)

    corrected = correct_composition(canonical_v1, protocol)
    object_id = v1_uid.split('::')[0]
    status, body, _ = client.put(
        f'/ehr/{ehr_id}/composition/{object_id}', corrected,
        {'If-Match': v1_uid, 'Prefer': 'return=representation'})
    v2 = _json(body)
    v2_uid = composition_uid(body, {})
    if not v2_uid:
        status2, body2, _ = client.get(f'/ehr/{ehr_id}/composition/{object_id}')
        v2 = _json(body2)
        v2_uid = composition_uid(body2, {})
    report['version_2_uid'] = v2_uid
    _add_check(report, 'correction_creates_new_version',
               200 <= status < 300 and bool(v2_uid) and v2_uid != v1_uid and uid_version(v2_uid) == 2,
               {'status': '2xx', 'new_uid': 'a different version 2 UID'},
               {'status': status, 'new_uid': v2_uid},
               body.decode(errors='replace')[:300])
    if not v2_uid:
        return _finish(report, out)
    status, body, _ = client.get(_version_path(ehr_id, v2_uid))
    version_2 = _json(body)
    audit_v2 = audit_summary(version_2)

    status, body, _ = client.get(f'/ehr/{ehr_id}/composition/{v1_uid}')
    prior = _json(body)
    prior_systolic = quantity_magnitude(prior, 'Systolic')
    _add_check(report, 'prior_version_retrievable',
               status == 200 and prior_systolic == protocol['correction']['from'],
               {'status': 200, 'systolic': protocol['correction']['from']},
               {'status': status, 'systolic': prior_systolic})

    status, body, _ = client.get(f'/ehr/{ehr_id}/composition/{v2_uid}')
    current = _json(body)
    current_systolic = quantity_magnitude(current, 'Systolic')
    _add_check(report, 'corrected_version_retrievable',
               status == 200 and current_systolic == protocol['correction']['to'],
               {'status': 200, 'systolic': protocol['correction']['to']},
               {'status': status, 'systolic': current_systolic})

    _add_check(report, 'audit_retained_on_both_versions',
               audit_v1 is not None and audit_v2 is not None
               and bool(audit_v2.get('time_committed'))
               and audit_v2.get('change_type') == 'modification',
               'audit metadata on both versions; the correction is recorded as a modification',
               {'version_1': audit_v1, 'version_2': audit_v2})

    report['audit_excerpts'] = {'version_1': audit_v1, 'version_2': audit_v2}
    return _finish(report, out)


def dry_run(out=None):
    protocol = load_kit()
    fixture_path = ROOT / protocol['initial_fixture']['path']
    template_path = ROOT / protocol['template']['path']
    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan',
        'status': 'dry-run',
        'requirement_ids': protocol['requirement_ids'],
        'fixture_checks': {
            'initial_fixture_sha256_matches': _sha256(fixture_path) == protocol['initial_fixture']['sha256'],
            'ferroehr_fixture_sha256_matches': _sha256(
                ROOT / protocol['ferroehr']['initial_fixture']['path'])
                == protocol['ferroehr']['initial_fixture']['sha256'],
            'template_sha256_matches': _sha256(template_path) == protocol['template']['sha256'],
            'fixture': protocol['initial_fixture']['path'],
            'template': protocol['template']['path'],
        },
        'planned_checks': [
            'template_upload',
            'ehr_create',
            'composition_create',
            'read_back_content',
            'provenance_and_audit_present',
            'correction_creates_new_version',
            'prior_version_retrievable',
            'corrected_version_retrievable',
            'audit_retained_on_both_versions',
        ],
        'executed': False,
    }
    if out:
        _write(Path(out), report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adapter', choices=['ehrbase', 'ferroehr'], default='ehrbase')
    parser.add_argument('--ehrbase', default=DEFAULT_EHRBASE)
    parser.add_argument('--auth', default=DEFAULT_AUTH)
    parser.add_argument('--software-version', default=None)
    parser.add_argument('--software-name', default=None)
    parser.add_argument('--flat-media', default=None)
    parser.add_argument('--wait', type=int, default=120)
    parser.add_argument('--out', default=None)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    protocol = load_kit()
    if args.adapter == 'ferroehr':
        adapter = protocol['ferroehr']
        flat_media = args.flat_media or adapter['flat_media']
        software_name = args.software_name or adapter['software_name']
        software_version = args.software_version or adapter['software_version']
    else:
        flat_media = args.flat_media or FLAT_MEDIA
        software_name = args.software_name or 'EHRbase'
        software_version = args.software_version or '2.39.0'
    report = dry_run(args.out) if args.dry_run else execute(
        args.ehrbase, args.auth, software_version, args.wait, args.out, software_name,
        flat_media, args.adapter)
    print(json.dumps({
        'kit_id': report['kit_id'],
        'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'out': args.out,
    }, indent=2))
    if report.get('status') == 'failed':
        for check in report.get('checks', []):
            if check['result'] == 'fail':
                print(f"- failed {check['id']}: expected {check['expected']!r}; observed {check['observed']!r}")
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
