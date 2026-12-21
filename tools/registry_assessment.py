#!/usr/bin/env python3
"""OCC-REGISTRY-R001 test kit for OpenCR.

The runner uses only Python's standard library. It submits five synthetic
clients through OpenCR's HTTPS API with the supplied test client certificate,
then verifies potential matches, a manual merge, break/unbreak, automatic
matching and conflict detection.

    python3 tools/registry_assessment.py \\
      --cert ../opencr/server/clientCertificates/openmrs_cert.pem \\
      --key ../opencr/server/clientCertificates/openmrs_key.pem \\
      --wait 120 --out demo/registry-assessment/evidence/opencr-run.json

The OpenCR Compose stack must be fresh and loopback-only. This is a bounded
technical test, not independent verification, security review or clinical
validation.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / 'demo/registry-assessment/protocol.json'
DEFAULT_BASE = 'https://localhost:3000'
BROKEN_MATCH = 'http://clientregistry.org/brokenMatch'
MATCH_ISSUE = 'http://openclientregistry.org/fhir/matchIssues'
HUMAN = 'http://openclientregistry.org/fhir/humanAdjudication'


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _json(body):
    if not body:
        return {}
    try:
        return json.loads(body)
    except (TypeError, ValueError):
        return {}


class Client:
    """OpenCR's HTTPS API with one fixed test client certificate."""

    def __init__(self, base_url, cert, key, timeout=90):
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE  # the bundled dev cert expired; see report limit
        context.load_cert_chain(certfile=str(cert), keyfile=str(key))
        self.base = base_url.rstrip('/')
        self.context = context
        self.timeout = timeout
        self.token = None

    def request(self, method, path, payload=None, content_type='application/json'):
        data = None if payload is None else json.dumps(payload).encode('utf-8')
        request = urllib.request.Request(self.base + path, data=data, method=method)
        if payload is not None:
            request.add_header('Content-Type', content_type)
        if self.token:
            request.add_header('Authorization', 'Bearer ' + self.token)
        request.add_header('Accept', 'application/fhir+json' if path.startswith('/fhir/')
                           else 'application/json')
        try:
            with urllib.request.urlopen(request, context=self.context, timeout=self.timeout) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as error:
            return error.code, dict(error.headers), error.read()

    def get(self, path):
        status, _, body = self.request('GET', path)
        return status, _json(body)

    def post(self, path, payload, content_type='application/json'):
        status, headers, body = self.request('POST', path, payload, content_type)
        return status, headers, _json(body)

    def authenticate(self, username, password):
        query = urllib.parse.urlencode({'username': username, 'password': password})
        status, _, body = self.request('POST', '/ocrux/user/authenticate?' + query, {})
        payload = _json(body)
        if status == 200 and payload.get('token'):
            self.token = payload['token']
        return status, {
            'authenticated': bool(payload.get('token')),
            'user_id': payload.get('userID'),
            'username': payload.get('username'),
            'role': payload.get('role'),
        }


def _header(headers, name):
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


def _links(patient):
    return [x.get('other', {}).get('reference') for x in patient.get('link', [])]


def _tags(patient):
    if isinstance(patient.get('tags'), list):
        return patient['tags']
    return [x.get('code') for x in (patient.get('meta') or {}).get('tag', [])]


def _has_tag(patient, code):
    return code in _tags(patient)


def _broken_links(patient):
    if isinstance(patient.get('broken_match'), list):
        return patient['broken_match']
    return [x.get('valueReference', {}).get('reference')
            for x in patient.get('extension', [])
            if x.get('url') == BROKEN_MATCH]


def _summary(patient):
    return {
        'id': patient.get('id'),
        'links': _links(patient),
        'tags': _tags(patient),
        'broken_match': _broken_links(patient),
        'identifiers': [
            {'system': x.get('system'), 'value': x.get('value')}
            for x in patient.get('identifier', [])
        ],
        'version_id': (patient.get('meta') or {}).get('versionId'),
    }


def _add_check(report, check_id, ok, expected, observed, detail=''):
    report['checks'].append({
        'id': check_id,
        'result': 'pass' if ok else 'fail',
        'expected': expected,
        'observed': observed,
        'detail': detail,
    })


def _patient(client, patient_id):
    status, body = client.get('/fhir/Patient/' + patient_id)
    return status, body


def _patient_state(client, patient_id):
    status, body = _patient(client, patient_id)
    if status != 200:
        return status, {'http_status': status}
    return status, _summary(body)


def _all_audits(client):
    status, body = client.get('/fhir/AuditEvent?_count=200')
    entries = body.get('entry', []) if isinstance(body, dict) else []
    resources = [entry.get('resource', {}) for entry in entries]
    resources.sort(key=lambda item: (item.get('meta') or {}).get('lastUpdated', ''))
    return status, resources


def _match_detail(audit):
    for entity in audit.get('entity', []):
        for detail in entity.get('detail', []):
            if detail.get('type') != 'match':
                continue
            try:
                match = json.loads(base64.b64decode(detail.get('valueBase64Binary', '')).decode())
            except (ValueError, UnicodeDecodeError):
                continue
            return {
                'auto_ids': [x.get('_id') for x in match.get('autoMatches', [])],
                'potential_ids': [x.get('_id') for x in match.get('potentialMatches', [])],
                'conflict_ids': [x.get('_id') for x in match.get('conflictMatches', [])],
            }
    return None


def _audit_summary(audit):
    return {
        'id': audit.get('id'),
        'last_updated': (audit.get('meta') or {}).get('lastUpdated'),
        'recorded': audit.get('recorded'),
        'action': audit.get('action'),
        'subtype_codes': [x.get('code') for x in audit.get('subtype', [])],
        'outcome': audit.get('outcome'),
        'entity_names': [x.get('name') for x in audit.get('entity', [])],
        'references': [x.get('what', {}).get('reference') for x in audit.get('entity', [])],
        'match_detail': _match_detail(audit),
    }


def _audit_by_submission(audits, patient_ref):
    for audit in reversed(audits):
        for entity in audit.get('entity', []):
            if (entity.get('name') == 'submittedResource'
                    and entity.get('what', {}).get('reference') == patient_ref):
                return audit
    return None


def _has_break_event(audits, patient_ref):
    return any(a.get('action') == 'U' and any(
        e.get('name') == 'break' and e.get('what', {}).get('reference') == patient_ref
        for e in a.get('entity', [])) for a in audits)


def _has_unbreak_event(audits, patient_ref):
    return any(a.get('action') == 'U' and any(
        e.get('name') == 'unBreak' and e.get('what', {}).get('reference') == patient_ref
        for e in a.get('entity', [])) for a in audits)


def _hapi_get(base_url, auth, path):
    """Read HAPI's version history directly; the OpenCR gateway does not proxy _history."""
    request = urllib.request.Request(base_url.rstrip('/') + path)
    request.add_header('Authorization', 'Basic ' + base64.b64encode(auth.encode()).decode())
    request.add_header('Accept', 'application/fhir+json')
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, _json(response.read())
    except urllib.error.HTTPError as error:
        return error.code, _json(error.read())


def _history(hapi_url, hapi_auth, patient_id):
    status, body = _hapi_get(hapi_url, hapi_auth,
                             '/Patient/' + patient_id + '/_history?_count=100')
    entries = body.get('entry', []) if isinstance(body, dict) else []
    versions = []
    for entry in entries:
        resource = entry.get('resource', {})
        versions.append({
            'version_id': (resource.get('meta') or {}).get('versionId'),
            'last_updated': (resource.get('meta') or {}).get('lastUpdated'),
            'links': _links(resource),
            'tags': _tags(resource),
            'broken_match': _broken_links(resource),
        })
    return status, versions


def _wait_state(client, patient_id, predicate, timeout=30, sleep=time.sleep):
    started = time.time()
    last = None
    while True:
        status, last = _patient_state(client, patient_id)
        if status == 200 and predicate(last):
            return last
        if time.time() - started >= timeout:
            raise TimeoutError(f'{patient_id} did not reach the expected state: {last!r}')
        sleep(0.5)


def _wait_ready(client, wait, username, password, sleep=time.sleep):
    started = time.time()
    attempts = 0
    last = None
    while True:
        attempts += 1
        try:
            if not client.token:
                auth_status, auth = client.authenticate(username, password)
                if auth_status != 200 or not auth.get('authenticated'):
                    raise urllib.error.URLError(f'authentication status {auth_status}')
            status, metadata = client.get('/fhir/metadata')
            if status == 200:
                admin_status, _ = client.get('/fhir/Person/default-admin-user')
                count_status, count = client.get('/fhir/Patient?_summary=count')
                if admin_status == 200 and count_status == 200:
                    return {
                        'status': status,
                        'attempts': attempts,
                        'waited_seconds': round(time.time() - started, 1),
                        'admin_user_ready': True,
                        'initial_patient_total': count.get('total'),
                        'authenticated': True,
                        'fhir_version': metadata.get('fhirVersion'),
                        'server_software': metadata.get('software'),
                    }
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last = str(error)[:200]
        if time.time() - started >= wait:
            raise TimeoutError(f'OpenCR API did not become ready within {wait}s: {last}')
        sleep(2)


def _finish(report, out):
    failed = [check for check in report.get('checks', []) if check['result'] == 'fail']
    report['passed'] = bool(report.get('checks')) and not failed
    report['status'] = 'passed' if report['passed'] else 'completed-with-findings'
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    report['findings'] = [
        f"{c['id']}: expected {c['expected']!r}; observed {c['observed']!r}" for c in failed
    ]
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def execute(base_url=DEFAULT_BASE, cert=None, key=None, wait=120, out=None,
            hapi_url='http://127.0.0.1:8080/fhir', hapi_auth='hapi:hapi'):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    fixtures = {}
    for name, descriptor in protocol['fixtures'].items():
        path = ROOT / descriptor['path']
        fixture = json.loads(path.read_text())
        fixtures[name] = fixture

    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': {
            'name': 'OpenCR',
            'version': 'published image; source.bb06e1a9',
            'base_url': base_url.rstrip('/'),
            'image': protocol['source']['published_image'],
            'repository': protocol['source']['repository'],
            'repository_head': protocol['source']['repository_head'],
        },
        'deployment': protocol['deployment'],
        'history_source': {'hapi_url': hapi_url.rstrip('/'),
                           'note': 'FHIR Resource._history is read from the local HAPI admin API; the OpenCR /fhir gateway returns 404 for _history.'},
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'observations': {},
        'limitations': list(protocol['limits']),
    }

    for name, descriptor in protocol['fixtures'].items():
        _add_check(report, 'fixture_sha256_' + name,
                   _sha256(ROOT / descriptor['path']) == descriptor['sha256'],
                   descriptor['sha256'], _sha256(ROOT / descriptor['path']))
    if any(check['result'] == 'fail' for check in report['checks']):
        return _finish(report, out)

    if not cert or not key:
        raise SystemExit('--cert and --key are required: use the OpenCR repository test certificate')
    client = Client(base_url, cert, key)
    try:
        report['readiness'] = _wait_ready(client, wait,
                                             protocol['authentication']['username'],
                                             protocol['authentication']['password'])
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        _add_check(report, 'readiness', False, 'OpenCR API and initial data ready', str(error)[:300])
        return _finish(report, out)

    status, metadata = client.get('/fhir/metadata')
    _add_check(report, 'server_fhir_version',
               status == 200 and metadata.get('fhirVersion') == '4.0.1',
               '4.0.1', {'status': status, 'fhirVersion': metadata.get('fhirVersion')})
    _add_check(report, 'clean_start',
               report['readiness'].get('initial_patient_total') == 0
               and report['readiness'].get('admin_user_ready') is True,
               {'initial_patient_total': 0, 'admin_user_ready': True},
               {'initial_patient_total': report['readiness'].get('initial_patient_total'),
                'admin_user_ready': report['readiness'].get('admin_user_ready')})
    if status != 200 or metadata.get('fhirVersion') != '4.0.1' \
            or report['readiness'].get('initial_patient_total') != 0:
        return _finish(report, out)

    def submit(fixture_name):
        fixture = fixtures[fixture_name]
        status, headers, body = client.post('/fhir/Patient', fixture,
                                             'application/fhir+json')
        return status, headers, body

    # ---- Potential match: A and B agree on five fields but not the sixth field. ----
    status, headers, _ = submit('potential_a')
    a_id = fixtures['potential_a']['id']
    a_uid = _header(headers, 'LocationCRUID')
    _add_check(report, 'potential_a_created', status == 200 and bool(a_uid),
               '200 and LocationCRUID', {'status': status, 'cr_uid': a_uid})
    if status != 200 or not a_uid:
        return _finish(report, out)

    status, headers, _ = submit('potential_b')
    b_id = fixtures['potential_b']['id']
    b_uid = _header(headers, 'LocationCRUID')
    _add_check(report, 'potential_b_created', status == 200 and bool(b_uid),
               '200 and LocationCRUID', {'status': status, 'cr_uid': b_uid})
    if status != 200 or not b_uid:
        return _finish(report, out)

    a_status, a = _patient_state(client, a_id)
    b_status, b = _patient_state(client, b_id)
    report['observations']['after_potential_pair'] = {
        'a': a, 'b': b, 'a_cr_uid': a_uid, 'b_cr_uid': b_uid,
    }
    _add_check(report, 'potential_pair_distinct_golden_records',
               a_status == b_status == 200 and a['links'] != b['links']
               and len(a['links']) == len(b['links']) == 1,
               'two separate one-link references before adjudication',
               {'a_links': a['links'], 'b_links': b['links']})
    _add_check(report, 'potential_match_flagged', _has_tag(b, 'potentialMatches'),
               'potentialMatches tag on the submitted client', {'tags': b['tags']})

    status, potential = client.get('/match/potential-matches/' + b_id)
    rows = potential if isinstance(potential, list) else []
    report['observations']['potential_match_rows'] = rows
    score_a_from_b = next((x.get('scores', {}).get('OCC-REG-A') for x in rows
                           if x.get('id') == b_id), None)
    score_b_from_a = next((x.get('scores', {}).get('OCC-REG-B') for x in rows
                           if x.get('id') == a_id), None)
    _add_check(report, 'potential_pair_score_5',
               status == 200 and len(rows) == 2
               and score_a_from_b == 5 and score_b_from_a == 5,
               {'rows': 2, 'scores': [5, 5]},
               {'status': status, 'rows': len(rows),
                'score_a_from_b': score_a_from_b, 'score_b_from_a': score_b_from_a})
    status, issues = client.get('/match/get-match-issues?flagType=potentialMatches')
    issue_ids = [x.get('id') for x in issues] if isinstance(issues, list) else []
    _add_check(report, 'potential_match_listed', status == 200 and b_id in issue_ids,
               {'status': 200, 'contains': b_id},
               {'status': status, 'issue_ids': issue_ids})

    audits_before_merge = _all_audits(client)[1]
    report['observations']['audit_count_before_merge'] = len(audits_before_merge)
    b_submit_audit = _audit_by_submission(audits_before_merge, 'Patient/' + b_id)
    b_match = _match_detail(b_submit_audit) if b_submit_audit else None
    _add_check(report, 'unresolved_match_audited',
               b_submit_audit is not None and b_match is not None
               and a_id in b_match['potential_ids'],
               'submission AuditEvent with potential match detail for A',
               b_match)

    # ---- Manual merge of the unresolved potential pair. ----
    if not rows:
        return _finish(report, out)
    target_uid = next(x['uid'] for x in rows if x.get('id') == b_id)
    resolves = copy.deepcopy(rows)
    original = {x['id']: {'uid': x.get('uid'), 'ouid': x.get('ouid')} for x in resolves}
    for row in resolves:
        row['uid'] = target_uid
    merge_payload = {
        'resolvingFrom': b_id,
        'resolves': resolves,
        'removeFlag': False,
        'flagType': 'potentialMatches',
    }
    report['observations']['manual_merge'] = {
        'chosen_golden': target_uid, 'original_links': original,
    }
    status, _, _ = client.post('/match/resolve-match-issue', merge_payload)
    _add_check(report, 'manual_merge_response', 200 <= status < 300, '2xx', status)

    a_after_merge = _wait_state(client, a_id, lambda s: target_uid.removeprefix('Patient/') in
                               [r.removeprefix('Patient/') for r in s['links']])
    _, b_after_merge = _patient_state(client, b_id)
    report['observations']['after_manual_merge'] = {
        'a': a_after_merge, 'b': b_after_merge,
    }
    _add_check(report, 'manual_merge_seen_in_links',
               a_after_merge['links'] == ['Patient/' + target_uid]
               and b_after_merge['links'] == ['Patient/' + target_uid],
               'both patient records reference the chosen golden',
               {'a': a_after_merge['links'], 'b': b_after_merge['links']})
    _, target_golden = client.get('/fhir/Patient/' + target_uid)
    old_golden_id = a['links'][0].removeprefix('Patient/')
    _, old_golden = client.get('/fhir/Patient/' + old_golden_id)
    _add_check(report, 'manual_merge_seen_in_golden_records',
               ('Patient/' + a_id) in _links(target_golden)
               and ('Patient/' + b_id) in _links(target_golden)
               and 'replaced-by' in [x.get('type') for x in old_golden.get('link', [])],
               'chosen golden links both clients; old golden is replaced-by',
               {'chosen_links': _links(target_golden),
                'old_links': old_golden.get('link')})
    _add_check(report, 'manual_merge_tagged_human_adjudication',
               _has_tag(b_after_merge, 'humanAdjudication'),
               'humanAdjudication tag', {'tags': b_after_merge['tags']})
    status, after_issue_list = client.get('/match/get-match-issues?flagType=potentialMatches')
    after_issue_ids = [x.get('id') for x in after_issue_list] if isinstance(after_issue_list, list) else []
    _add_check(report, 'manual_merge_clears_potential_flag', status == 200 and b_id not in after_issue_ids,
               'the potential match issue is cleared', {'issue_ids': after_issue_ids})

    audit_after_merge = _all_audits(client)[1]
    report['observations']['audit_count_after_merge'] = len(audit_after_merge)
    new_after_merge = [x for x in audit_after_merge if x.get('id') not in
                       {a.get('id') for a in audits_before_merge}]
    report['observations']['new_audit_events_after_merge'] = [
        _audit_summary(x) for x in new_after_merge
    ]
    report['observations']['merge_audit_event_written'] = bool(new_after_merge)
    _add_check(report, 'merge_resolution_writes_audit_event', bool(new_after_merge),
               'a new AuditEvent reference to the merge',
               {'new_audit_events': len(new_after_merge)})
    if not new_after_merge:
        report['limitations'].append(
            'The manual merge changes Patient/golden resource history and adds a '
            'humanAdjudication tag, but produces no new AuditEvent. The merge is '
            'traceable from version history, not from a dedicated audit event.')

    # Resource history is the merge trace available in this version.
    hist_status_merge, history_merge = _history(hapi_url, hapi_auth, a_id)
    previous_link_seen = any('Patient/' + target_uid not in version['links']
                             and version['links'] for version in history_merge)
    _add_check(report, 'merge_change_traceable_in_patient_history',
               hist_status_merge == 200 and previous_link_seen
               and len(history_merge) >= 2,
               'patient history has at least an unchanged-submission state and the merged state',
               {'versions': len(history_merge),
                'version_links': [v['links'] for v in history_merge]})

    # ---- Break the manual merge. ----
    status, _, _ = client.post('/match/break-match', ['Patient/' + a_id])
    _add_check(report, 'break_after_merge_response', status == 200, '200', status)
    # wait until the link changes away from the merged golden
    try:
        a_after_break = _wait_state(client, a_id,
                                    lambda s: s['links'] != ['Patient/' + target_uid],
                                    timeout=30)
    except TimeoutError:
        a_after_break = _patient_state(client, a_id)[1]
    _, b_after_break = _patient_state(client, b_id)
    report['observations']['after_break'] = {'a': a_after_break, 'b': b_after_break}
    _add_check(report, 'break_separates_a_from_merged_golden',
               len(a_after_break['links']) == 1
               and a_after_break['links'] != ['Patient/' + target_uid]
               and b_after_break['links'] == ['Patient/' + target_uid],
               'A moves to a new golden record; B stays on the merged golden',
               {'a_links': a_after_break['links'], 'b_links': b_after_break['links']})
    _add_check(report, 'break_recorded_on_both_patients',
               _broken_links(a_after_break) == ['Patient/' + b_id]
               and _broken_links(b_after_break) == ['Patient/' + a_id],
               {'a_broken_match': 'Patient/' + b_id, 'b_broken_match': 'Patient/' + a_id},
               {'a': a_after_break['broken_match'], 'b': b_after_break['broken_match']})
    _, audits_after_break = _all_audits(client)
    report['observations']['break_audit_count'] = len(audits_after_break)
    _add_check(report, 'break_audit_event_present',
               _has_break_event(audits_after_break, 'Patient/' + a_id),
               'AuditEvent entity name break for A',
               [x.get('id') for x in audits_after_break if any(
                   e.get('name') == 'break' for e in x.get('entity', []))])
    _, history_break = _history(hapi_url, hapi_auth, a_id)
    _add_check(report, 'prior_link_retained_after_break',
               any('Patient/' + target_uid in v['links'] for v in history_break)
               and a_after_break['identifiers'] == _summary(fixtures['potential_a'])['identifiers'],
               'the former merged link remains in history and identifiers are intact',
               {'history_links': [v['links'] for v in history_break],
                'identifiers': a_after_break['identifiers']})

    # ---- Automatic duplicate match, then break/revert. ----
    status, headers, _ = submit('auto_a')
    c_id = fixtures['auto_a']['id']
    c_uid = _header(headers, 'LocationCRUID')
    _add_check(report, 'auto_a_created', status == 200 and bool(c_uid),
               '200 and LocationCRUID', {'status': status, 'cr_uid': c_uid})
    status, headers, _ = submit('auto_b')
    d_id = fixtures['auto_b']['id']
    d_uid = _header(headers, 'LocationCRUID')
    _add_check(report, 'auto_b_created', status == 200 and bool(d_uid),
               '200 and LocationCRUID', {'status': status, 'cr_uid': d_uid})
    if status != 200 or not c_uid or not d_uid:
        return _finish(report, out)
    _, c = _patient_state(client, c_id)
    _, d = _patient_state(client, d_id)
    report['observations']['after_auto_pair'] = {'c': c, 'd': d}
    _add_check(report, 'duplicate_auto_matched',
               c['links'] == d['links'] and len(c['links']) == 1
               and _has_tag(d, 'autoMatches'),
               'C and D share one golden record with an autoMatches tag',
               {'c_links': c['links'], 'd_links': d['links'], 'd_tags': d['tags']})
    _, audits_after_d = _all_audits(client)
    d_audit = _audit_by_submission(audits_after_d, 'Patient/' + d_id)
    d_match = _match_detail(d_audit) if d_audit else None
    _add_check(report, 'duplicate_auto_match_audited',
               d_match is not None and c_id in d_match['auto_ids'],
               'D submission AuditEvent lists C as an auto match',
               d_match)

    status, _, _ = client.post('/match/break-match', ['Patient/' + d_id])
    _add_check(report, 'break_auto_match_response', status == 200, '200', status)
    d_after_break = _wait_state(client, d_id,
                                lambda s: s['links'] != c['links'], timeout=30)
    _add_check(report, 'auto_break_creates_new_golden',
               d_after_break['links'] != c['links']
               and _broken_links(d_after_break) == ['Patient/' + c_id],
               'D moves to a new golden and records brokenMatch to C',
               d_after_break)

    status, _, _ = client.post('/match/unbreak-match',
                               [{'id1': 'Patient/' + d_id,
                                 'id2': 'Patient/' + c_id}])
    _add_check(report, 'unbreak_auto_match_response', status in (200, 201),
               '200 or 201', status)
    try:
        d_after_unbreak = _wait_state(client, d_id,
                                      lambda s: s['links'] == c['links']
                                      and not s['broken_match'], timeout=30)
        _, c_after_unbreak = _patient_state(client, c_id)
    except TimeoutError:
        d_after_unbreak = _patient_state(client, d_id)[1]
        _, c_after_unbreak = _patient_state(client, c_id)
    report['observations']['after_unbreak'] = {'c': c_after_unbreak, 'd': d_after_unbreak}
    _add_check(report, 'unbreak_restores_auto_merged_link',
               d_after_unbreak['links'] == c_after_unbreak['links']
               and not d_after_unbreak['broken_match'],
               'C and D again share the original golden and have no brokenMatch extension',
               {'c_links': c_after_unbreak['links'], 'd_links': d_after_unbreak['links'],
                'd_broken': d_after_unbreak['broken_match']})
    _, audits_after_unbreak = _all_audits(client)
    _add_check(report, 'unbreak_audit_event_present',
               _has_unbreak_event(audits_after_unbreak, 'Patient/' + d_id),
               'AuditEvent entity name unBreak for D', True)

    # ---- Create two high-similarity golden groups, then a conflict. ----
    status, _, _ = client.post('/match/break-match', ['Patient/' + d_id])
    _add_check(report, 'second_break_for_conflict_response', status == 200, '200', status)
    d_split = _wait_state(client, d_id, lambda s: s['links'] != c['links'], timeout=30)
    _add_check(report, 'two_similar_golden_groups_ready',
               d_split['links'] != c['links'],
               'C and D are on different golden records', {'d_links': d_split['links']})

    status, headers, _ = submit('conflict')
    e_id = fixtures['conflict']['id']
    e_uid = _header(headers, 'LocationCRUID')
    _add_check(report, 'conflict_submit_response', status == 200 and bool(e_uid),
               '200 and LocationCRUID', {'status': status, 'cr_uid': e_uid})
    _, e = _patient_state(client, e_id)
    report['observations']['after_conflict'] = {'e': e, 'c_before': c,
                                              'd_before': d_split}
    _add_check(report, 'conflict_flagged',
               _has_tag(e, 'conflictMatches') and _has_tag(e, 'autoMatches'),
               'conflictMatches and autoMatches tags on E', {'tags': e['tags']})
    _, audits_after_e = _all_audits(client)
    e_audit = _audit_by_submission(audits_after_e, 'Patient/' + e_id)
    e_match = _match_detail(e_audit) if e_audit else None
    _add_check(report, 'conflict_has_distinct_audited_candidates',
               e_match is not None and len(e_match['auto_ids']) == 1
               and len(e_match['conflict_ids']) == 1
               and set(e_match['auto_ids']).isdisjoint(e_match['conflict_ids']),
               'one auto candidate and one distinct conflict candidate',
               e_match)
    status, conflict_issues = client.get('/match/get-match-issues?flagType=conflictMatches')
    conflict_ids = [x.get('id') for x in conflict_issues] if isinstance(conflict_issues, list) else []
    _add_check(report, 'conflict_listed_as_match_issue',
               status == 200 and e_id in conflict_ids,
               {'status': 200, 'contains': e_id},
               {'status': status, 'issue_ids': conflict_ids})

    _, audits_final = _all_audits(client)
    report['observations']['audit_events'] = [_audit_summary(x) for x in audits_final]
    report['observations']['audit_count'] = len(audits_final)
    report['observations']['history_after_manual_break'] = history_break
    identifiers_preserved = True
    identifier_details = {}
    for key in ('potential_a', 'potential_b', 'auto_a', 'auto_b', 'conflict'):
        expected = [{'system': x.get('system'), 'value': x.get('value')}
                    for x in fixtures[key].get('identifier', [])]
        observed = _patient_state(client, fixtures[key]['id'])[1]['identifiers']
        identifier_details[key] = {'expected': expected, 'observed': observed,
                                   'unchanged': expected == observed}
        identifiers_preserved = identifiers_preserved and expected == observed
    report['observations']['all_identifiers_unchanged'] = identifiers_preserved
    report['observations']['identifier_details'] = identifier_details
    _add_check(report, 'prior_identifiers_preserved', identifiers_preserved,
               'each fixture identifier is still present and unchanged',
               {'all_unchanged': identifiers_preserved})

    return _finish(report, out)


def dry_run(out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    checks = {name: _sha256(ROOT / item['path']) == item['sha256']
              for name, item in protocol['fixtures'].items()}
    report = {
        'schema_version': '1.0', 'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan', 'status': 'dry-run', 'executed': False,
        'fixture_checks': checks,
        'planned_checks': [
            'potential_match_score_5', 'manual_merge', 'manual_merge_history',
            'break_after_merge_and_audit', 'duplicate_auto_match', 'auto_break_and_unbreak',
            'conflict_on_match', 'conflict_audit', 'prior_identifier_history',
        ],
    }
    if out:
        Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('OCC_OPENCR_BASE', DEFAULT_BASE))
    parser.add_argument('--cert', required=False)
    parser.add_argument('--key', required=False)
    parser.add_argument('--wait', type=int, default=120)
    parser.add_argument('--out', default=None)
    parser.add_argument('--hapi-url', default='http://127.0.0.1:8080/fhir')
    parser.add_argument('--hapi-auth', default='hapi:hapi')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    report = dry_run(args.out) if args.dry_run else execute(
        args.base_url, args.cert, args.key, args.wait, args.out,
        args.hapi_url, args.hapi_auth)
    print(json.dumps({
        'kit_id': report['kit_id'], 'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'findings': report.get('findings', []), 'out': args.out,
    }, indent=2))
    return 0 if report['status'] in ('passed', 'dry-run', 'completed-with-findings') else 1


if __name__ == '__main__':
    sys.exit(main())
