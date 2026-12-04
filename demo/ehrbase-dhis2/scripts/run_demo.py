#!/usr/bin/env python3
"""Reproducible EHRbase → DHIS2 demonstrator (standard library only).

Executed against a local EHRbase 2.39.0 for the clinical half. The DHIS2 half is
implemented but was not executed in the OCC research environment (disk limits);
it requires a running DHIS2 instance and is skipped unless DHIS2_URL is set.

Fixtures come from the upstream EHRbase integration tests at a pinned commit;
they are downloaded, not vendored.
"""
import argparse, base64, json, os, sys, tempfile, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

PIN = 'cef54d6b5eab17c619f6d95adacd158c94fa0fd7'
RAW = f'https://raw.githubusercontent.com/ehrbase/integration-tests/{PIN}/tests/robot/_resources/test_data_sets/valid_templates/minimal_entry_combination'
TEMPLATE = 'obs_act.opt'
COMPOSITION = 'obs_act.composition.xml'
HERE = Path(__file__).resolve().parents[1]

def request(method, url, data=None, ctype='application/json', auth=None, headers=None, accept='application/json'):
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
        with urllib.request.urlopen(req, timeout=120) as response:
            return response.status, response.read(), dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)

def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()

class Ehrbase:
    def __init__(self, url, auth):
        self.base = url.rstrip('/') + '/ehrbase/rest/openehr/v1'
        self.auth = auth
    def post(self, path, data, ctype='application/json', headers=None, accept='application/json'):
        return request('POST', self.base + path, data, ctype, self.auth, headers, accept)
    def put(self, path, data, headers=None):
        return request('PUT', self.base + path, data, 'application/json', self.auth, headers)
    def get(self, path):
        return request('GET', self.base + path, None, auth=self.auth)
    def delete(self, path):
        return request('DELETE', self.base + path, None, auth=self.auth)

def ehr_status():
    return {'_type': 'EHR_STATUS', 'archetype_node_id': 'openEHR-EHR-EHR_STATUS.generic.v1',
            'name': {'_type': 'DV_TEXT', 'value': 'EHR Status'},
            'subject': {'_type': 'PARTY_SELF'}, 'is_queryable': True, 'is_modifiable': True}

def correct(composition):
    composition = json.loads(json.dumps(composition))
    for entry in composition['content']:
        if entry['archetype_node_id'].startswith('openEHR-EHR-OBSERVATION'):
            for event in entry['data']['events']:
                for item in event['data'].get('items', []):
                    if item['name']['value'] == 'text':
                        item['value']['value'] = 'Synthetic postpartum contact recorded for the OCC EHRbase-DHIS2 demonstrator.'
    return composition

def to_fhir(composition, ehr_id):
    """Minimal openEHR OBSERVATION -> FHIR R4 Observation mapping for exchange."""
    obs = next(c for c in composition['content'] if c['archetype_node_id'].startswith('openEHR-EHR-OBSERVATION'))
    event = obs['data']['events'][0]
    text = event['data']['items'][0]['value']['value']
    return {
        'resourceType': 'Observation',
        'id': composition['uid']['value'].split('::')[0],
        'status': 'final',
        'category': [{'coding': [{'system': 'http://terminology.hl7.org/CodeSystem/observation-category',
                                  'code': 'community', 'display': 'Community'}]}],
        'code': {'text': 'Postpartum contact'},
        'subject': {'identifier': {'system': 'urn:occ:synthetic-ehr', 'value': ehr_id}},
        'effectiveDateTime': event['time']['value'],
        'valueString': text,
        'derivedFrom': [{'display': f"openEHR composition {composition['uid']['value']}"}],
        'meta': {'tag': [{'system': 'urn:occ:provenance', 'code': 'synthetic'}],
                 'source': 'openEHR'},
    }

def dhis2_payload(count, period, org_unit='OCC_DEMO_FACILITY', data_element='OCC_POSTPARTUM_CONTACTS',
                  data_set='OCC_POSTPARTUM_REPORTING'):
    return {'dataSet': data_set, 'period': period, 'orgUnit': org_unit, 'completeDate': None,
            'dataValues': [{'dataElement': data_element, 'value': str(count),
                            'comment': 'Derived from an AQL count of openEHR postpartum contacts; synthetic only.'}]}

def submit_dhis2(url, payload, auth):
    status, body, _ = request('POST', url.rstrip('/') + '/api/dataValueSets', payload, auth=auth)
    return status, body.decode(errors='replace')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ehrbase', default=os.environ.get('EHRBASE_URL', 'http://127.0.0.1:8080'))
    parser.add_argument('--auth', default=os.environ.get('EHRBASE_AUTH', 'ehrbase-user:SuperSecretPassword'))
    parser.add_argument('--dhis2', default=os.environ.get('DHIS2_URL'))
    parser.add_argument('--dhis2-auth', default=os.environ.get('DHIS2_AUTH', 'admin:district'))
    parser.add_argument('--period', default=datetime.now(timezone.utc).strftime('%Y%m'))
    parser.add_argument('--out', default=str(HERE / 'evidence' / 'run.json'))
    args = parser.parse_args()

    work = Path(tempfile.mkdtemp(prefix='occ-ehrbase-'))
    opt = work / TEMPLATE
    comp_xml = work / COMPOSITION
    opt.write_bytes(fetch(f'{RAW}/{TEMPLATE}'))
    comp_xml.write_bytes(fetch(f'{RAW}/{COMPOSITION}'))

    api = Ehrbase(args.ehrbase, args.auth)
    run = {'started_at': datetime.now(timezone.utc).isoformat(), 'fixture_pin': PIN, 'steps': {}}

    api.delete('/definition/template/adl1.4/obs_act.en.v1')  # idempotent reruns
    status, body, _ = api.post('/definition/template/adl1.4', opt.read_bytes(), 'application/xml', accept='application/xml')
    run['steps']['template_upload'] = {'status': status, 'body': body.decode(errors='replace')[:200]}

    status, body, _ = api.post('/ehr', ehr_status(), headers={'Prefer': 'return=representation'})
    ehr_id = json.loads(body)['ehr_id']['value']
    run['steps']['ehr_create'] = {'status': status, 'ehr_id': ehr_id}

    status, body, hdrs = api.post(f'/ehr/{ehr_id}/composition', comp_xml.read_bytes(), 'application/xml',
                                  {'Prefer': 'return=representation'})
    composition = json.loads(body) if body else {}
    uid = (composition.get('uid') or {}).get('value') or hdrs.get('ETag', '').strip('"')
    composition['uid'] = {'value': uid} if 'uid' not in composition else composition['uid']
    run['steps']['composition_create'] = {'status': status, 'uid': uid}

    query = {'q': f"SELECT COUNT(c/uid/value) AS contacts FROM EHR e CONTAINS COMPOSITION c "
                   f"WHERE e/ehr_id/value = '{ehr_id}' AND c/archetype_details/template_id/value = 'obs_act.en.v1'"}
    status, body, _ = api.post('/query/aql', query)
    rows = json.loads(body)['rows']
    count = rows[0][0]
    run['steps']['aql_count'] = {'status': status, 'count': count}

    corrected = correct(composition)
    object_id = uid.split('::')[0]
    status, body, _ = api.put(f'/ehr/{ehr_id}/composition/{object_id}', corrected,
                              {'If-Match': uid, 'Prefer': 'return=representation'})
    v2 = json.loads(body)
    run['steps']['correction'] = {'status': status, 'uid': v2['uid']['value']}

    versions = {}
    for version in (1, 2):
        status, body, _ = api.get(f'/ehr/{ehr_id}/composition/{object_id}::local.ehrbase.org::{version}')
        versions[str(version)] = {'status': status, 'uid': json.loads(body)['uid']['value']}
    run['steps']['versions'] = versions

    fhir = to_fhir(v2, ehr_id)
    run['fhir_observation'] = fhir
    payload = dhis2_payload(count, args.period)
    run['dhis2_payload'] = payload
    run['steps']['dhis2'] = {'status': 'skipped', 'reason': 'DHIS2_URL not configured'}
    if args.dhis2:
        status, text = submit_dhis2(args.dhis2, payload, args.dhis2_auth)
        run['steps']['dhis2'] = {'status': 'submitted', 'http_status': status, 'response': text[:500]}

    run['finished_at'] = datetime.now(timezone.utc).isoformat()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(run, indent=2) + '\n')
    print(json.dumps({k: v for k, v in run['steps'].items()}, indent=1))
    print('FHIR Observation and DHIS2 payload written to', out)

if __name__ == '__main__':
    sys.exit(main())
