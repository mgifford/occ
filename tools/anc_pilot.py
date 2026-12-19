#!/usr/bin/env python3
"""Bounded synthetic ANC blood-pressure mapping check.

Standard-library only. Reads the candidate ANC mapping, the candidate template
contract and synthetic ANC contacts; applies the transcribed DAK validation
rules; emits a report and illustrative openEHR-shaped compositions.

This is not an openEHR CDR run, an AQL execution, a clinical assessment or a
WHO conformance claim. It is a deterministic check of a proposed mapping.

Run:
    python3 tools/anc_pilot.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo' / 'anc-pilot'
MAPPING = DEMO / 'mapping.json'
TEMPLATE = DEMO / 'template-contract.json'
FIXTURES = DEMO / 'fixtures' / 'synthetic-cases.json'
EVIDENCE = DEMO / 'evidence'
TOOL_VERSION = '1.0.0'
GENERATED_ON = '2026-12-19'

DAK_MIN_MMHG = 60
DAK_MAX_MMHG = 260


def _load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def _write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def validate_mapping(mapping, template):
    """Return a list of structural errors in the candidate mapping."""
    errors = []
    if mapping.get('status') != 'proposed-not-tested':
        errors.append('mapping status must be proposed-not-tested')
    if template.get('status') != 'illustrative-not-an-official-openEHR-template':
        errors.append('template status must be illustrative-not-an-official-openEHR-template')
    if template.get('observation_archetype') != mapping.get('target', {}).get('archetype_id'):
        errors.append('template archetype and mapping target disagree')
    if template.get('archetype_revision') != mapping.get('target', {}).get('archetype_revision'):
        errors.append('template and mapping archetype revisions disagree')
    target_paths = mapping.get('target', {}).get('data_paths', {})
    elements = mapping.get('elements', [])
    by_dak = {e.get('dak_id'): e for e in elements}
    for expected in ('ANC.B8.DE17', 'ANC.B8.DE19', 'ANC.B8.DE20', 'ANC.B8.DE21'):
        if expected not in by_dak:
            errors.append(f'missing mapping element {expected}')
    for e in elements:
        path = e.get('target_path', '')
        roots = {target_paths.get('systolic'), target_paths.get('diastolic')}
        if not any(path == root + '/value' for root in roots):
            errors.append(f'{e.get("dak_id")}: target_path is not a mapped systolic or diastolic path')
        if e.get('target_units') != 'mm[Hg]':
            errors.append(f'{e.get("dak_id")}: target_units must be mm[Hg]')
    if by_dak.get('ANC.B8.DE17', {}).get('loinc') != '8480-6':
        errors.append('ANC.B8.DE17 LOINC should be 8480-6')
    if by_dak.get('ANC.B8.DE19', {}).get('loinc') != '8462-4':
        errors.append('ANC.B8.DE19 LOINC should be 8462-4')
    for wb in mapping.get('sources', {}).get('dak', {}).get('workbooks', []):
        digest = wb.get('sha256', '')
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            errors.append(f'workbook {wb.get("file")}: bad sha256')
    ind = mapping.get('indicator', {})
    for key in ('code', 'name', 'numerator_definition', 'numerator_computation',
                'denominator_definition', 'denominator_computation'):
        if not ind.get(key):
            errors.append(f'indicator missing {key}')
    if ind.get('code') != 'ANC.IND.7':
        errors.append('indicator code should be ANC.IND.7')
    return errors


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check_range(name, value, reasons):
    if not _is_int(value):
        reasons.append(f'{name}_not_integer')
    elif not (DAK_MIN_MMHG <= value <= DAK_MAX_MMHG):
        reasons.append(f'{name}_outside_dak_range')


def classify_contact(contact):
    """Classify one synthetic contact under the transcribed DAK rules."""
    reasons = []
    measurements = []
    units = contact.get('bp_units')
    initial = (contact.get('systolic_mmhg'), contact.get('diastolic_mmhg'))
    repeat = (contact.get('repeat_systolic_mmhg'), contact.get('repeat_diastolic_mmhg'))
    initial_any = any(v is not None for v in initial)
    initial_all = all(v is not None for v in initial)
    repeat_any = any(v is not None for v in repeat)
    repeat_all = all(v is not None for v in repeat)

    if initial_any and not initial_all:
        reasons.append('incomplete_initial_pair')
    if repeat_any and not repeat_all:
        reasons.append('incomplete_repeat_pair')
    if contact.get('bp_cannot_be_taken') is True:
        if initial_any or repeat_any:
            reasons.append('measurement_and_not_taken_conflict')
        if not contact.get('reason_bp_not_taken'):
            reasons.append('missing_reason_for_not_measured')
    if (contact.get('bp_cannot_be_taken') is False
            and not initial_any and not repeat_any):
        reasons.append('no_measurement_recorded')
    if (contact.get('bp_cannot_be_taken') is None
            and not initial_any and not repeat_any):
        reasons.append('no_measurement_and_no_not_taken_flag')

    for role, values, present in (('initial', initial, initial_all),
                                  ('repeat', repeat, repeat_all)):
        if not present:
            continue
        local = []
        _check_range(f'{role}_systolic', values[0], local)
        _check_range(f'{role}_diastolic', values[1], local)
        if units != 'mm[Hg]':
            local.append(f'{role}_unexpected_units')
        reasons.extend(local)
        if not local:
            measurements.append({
                'role': role,
                'systolic_mmhg': values[0],
                'diastolic_mmhg': values[1],
                'units': 'mm[Hg]',
            })

    not_taken = contact.get('bp_cannot_be_taken') is True
    if reasons:
        outcome = 'rejected'
    elif measurements:
        outcome = 'valid-measurement'
    elif not_taken:
        outcome = 'not-measured'
    else:
        outcome = 'rejected'
        reasons.append('no_measurement_and_no_not_taken_flag')

    return {
        'contact_id': contact.get('contact_id'),
        'contact_date': contact.get('contact_date'),
        'trimester': contact.get('trimester'),
        'outcome': outcome,
        'measurements': measurements,
        'reasons': reasons,
        'not_taken_reason': contact.get('reason_bp_not_taken') if outcome == 'not-measured' else None,
    }


def _in_period(date_text, period):
    if not date_text:
        return False
    return period['from'] <= date_text <= period['to']


def run_pilot(write=False):
    mapping = _load(MAPPING)
    template = _load(TEMPLATE)
    fixtures = _load(FIXTURES)
    errors = validate_mapping(mapping, template)
    if errors:
        raise ValueError('mapping validation failed: ' + '; '.join(errors))

    period = fixtures['reporting_period']
    close_reasons = mapping['indicator'].get('closure_reasons', [])
    contacts = []
    women = []
    for woman in fixtures['women']:
        woman_contacts = []
        for contact in woman['contacts']:
            result = classify_contact(contact)
            result['woman_id'] = woman['woman_id']
            contacts.append(result)
            woman_contacts.append(result)

        has_measurement = any(c['outcome'] == 'valid-measurement' for c in woman_contacts)
        in_denominator = (
            woman.get('record_status') == 'closed'
            and woman.get('close_reason') in close_reasons
            and _in_period(woman.get('closed_on'), period)
        )
        exclusion = None
        if not in_denominator:
            if woman.get('record_status') != 'closed':
                exclusion = 'record_not_closed'
            elif woman.get('close_reason') not in close_reasons:
                exclusion = 'close_reason_not_in_indicator_definition'
            else:
                exclusion = 'closed_outside_reporting_period'
        in_numerator = in_denominator and has_measurement
        women.append({
            'woman_id': woman['woman_id'],
            'record_status': woman.get('record_status'),
            'close_reason': woman.get('close_reason'),
            'closed_on': woman.get('closed_on'),
            'in_denominator': in_denominator,
            'exclusion_reason': exclusion,
            'has_valid_measurement': has_measurement,
            'in_numerator': in_numerator,
            'contact_ids': [c['contact_id'] for c in woman_contacts],
        })

    valid_contacts = [c for c in contacts if c['outcome'] == 'valid-measurement']
    not_measured = [c for c in contacts if c['outcome'] == 'not-measured']
    rejected = [c for c in contacts if c['outcome'] == 'rejected']
    denominator = sum(1 for w in women if w['in_denominator'])
    numerator = sum(1 for w in women if w['in_numerator'])
    proportion = round(100.0 * numerator / denominator, 1) if denominator else None

    report = {
        'schema_version': '1.0',
        'status': 'synthetic-check-only',
        'generated_on': GENERATED_ON,
        'tool': 'tools/anc_pilot.py',
        'tool_version': TOOL_VERSION,
        'note': 'Deterministic synthetic check of the proposed ANC blood-pressure mapping. It is not an EHRbase or AQL run, not a clinical assessment and not a population estimate.',
        'mapping': {
            'mapping_id': mapping['mapping_id'],
            'mapping_version': mapping['mapping_version'],
            'status': mapping['status'],
        },
        'reporting_period': period,
        'summary': {
            'women': len(women),
            'contacts': len(contacts),
            'valid_measurement_contacts': len(valid_contacts),
            'valid_measurement_events': sum(len(c['measurements']) for c in valid_contacts),
            'not_measured_contacts': len(not_measured),
            'rejected_contacts': len(rejected),
            'women_with_valid_measurement': sum(1 for w in women if w['has_valid_measurement']),
            'denominator_women': denominator,
            'numerator_women': numerator,
            'synthetic_proportion_percent': proportion,
        },
        'indicator_interpretation': {
            'code': mapping['indicator']['code'],
            'name': mapping['indicator']['name'],
            'denominator_basis': 'computation',
            'definition_ambiguity': mapping['indicator']['ambiguity'],
            'note': 'The synthetic proportion is a fixture check, not an ANC.IND.7 estimate.',
        },
        'women': women,
        'contacts': contacts,
        'limits': [
            'Synthetic fixtures only; no real person is represented.',
            'No EHRbase or other CDR was available; no AQL was executed.',
            'The DAK validation range and the denominator computation are transcribed, not clinically reviewed.',
            'The denominator definition and computation disagree in the source table.',
            'The not-taken flag and reasons (ANC.B8.DE22-DE26) have no mapped target and are not exported.',
            'One EHR per synthetic woman is assumed; identity linkage and pregnancy episodes are not modelled.',
        ],
    }

    compositions = build_compositions(valid_contacts, mapping, template, period)
    if write:
        _write(EVIDENCE / 'report.json', report)
        _write(EVIDENCE / 'illustrative-compositions.json', compositions)
    return report, compositions


def _event(measurement, contact_date, index):
    minutes = 0 if measurement['role'] == 'initial' else 15
    return {
        '_type': 'POINT_EVENT',
        'archetype_node_id': 'at0006',
        'name': {'_type': 'DV_TEXT', 'value': 'Initial measurement' if index == 0 else 'Repeat measurement'},
        'time': {'_type': 'DV_DATE_TIME', 'value': f'{contact_date}T09:{minutes:02d}:00Z'},
        'data': {
            '_type': 'ITEM_TREE',
            'archetype_node_id': 'at0003',
            'items': [
                {
                    '_type': 'ELEMENT',
                    'archetype_node_id': 'at0004',
                    'name': {'_type': 'DV_TEXT', 'value': 'Systolic'},
                    'value': {'_type': 'DV_QUANTITY', 'magnitude': float(measurement['systolic_mmhg']), 'units': 'mm[Hg]'},
                },
                {
                    '_type': 'ELEMENT',
                    'archetype_node_id': 'at0005',
                    'name': {'_type': 'DV_TEXT', 'value': 'Diastolic'},
                    'value': {'_type': 'DV_QUANTITY', 'magnitude': float(measurement['diastolic_mmhg']), 'units': 'mm[Hg]'},
                },
            ],
        },
    }


def build_compositions(valid_contacts, mapping, template, period):
    compositions = []
    for contact in valid_contacts:
        uid = f"{contact['contact_id']}::synthetic:1"
        compositions.append({
            '_type': 'COMPOSITION',
            '_occ_illustrative': True,
            'name': {'_type': 'DV_TEXT', 'value': 'ANC contact blood pressure (synthetic)'},
            'archetype_node_id': template['composition_archetype'],
            'uid': {'_type': 'OBJECT_VERSION_ID', 'value': uid},
            'context': {
                'start_time': {'_type': 'DV_DATE_TIME', 'value': f"{contact['contact_date']}T09:00:00Z"},
                'setting': {'_type': 'DV_CODED_TEXT', 'value': 'synthetic-anc'},
                'composer': {'_type': 'PARTY_IDENTIFIED', 'name': 'synthetic-anc-worker'},
            },
            'content': [
                {
                    '_type': 'OBSERVATION',
                    '_occ_illustrative': True,
                    'name': {'_type': 'DV_TEXT', 'value': 'Blood pressure'},
                    'archetype_node_id': template['observation_archetype'],
                    'data': {
                        '_type': 'HISTORY',
                        'archetype_node_id': 'at0001',
                        'events': [
                            _event(m, contact['contact_date'], i)
                            for i, m in enumerate(contact['measurements'])
                        ],
                    },
                }
            ],
        })
    return {
        'schema_version': '1.0',
        'status': 'illustrative-not-conformance-tested',
        'generated_on': GENERATED_ON,
        'note': 'Illustrative openEHR-shaped compositions for the synthetic ANC check. Not validated against the Reference Model, archetypes, a template or a CDR. No real patient data.',
        'template': {
            'template_id': template['template_id'],
            'template_version': template['template_version'],
            'status': template['status'],
            'note': template['note'],
        },
        'mapping': {
            'mapping_id': mapping['mapping_id'],
            'mapping_version': mapping['mapping_version'],
        },
        'reporting_period': period,
        'compositions': compositions,
    }


if __name__ == '__main__':
    report, _ = run_pilot(write=True)
    summary = report['summary']
    print(f"ANC pilot check: {summary['women']} women, {summary['contacts']} contacts, "
          f"{summary['valid_measurement_contacts']} valid measurement contacts, "
          f"{summary['not_measured_contacts']} not-measured, {summary['rejected_contacts']} rejected")
    print(f"Synthetic ANC.IND.7 check: {summary['numerator_women']}/{summary['denominator_women']} "
          f"= {summary['synthetic_proportion_percent']}% (fixture only)")
