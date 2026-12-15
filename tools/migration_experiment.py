#!/usr/bin/env python3
"""Bounded synthetic legacy-to-openEHR/FHIR migration experiment.

Standard-library only. Uses synthetic data, a hand-authored illustrative template and
contract, and a temporary SQLite database. It is not a reproduction of openEHR on SQL
and makes no clinical, conformance or production-readiness claim.

Run:
    python3 tools/migration_experiment.py
"""
from __future__ import annotations
import hashlib
import json
import platform
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo' / 'migration'
FIXTURES = DEMO / 'fixtures' / 'fixtures.json'
SCHEMA = DEMO / 'fixtures' / 'legacy_schema.sql'
CONTRACT = DEMO / 'contract' / 'contract.json'
TEMPLATE = DEMO / 'contract' / 'bp_template.json'
EVIDENCE = DEMO / 'evidence'
TRANSFORMATION_VERSION = '1.0.0'


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def create_database(db_path: Path, schema_sql: str, records: list[dict]):
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)
        columns = [r[1] for r in conn.execute('PRAGMA table_info(legacy_bp_reading)')]
        placeholders = ','.join('?' for _ in columns)
        sql = f"INSERT INTO legacy_bp_reading ({','.join(columns)}) VALUES ({placeholders})"
        for record in records:
            conn.execute(sql, [record.get(c) for c in columns])
        conn.commit()
    finally:
        conn.close()


def profile_schema(conn: sqlite3.Connection):
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    columns = {}
    for table in tables:
        columns[table] = [
            {'name': r[1], 'type': r[2], 'notnull': bool(r[3]), 'pk': bool(r[5])}
            for r in conn.execute(f'PRAGMA table_info("{table}")')
        ]
    return {'tables': tables, 'columns': columns}


def read_records(conn: sqlite3.Connection):
    conn.row_factory = sqlite3.Row
    rows = conn.execute('SELECT rowid AS _rowid, * FROM legacy_bp_reading ORDER BY rowid').fetchall()
    return [dict(r) for r in rows]


def _empty(value):
    return value is None or (isinstance(value, str) and value.strip() == '')


def _number(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def classify_and_transform(rows, contract):
    """Classify every source row. No row is silently discarded."""
    required = contract['required_fields']
    provenance_fields = {'recorded_by', 'provenance_source'}
    units = contract['units']
    factor_by_unit = units['accepted']
    canonical = units['canonical']
    mappings = contract['code_mappings']
    unsupported = set(contract.get('unsupported_constructs', []))
    ranges = contract['quantity_rules']
    seen_ids = set()
    duplicate_indexes = []
    results = []

    for index, row in enumerate(rows):
        reasons = []
        classification = None
        fields_transformed = []
        transformed_values = {}
        source_values = {}
        # 1. Unsupported constructs.
        if row.get('record_kind') in unsupported:
            classification = 'unsupported'
            reasons.append(f"unsupported_construct_{row.get('record_kind')}")
            results.append({
                'index': index, 'row': row, 'classification': classification, 'reasons': reasons,
                'fields_transformed': fields_transformed, 'transformed_values': transformed_values,
                'source_values': source_values, 'duplicate': False,
            })
            continue
        # 2. Duplicate reading identifiers.
        rid = row.get('reading_id')
        if rid in seen_ids:
            duplicate_indexes.append(index)
            results.append({
                'index': index, 'row': row, 'classification': 'quarantined',
                'reasons': ['duplicate_reading_id'], 'fields_transformed': [],
                'transformed_values': {}, 'source_values': {}, 'duplicate': True,
            })
            continue
        seen_ids.add(rid)
        # 3. Required fields. Missing provenance is quarantined separately.
        missing_required = []
        missing_provenance = []
        for field in required:
            if _empty(row.get(field)):
                if field in provenance_fields:
                    missing_provenance.append(field)
                else:
                    missing_required.append(field)
        if missing_required:
            reasons.extend(f'missing_{"required_" if field in {"systolic", "diastolic"} else ""}{field}' for field in missing_required)
            # Expected reason naming for timestamps and required values.
            reasons = [('missing_observed_at' if reason == 'missing_observed_at' else reason) for reason in reasons]
            results.append({
                'index': index, 'row': row, 'classification': 'rejected', 'reasons': reasons,
                'fields_transformed': [], 'transformed_values': {}, 'source_values': {},
                'duplicate': False, 'missing_required': missing_required,
            })
            continue
        # 4. Units and quantities.
        unit = row.get('units')
        if unit not in factor_by_unit:
            results.append({
                'index': index, 'row': row, 'classification': 'rejected',
                'reasons': ['unsupported_units'], 'fields_transformed': [],
                'transformed_values': {}, 'source_values': {}, 'duplicate': False,
            })
            continue
        factor = factor_by_unit[unit]
        quantities = {}
        invalid_quantity = False
        for field in ('systolic', 'diastolic'):
            value = _number(row.get(field))
            rule = ranges[field]
            if value is None:
                invalid_quantity = True
                break
            converted = value * factor
            if converted < rule['min'] or (converted >= rule['max'] if rule.get('exclusive_max') else converted > rule['max']):
                invalid_quantity = True
                break
            quantities[field] = round(converted, 1)
        if invalid_quantity:
            results.append({
                'index': index, 'row': row, 'classification': 'rejected',
                'reasons': ['invalid_quantity'], 'fields_transformed': [],
                'transformed_values': {}, 'source_values': {}, 'duplicate': False,
            })
            continue
        if factor != 1.0:
            fields_transformed.extend(['units', 'systolic', 'diastolic'])
            source_values.update({'units': unit, 'systolic': row.get('systolic'), 'diastolic': row.get('diastolic')})
            transformed_values.update({'units': canonical, 'systolic': quantities['systolic'], 'diastolic': quantities['diastolic']})
        # 5. Local code mappings.
        mapped_codes = []
        for field, mapping in mappings.items():
            source = row.get(field)
            if _empty(source):
                continue
            if source in mapping:
                mapped_codes.append(field)
                source_values[field] = source
                transformed_values[field] = mapping[source]
            elif source not in mapping.values():
                results.append({
                    'index': index, 'row': row, 'classification': 'quarantined',
                    'reasons': [f'unmapped_code_{field}'], 'fields_transformed': [],
                    'transformed_values': {}, 'source_values': {}, 'duplicate': False,
                })
                invalid_quantity = None
                break
        if mapped_codes:
            fields_transformed.extend(mapped_codes)
        if invalid_quantity is None:
            continue
        # 6. Incomplete provenance.
        if missing_provenance:
            results.append({
                'index': index, 'row': row, 'classification': 'quarantined',
                'reasons': ['incomplete_provenance'], 'fields_transformed': [],
                'transformed_values': {}, 'source_values': {}, 'duplicate': False,
            })
            continue
        # 7. Historical corrections.
        if not _empty(row.get('replaces_reading_id')):
            fields_transformed.append('replaces_reading_id')
            source_values['replaces_reading_id'] = row.get('replaces_reading_id')
            transformed_values['replaces_reading_id'] = row.get('replaces_reading_id')
        results.append({
            'index': index, 'row': row,
            'classification': 'transformed' if fields_transformed else 'accepted',
            'reasons': (['converted_units_' + unit + '_to_mmHg'] if factor != 1.0 else []) +
                       (['mapped_local_codes'] if mapped_codes else []) +
                       (['historical_correction'] if not _empty(row.get('replaces_reading_id')) else []),
            'fields_transformed': fields_transformed, 'transformed_values': transformed_values,
            'source_values': source_values, 'duplicate': False,
            'canonical_values': quantities,
        })

    # Conflict detection among otherwise accepted/transformed rows with distinct IDs.
    groups = {}
    for result in results:
        if result['classification'] not in ('accepted', 'transformed'):
            continue
        row = result['row']
        if not _empty(row.get('replaces_reading_id')):
            continue
        key = (row.get('patient_id'), row.get('observed_at'))
        groups.setdefault(key, []).append(result)
    for group in groups.values():
        if len(group) < 2:
            continue
        ids = {r['row'].get('reading_id') for r in group}
        if len(ids) < 2:
            continue
        values = {((r.get('canonical_values') or {}).get('systolic'),
                   (r.get('canonical_values') or {}).get('diastolic')) for r in group}
        if len(values) < 2:
            continue
        replaces = {r['row'].get('replaces_reading_id') for r in group if not _empty(r['row'].get('replaces_reading_id'))}
        if replaces & ids:
            continue
        for result in group:
            result['classification'] = 'quarantined'
            result['reasons'] = ['conflicting_observation']
            result['fields_transformed'] = []
            result['transformed_values'] = {}
    return results


def build_composition(row, contract, template, transformation_version):
    rid = row['reading_id']
    position = row.get('position_code')
    method = row.get('method_code')
    cuff = row.get('cuff_size')
    return {
        '_type': 'COMPOSITION',
        '_occ_illustrative': True,
        'name': {'_type': 'DV_TEXT', 'value': 'Blood pressure (synthetic)'},
        'archetype_node_id': 'openEHR-EHR-COMPOSITION.report.v1',
        'uid': {'_type': 'OBJECT_VERSION_ID', 'value': f'occ-bp-{rid}::synthetic:1'},
        'context': {
            'start_time': {'_type': 'DV_DATE_TIME', 'value': row.get('observed_at')},
            'setting': {'_type': 'DV_CODED_TEXT', 'value': 'synthetic-primary-care'},
            'composer': {'_type': 'PARTY_IDENTIFIED', 'name': row.get('recorded_by')},
        },
        'content': [{
            '_type': 'OBSERVATION',
            'name': {'_type': 'DV_TEXT', 'value': 'Blood pressure'},
            'archetype_node_id': 'openEHR-EHR-OBSERVATION.blood_pressure.v2',
            'data': [{
                '_type': 'HISTORY',
                'events': [{
                    '_type': 'POINT_EVENT',
                    'time': {'_type': 'DV_DATE_TIME', 'value': row.get('observed_at')},
                    'data': {
                        '_type': 'ITEM_TREE',
                        'items': [
                            {'_type': 'ELEMENT', 'name': {'_type': 'DV_TEXT', 'value': 'Systolic'},
                             'value': {'_type': 'DV_QUANTITY', 'magnitude': row.get('systolic'), 'units': 'mm[Hg]'}},
                            {'_type': 'ELEMENT', 'name': {'_type': 'DV_TEXT', 'value': 'Diastolic'},
                             'value': {'_type': 'DV_QUANTITY', 'magnitude': row.get('diastolic'), 'units': 'mm[Hg]'}},
                            {'_type': 'ELEMENT', 'name': {'_type': 'DV_TEXT', 'value': 'Position'},
                             'value': {'_type': 'DV_CODED_TEXT', 'value': position} if position else None},
                            {'_type': 'ELEMENT', 'name': {'_type': 'DV_TEXT', 'value': 'Cuff size'},
                             'value': {'_type': 'DV_CODED_TEXT', 'value': cuff} if cuff else None},
                            {'_type': 'ELEMENT', 'name': {'_type': 'DV_TEXT', 'value': 'Method'},
                             'value': {'_type': 'DV_CODED_TEXT', 'value': method} if method else None},
                        ],
                    },
                }],
            }],
        }],
        'occ_provenance': {
            'source_table': contract['source_table'],
            'source_record_id': rid,
            'source_schema_version': row.get('source_schema_version'),
            'contract_id': contract['contract_id'],
            'contract_version': contract['contract_version'],
            'template_id': contract['template_id'],
            'template_version': contract['template_version'],
            'transformation_version': transformation_version,
            'recorded_by': row.get('recorded_by'),
            'replaces_reading_id': row.get('replaces_reading_id'),
            'note': 'Illustrative composition; not validated against the openEHR Reference Model or a CDR.',
        },
    }


def build_fhir_observation(row, contract, transformation_version):
    rid = row['reading_id']
    return {
        'resourceType': 'Observation',
        '_occ_illustrative': True,
        'id': f'occ-bp-{rid}',
        'status': 'final',
        'category': [{'coding': [{'system': 'urn:occ:synthetic:code-system', 'code': 'vital-signs',
                                  'display': 'Vital signs (synthetic)'}]}],
        'code': {'coding': [{'system': 'urn:occ:synthetic:code-system', 'code': 'blood-pressure',
                             'display': 'Blood pressure (synthetic)'}]},
        'subject': {'identifier': {'system': 'urn:occ:synthetic:patient', 'value': row.get('patient_id')}},
        'effectiveDateTime': row.get('observed_at'),
        'component': [
            {'code': {'coding': [{'system': 'urn:occ:synthetic:code-system', 'code': 'systolic',
                                  'display': 'Systolic (synthetic)'}]},
             'valueQuantity': {'value': row.get('systolic'), 'unit': 'mm[Hg]',
                               'system': 'http://unitsofmeasure.org', 'code': 'mm[Hg]'}},
            {'code': {'coding': [{'system': 'urn:occ:synthetic:code-system', 'code': 'diastolic',
                                  'display': 'Diastolic (synthetic)'}]},
             'valueQuantity': {'value': row.get('diastolic'), 'unit': 'mm[Hg]',
                               'system': 'http://unitsofmeasure.org', 'code': 'mm[Hg]'}},
        ],
        'occ_provenance': {
            'source_record_id': rid,
            'contract_version': contract['contract_version'],
            'template_version': contract['template_version'],
            'transformation_version': transformation_version,
            'recorded_by': row.get('recorded_by'),
            'note': 'Illustrative FHIR-shaped resource; no profile conformance is claimed.',
        },
    }


def run_experiment(write=True):
    fixtures = load_json(FIXTURES)
    schema_sql = SCHEMA.read_text(encoding='utf-8')
    contract = load_json(CONTRACT)
    template = load_json(TEMPLATE)
    records = fixtures['records']
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / 'legacy.sqlite'
        create_database(db_path, schema_sql, records)
        conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
        try:
            profile = profile_schema(conn)
            rows = read_records(conn)
        finally:
            conn.close()
    for index, row in enumerate(rows):
        row['fixture_id'] = records[index].get('fixture_id')
    classified = classify_and_transform(rows, contract)
    exported_compositions = []
    exported_fhir = []
    quarantine = []
    report_records = []
    for result in classified:
        row = result['row']
        classification = result['classification']
        reasons = result['reasons']
        source_id = row.get('reading_id')
        target_id = None
        if classification in ('accepted', 'transformed'):
            target_id = f'urn:occ:composition:bp:{source_id}'
            merged = dict(row)
            merged.update(result.get('transformed_values') or {})
            exported_compositions.append(build_composition(merged, contract, template, TRANSFORMATION_VERSION))
            exported_fhir.append(build_fhir_observation(merged, contract, TRANSFORMATION_VERSION))
        else:
            quarantine.append({
                'quarantine_id': f"urn:occ:quarantine:row:{result['index'] + 1}",
                'classification': classification,
                'reasons': reasons,
                'source_record': row,
                'note': 'Preserved in quarantine; never silently discarded.',
            })
        fields_unsupported = []
        if classification == 'unsupported':
            fields_unsupported = [f"record_kind:{row.get('record_kind')}", 'structured content retained only in quarantine']
        preserved = sorted(set(row.keys()) - set(result['fields_transformed']) - {'_rowid'})
        provenance_preserved = not _empty(row.get('recorded_by')) and not _empty(row.get('provenance_source'))
        report_records.append({
            'fixture_id': row.get('fixture_id'),
            'source_record_id': source_id,
            'source_row_index': result['index'] + 1,
            'source_schema_version': row.get('source_schema_version'),
            'clinical_template_version': contract['template_version'],
            'contract_version': contract['contract_version'],
            'transformation_version': TRANSFORMATION_VERSION,
            'target_identifier': target_id,
            'validation_outcome': classification,
            'reasons': reasons,
            'fields_preserved': preserved,
            'fields_transformed': result['fields_transformed'],
            'fields_lost': [],
            'fields_unsupported': fields_unsupported,
            'provenance_preserved': provenance_preserved,
            'required_clinical_review': classification != 'accepted',
            'clinical_review_status': 'not-performed',
            'tool_and_dependency_versions': {
                'experiment_script': TRANSFORMATION_VERSION,
                'python': platform.python_version(),
                'sqlite': sqlite3.sqlite_version,
                'contract': contract['contract_version'],
                'template': contract['template_version'],
            },
        })

    # Fixture expectation check (order-aware for duplicate reading ids).
    expected_by_id = fixtures['expected_outcomes']['by_record']
    actual_by_id = {}
    for item in report_records:
        actual_by_id.setdefault(item['source_record_id'], []).append(item)
    mismatches = []
    for rid, expected in expected_by_id.items():
        actual_list = actual_by_id.get(rid, [])
        expected_list = expected if isinstance(expected, list) else [expected]
        if len(actual_list) != len(expected_list):
            mismatches.append({'source_record_id': rid, 'expected_count': len(expected_list), 'actual_count': len(actual_list)})
            continue
        for expected_item, actual_item in zip(expected_list, actual_list):
            if expected_item['classification'] != actual_item['validation_outcome']:
                mismatches.append({'source_record_id': rid, 'expected': expected_item['classification'],
                                   'actual': actual_item['validation_outcome']})
            if sorted(expected_item['reasons']) != sorted(actual_item['reasons']):
                mismatches.append({'source_record_id': rid, 'expected_reasons': expected_item['reasons'],
                                   'actual_reasons': actual_item['reasons']})

    counts = {}
    for item in report_records:
        counts[item['validation_outcome']] = counts.get(item['validation_outcome'], 0) + 1
    fixture_hash = hashlib.sha256(FIXTURES.read_bytes()).hexdigest()
    report = {
        'schema_version': '1.0',
        'report_id': 'occ-synthetic-bp-migration-v1',
        'status': 'executed-synthetic',
        'generated_at': '2026-12-15',
        'synthetic_only': True,
        'clinical_accuracy_claimed': False,
        'production_readiness': 'not_assessed',
        'fixture_file_sha256': fixture_hash,
        'tool_and_dependency_versions': {
            'experiment_script': TRANSFORMATION_VERSION,
            'python': platform.python_version(),
            'sqlite': sqlite3.sqlite_version,
        },
        'source_profile': profile,
        'contract': {
            'id': contract['contract_id'], 'version': contract['contract_version'],
            'template_id': contract['template_id'], 'template_version': contract['template_version'],
            'note': contract['disclaimer'],
        },
        'summary': {
            'source_records': len(report_records),
            'outcomes': counts,
            'fixture_expectation_mismatches': mismatches,
            'expected_outcomes_met': not mismatches,
            'records_never_silently_discarded': True,
        },
        'records': report_records,
        'failure_and_recovery_notes': [
            'Duplicate identifiers are quarantined rather than overwriting.',
            'Rejected, quarantined and unsupported records retain their source values.',
            'Exports are deterministic; re-running regenerates identical identifiers.',
            'Interrupted writes, partial commits, replay and rollback against a real CDR are not tested here.',
            'No production dual-write behaviour is implemented.',
        ],
        'not_demonstrated': [
            'Import into the existing EHRbase demonstrator (requires Docker, which was unavailable).',
            'Validation by the upstream openEHR on SQL implementation.',
            'Independent reproduction or clinical review.',
            'Full openEHR versioning, audit, contributions, access control or repository APIs.',
            'FHIR profile conformance or terminology server validation.',
        ],
    }
    if write:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / 'reconciliation-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
        (EVIDENCE / 'exported-compositions.json').write_text(json.dumps({
            'schema_version': '1.0', 'status': 'illustrative-not-conformance-tested',
            'note': 'Illustrative openEHR-shaped compositions. Not validated against the Reference Model, archetypes or a CDR.',
            'compositions': exported_compositions}, indent=2, ensure_ascii=False) + '\n')
        (EVIDENCE / 'exported-fhir-observations.json').write_text(json.dumps({
            'schema_version': '1.0', 'status': 'illustrative-not-conformance-tested',
            'note': 'Illustrative FHIR-shaped resources. No profile conformance is claimed.',
            'observations': exported_fhir}, indent=2, ensure_ascii=False) + '\n')
        (EVIDENCE / 'quarantine-records.json').write_text(json.dumps({
            'schema_version': '1.0', 'status': 'synthetic-quarantine',
            'note': 'Rejected, quarantined and unsupported records preserved with their source values.',
            'records': quarantine}, indent=2, ensure_ascii=False) + '\n')
        md = render_markdown(report)
        (EVIDENCE / 'reconciliation-report.md').write_text(md)
    return report, exported_compositions, exported_fhir, quarantine


def render_markdown(report):
    lines = [
        '# Synthetic legacy migration reconciliation report',
        '',
        'Status: executed synthetic experiment, 2026-12-15. Not clinical validation and not a production-readiness assessment.',
        '',
        'Tool and dependency versions: ' + ', '.join(f'{k}={v}' for k, v in report['tool_and_dependency_versions'].items()) + '.',
        '',
        '## Summary',
        '',
        f"- Source records: {report['summary']['source_records']}",
        f"- Outcomes: {', '.join(f'{k}={v}' for k, v in report['summary']['outcomes'].items())}",
        f"- Expected outcomes met: {'yes' if report['summary']['expected_outcomes_met'] else 'no'}",
        f"- Records never silently discarded: {'yes' if report['summary']['records_never_silently_discarded'] else 'no'}",
        f"- Fixture SHA-256: `{report['fixture_file_sha256']}`",
        '',
        '## Records',
        '',
        '| Fixture | Source record | Outcome | Reasons | Target | Clinical review required |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for item in report['records']:
        lines.append(
            f"| {item['fixture_id']} | {item['source_record_id']} | {item['validation_outcome']} | "
            f"{', '.join(item['reasons']) or 'none'} | {item['target_identifier'] or 'quarantined / unsupported'} | "
            f"{'yes' if item['required_clinical_review'] else 'no'} |")
    lines += [
        '',
        '## Limitations',
        '',
        '- This experiment uses synthetic data only.',
        '- Structural validation and deterministic mapping are not clinical correctness.',
        '- Exports are illustrative JSON and are not validated against the openEHR Reference Model, archetypes, FHIR profiles or a CDR.',
        '- No import into the existing EHRbase demonstrator was executed (Docker unavailable).',
        '- No independent reproduction, clinical review or production deployment was performed.',
        '- The contract is hand-authored and is not claimed to conform to ODCS or any published standard.',
        '',
        '## Failure and recovery notes',
        '',
    ]
    lines += [f'- {x}' for x in report['failure_and_recovery_notes']]
    lines += ['', 'Not demonstrated:', '']
    lines += [f'- {x}' for x in report['not_demonstrated']]
    return '\n'.join(lines) + '\n'


def main():
    report, _, _, _ = run_experiment(write=True)
    print('Records:', report['summary']['source_records'])
    print('Outcomes:', report['summary']['outcomes'])
    print('Expected outcomes met:', report['summary']['expected_outcomes_met'])
    if report['summary']['fixture_expectation_mismatches']:
        print('Mismatches:', json.dumps(report['summary']['fixture_expectation_mismatches'], indent=2))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
