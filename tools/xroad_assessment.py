#!/usr/bin/env python3
"""OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 test kit for the X-Road dev stack.

Runs against the official X-Road 7.8.x two-security-server development stack:
an authorized synthetic clinical exchange through SS1, an ungranted endpoint
request, a profile-invalid clinical payload, and read-only checks of the SS1
message-log and operational-monitor databases.

    python3 tools/xroad_assessment.py --wait 120 \\
      --out demo/xroad-assessment/evidence/xroad-run.json

The runner uses the local Docker CLI to read two local audit databases. It
does not claim production, security or independent verification.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / 'demo/xroad-assessment/protocol.json'
DEFAULT_PROXY = 'http://localhost:4310'
DEFAULT_SS = 'ss1'
PATH_CLINICAL = '/r1/DEV/COM/1234/TestService/mock1'
PATH_RESTRICTED = '/r1/DEV/COM/1234/TestService/restapi/api/members'


def _json(body):
    if not body:
        return {}
    try:
        return json.loads(body)
    except (TypeError, ValueError):
        return {}


def _request(method, url, payload=None, headers=None, timeout=120):
    body = payload if isinstance(payload, (bytes, type(None))) else json.dumps(payload).encode()
    request = urllib.request.Request(url, data=body, method=method)
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, {k.lower(): v for k, v in response.headers.items()}, response.read()
    except urllib.error.HTTPError as error:
        return error.code, {k.lower(): v for k, v in error.headers.items()}, error.read()


def _check(report, check_id, ok, expected, observed):
    report['checks'].append({
        'id': check_id, 'result': 'pass' if ok else 'fail',
        'expected': expected, 'observed': observed,
    })


def _db_password(container, password_key):
    output = subprocess.check_output(
        ['docker', 'exec', container, 'cat', '/etc/xroad/db.properties'], text=True)
    for line in output.splitlines():
        if line.strip().startswith(password_key):
            return line.split('=', 1)[1].strip()
    raise RuntimeError('missing DB password key ' + password_key)


def _sql_json(container, user, db, password_key, sql):
    password = _db_password(container, password_key)
    result = subprocess.run(
        ['docker', 'exec', '-i', '-e', 'PGPASSWORD=' + password, container,
         'psql', '-h', '127.0.0.1', '-U', user, '-d', db, '-At'],
        input=sql, text=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError('psql failed: ' + result.stderr.strip()[:300])
    text = result.stdout.strip()
    return json.loads(text) if text else []


def _max_op_id(container):
    rows = _sql_json(container, 'opmonitor', 'op-monitor',
                     'op-monitor.hibernate.connection.password',
                     "SELECT coalesce(json_agg(id),'[]'::json)::text FROM opmonitor.operational_data;")
    return max(rows) if rows else 0


def _message_rows(container, request_ids):
    ids = [x for x in request_ids if re.fullmatch('[0-9a-f-]+', x)]
    if not ids:
        return []
    quoted = ','.join("'" + x + "'" for x in ids)
    sql = (
        "SELECT coalesce(json_agg(row_to_json(t)),'[]'::json)::text FROM ("
        "SELECT id, discriminator, response, xrequestid, "
        "length(signature)>0 AS signed, length(signature) AS signature_len, "
        "length(hashchain) AS hashchain_len, length(message) AS message_len, "
        "position('occ-xroad-' in lower(message))>0 AS has_payload_marker, "
        "position('Authorization' in message)>0 AS has_authorization, "
        "position('Cookie' in message)>0 AS has_cookie, "
        "position('password' in lower(message))>0 AS has_password_word, "
        "position('x-road-client:dev/com/4321/testclient' in lower(message))>0 AS has_client, "
        "position(xrequestid in message)>0 AS has_request_id, "
        "split_part(regexp_replace(message, E'[\\r\\n]+', ' ', 'g'), ' ', 1) AS first_token "
        "FROM messagelog.logrecord WHERE xrequestid IN (" + quoted + ") ORDER BY id"
        ") t;"
    )
    return _sql_json(container, 'messagelog', 'messagelog',
                     'messagelog.hibernate.connection.password', sql)


def _operational_row(container, x_request_id):
    sql = (
        "SELECT coalesce(json_agg(row_to_json(t2)),'[]'::json)::text FROM ("
        "SELECT x_request_id, succeeded, status_code, fault_code, fault_string, "
        "service_code, rest_method, rest_path, request_size, response_size, "
        "message_id, client_subsystem_code, service_subsystem_code, "
        "position('occ-xroad-' in lower(row_to_json(t)::text))>0 AS has_payload_marker "
        "FROM (SELECT * FROM opmonitor.operational_data WHERE x_request_id='" + x_request_id + "') t"
        ") t2;"
    )
    rows = _sql_json(container, 'opmonitor', 'op-monitor',
                     'op-monitor.hibernate.connection.password', sql)
    return rows[0] if rows else None

def _operational_rows_after(container, max_id):
    sql = (
        f"SELECT coalesce(json_agg(row_to_json(t2)),'[]'::json)::text FROM ("
        f"SELECT id, x_request_id, succeeded, status_code, fault_code, fault_string, "
        f"service_code, rest_method, rest_path, request_size, response_size, "
        f"message_id, client_subsystem_code, service_subsystem_code, "
        f"position('occ-xroad-' in lower(row_to_json(t)::text))>0 AS has_payload_marker "
        f"FROM (SELECT * FROM opmonitor.operational_data WHERE id > {int(max_id)}) t"
        f") t2;"
    )
    return _sql_json(container, 'opmonitor', 'op-monitor',
                     'op-monitor.hibernate.connection.password', sql)

def _wait_for(fn, timeout=30, sleep=time.sleep):
    started = time.time()
    last = None
    while True:
        last = fn()
        if last:
            return last
        if time.time() - started >= timeout:
            raise TimeoutError(f'audit data did not appear within {timeout}s')
        sleep(0.5)


def _version(container):
    try:
        return subprocess.check_output(
            ['docker', 'exec', container, 'cat', '/etc/xroad/VERSION'],
            text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _finish(report, out):
    failed = [c for c in report.get('checks', []) if c['result'] == 'fail']
    report['passed'] = bool(report.get('checks')) and not failed
    report['status'] = 'passed' if report['passed'] else 'completed-with-findings'
    report['outcome'] = 'pass' if report['passed'] else 'partial'
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    report['findings'] = [
        f"{c['id']}: expected {c['expected']!r}; observed {c['observed']!r}" for c in failed
    ]
    # Map checks to the three stated acceptance criteria and the explicit statement gap.
    by_id = {c['id']: c for c in report.get('checks', [])}
    report['acceptance'] = [
        {
            'criterion': 'An authorised synthetic exchange succeeds and preserves provenance.',
            'result': 'pass' if all(by_id.get(x, {}).get('result') == 'pass' for x in (
                'authorized_exchange_200', 'authorized_echo_matches_fixture',
                'authorized_provenance_headers', 'authorized_message_log_signed')) else 'fail',
        },
        {
            'criterion': 'An out-of-purpose request is rejected with an auditable reason.',
            'result': 'partial',
            'basis': 'The ungranted endpoint was denied and the reason is logged, but X-Road '
                     'authorises client/service/endpoint access rights; no purpose claim is present.',
        },
        {
            'criterion': 'No clinical payload or credential is exposed in the audit record.',
            'result': 'pass' if all(by_id.get(x, {}).get('result') == 'pass' for x in (
                'authorized_audit_no_payload', 'authorized_audit_no_credential',
                'denied_audit_no_payload', 'operational_audit_no_payload',
                'all_inspected_audits_have_no_credential')) else 'fail',
        },
    ]
    report['requirement_scope_gap'] = {
        'statement': 'validate purpose, clinical profile and provenance, not transport alone',
        'purpose_validation': 'not present in tested X-Road configuration; client/service/endpoint access only',
        'clinical_profile_validation': 'not enforced by X-Road; a profile-invalid Observation was delivered with 200',
        'provenance': 'preserved and signed message-log records present',
    }
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def execute(proxy_url=DEFAULT_PROXY, ss_container=DEFAULT_SS, wait=0, out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    valid_path = ROOT / protocol['fixtures']['synthetic_observation']['path']
    invalid_path = ROOT / protocol['fixtures']['clinically_invalid_observation']['path']
    valid = json.loads(valid_path.read_text())
    invalid = json.loads(invalid_path.read_text())

    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': protocol['source'],
        'dev_stack': protocol['dev_stack'],
        'routes': protocol['routes'],
        'fixtures': protocol['fixtures'],
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'observations': {},
        'limitations': list(protocol['limits']),
    }
    # The local stack is initialized by its official scenario. This runner
    # intentionally does not change service access rights.
    observed_version = _version(ss_container)
    report['observed_xroad_version'] = observed_version
    _check(report, 'xroad_version_7_8_1',
           observed_version == protocol['source']['installed_version'],
           protocol['source']['installed_version'], observed_version)
    try:
        before_denied = _max_op_id(ss_container)
    except Exception as error:  # docker/psql may not be available or not initialized
        _check(report, 'audit_database_readable', False, 'SS1 operational-monitor DB readable',
               str(error)[:300])
        return _finish(report, out)

    headers = {
        'Content-Type': 'application/fhir+json',
        'Accept': 'application/fhir+json',
        'X-Road-Client': protocol['dev_stack']['client'],
    }
    status, response_headers, body = _request(
        'POST', proxy_url.rstrip('/') + PATH_CLINICAL, valid_path.read_bytes(), headers)
    response = _json(body)
    report['observations']['authorized'] = {
        'http_status': status, 'headers': response_headers,
        'response_body': response,
    }
    _check(report, 'authorized_exchange_200', status == 200, 200, status)
    _check(report, 'authorized_echo_matches_fixture',
           response.get('requestBody') == valid, 'requestBody equals synthetic Observation',
           {'resourceType': (response.get('requestBody') or {}).get('resourceType')})
    request_id = response_headers.get('x-road-request-id')
    provenance_ok = bool(request_id
                         and response_headers.get('x-road-client') == protocol['dev_stack']['client']
                         and response_headers.get('x-road-service') == 'DEV/COM/1234/TestService/mock1'
                         and (response_headers.get('x-road-id') or '').startswith('DEV-')
                         and bool(response_headers.get('x-road-request-hash')))
    _check(report, 'authorized_provenance_headers', provenance_ok,
           {'client': protocol['dev_stack']['client'], 'service': 'DEV/COM/1234/TestService/mock1',
            'id': 'DEV-…', 'request_hash': 'present'},
           {k: response_headers.get(k) for k in
            ('x-road-client', 'x-road-service', 'x-road-id', 'x-road-request-id', 'x-road-request-hash')})

    if request_id:
        rows = _wait_for(lambda: _message_rows(ss_container, [request_id]))
        report['observations']['authorized_message_log'] = rows
        _check(report, 'authorized_message_log_present',
               any(x['response'] is False for x in rows) and any(x['response'] is True for x in rows),
               'request and response log records', [{'id': x['id'], 'response': x['response']} for x in rows])
        _check(report, 'authorized_message_log_signed',
               all(x['signed'] for x in rows), 'a signature on each message-log record',
               [x['signature_len'] for x in rows])
        _check(report, 'authorized_audit_no_payload',
               not any(x['has_payload_marker'] for x in rows),
               'no synthetic payload marker in message-log text', 
               [x['has_payload_marker'] for x in rows])
        _check(report, 'authorized_audit_no_credential',
               not any(x['has_authorization'] or x['has_cookie'] or x['has_password_word'] for x in rows),
               'no Authorization/Cookie/password text in message log',
               [{'auth': x['has_authorization'], 'cookie': x['has_cookie'],
                 'password': x['has_password_word']} for x in rows])
        _check(report, 'authorized_message_log_has_client',
               all(x['has_client'] for x in rows), 'client identifier in message-log rows',
               [x['has_client'] for x in rows])
        _check(report, 'authorized_message_log_has_request_id',
               all(x['has_request_id'] for x in rows), 'request id in each message-log row',
               [x['has_request_id'] for x in rows])
        report['operational_success'] = _wait_for(lambda: _operational_row(ss_container, request_id))
        op = report['operational_success']
        _check(report, 'authorized_operational_monitor_success',
               op is not None and op.get('succeeded') is True and op.get('status_code') == 200
               and op.get('service_code') == 'mock1'
               and op.get('client_subsystem_code') == 'TestClient',
               {'succeeded': True, 'status_code': 200, 'service_code': 'mock1'},
               {k: op.get(k) for k in ('succeeded', 'status_code', 'service_code',
                                        'client_subsystem_code')} if op else None)
        _check(report, 'operational_audit_no_payload',
               op is not None and not op.get('has_payload_marker'),
               'no payload marker in operational-monitor row', op.get('has_payload_marker') if op else None)
    else:
        _check(report, 'authorized_request_id_present', False, 'x-road-request-id', request_id)
        return _finish(report, out)

    # A profile-invalid observation. It is the earlier OCC-EXCHANGE-R001
    # missing-effectiveDateTime fixture; HAPI rejected this shape.
    status, invalid_headers, body = _request(
        'POST', proxy_url.rstrip('/') + PATH_CLINICAL, invalid_path.read_bytes(), headers)
    invalid_response = _json(body)
    invalid_request_id = invalid_headers.get('x-road-request-id')
    report['observations']['invalid_clinical_payload'] = {
        'http_status': status, 'headers': invalid_headers, 'response_body': invalid_response,
        'basis': 'Same missing-effectiveDateTime Observation shape rejected by HAPI in OCC-EXCHANGE-R001.',
    }
    invalid_routed_ok = (status == 200 and invalid_response.get('requestBody') == invalid)
    _add_note = report['observations']
    _add_note['invalid_payload_was_echoed'] = invalid_routed_ok
    _check(report, 'clinical_profile_validation_rejects_invalid',
           status != 200 and not invalid_routed_ok,
           'profile-invalid Observation rejected before delivery',
           {'status': status, 'echoed': invalid_routed_ok})
    if invalid_request_id:
        invalid_rows = _wait_for(lambda: _message_rows(ss_container, [invalid_request_id]))
        report['observations']['invalid_message_log'] = invalid_rows
        _check(report, 'invalid_payload_audit_no_payload',
               not any(x['has_payload_marker'] for x in invalid_rows),
               'no invalid payload marker in message-log text',
               [x['has_payload_marker'] for x in invalid_rows])
        _check(report, 'invalid_payload_audit_signed',
               all(x['signed'] for x in invalid_rows), 'signed message-log records',
               [x['signature_len'] for x in invalid_rows])

    # A request to an endpoint to which TestClient has no access right.
    status, denied_headers, denied_body = _request(
        'POST', proxy_url.rstrip('/') + PATH_RESTRICTED, valid_path.read_bytes(), headers)
    denied = _json(denied_body)
    report['observations']['denied_endpoint'] = {
        'http_status': status, 'headers': denied_headers, 'response_body': denied,
    }
    error_code = denied_headers.get('x-road-error')
    _check(report, 'unauthorized_endpoint_denied',
           status == 500 and error_code == 'server.serverproxy.access_denied'
           and denied.get('type') == 'server.serverproxy.access_denied',
           {'status': 500, 'X-Road-Error': 'server.serverproxy.access_denied'},
           {'status': status, 'error': error_code, 'type': denied.get('type')})
    try:
        new_rows = _wait_for(lambda: [x for x in _operational_rows_after(ss_container, before_denied)
                                     if x.get('service_code') == 'restapi'
                                     and x.get('succeeded') is False])
    except TimeoutError:
        new_rows = []
    report['observations']['denied_operational_rows'] = new_rows
    denied_row = new_rows[-1] if new_rows else None
    report['operational_denied'] = denied_row
    _check(report, 'denied_request_has_auditable_reason',
           denied_row is not None
           and denied_row.get('fault_code') == 'server.serverproxy.access_denied'
           and 'SERVICE:DEV/COM/1234/TestService/restapi' in (denied_row.get('fault_string') or ''),
           'operational-monitor fault_code and fault_string record access denial',
           denied_row)
    _check(report, 'denied_audit_no_payload',
           denied_row is not None and not denied_row.get('has_payload_marker'),
           'no payload marker in denied operational row',
           denied_row.get('has_payload_marker') if denied_row else None)
    if denied_row:
        denied_message = _wait_for(lambda: _message_rows(ss_container, [denied_row['x_request_id']]))
        report['observations']['denied_message_log'] = denied_message
        _check(report, 'denied_message_log_signed',
               bool(denied_message) and all(x['signed'] for x in denied_message),
               'signed log record for denied request',
               [x['signature_len'] for x in denied_message])
        _check(report, 'denied_message_log_no_payload',
               not any(x['has_payload_marker'] for x in denied_message),
               'no payload marker in denied message-log row',
               [x['has_payload_marker'] for x in denied_message])

    all_rows = _message_rows(ss_container, [request_id, invalid_request_id or '',
                                            denied_row['x_request_id'] if denied_row else ''])
    report['observations']['all_inspected_message_log'] = all_rows
    _check(report, 'all_inspected_audits_have_no_payload',
           bool(all_rows) and not any(x['has_payload_marker'] for x in all_rows),
           'no synthetic payload marker in all inspected message-log rows',
           {'rows': len(all_rows), 'any_payload': any(x['has_payload_marker'] for x in all_rows)})
    _check(report, 'all_inspected_audits_have_no_credential',
           bool(all_rows) and not any(x['has_authorization'] or x['has_cookie'] or x['has_password_word']
                                      for x in all_rows),
           'no Authorization/Cookie/password text in all inspected message-log rows',
           {'rows': len(all_rows),
            'any_credential_text': any(x['has_authorization'] or x['has_cookie'] or x['has_password_word']
                                       for x in all_rows)})

    # X-Road validates access rights but has no purpose claim in its message protocol.
    _check(report, 'purpose_claim_validation',
           False,
           'a purpose claim is validated and an out-of-purpose request rejected for that reason',
           'No purpose claim field is documented for X-Road REST messages. The rejection above '
           'is endpoint access control, not purpose validation.')

    return _finish(report, out)


def dry_run(out=None):
    protocol = json.loads(PROTOCOL_PATH.read_text())
    report = {
        'schema_version': '1.0', 'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan', 'status': 'dry-run', 'executed': False,
        'fixtures': protocol['fixtures'],
        'planned_checks': [
            'xroad_version_7_8_1', 'authorized_exchange_200',
            'authorized_echo_matches_fixture', 'authorized_provenance_headers',
            'authorized_message_log_signed', 'authorized_audit_no_payload',
            'authorized_audit_no_credential', 'authorized_operational_monitor_success',
            'operational_audit_no_payload', 'clinical_profile_validation_rejects_invalid',
            'unauthorized_endpoint_denied', 'denied_request_has_auditable_reason',
            'denied_audit_no_payload', 'denied_message_log_signed',
            'denied_message_log_no_payload', 'all_inspected_audits_have_no_payload',
            'purpose_claim_validation',
        ],
    }
    if out:
        Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proxy-url', default=os.environ.get('OCC_XROAD_PROXY', DEFAULT_PROXY))
    parser.add_argument('--ss-container', default=DEFAULT_SS)
    parser.add_argument('--wait', type=int, default=0)
    parser.add_argument('--out', default=None)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    report = dry_run(args.out) if args.dry_run else execute(
        args.proxy_url, args.ss_container, args.wait, args.out)
    print(json.dumps({
        'kit_id': report['kit_id'], 'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'findings': report.get('findings', []), 'out': args.out,
    }, indent=2))
    return 0 if report['status'] in ('passed', 'dry-run', 'completed-with-findings') else 1


if __name__ == '__main__':
    sys.exit(main())
