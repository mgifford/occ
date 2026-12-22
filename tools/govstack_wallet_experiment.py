#!/usr/bin/env python3
"""Deterministic synthetic Wallet healthcare-credential decision experiment.

This is a bounded decision model over synthetic inputs. It does not implement a
wallet, cryptography, OpenID4VCI/OpenID4VP, ISO/IEC 18013-5, W3C VC, FHIR or a
trust network. It makes no wallet, clinical, accessibility or security claim.

Run:
    python3 tools/govstack_wallet_experiment.py
    python3 tools/govstack_wallet_experiment.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo' / 'govstack-wallet'
FIXTURES = DEMO / 'fixtures.json'
EVIDENCE = DEMO / 'evidence'
POLICY_VERSION = '1.0.0'
REPORT_DATE = '2026-12-22'


def _load(path=FIXTURES):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _when(value):
    return datetime.fromisoformat(str(value).replace('Z', '+00:00'))


def _status_observation(data, policy):
    return data.get('status_check') or {}


def _allowed(result_code):
    return result_code


def evaluate(input_data, policy):
    """Evaluate one synthetic input from its own fields, never from expectations."""
    now = _when(policy['fixed_clock'])
    limit = int(policy['freshness_interval_seconds'])
    denied, unknown = [], []

    if input_data.get('subject_id') != policy.get('synthetic_identifiers', {}).get('subject_id'):
        denied.append('subject-mismatch')

    authority = input_data.get('authority_period') or {}
    if authority.get('actor_id') != input_data.get('actor_id'):
        denied.append('authority-actor-mismatch')
    if authority.get('subject_id') != input_data.get('subject_id'):
        denied.append('authority-subject-mismatch')
    if authority.get('starts_at') and now < _when(authority['starts_at']):
        denied.append('authority-not-yet-active')
    if authority.get('ends_at') and now > _when(authority['ends_at']):
        denied.append('authority-period-ended')
    if input_data.get('purpose') not in (authority.get('purposes') or []):
        denied.append('purpose-not-authorised')
    requested = list(input_data.get('requested_claims') or [])
    if not requested or not set(requested).issubset(set(authority.get('claims') or [])):
        denied.append('claim-not-authorised')
    if input_data.get('desired_resource') != 'vaccination-status':
        denied.append('desired-resource-not-authorised')

    trust = input_data.get('issuer_trust')
    if trust == 'unknown':
        unknown.append('issuer-trust-unknown')
    elif trust != 'trusted':
        denied.append('issuer-not-trusted')

    credential = input_data.get('credential') or {}
    if credential.get('subject_id') != input_data.get('subject_id'):
        denied.append('credential-subject-mismatch')
    if credential.get('issuer_id') != input_data.get('issuer_id'):
        denied.append('issuer-credential-mismatch')
    if credential.get('issued_at') and now < _when(credential['issued_at']):
        denied.append('credential-not-yet-valid')
    if credential.get('expires_at') and now >= _when(credential['expires_at']):
        denied.append('credential-expired')

    status = input_data.get('status_check') or {}
    result = status.get('result')
    status_age = None
    if status.get('checked_at'):
        status_age = int((now - _when(status['checked_at'])).total_seconds())
    if result == 'revoked':
        denied.append('credential-revoked')
    elif result == 'suspended':
        denied.append('credential-suspended')
    elif result == 'unavailable':
        unknown.append('status-unavailable')
    elif result == 'valid':
        if not status.get('checked_at'):
            unknown.append('status-not-checked')
        elif status_age is None or status_age < 0:
            unknown.append('status-check-in-future')
        elif status_age > limit:
            unknown.append('stale-cached-status')
        if input_data.get('connection') == 'offline' and status.get('source') != 'cached':
            unknown.append('offline-without-cached-status')
    else:
        unknown.append('status-not-checked')

    if denied:
        decision, verification = 'deny', 'not-positive'
    elif unknown:
        decision, verification = 'unknown', 'unknown'
    else:
        decision, verification = 'permit-minimum-disclosure', 'positive'
    if decision == 'permit-minimum-disclosure':
        reasons = ['authorised-minimum-disclosure']
        if input_data.get('channel') in ('paper', 'assisted'):
            reasons.append('assisted-or-paper-route-equivalent')
        fields = sorted(set(requested))
        if input_data.get('channel') in ('paper', 'assisted'):
            fallback = 'Use this assisted or paper route with the same minimum-claim scope; no smartphone or QR code is required.'
        else:
            fallback = 'No fallback is required for this case.'
    elif decision == 'unknown':
        reasons = list(dict.fromkeys(unknown))
        fields = []
        fallback = 'Offer the assisted route; an unknown result is not an exclusion from care or school.'
    else:
        reasons = list(dict.fromkeys(denied + unknown))
        fields = []
        fallback = 'Offer the assisted route for a lawful request; this result is not an exclusion from care or school.'
    return {
        'decision': decision,
        'verification': verification,
        'reasons': reasons,
        'fields_actually_disclosed': fields,
        'fallback': fallback,
        'status_age_seconds': status_age,
        'freshness_limit_seconds': limit,
    }


def compare_expected(case, observation):
    """Return differences; an extra disclosed field is a failure."""
    expected = case.get('expected') or {}
    errors = []
    for field in ('decision', 'verification'):
        if expected.get(field) != observation.get(field):
            errors.append(f'{field}: expected {expected.get(field)!r}, got {observation.get(field)!r}')
    want = set(expected.get('fields_actually_disclosed') or [])
    got = set(observation.get('fields_actually_disclosed') or [])
    if got - want:
        errors.append('extra field disclosed: ' + ', '.join(sorted(got - want)))
    if want - got:
        errors.append('expected field not disclosed: ' + ', '.join(sorted(want - got)))
    for code in expected.get('reasons_include') or []:
        if code not in (observation.get('reasons') or []):
            errors.append(f'missing expected reason: {code}')
    if expected.get('fallback_required') and not observation.get('fallback'):
        errors.append('expected fallback is absent')
    return errors


def run_experiment(write=False):
    fixtures = _load()
    policy = {
        'fixed_clock': fixtures['fixed_clock'],
        'freshness_interval_seconds': fixtures['freshness_rule']['freshness_interval_seconds'],
        'synthetic_identifiers': fixtures['synthetic_identifiers'],
    }
    outcomes = []
    for case in fixtures['cases']:
        observation = evaluate(case['input'], policy)
        differences = compare_expected(case, observation)
        outcomes.append({
            'case_id': case['id'],
            'label': case['label'],
            'journey_refs': case['journey_refs'],
            'mapping_refs': case['mapping_refs'],
            'gap_refs': case['gap_refs'],
            'expected_result': case['expected_result'],
            'expected': case['expected'],
            'observation': observation,
            'matches_expected': not differences,
            'differences': differences,
            'evidence_ref': f'demo/govstack-wallet/fixtures.json#{case["id"]}',
            'simulation_scope': 'Synthetic decision model only; no wallet, cryptographic, clinical, accessibility or trust-network validation.',
        })
    by_decision = {}
    for outcome in outcomes:
        decision = outcome['observation']['decision']
        by_decision[decision] = by_decision.get(decision, 0) + 1
    # A deliberately malformed observation must fail on its extra field.
    control = {
        'name': 'deliberate-extra-field-is-rejected',
        'description': 'Adding batch_lot to the first case disclosure must fail an exact-field check.',
        'failure': None,
    }
    if outcomes:
        bad = dict(outcomes[0]['observation'])
        bad['fields_actually_disclosed'] = sorted(
            set(bad['fields_actually_disclosed']) | {'batch_lot'})
        control_errors = compare_expected(fixtures['cases'][0], bad)
        control['failure'] = control_errors[0] if control_errors else None
    control['rejected'] = bool(control['failure'])
    report = {
        'schema_version': '1.0',
        'report_id': 'synthetic-govstack-wallet-decision-2026-12-22',
        'status': 'executed-synthetic-simulation',
        'generated_at': REPORT_DATE,
        'synthetic_only': True,
        'clinical_validation_claimed': False,
        'wallet_validation_claimed': False,
        'accessibility_validation_claimed': False,
        'trust_network_validation_claimed': False,
        'production_readiness': 'not_assessed',
        'fixture_file_sha256': hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
        'policy_version': POLICY_VERSION,
        'policy': {
            'fixed_clock': fixtures['fixed_clock'],
            'freshness_rule': fixtures['freshness_rule'],
        },
        'shared_identifiers': fixtures['synthetic_identifiers'],
        'summary': {
            'cases': len(outcomes),
            'passed': sum(1 for x in outcomes if x['matches_expected']),
            'by_decision': dict(sorted(by_decision.items())),
            'extra_field_control_rejected': control['rejected'],
        },
        'controls': [control],
        'cases': outcomes,
        'limitations': [
            'Synthetic fixture and local decision logic only. No wallet, credential, issuer, verifier, trust network, clinical record, phone, QR code or assisted service was exercised.',
            'The freshness interval and its inclusive boundary are illustrative for this simulation; they are not a clinical, legal or vendor policy.',
            'The evaluator checks a local authority period, purpose, claim scope and trust flag. It does not evaluate guardianship law, consent, capacity, identity proofing, cryptographic validity or revocation propagation.',
            'Accessibility is represented only as an alternate channel choice. No keyboard, screen-reader, language, paper or assisted-service test was executed.',
            'Unknown is an explicit outcome and never an automatic exclusion from care or school. The evaluator does not decide eligibility.',
            'The report never includes a full clinical history or field values. It records claim names and decision metadata only.',
        ],
        'not_demonstrated': [
            'Wallet implementation or conformance',
            'Cryptographic trust, issuer signature or status-list validation',
            'Clinical or clinical-safety validation',
            'Accessibility or assistive-technology conformance',
            'Real identity, guardianship, consent or legal authority',
            'A trust network, production readiness or independent reproduction',
        ],
    }
    if write:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / 'wallet-decision-report.json').write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        (EVIDENCE / 'wallet-decision-report.md').write_text(
            render_markdown(report), encoding='utf-8')
    return report


def render_markdown(report):
    rows = '\n'.join(
        f"| {x['case_id']} | {x['label']} | {', '.join(x['gap_refs']) or '—'} | "
        f"{x['observation']['decision']} | {x['observation']['verification']} | "
        + ', '.join(x['observation']['fields_actually_disclosed'] or [])
        + f" | {'yes' if x['matches_expected'] else 'no'} |"
        for x in report['cases'])
    return f'''# Synthetic Wallet immunization decision simulation

Status: executed synthetic simulation, {report['generated_at']}. Not a wallet, clinical,
accessibility or trust-network validation.

- Synthetic only: **{str(report['synthetic_only']).lower()}**
- Clinical validation claimed: **{str(report['clinical_validation_claimed']).lower()}**
- Wallet validation claimed: **{str(report['wallet_validation_claimed']).lower()}**
- Accessibility validation claimed: **{str(report['accessibility_validation_claimed']).lower()}**
- Trust-network validation claimed: **{str(report['trust_network_validation_claimed']).lower()}**
- Fixture SHA-256: `{report['fixture_file_sha256']}`
- Policy version: `{report['policy_version']}`

## What was tested

The runner applied a deterministic decision model to 16 synthetic inputs. It used the fixed clock
`{report['policy']['fixed_clock']}` and an illustrative freshness interval of
{report['policy']['freshness_rule']['freshness_interval_seconds']} seconds. Exactly at the limit is
fresh; one second after it is stale and becomes unknown. The result is {report['summary']['passed']}
of {report['summary']['cases']} cases matching their expectations.

| Case | Input | Gap links | Decision | Verification | Fields actually disclosed | Pass |
| --- | --- | --- | --- | --- | --- | --- |
{rows}

## What is not demonstrated

{chr(10).join('- ' + x for x in report['not_demonstrated'])}

## Limitations

{chr(10).join('- ' + x for x in report['limitations'])}

The machine-readable result is `wallet-decision-report.json`; the input and expected results are
`../fixtures.json`. The local command is `python3 tools/govstack_wallet_experiment.py`.
'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='recompute in memory and fail if committed evidence is stale')
    args = parser.parse_args(argv)
    if args.check:
        report = run_experiment(write=False)
        current = json.loads((EVIDENCE / 'wallet-decision-report.json').read_text(encoding='utf-8'))
        if current != report:
            print('Committed Wallet evidence differs from a fresh run; run the writer.', file=sys.stderr)
            return 1
        print(json.dumps(report['summary'], indent=2))
        return 0
    report = run_experiment(write=True)
    print(json.dumps(report['summary'], indent=2))
    return 0 if all(case['matches_expected'] for case in report['cases']) else 1


if __name__ == '__main__':
    raise SystemExit(main())
