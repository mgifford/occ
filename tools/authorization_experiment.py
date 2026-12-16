#!/usr/bin/env python3
"""Bounded synthetic authorization-continuity experiment.

Standard-library only. It evaluates a small deterministic policy model over
synthetic patient, institution, record, grant, token, subscription and delegation
fixtures. It is not a clinical system, identity provider, FHIR server or legal
analysis, and makes no conformance, production-readiness or clinical claim.

Run:
    python3 tools/authorization_experiment.py
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo' / 'authorization'
FIXTURES = DEMO / 'fixtures.json'
EVIDENCE = DEMO / 'evidence'
POLICY_VERSION = '1.0.0'
REPORT_DATE = '2026-12-16'


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def as_date(value):
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value), '%Y-%m-%d').date()


def selected(fixtures, key, ident):
    for item in fixtures.get(key, []):
        if item.get('id') == ident:
            return item
    return None


def relationship_for(fixtures, institution_id, patient_id, as_of):
    for rel in fixtures.get('relationships', []):
        if rel['institution_id'] != institution_id or rel['patient_id'] != patient_id:
            continue
        if as_date(rel['started_at']) <= as_of <= (as_date(rel['ended_at']) or date.max):
            if rel.get('status') == 'active' or (rel.get('status') == 'ended' and as_date(rel['ended_at']) >= as_of):
                return rel
    return None


def any_relationship_for(fixtures, institution_id, patient_id):
    return [r for r in fixtures.get('relationships', [])
            if r['institution_id'] == institution_id and r['patient_id'] == patient_id]


def grant_matches(grant, request, fixtures, as_of):
    if grant.get('recipient') != request['requester']:
        return False
    if grant.get('purpose') != request.get('purpose'):
        return False
    if request.get('operation') not in grant.get('operations', []):
        return False
    info = set(request.get('information_scope') or [])
    allowed = set(grant.get('information_scope') or [])
    if not info.issubset(allowed) and 'own-authored-records' not in allowed:
        return False
    start = as_date(grant.get('starts_at'))
    if start and as_of < start:
        return False
    end = as_date(grant.get('expires_at'))
    if end and as_of > end:
        return False
    if grant.get('status') != 'active':
        return False
    conditions = grant.get('conditions') or {}
    if conditions.get('active_care_relationship') and not relationship_for(
            fixtures, request['requester'], request['patient_id'], as_of):
        return False
    return True


def evaluate(request, fixtures, as_of_value):
    """Evaluate one synthetic access request. Deny reasons are first-class outcomes."""
    as_of = as_date(as_of_value)
    patient = fixtures['patient']['id']
    reasons = []
    token = selected(fixtures, 'tokens', request.get('token_id'))
    grant = None

    if request.get('patient_id') != patient:
        reasons.append('wrong-patient-identity')
    if request.get('record_ids'):
        for rid in request['record_ids']:
            record = selected(fixtures, 'records', rid)
            if not record or record.get('patient_id') != patient:
                reasons.append('wrong-patient-identity')
                break
    if request.get('policy_service_available') is False:
        reasons.append('policy-service-unavailable')
    if request.get('emergency'):
        allowed_conditions = set(fixtures.get('emergency_rules', {}).get('permitted_conditions', []))
        if request.get('emergency_condition') not in allowed_conditions:
            reasons.append('emergency-outside-permitted-conditions')
    if request.get('subscription_id'):
        sub = selected(fixtures, 'subscriptions', request['subscription_id'])
        if not sub or sub.get('subscriber') != request['requester']:
            reasons.append('unauthorised-subscription')
        else:
            end = as_date(sub.get('ends_at'))
            if sub.get('status') != 'active' or (end and as_of > end):
                reasons.append('terminated-subscription')
    if request.get('on_behalf_of'):
        delegation = selected(fixtures, 'delegations', request.get('delegation_id'))
        authority_ok = False
        if delegation:
            authority = delegation.get('authority_type')
            allowed_authority = {
                'view': {'read'},
                'manage-appointments': {'read'},
                'healthcare-decisions': {'read', 'write'},
                'grant-access': {'read', 'grant'},
                'emergency-action': {'read', 'emergency'},
            }
            authority_ok = request.get('operation') in allowed_authority.get(authority, set())
            authority_ok = authority_ok and delegation.get('status') == 'active'
            authority_ok = authority_ok and delegation.get('delegator') == patient
            authority_ok = authority_ok and delegation.get('delegate') == request.get('requester_identity')
            authority_ok = authority_ok and delegation.get('recipient') == request['requester']
            authority_ok = authority_ok and as_date(delegation['starts_at']) <= as_of <= (as_date(delegation.get('expires_at')) or date.max)
            authority_ok = authority_ok and set(request.get('information_scope') or []).issubset(set(delegation.get('information_scope') or []))
        if not authority_ok:
            reasons.append('unauthorised-delegation')

    if not token:
        reasons.append('missing-token')
    else:
        if token.get('recipient') != request['requester']:
            reasons.append('token-recipient-mismatch')
        if token.get('status') == 'compromised':
            reasons.append('compromised-credentials')
        if request.get('offline') and token.get('cached'):
            prior = any_relationship_for(fixtures, request['requester'], patient)
            ended = [as_date(r.get('ended_at')) for r in prior if r.get('ended_at')]
            grace_hours = fixtures.get('offline_policy', {}).get('proposed_maximum_offline_grace_hours', 24)
            if ended and as_of > max(ended) + timedelta(hours=grace_hours):
                reasons.append('offline-revocation-window-expired')
        if token.get('status') == 'revoked':
            if request.get('cached_copy'):
                reasons.append('stale-access-token')
            else:
                reasons.append('revoked-access-token')
        expires = as_date(token.get('expires_at'))
        if expires and as_of > expires:
            reasons.append('expired-access-token')
        if as_date(token.get('issued_at')) > as_of:
            reasons.append('token-not-yet-valid')
        grant = selected(fixtures, 'grants', token.get('grant_id'))

    # Deny overrides permit. Report a conflict when matching permit and deny grants both exist.
    matches = [g for g in fixtures.get('grants', []) if grant_matches(g, request, fixtures, as_of)]
    decisions = {g.get('decision') for g in matches}
    if 'permit' in decisions and 'deny' in decisions:
        reasons.append('conflicting-authorization-policies')

    if grant:
        conditions = grant.get('conditions') or {}
        if request.get('purpose') == 'onward-disclosure' and conditions.get('onward_disclosure') == 'restricted':
            reasons.append('unauthorised-onward-disclosure')
        if grant.get('purpose') != request.get('purpose') and request.get('purpose') != 'onward-disclosure':
            reasons.append('purpose-mismatch')
        if request.get('operation') not in grant.get('operations', []):
            reasons.append('operation-not-permitted')
        if grant.get('status') == 'revoked':
            reasons.append('revoked-authorization')
        if grant.get('decision') == 'deny':
            reasons.append('explicit-deny')
        expires = as_date(grant.get('expires_at'))
        if expires and as_of > expires:
            reasons.append('expired-authorization')
        if as_date(grant.get('starts_at')) > as_of:
            reasons.append('authorization-not-yet-active')
        if conditions.get('active_care_relationship') and not relationship_for(
                fixtures, request['requester'], request['patient_id'], as_of):
            reasons.append('no-active-care-relationship')
        if conditions.get('retention_only'):
            rels = [r for r in any_relationship_for(fixtures, request['requester'], patient) if r.get('ended_at')]
            ended = max(as_date(r['ended_at']) for r in rels) if rels else None
            owned = all((selected(fixtures, 'records', rid) or {}).get('authored_by') == request['requester']
                        for rid in request.get('record_ids') or [])
            timely = bool(ended) and all(as_date((selected(fixtures, 'records', rid) or {}).get('created_at')) <= ended
                                         for rid in request.get('record_ids') or [])
            if not owned or not timely:
                reasons.append('retention-scope-violation')
        allowed_scope = set(grant.get('information_scope') or [])
        requested_scope = set(request.get('information_scope') or [])
        if 'own-authored-records' not in allowed_scope and not requested_scope.issubset(allowed_scope):
            reasons.append('excessively-broad-request')
        for rid in request.get('record_ids') or []:
            record = selected(fixtures, 'records', rid)
            if not record:
                reasons.append('unknown-record')
                continue
            if 'own-authored-records' not in allowed_scope and not set(record.get('information_scope') or []).issubset(allowed_scope):
                reasons.append('record-outside-authorized-scope')
            if record.get('authored_by') != request['requester'] and conditions.get('retention_only'):
                reasons.append('retention-scope-violation')
    elif token:
        reasons.append('no-matching-authorization')

    if grant and not matches:
        reasons.append('no-matching-authorization')

    reasons = sorted(set(reasons))
    allowed = not reasons
    return {
        'request_id': request['id'],
        'as_of': as_of.isoformat(),
        'requester': request['requester'],
        'requester_identity': request.get('requester_identity'),
        'patient_id': request.get('patient_id'),
        'operation': request.get('operation'),
        'purpose': request.get('purpose'),
        'information_scope': request.get('information_scope', []),
        'record_ids': request.get('record_ids', []),
        'token_id': request.get('token_id'),
        'grant_id': grant.get('id') if grant else None,
        'allowed': allowed,
        'reasons': reasons,
        'decision': 'permit' if allowed else 'deny',
        'synthetic_only': True,
    }


def patient_view(fixtures, decisions, as_of_value):
    """Return a patient-facing view of current grants and available access history. No secrets."""
    as_of = as_date(as_of_value)
    grants = []
    for grant in fixtures.get('grants', []):
        if grant['patient_id'] != fixtures['patient']['id'] or grant.get('status') != 'active':
            continue
        end = as_date(grant.get('expires_at'))
        if end and as_of > end:
            continue
        grants.append({
            'grant_id': grant['id'],
            'who': grant['recipient'],
            'why': grant['purpose'],
            'what': grant['information_scope'],
            'operations': grant['operations'],
            'starts_at': grant['starts_at'],
            'expires_at': grant.get('expires_at'),
            'retention_only': bool((grant.get('conditions') or {}).get('retention_only')),
        })
    history = [{
        'request_id': d['request_id'],
        'as_of': d['as_of'],
        'who': d['requester'],
        'why': d['purpose'],
        'what': d['information_scope'],
        'operation': d['operation'],
        'outcome': d['decision'],
        'reasons': d['reasons'],
    } for d in decisions]
    return {
        'patient_id': fixtures['patient']['id'],
        'note': 'Synthetic patient view. It shows current grants and the access decisions made in this experiment only; it is not a complete institutional audit trail.',
        'current_grants': grants,
        'access_history': history,
        'limits': [
            'Previously disclosed copies cannot be recalled by this model.',
            'Historical retention records remain held by the former provider under its legal obligations.',
            'No real identity, consent, clinical system or legal process was tested.',
        ],
    }


def build_requests():
    return {
        'positive_path': [
            {'id': 'seq-1-b-retrieves-history', 'as_of': '2026-07-16', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications', 'allergies'], 'record_ids': ['rec-a-1'], 'token_id': 'token-b-valid'},
            {'id': 'seq-3-a-attempts-new-record', 'as_of': '2026-08-01', 'requester': 'institution-a', 'requester_identity': 'clinician-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-a-stale'},
            {'id': 'seq-4-a-retains-own-history', 'as_of': '2026-08-01', 'requester': 'institution-a', 'requester_identity': 'records-team-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'retention', 'information_scope': ['own-authored-records'], 'record_ids': ['rec-a-1'], 'token_id': 'token-a-retention'},
            {'id': 'seq-5-c-specialist-access', 'as_of': '2026-09-15', 'requester': 'institution-c', 'requester_identity': 'clinician-c', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'specialist-treatment', 'information_scope': ['allergies'], 'record_ids': ['rec-a-1'], 'token_id': 'token-c-valid'},
            {'id': 'seq-6-c-access-expired', 'as_of': '2026-10-05', 'requester': 'institution-c', 'requester_identity': 'clinician-c', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'specialist-treatment', 'information_scope': ['allergies'], 'record_ids': ['rec-a-1'], 'token_id': 'token-c-valid'},
        ],
        'negative_cases': [
            {'case_id': 'expired-authorization', 'description': 'An expired access token is presented.', 'request': {'id': 'neg-expired', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-expired'}, 'expected_reason': 'expired-access-token'},
            {'case_id': 'revoked-authorization', 'description': 'A revoked token is presented for access.', 'request': {'id': 'neg-revoked', 'as_of': '2026-07-10', 'requester': 'institution-a', 'requester_identity': 'clinician-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-a-1'], 'token_id': 'token-a-stale'}, 'expected_reason': 'revoked-access-token'},
            {'case_id': 'incorrect-patient-identity', 'description': 'The request names a different patient.', 'request': {'id': 'neg-wrong-patient', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-999', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid'}, 'expected_reason': 'wrong-patient-identity'},
            {'case_id': 'unrelated-care-provider', 'description': 'An institution with no care relationship requests access.', 'request': {'id': 'neg-unrelated', 'as_of': '2026-08-01', 'requester': 'institution-d', 'requester_identity': 'clinician-d', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-a-1'], 'token_id': 'token-d-unrelated'}, 'expected_reason': 'no-active-care-relationship'},
            {'case_id': 'excessively-broad-request', 'description': 'A request includes information outside the granted scope.', 'request': {'id': 'neg-broad', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications', 'genomics'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid'}, 'expected_reason': 'excessively-broad-request'},
            {'case_id': 'unauthorised-onward-disclosure', 'description': 'A provider attempts to onward-disclose under a restricted grant.', 'request': {'id': 'neg-onward', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'onward-disclosure', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid'}, 'expected_reason': 'unauthorised-onward-disclosure'},
            {'case_id': 'stale-access-token', 'description': 'A cached token that predates revocation is retained by a client.', 'request': {'id': 'neg-stale-token', 'as_of': '2026-07-10', 'requester': 'institution-a', 'requester_identity': 'clinician-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-a-1'], 'token_id': 'token-a-stale', 'cached_copy': True}, 'expected_reason': 'stale-access-token'},
            {'case_id': 'terminated-subscription', 'description': 'A terminated subscription is used to request updates.', 'request': {'id': 'neg-subscription', 'as_of': '2026-08-01', 'requester': 'institution-a', 'requester_identity': 'records-team-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'retention', 'information_scope': ['own-authored-records'], 'record_ids': ['rec-a-1'], 'token_id': 'token-a-retention', 'subscription_id': 'sub-a-updates'}, 'expected_reason': 'terminated-subscription'},
            {'case_id': 'compromised-credentials', 'description': 'A credential reported compromised cannot be used.', 'request': {'id': 'neg-compromised', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-compromised'}, 'expected_reason': 'compromised-credentials'},
            {'case_id': 'unauthorised-delegation', 'description': 'A delegate whose authority does not include this operation attempts access.', 'request': {'id': 'neg-delegation', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'synthetic-representative-003', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid', 'on_behalf_of': 'synthetic-patient-001', 'delegation_id': 'delegation-appointments-only'}, 'expected_reason': 'unauthorised-delegation'},
            {'case_id': 'conflicting-authorization-policies', 'description': 'Permit and deny policies both match the same request.', 'request': {'id': 'neg-conflict', 'as_of': '2026-08-05', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['mental-health'], 'record_ids': ['rec-b-2'], 'token_id': 'token-b-conflict'}, 'expected_reason': 'conflicting-authorization-policies'},
            {'case_id': 'unavailable-policy-service', 'description': 'The policy service is unavailable for a routine request.', 'request': {'id': 'neg-policy-down', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clinician-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid', 'policy_service_available': False}, 'expected_reason': 'policy-service-unavailable'},
            {'case_id': 'offline-sync-following-revocation', 'description': 'A disconnected device retains a cached token past the proposed offline grace window.', 'request': {'id': 'neg-offline', 'as_of': '2026-07-10', 'requester': 'institution-a', 'requester_identity': 'clinician-a', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-a-1'], 'token_id': 'token-a-stale', 'cached_copy': True, 'offline': True}, 'expected_reason': 'offline-revocation-window-expired'},
            {'case_id': 'emergency-access-outside-conditions', 'description': 'An emergency flag is used for an administrative query.', 'request': {'id': 'neg-emergency', 'as_of': '2026-08-01', 'requester': 'institution-b', 'requester_identity': 'clerk-b', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'ongoing-treatment', 'information_scope': ['medications'], 'record_ids': ['rec-b-1'], 'token_id': 'token-b-valid', 'emergency': True, 'emergency_condition': 'administrative-query'}, 'expected_reason': 'emergency-outside-permitted-conditions'},
            {'case_id': 'secondary-use-not-authorized', 'description': 'Clinical access is not permission to reuse information for model training.', 'request': {'id': 'neg-secondary-use', 'as_of': '2026-08-01', 'requester': 'institution-a', 'requester_identity': 'analytics-team', 'patient_id': 'synthetic-patient-001', 'operation': 'read', 'purpose': 'model-training', 'information_scope': ['analytics'], 'record_ids': ['rec-a-derived'], 'token_id': 'token-secondary-use'}, 'expected_reason': 'explicit-deny'},
        ],
    }


def run_experiment(write=True):
    fixtures = load_json(FIXTURES)
    requests = build_requests()
    decisions = []
    sequence = []
    for req in requests['positive_path']:
        result = evaluate(req, fixtures, req['as_of'])
        decisions.append(result)
        sequence.append({
            'request_id': req['id'], 'as_of': req['as_of'], 'requester': req['requester'],
            'purpose': req['purpose'], 'record_ids': req.get('record_ids', []),
            'decision': result['decision'], 'reasons': result['reasons'],
        })
    negative_results = []
    for case in requests['negative_cases']:
        req = case['request']
        result = evaluate(req, fixtures, req['as_of'])
        decisions.append(result)
        negative_results.append({
            'case_id': case['case_id'], 'description': case['description'],
            'request_id': req['id'], 'decision': result['decision'], 'reasons': result['reasons'],
            'expected_denied': True, 'expected_reason': case['expected_reason'],
            'passed': (not result['allowed']) and case['expected_reason'] in result['reasons'],
            'simulation_scope': 'Deterministic local policy evaluation with synthetic fixtures; not a deployed identity, clinical or legal system.',
        })
    view = patient_view(fixtures, decisions, '2026-10-05')
    by_reason = {}
    for d in decisions:
        for reason in d['reasons']:
            by_reason[reason] = by_reason.get(reason, 0) + 1
    allowed = [d for d in decisions if d['allowed']]
    denied = [d for d in decisions if not d['allowed']]
    report = {
        'schema_version': '1.0',
        'report_id': 'synthetic-authorization-continuity-2026-12-16',
        'status': 'executed-synthetic-experiment',
        'generated_at': REPORT_DATE,
        'synthetic_only': True,
        'clinical_validation_claimed': False,
        'production_readiness': 'not_assessed',
        'fixture_file_sha256': hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
        'policy_engine_version': POLICY_VERSION,
        'tool_and_dependency_versions': {'python': platform.python_version(), 'stdlib_only': True, 'policy_engine': POLICY_VERSION},
        'summary': {
            'requests': len(decisions),
            'allowed': len(allowed),
            'denied': len(denied),
            'by_reason': dict(sorted(by_reason.items())),
            'sequence_completed': True,
            'positive_path_allowed': all(d['allowed'] for d in decisions[:len(requests['positive_path'])] if d['request_id'] in ('seq-1-b-retrieves-history', 'seq-4-a-retains-own-history', 'seq-5-c-specialist-access')),
            'negative_cases_total': len(negative_results),
            'negative_cases_passed': sum(1 for x in negative_results if x['passed']),
            'negative_cases_all_passed': all(x['passed'] for x in negative_results),
            'unresolved_test_requirements': [],
        },
        'sequence': sequence,
        'decisions': decisions,
        'negative_case_results': negative_results,
        'patient_view': view,
        'limitations': [
            'Synthetic fixture and local policy evaluator only; no identity provider, FHIR server, openEHR repository, network or clinical workflow was exercised.',
            'The evaluator is a demonstration of separable decisions, not a reference consent or authorization standard.',
            'Revocation and offline bounds are proposed targets; no production guarantee is claimed.',
            'A missing care relationship and a revoked token are distinct reasons but both can be present; the evaluator reports all reasons it finds.',
            'Previously disclosed copies, backups and derived datasets cannot be recalled by this model.',
            'Legal authority, guardianship, capacity and cross-border agreements were not reviewed.',
            'No patient, caregiver or clinician was involved in designing or evaluating this experiment.',
        ],
        'not_demonstrated': [
            'Clinical validation or clinical safety',
            'Production readiness or scale',
            'FHIR, SMART, openEHR or IHE conformance',
            'Real identity or patient matching',
            'Cross-organisation deployment or live policy propagation',
            'Accessibility of any real patient-facing interface',
        ],
    }
    if write:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / 'authorization-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        (EVIDENCE / 'authorization-report.md').write_text(render_markdown(report), encoding='utf-8')
    return report


def render_markdown(report):
    rows = '\n'.join(
        f"| {x['case_id']} | {x['decision']} | {', '.join(x['reasons'])} | {'yes' if x['passed'] else 'no'} |"
        for x in report['negative_case_results'])
    seq_rows = '\n'.join(
        f"| {x['request_id']} | {x['as_of']} | {x['requester']} | {x['decision']} | {', '.join(x['reasons']) or '—'} |"
        for x in report['sequence'])
    return f'''# Synthetic authorization-continuity experiment

Status: executed synthetic experiment, {report['generated_at']}. This is not a clinical or production system.

- Synthetic only: **{str(report['synthetic_only']).lower()}**
- Clinical validation claimed: **{str(report['clinical_validation_claimed']).lower()}**
- Production readiness: **{report['production_readiness']}**
- Fixture SHA-256: `{report['fixture_file_sha256']}`
- Policy engine version: `{report['policy_engine_version']}`

## What was tested

A deterministic local policy evaluator processed synthetic patient, institution, record, grant, token,
subscription and delegation fixtures. The intended sequence was: A creates information; B establishes a
care relationship and retrieves history; B creates new information; A's previous authorization ends;
A is denied new information; C receives narrow specialist access; C's access expires; the patient
reviews available grants and access history.

Summary: {report['summary']['requests']} requests, {report['summary']['allowed']} permitted and
{report['summary']['denied']} denied. Negative cases passed: {report['summary']['negative_cases_passed']} of
{report['summary']['negative_cases_total']}.

## Sequence results

| Request | Date | Requester | Decision | Reasons |
| --- | --- | --- | --- | --- |
{seq_rows}

## Negative cases

| Case | Decision | Reasons | Passed |
| --- | --- | --- | --- |
{rows}

## What is not demonstrated

{chr(10).join('- ' + x for x in report['not_demonstrated'])}

## Limitations

{chr(10).join('- ' + x for x in report['limitations'])}

The machine-readable result is `authorization-report.json`; the specification is `../README.md`.
'''


if __name__ == '__main__':
    result = run_experiment()
    print(json.dumps(result['summary'], indent=2))
    if not result['summary']['negative_cases_all_passed']:
        sys.exit(1)
