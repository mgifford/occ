#!/usr/bin/env python3
"""OCC-LHR-R001 adapter for CaboLabs EHRServer's v1 REST API.

This sends the same synthetic composition through CaboLabs's XML commit
format: create an EHR, commit version 1, read it back, commit a correction,
then compare what the documented REST endpoints return. It emits a scoped
assessment-kit-run report and does not change data/assessments.json.

The CaboLabs server uses a version of the openEHR XML format validated by its
Version.xsd. The shared ancillary namespace is declared in the derived OPT.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import lhr_assessment as base

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE = 'http://127.0.0.1:8888'
DEFAULT_EMAIL = 'admin@cabolabs.com'
DEFAULT_PASSWORD = 'admin'
DEFAULT_ORGANIZATION = '123456'
NS = 'http://schemas.openehr.org/v1'
XSI = 'http://www.w3.org/2001/XMLSchema-instance'
ET.register_namespace('', NS)
ET.register_namespace('xsi', XSI)


def _q(name):
    return '{%s}%s' % (NS, name)


def http(method, url, data=None, ctype=None, token=None, accept='application/json', timeout=120):
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=data, method=method)
    if ctype:
        req.add_header('Content-Type', ctype)
    req.add_header('Accept', accept)
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status, response.read(), dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)


def _json(body):
    try:
        return json.loads(body) if body else {}
    except (TypeError, ValueError):
        return {}


def _version(body):
    value = _json(body)
    return value.get('version', value) if isinstance(value, dict) else {}


def _audit(version):
    audit = version.get('commit_audit') or version.get('commitAudit') or {}
    contribution = version.get('contribution') or {}
    return {
        'uid': version.get('uid', {}).get('value') if isinstance(version.get('uid'), dict) else version.get('uid'),
        'system_id': audit.get('system_id') or audit.get('systemId'),
        'time_committed': ((audit.get('time_committed') or {}).get('value')
                           if isinstance(audit.get('time_committed'), dict) else audit.get('timeCommitted')),
        'change_type': ((audit.get('change_type') or {}).get('value')
                        if isinstance(audit.get('change_type'), dict) else audit.get('changeType')),
        'committer_name': ((audit.get('committer') or {}).get('name')
                           if isinstance(audit.get('committer'), dict) else None),
        'contribution_id': ((contribution.get('id') or {}).get('value')
                            if isinstance(contribution.get('id'), dict) else None),
    }


def _add(report, check_id, ok, expected, observed, detail=''):
    report['checks'].append({
        'id': check_id,
        'result': 'pass' if ok else 'fail',
        'expected': expected,
        'observed': observed,
        'detail': detail,
    })


_DV_QUANTITY_ORDER = {'magnitude': 0, 'units': 1, 'precision': 2}


def _fill(element, value):
    if '_type' in value:
        element.set('{%s}type' % XSI, value['_type'])
    items = list(value.items())
    if value.get('_type') == 'DV_QUANTITY':
        items.sort(key=lambda item: (_DV_QUANTITY_ORDER.get(item[0], 99), item[0]))
    for key, child in items:
        if key == '_type':
            continue
        if key == 'archetype_node_id':
            element.set('archetype_node_id', str(child))
            continue
        _add_child(element, key, child)


def _add_child(parent, name, value):
    if isinstance(value, list):
        for item in value:
            child = ET.SubElement(parent, _q(name))
            if isinstance(item, dict):
                _fill(child, item)
            else:
                child.text = str(item)
    else:
        child = ET.SubElement(parent, _q(name))
        if isinstance(value, dict):
            _fill(child, value)
        else:
            child.text = str(value)


def _sub(parent, name, text=None, attributes=None):
    element = ET.SubElement(parent, _q(name))
    for key, value in (attributes or {}).items():
        element.set(key, value)
    if text is not None:
        element.text = str(text)
    return element


def _composition_with_uid(content, object_uid):
    result = {}
    for key, value in content.items():
        if key == 'uid':
            continue
        result[key] = value
        if key == 'name' and object_uid:
            result['uid'] = {'_type': 'HIER_OBJECT_ID', 'value': object_uid}
    return result


def build_versions_xml(content, change_type, preceding_uid=None, object_uid=None,
                       system_id='OCC_ASSESSMENT', contribution_uid=None, when=None):
    """Build the openEHR XML commit accepted by CaboLabs's RestController."""
    when = when or datetime.now(timezone.utc)
    data_content = _composition_with_uid(content, object_uid)
    versions = ET.Element(_q('versions'))
    version = ET.SubElement(versions, _q('version'), {'{%s}type' % XSI: 'ORIGINAL_VERSION'})
    contribution = {
        'id': {'_type': 'HIER_OBJECT_ID', 'value': contribution_uid or str(uuid.uuid4())},
        'namespace': 'EHR::COMMON',
        'type': 'CONTRIBUTION',
    }
    _fill(_sub(version, 'contribution'), contribution)
    audit = _sub(version, 'commit_audit')
    _sub(audit, 'system_id', system_id)
    committer = _sub(audit, 'committer', attributes={'{%s}type' % XSI: 'PARTY_IDENTIFIED'})
    _sub(committer, 'name', 'OCC synthetic assessment')
    _sub(_sub(audit, 'time_committed'), 'value',
         when.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z')
    change = _sub(audit, 'change_type')
    _sub(change, 'value', change_type)
    code = _sub(change, 'defining_code')
    _sub(_sub(code, 'terminology_id'), 'value', 'openehr')
    _sub(code, 'code_string', '249' if change_type == 'creation' else '251')
    _fill(_sub(version, 'data'), data_content)
    if preceding_uid:
        _sub(_sub(version, 'preceding_version_uid'), 'value', preceding_uid)
    lifecycle = _sub(version, 'lifecycle_state')
    _sub(lifecycle, 'value', 'complete')
    code = _sub(lifecycle, 'defining_code')
    _sub(_sub(code, 'terminology_id'), 'value', 'openehr')
    _sub(code, 'code_string', '532')
    return ET.tostring(versions, encoding='utf-8', xml_declaration=True)


def wait_ready(url, wait=120, sleep=time.sleep):
    started = time.time()
    attempts = 0
    last = None
    while True:
        attempts += 1
        try:
            last, _, _ = http('GET', url.rstrip('/') + '/', timeout=5)
        except (urllib.error.URLError, OSError, TimeoutError):
            last = None
        if last is not None and last < 500:
            return {'status': last, 'attempts': attempts,
                    'waited_seconds': round(time.time() - started, 1)}
        if time.time() - started >= max(0, wait):
            raise TimeoutError(f'CaboLabs did not become ready within {wait}s (last status {last})')
        sleep(1)


def _find_text(body, key):
    value = _json(body)
    return value.get(key)


def execute(base_url=DEFAULT_BASE, email=DEFAULT_EMAIL, password=DEFAULT_PASSWORD,
            organization=DEFAULT_ORGANIZATION, software_version='2.3+source.ca4088c6',
            out=None, wait=0):
    """Run the bounded OCC-LHR-R001 CaboLabs adapter and return its report."""
    protocol = base.load_kit()
    canonical_path = ROOT / protocol['canonical_content']['path']
    cabolabs_path = ROOT / protocol['cabolabs']['template']['path']
    content = json.loads(canonical_path.read_text(encoding='utf-8'))
    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-run',
        'status': 'running',
        'requirement_ids': protocol['requirement_ids'],
        'software': {'name': 'CaboLabs EHRServer', 'version': software_version,
                     'base_url': base_url.rstrip('/')},
        'fixture': {
            'protocol': 'demo/lhr-assessment/protocol.json',
            'canonical_content': protocol['canonical_content']['path'],
            'canonical_content_sha256': base._sha256(canonical_path),
            'template': protocol['cabolabs']['template']['path'],
            'template_sha256': base._sha256(cabolabs_path),
            'template_original_sha256': protocol['template']['sha256'],
        },
        'started_at': datetime.now(timezone.utc).isoformat(),
        'checks': [],
        'limitations': [
            'A bounded local automated API test. It does not establish clinical safety, full OCC conformance, security, accessibility or production readiness.',
            'The run is not independent verification unless a person or party independent of the software supplier reproduces it.',
            'Only OCC-LHR-R001 is scoped here; the report does not assert every LHR requirement.',
            'The CaboLabs adapter uses the same synthetic content and OPT with an added xmlns:xs declaration required by its XSD validator.',
            'The fixture is synthetic and not patient data.',
        ],
    }
    _add(report, 'canonical_content_sha256',
         report['fixture']['canonical_content_sha256'] == protocol['canonical_content']['sha256'],
         protocol['canonical_content']['sha256'], report['fixture']['canonical_content_sha256'])
    _add(report, 'cabolabs_template_sha256',
         report['fixture']['template_sha256'] == protocol['cabolabs']['template']['sha256'],
         protocol['cabolabs']['template']['sha256'], report['fixture']['template_sha256'])
    _add(report, 'template_original_sha256', report['fixture']['template_original_sha256']
         == protocol['template']['sha256'], protocol['template']['sha256'],
         report['fixture']['template_original_sha256'])
    if any(c['result'] == 'fail' for c in report['checks']):
        return _finish(report, out)

    if wait:
        try:
            report['readiness'] = wait_ready(base_url, wait)
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            _add(report, 'readiness', False, 'CaboLabs reachable', str(error)[:300])
            return _finish(report, out)

    status, body, _ = http(
        'POST', base_url.rstrip('/') + '/rest/v1/auth',
        {'email': email, 'password': password, 'organization': organization},
        'application/x-www-form-urlencoded')
    token = _json(body).get('token') if isinstance(_json(body), dict) else None
    _add(report, 'authentication', status == 200 and bool(token), '200 with token',
         {'status': status, 'token_present': bool(token)})
    if not token:
        return _finish(report, out)

    status, body, _ = http('GET', base_url.rstrip('/') + '/rest/v1/templates?format=json',
                           token=token)
    template_ids = [t.get('templateId') for t in _json(body).get('templates', [])]
    _add(report, 'template_available', status == 200
         and protocol['template']['id'] in template_ids,
         protocol['template']['id'], {'status': status, 'template_ids': template_ids})
    if protocol['template']['id'] not in template_ids:
        return _finish(report, out)

    status, body, _ = http(
        'POST', base_url.rstrip('/') + '/rest/v1/ehrs',
        {'format': 'json', 'subjectUid': str(uuid.uuid4())},
        'application/x-www-form-urlencoded', token)
    created = _json(body)
    ehr_uid = created.get('uid') if isinstance(created, dict) else None
    report['ehr_id'] = ehr_uid
    _add(report, 'ehr_create', status == 201 and bool(ehr_uid), '201 with uid',
         {'status': status, 'uid': ehr_uid}, body.decode(errors='replace')[:300])
    if not ehr_uid:
        return _finish(report, out)

    commit_url = (base_url.rstrip('/') + f'/rest/v1/ehrs/{ehr_uid}/compositions?'
                  + urllib.parse.urlencode({'auditCommitter': 'OCC synthetic assessment'}))
    status, body, _ = http('POST', commit_url, build_versions_xml(content, 'creation'),
                           'application/xml', token)
    result = _json(body)
    versions = result.get('versions', []) if isinstance(result, dict) else []
    v1 = versions[0] if versions else {}
    v1_uid = v1.get('uid')
    v1_data = v1.get('data') or {}
    composition_uid = v1_data.get('uid')
    report['version_1_uid'] = v1_uid
    report['composition_uid'] = composition_uid
    _add(report, 'composition_create', status == 201 and bool(v1_uid) and bool(composition_uid),
         '201 with version 1 and composition uid',
         {'status': status, 'version_uid': v1_uid, 'composition_uid': composition_uid},
         body.decode(errors='replace')[:300])
    if not (v1_uid and composition_uid):
        return _finish(report, out)

    status, body, _ = http(
        'GET', base_url.rstrip('/') + f'/rest/v1/compositions/{composition_uid}',
        token=token)
    returned_v1 = _version(body)
    observed_v1 = {
        'status': status,
        'uid': _audit(returned_v1).get('uid'),
        'systolic': base.quantity_magnitude(returned_v1.get('data') or {}, 'Systolic'),
        'diastolic': base.quantity_magnitude(returned_v1.get('data') or {}, 'Diastolic'),
        'composer': (((returned_v1.get('data') or {}).get('composer') or {}).get('name')
                     if isinstance((returned_v1.get('data') or {}).get('composer'), dict) else None),
    }
    _add(report, 'read_back_content',
         status == 200 and observed_v1['uid'] == v1_uid
         and observed_v1['systolic'] == protocol['correction']['from']
         and observed_v1['diastolic'] == 76.0,
         {'status': 200, 'uid': v1_uid, 'systolic': protocol['correction']['from'],
          'diastolic': 76.0, 'composer': 'OCC synthetic ANC pilot'},
         observed_v1)
    audit_v1 = _audit(returned_v1)
    _add(report, 'provenance_and_audit_present',
         status == 200 and audit_v1.get('change_type') == 'creation'
         and bool(audit_v1.get('time_committed')) and bool(audit_v1.get('system_id'))
         and bool(audit_v1.get('committer_name')) and bool(audit_v1.get('contribution_id')),
         'version 1 has creation audit time, system, committer and contribution',
         audit_v1)
    if status != 200 or audit_v1.get('change_type') != 'creation':
        return _finish(report, out)

    corrected_content = copy.deepcopy(content)
    for item in corrected_content.get('content', []):
        if item.get('_type') == 'OBSERVATION':
            for event in item.get('data', {}).get('events', []):
                for data_item in event.get('data', {}).get('items', []):
                    if (data_item.get('name') or {}).get('value') == 'Systolic':
                        data_item['value']['magnitude'] = protocol['correction']['to']
    xml_v2 = build_versions_xml(corrected_content, 'modification',
                               preceding_uid=v1_uid, object_uid=composition_uid)
    status, body, _ = http('POST', commit_url, xml_v2, 'application/xml', token)
    result = _json(body)
    versions = result.get('versions', []) if isinstance(result, dict) else []
    v2 = versions[0] if versions else {}
    v2_uid = v2.get('uid')
    v2_data = v2.get('data') or {}
    report['version_2_uid'] = v2_uid
    audit_v2 = _audit(v2)
    _add(report, 'correction_creates_new_version',
         status == 201 and bool(v2_uid) and v2_uid != v1_uid
         and v2_uid.endswith('::2') and v2.get('precedingVersionUid') == v1_uid
         and v2_data.get('lastVersion') is True
         and audit_v2.get('change_type') == 'MODIFICATION',
         {'status': 201, 'new_uid': 'a different version 2 UID',
          'preceding_uid': v1_uid, 'last_version': True, 'change_type': 'MODIFICATION'},
         {'status': status, 'uid': v2_uid, 'preceding_uid': v2.get('precedingVersionUid'),
          'last_version': v2_data.get('lastVersion'), 'change_type': audit_v2.get('change_type')},
         body.decode(errors='replace')[:300])
    if status != 201 or not v2_uid:
        return _finish(report, out)

    status, body, _ = http(
        'GET', base_url.rstrip('/') + f'/rest/v1/compositions/{composition_uid}',
        token=token)
    after_v2 = _version(body)
    after_v2_uid = _audit(after_v2).get('uid')
    after_v2_systolic = base.quantity_magnitude(after_v2.get('data') or {}, 'Systolic')
    report['after_v2_read'] = {'status': status, 'version_uid': after_v2_uid,
                                'systolic': after_v2_systolic}
    _add(report, 'prior_version_retrievable',
         status == 200 and after_v2_uid == v1_uid
         and after_v2_systolic == protocol['correction']['from'],
         {'status': 200, 'version_uid': v1_uid,
          'systolic': protocol['correction']['from']},
         {'status': status, 'version_uid': after_v2_uid, 'systolic': after_v2_systolic})
    _add(report, 'corrected_version_retrievable',
         status == 200 and after_v2_uid == v2_uid
         and after_v2_systolic == protocol['correction']['to'],
         {'status': 200, 'version_uid': v2_uid, 'systolic': protocol['correction']['to']},
         {'status': status, 'version_uid': after_v2_uid, 'systolic': after_v2_systolic},
         'The composition endpoint by composition UID still returns version 1 after version 2 was accepted.')

    status, body, _ = http(
        'GET', base_url.rstrip('/') + '/rest/v1/compositions?'
        + urllib.parse.urlencode({'ehrUid': ehr_uid, 'format': 'json', 'max': 50}),
        token=token)
    rows = _json(body).get('result', []) if isinstance(_json(body), dict) else []
    row = next((r for r in rows if r.get('uid') == composition_uid), {})
    _add(report, 'version_index_reports_latest',
         status == 200 and row.get('lastVersion') is True and row.get('parent') == v2_uid,
         {'last_version': True, 'parent': v2_uid},
         {'status': status, 'last_version': row.get('lastVersion'), 'parent': row.get('parent')})

    status, body, _ = http(
        'GET', base_url.rstrip('/') + f'/rest/v1/ehrs/{ehr_uid}/contributions?'
        + urllib.parse.urlencode({'format': 'json', 'max': 50}),
        token=token)
    contributions = _json(body).get('contributions', []) if isinstance(_json(body), dict) else []
    listed = {uid for c in contributions for uid in (c.get('versions') or [])}
    _add(report, 'version_history_lists_both_versions',
         status == 200 and {v1_uid, v2_uid} <= listed and len(contributions) >= 2,
         {'version_1_uid': v1_uid, 'version_2_uid': v2_uid, 'contributions': 2},
         {'status': status, 'versions': sorted(listed), 'contributions': len(contributions)})

    report['audit_excerpts'] = {'version_1': audit_v1, 'version_2': audit_v2}
    return _finish(report, out)


def _finish(report, out):
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    failed = [c for c in report.get('checks', []) if c['result'] == 'fail']
    report['passed'] = bool(report.get('checks')) and not failed
    report['status'] = 'passed' if report['passed'] else 'completed-with-findings'
    report['findings'] = [
        f"{c['id']}: expected {c['expected']!r}; observed {c['observed']!r}"
        for c in failed
    ]
    if out:
        base._write(Path(out), report)
    return report


def dry_run(out=None):
    protocol = base.load_kit()
    canonical_path = ROOT / protocol['canonical_content']['path']
    cabolabs_path = ROOT / protocol['cabolabs']['template']['path']
    report = {
        'schema_version': '1.0',
        'kit_id': protocol['kit_id'],
        'report_type': 'assessment-kit-plan',
        'status': 'dry-run',
        'fixture_checks': {
            'canonical_content_sha256_matches': base._sha256(canonical_path)
                == protocol['canonical_content']['sha256'],
            'template_sha256_matches': base._sha256(cabolabs_path)
                == protocol['cabolabs']['template']['sha256'],
            'canonical_content': protocol['canonical_content']['path'],
            'template': protocol['cabolabs']['template']['path'],
        },
        'planned_checks': [
            'canonical_content_sha256', 'cabolabs_template_sha256',
            'template_original_sha256', 'authentication', 'template_available',
            'ehr_create', 'composition_create', 'read_back_content',
            'provenance_and_audit_present', 'correction_creates_new_version',
            'prior_version_retrievable', 'corrected_version_retrievable',
            'version_index_reports_latest', 'version_history_lists_both_versions',
        ],
        'executed': False,
    }
    if out:
        base._write(Path(out), report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=DEFAULT_BASE)
    parser.add_argument('--email', default=os.environ.get('CABOLABS_EMAIL', DEFAULT_EMAIL))
    parser.add_argument('--password', default=os.environ.get('CABOLABS_PASSWORD', DEFAULT_PASSWORD))
    parser.add_argument('--organization', default=DEFAULT_ORGANIZATION)
    parser.add_argument('--software-version', default='2.3+source.ca4088c6')
    parser.add_argument('--wait', type=int, default=0)
    parser.add_argument('--out', default=None)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    report = dry_run(args.out) if args.dry_run else execute(
        args.base_url, args.email, args.password, args.organization,
        args.software_version, args.out, args.wait)
    print(json.dumps({
        'kit_id': report['kit_id'],
        'status': report['status'],
        'passed': report.get('passed', False),
        'checks': len(report.get('checks', report.get('planned_checks', []))),
        'findings': report.get('findings', []),
        'out': args.out,
    }, indent=2))
    return 0 if report['status'] in ('passed', 'dry-run', 'completed-with-findings') else 1


if __name__ == '__main__':
    sys.exit(main())
