#!/usr/bin/env python3
"""Deterministic transition planning from data/transitions.json.

The browser planner implements the same rules in assets/transition-planner.js.
This module exists so the shared rules can be tested and used to generate the
static fallback example. It never calls an external service and never asserts
clinical approval or production readiness.
"""
from copy import deepcopy


def _unique(items):
    out = []
    for item in items:
        if item not in out:
            out.append(item)
    return out


def matching_rules(rules, scenario):
    matched = []
    for rule in rules:
        if all(str(scenario.get(key, '')) in [str(v) for v in values]
               for key, values in (rule.get('when') or {}).items()):
            matched.append(rule)
    return matched


def build_plan(transitions, scenario, software_by_id=None):
    software_by_id = software_by_id or {}
    patterns = transitions.get('patterns', [])
    by_id = {p['id']: p for p in patterns}
    matched = matching_rules(transitions.get('planner_rules', []), scenario)
    selected = set()
    rationale = {}
    for rule in matched:
        for pid in rule.get('suggest', []):
            if pid in by_id:
                selected.add(pid)
                rationale.setdefault(pid, []).append(
                    {'rule_id': rule['id'], 'rationale': rule['rationale']})
    # Stable order: the order in the published pattern library.
    selected_ids = [p['id'] for p in patterns if p['id'] in selected]
    selected_patterns = [by_id[pid] for pid in selected_ids]

    candidate_software = []
    seen_software = set()
    for p in selected_patterns:
        for cs in p.get('candidate_software', []):
            sid = cs.get('software_id')
            if not sid or sid in seen_software:
                continue
            seen_software.add(sid)
            record = software_by_id.get(sid, {})
            migration = record.get('migration') or {}
            candidate_software.append({
                'project': sid,
                'name': record.get('name', sid),
                'role': cs.get('role'),
                'status': cs.get('status'),
                'licence': (record.get('licensing') or {}).get('classification', 'unknown'),
                'maturity': migration.get('maturity', 'unknown'),
                'evidence_date': migration.get('evidence_date'),
            })

    evidence = _unique(
        [e for p in selected_patterns for e in p.get('evidence_required', [])] +
        [d['id'] for d in transitions.get('assurance_dimensions', [])])
    prerequisites = _unique([x for p in selected_patterns for x in p.get('prerequisites', [])])
    risks = _unique([x for p in selected_patterns for x in p.get('clinical_and_operational_risks', [])])
    rollback = _unique([x for p in selected_patterns for x in p.get('rollback_considerations', [])])
    blocks = _unique([x for p in selected_patterns for x in p.get('building_blocks', [])])
    rq_ids = _unique([x for p in selected_patterns for x in p.get('research_question_ids', [])])
    package_ids = _unique([x for p in selected_patterns for x in p.get('procurement_packages', [])])
    packages_by_id = {p['id']: p for p in transitions.get('procurement_packages', [])}
    packages = [packages_by_id[pid] for pid in package_ids if pid in packages_by_id]
    procurement_deliverables = _unique([d for p in packages for d in p.get('deliverables', [])])

    condition = next((c for c in transitions.get('starting_conditions', [])
                      if c['id'] == scenario.get('source_type')), None)
    alternatives = [pid for pid in (condition or {}).get('candidate_patterns', [])
                    if pid not in selected and pid in by_id]
    source_type = scenario.get('source_type')
    if source_type == 'openehr_repository':
        authority = 'existing-openEHR-repository'
    elif source_type == 'fhir_native':
        authority = 'existing-fhir-system'
    else:
        authority = 'legacy'

    rq_by_id = {r['id']: r for r in transitions.get('research_questions', [])}
    unresolved = [{'id': rid, 'question': rq_by_id[rid]['question']}
                  for rid in rq_ids if rid in rq_by_id]

    known_limitations = [
        'This is a deterministic candidate plan, not clinical approval, procurement advice or a production-readiness assessment.',
        'Structural validation is not clinical correctness.',
        'Patterns and candidate software are proposed and have not been validated by OCC in a healthcare deployment.',
        'Clinical authority must be named explicitly and transfer approved by the accountable clinical owner.',
    ]
    if condition:
        known_limitations.extend(condition.get('considerations', []))

    return {
        'schema_version': '1.0',
        'status': 'proposed-not-tested',
        'generated_by': 'OCC deterministic transition planner (rules from data/transitions.json)',
        'scenario': deepcopy(scenario),
        'candidate_patterns': selected_ids,
        'pattern_rationale': {pid: rationale.get(pid, []) for pid in selected_ids},
        'alternative_patterns': alternatives,
        'prerequisites': prerequisites,
        'building_blocks': blocks,
        'candidate_software': candidate_software,
        'evidence_requirements': evidence,
        'clinical_authority': {
            'initial_authoritative_system': authority,
            'transfer_requires_approval': True,
            'explicit_owner_required': True,
            'note': 'The planner does not identify a named accountable clinician or approve a transfer.',
        },
        'production_readiness': 'not_assessed',
        'clinical_approval_claimed': False,
        'known_limitations': known_limitations,
        'clinical_risks': risks,
        'rollback_requirements': rollback,
        'procurement_packages': [{'id': p['id'], 'title': p['title']} for p in packages],
        'procurement_deliverables': procurement_deliverables,
        'exit_criteria': [
            'source_to_target_reconciliation_passed',
            'clinical_review_recorded',
            'clinical_authority_transfer_approved',
            'rollback_rehearsed',
            'accessibility_no_regression_verified',
            'historical_record_access_verified',
        ],
        'unresolved_research_questions': unresolved,
        'assurance_dimensions': transitions.get('assurance_dimensions', []),
        'readiness_checks': transitions.get('readiness_dimensions', []),
        'fixed_foundation': {
            'clinical_information': 'openEHR',
            'exchange': 'HL7 FHIR',
            'clinical_terminology': 'SNOMED CT (licensed editions; other code systems as required)',
        },
    }
