#!/usr/bin/env python3
"""Validate and render the structured GovStack healthcare procurement evidence rows.

The rows are buyer questions and evidence states, not a supplier qualification, total score
or conformance result. Standard library only; no network.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re
import argparse
from pathlib import Path

try:
    from govstack_mappings import upstream_changes_by_mapping
except ImportError:
    from tools.govstack_mappings import upstream_changes_by_mapping

ROOT = Path(__file__).resolve().parents[1]
DATE = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
METHODS = {'synthetic', 'supplier-provided', 'local', 'independent-reproduction', 'manual-review', 'none'}
OUTCOMES = {'pending', 'pass', 'fail', 'inconclusive', 'justified-non-applicability'}
INDEPENDENCE = {'occ-local', 'supplier-self', 'independent', 'unknown'}
METHOD_INDEPENDENCE = {
    'synthetic': {'occ-local'}, 'local': {'occ-local'}, 'supplier-provided': {'supplier-self'},
    'independent-reproduction': {'independent'}, 'manual-review': {'occ-local', 'independent'},
    'none': {'unknown'},
}
APPLICABILITY = {'applicable', 'conditional', 'not-applicable'}


def _is_date(value):
    if not isinstance(value, str) or not DATE.match(value):
        return False
    try:
        datetime.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def _items(value):
    return value.get('items', value) if isinstance(value, dict) else value


def _fixture_case_ids(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    return {case['id'] for case in data.get('cases', [])} | {case['id'] for case in data.get('actions', [])}


def validate_govstack_procurement(document, requirements, mappings_document, root=None,
                                    catalogue=None):
    """Return a list of problems in the procurement evidence register."""
    root = Path(root or ROOT)
    errors = []
    if not isinstance(document, dict):
        return ['GovStack procurement register must be a JSON object']
    for field in ('schema_version', 'status', 'checked_at', 'note', 'aggregation_rule',
                  'priority_rule', 'community_health_rule', 'qualified_suppliers',
                  'no_supplier_qualified', 'evidence_dimensions', 'items', 'manual_checks',
                  'counterexample'):
        if field not in document:
            errors.append(f'GovStack procurement register is missing {field}')
    if document.get('status') not in {'draft', 'reviewed', 'superseded'}:
        errors.append('GovStack procurement register: invalid status')
    if not _is_date(document.get('checked_at')):
        errors.append('GovStack procurement register: checked_at must be a YYYY-MM-DD date')
    if document.get('qualified_suppliers') != []:
        errors.append('GovStack procurement register: no supplier is qualified by this register')
    if document.get('no_supplier_qualified') is not True:
        errors.append('GovStack procurement register: no_supplier_qualified must be true')
    if any(k in document for k in ('total_score', 'aggregate_score', 'ranking', 'best_supplier')):
        errors.append('GovStack procurement register must not contain a total score or ranking')

    dimensions = document.get('evidence_dimensions') or {}
    if set(dimensions.get('method') or []) != METHODS:
        errors.append('GovStack procurement register: method dimension differs from the validator vocabulary')
    if set(dimensions.get('outcome') or []) != OUTCOMES:
        errors.append('GovStack procurement register: outcome dimension differs from the validator vocabulary')
    if set(dimensions.get('independence') or []) != INDEPENDENCE:
        errors.append('GovStack procurement register: independence dimension differs from the validator vocabulary')

    req_ids = {r['id'] for r in _items(requirements) or []}
    mapping_ids = {x['id'] for x in _items(mappings_document) or []}
    wallet_cases = _fixture_case_ids(root / 'demo/govstack-wallet/fixtures.json')
    document_cases = _fixture_case_ids(root / 'demo/govstack-document-management/fixtures.json')
    case_ids = wallet_cases | document_cases

    items = document.get('items')
    if not isinstance(items, list) or not items:
        return errors + ['GovStack procurement register needs at least one evidence row']
    seen = set()
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f'procurement item[{i}] must be an object')
            continue
        label = item.get('id') or f'procurement item[{i}]'
        if label in seen:
            errors.append(f'{label}: duplicate procurement row id')
        seen.add(label)
        for field in ('id', 'profile', 'topic', 'title', 'patient_need', 'occ_addition',
                      'buyer_question', 'supplier_deliverable', 'expected_result'):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f'{label}: missing {field}')
        for field in ('requirement_ids', 'mapping_ids', 'test_case_ids', 'acceptance_steps'):
            if not isinstance(item.get(field), list):
                errors.append(f'{label}: {field} must be a list')
        for rid in item.get('requirement_ids') or []:
            if rid not in req_ids:
                errors.append(f'{label}: requirement does not exist: {rid}')
        for mid in item.get('mapping_ids') or []:
            if mid not in mapping_ids:
                errors.append(f'{label}: mapping does not exist: {mid}')
        for cid in item.get('test_case_ids') or []:
            if cid not in case_ids:
                errors.append(f'{label}: test case does not exist: {cid}')
        if not item.get('acceptance_steps') or not all(
                isinstance(x, str) and x.strip() for x in item['acceptance_steps']):
            errors.append(f'{label}: acceptance_steps must be non-empty strings')

        applicability = item.get('applicability')
        if not isinstance(applicability, dict) or applicability.get('state') not in APPLICABILITY:
            errors.append(f'{label}: invalid applicability state')
        elif applicability.get('state') == 'conditional' and not str(applicability.get('condition') or '').strip():
            errors.append(f'{label}: conditional applicability needs a condition')

        upstream = item.get('upstream') or {}
        if not isinstance(upstream, dict):
            errors.append(f'{label}: upstream must be an object')
        else:
            for field in ('edition', 'module', 'level'):
                if field not in upstream:
                    errors.append(f'{label}: upstream missing {field}')

        evidence = item.get('evidence') or {}
        if not isinstance(evidence, dict):
            errors.append(f'{label}: evidence must be an object')
            continue
        method = evidence.get('method')
        outcome = evidence.get('outcome')
        independence = evidence.get('independence')
        if method not in METHODS:
            errors.append(f'{label}: invalid evidence method {method!r}')
        if outcome not in OUTCOMES:
            errors.append(f'{label}: invalid evidence outcome {outcome!r}')
        if independence not in INDEPENDENCE:
            errors.append(f'{label}: invalid independence {independence!r}')
        if method in METHOD_INDEPENDENCE and independence not in METHOD_INDEPENDENCE[method]:
            errors.append(f'{label}: method {method!r} and independence {independence!r} disagree')
        if not isinstance(evidence.get('limitations'), list) or not evidence.get('limitations'):
            errors.append(f'{label}: evidence needs limitations')
        if outcome == 'pass':
            if not evidence.get('evidence_reference'):
                errors.append(f'{label}: a pass needs an evidence reference')
            if method == 'none':
                errors.append(f'{label}: a pass cannot use method none')
            if not evidence.get('evaluated_on') or not _is_date(evidence.get('evaluated_on')):
                errors.append(f'{label}: a pass needs a real evaluated_on date')
        if evidence.get('known_failures') and outcome == 'pass':
            errors.append(f'{label}: a pass hides a known failure')
        if outcome == 'pass' and applicability.get('state') == 'not-applicable':
            errors.append(f'{label}: a pass cannot be recorded when applicability is not-applicable')
        if outcome == 'justified-non-applicability' and applicability.get('state') != 'not-applicable':
            errors.append(f'{label}: justified-non-applicability needs applicability not-applicable')
        if applicability.get('state') == 'not-applicable' and outcome != 'justified-non-applicability':
            errors.append(f'{label}: a not-applicable row needs justified-non-applicability outcome')
        ref = evidence.get('evidence_reference')
        if ref:
            file_part = str(ref).split('#', 1)[0]
            target = (root / file_part).resolve()
            try:
                inside = target.is_relative_to(root.resolve())
            except AttributeError:
                inside = root.resolve() == target or root.resolve() in target.parents
            if not inside or not target.is_file():
                errors.append(f'{label}: evidence reference does not resolve: {ref}')
        next_review = evidence.get('next_review')
        if next_review is not None and not _is_date(next_review):
            errors.append(f'{label}: next_review must be a date or null')
        if item.get('qualification') != 'not-qualified':
            errors.append(f'{label}: no supplier is qualified by this register')
        if evidence.get('known_failures') and not isinstance(evidence['known_failures'], list):
            errors.append(f'{label}: known_failures must be a list')

    manual = document.get('manual_checks')
    if not isinstance(manual, list) or len(manual) < 9:
        errors.append('GovStack procurement register needs the accessibility manual checks')
    else:
        mids = set()
        for check in manual:
            cid = check.get('id')
            if cid in mids:
                errors.append(f'duplicate manual check id: {cid}')
            mids.add(cid)
            if check.get('status') != 'not-run':
                errors.append(f'{cid}: manual check status must stay not-run')
            if not check.get('criteria') or not check.get('task'):
                errors.append(f'{cid}: manual check needs a task and criteria')
            script = str(check.get('script') or '').split('#')[0]
            if not (root / script).is_file():
                errors.append(f'{cid}: manual script file does not exist: {script}')

    counter = document.get('counterexample') or {}
    if not (counter.get('illustrative_only') is True
            and counter.get('qualification') == 'not-qualified'
            and counter.get('community_health_signal')
            and counter.get('privacy_or_access_control_outcome') == 'fail'):
        errors.append('counterexample must be fictional, strong community health, failed privacy/access control, and not-qualified')

    if catalogue is not None and catalogue.get('govstack_procurement') != document:
        errors.append('data/catalogue.json govstack_procurement is stale; run tools/build.py')
    return errors


def upstream_warning(item, changes):
    """Warning text for a row whose mappings cite removed upstream wording, or None."""
    for mapping_id in item['mapping_ids']:
        if mapping_id in changes:
            change, _ = changes[mapping_id]
            return (f"GovStack removed the section this row cites in version {change['published_version']} "
                    f"(checked {change['checked_at']}). Do not ask suppliers to show conformance to it. "
                    "The buyer question and acceptance steps are OCC proposals and do not depend on it.")
    return None


def render_markdown(document, mappings_document):
    changes = upstream_changes_by_mapping(mappings_document)
    lines = [
        '# GovStack procurement evidence — portable export', '',
        'Status: draft, checked ' + document['checked_at'] + '. Generated from '
        '[`data/govstack-procurement.json`](../../data/govstack-procurement.json).', '',
        document['note'], '',
        '**Aggregation.** ' + document['aggregation_rule'], '',
        '**Priority.** ' + document['priority_rule'], '',
        '**Community health.** ' + document['community_health_rule'], '',
        '## Evidence dimensions', '',
        'A record is read as separate columns: '
        + 'method = ' + ', '.join(document['evidence_dimensions']['method']) + '; '
        + 'outcome = ' + ', '.join(document['evidence_dimensions']['outcome']) + '; '
        + 'independence = ' + ', '.join(document['evidence_dimensions']['independence']) + '. '
        + document['evidence_dimensions']['note'], '',
        '## Rows', '',
    ]
    for item in document['items']:
        e = item['evidence']
        up = item['upstream']
        a = item['applicability']
        lines += [
            f"### {item['id']} — {item['title']}", '',
            f"- **Profile:** {item['profile']}",
            f"- **Patient need:** {item['patient_need']}",
            f"- **Requirement IDs:** {', '.join(item['requirement_ids'])}",
            f"- **Mapping IDs:** {', '.join(item['mapping_ids']) or 'none'}",
            f"- **Test case IDs:** {', '.join(item['test_case_ids']) or 'none — acceptance steps are a proposed test'}",
            *([f'- **Warning:** {upstream_warning(item, changes)}'] if upstream_warning(item, changes) else []),
            f"- **Upstream edition:** {up.get('edition') or 'not established'}",
            f"- **Upstream module:** {up.get('module') or 'not established'}",
            f"- **Upstream level:** {up.get('level') or 'not established'}",
            f"- **OCC addition:** {item['occ_addition']}",
            f"- **Applicability:** {a['state']}" + (f" — {a.get('condition')}" if a.get('condition') else ''),
            f"- **Buyer question:** {item['buyer_question']}",
            f"- **Supplier deliverable:** {item['supplier_deliverable']}",
            '- **Acceptance steps:** ' + '; '.join(item['acceptance_steps']),
            f"- **Expected result:** {item['expected_result']}",
            f"- **Evidence reference:** {e.get('evidence_reference') or 'none yet'}",
            f"- **Product/version tested:** {e.get('product_version_tested') or 'none — no supplier product tested'}",
            f"- **Method:** {e['method']}",
            f"- **Outcome:** {e['outcome']}",
            f"- **Independence:** {e['independence']}",
            f"- **Evaluated on:** {e.get('evaluated_on') or 'not evaluated'}",
            f"- **Evaluator relationship:** {e['evaluator_relationship']}",
            '- **Limitations:** ' + '; '.join(e['limitations']),
            f"- **Known failures:** {', '.join(e.get('known_failures') or []) or 'none recorded'}",
            f"- **Next review:** {e.get('next_review') or 'not set'}",
            f"- **Qualification:** {item['qualification']}", '',
        ]
    lines += ['## Manual accessibility checks', '',
              document.get('manual_check_criteria', ''), '',
              '| ID | Task | Candidate criteria | Status |', '| --- | --- | --- | --- |']
    for check in document['manual_checks']:
        lines.append(f"| {check['id']} | {check['task']} | {check['criteria']} | {check['status']} |")
    lines += ['', 'Scripts: [`docs/procurement/govstack-accessibility-manual-scripts.md`]'
              '(../../docs/procurement/govstack-accessibility-manual-scripts.md).', '',
              '## Fictional counterexample', '', document['counterexample']['explanation'], '',
              '## Qualified suppliers', '',
              'None. ' + ('No supplier is qualified by this register.' if document['no_supplier_qualified'] else '')]
    return '\n'.join(lines) + '\n'


def _load_defaults():
    document = json.loads((ROOT / 'data/govstack-procurement.json').read_text(encoding='utf-8'))
    requirements = json.loads((ROOT / 'data/requirements.json').read_text(encoding='utf-8'))['items']
    mappings = json.loads((ROOT / 'data/govstack-mappings.json').read_text(encoding='utf-8'))
    catalogue_path = ROOT / 'data/catalogue.json'
    catalogue = json.loads(catalogue_path.read_text(encoding='utf-8')) if catalogue_path.exists() else None
    return document, requirements, mappings, catalogue


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)
    document, requirements, mappings, catalogue = _load_defaults()
    errors = validate_govstack_procurement(
        document, requirements, mappings, root=ROOT,
        catalogue=catalogue if args.check else None)
    if errors:
        print(f'GovStack procurement evidence FAILED with {len(errors)} error(s):')
        for error in errors:
            print(' -', error)
        return 1
    if args.write:
        out = ROOT / 'demo/govstack-procurement/procurement-evidence.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_markdown(document, mappings), encoding='utf-8')
        print('Wrote', out.relative_to(ROOT))
    else:
        print(f'GovStack procurement evidence valid: {len(document["items"])} rows, '
              f'{len(document["manual_checks"])} manual checks, no supplier qualified.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
