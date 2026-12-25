#!/usr/bin/env python3
"""Deterministic synthetic Document Management issued-certificate experiment.

This is a bounded decision and state model over synthetic fixtures. It is not a
Document Management service, wallet, cryptographic implementation or clinical
system. It makes no conformance, wallet, clinical, accessibility or trust-network
claim.

Run:
    python3 tools/govstack_document_experiment.py
    python3 tools/govstack_document_experiment.py --check
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo' / 'govstack-document-management'
FIXTURES = DEMO / 'fixtures.json'
EVIDENCE = DEMO / 'evidence'
POLICY_VERSION = '1.0.0'
REPORT_DATE = '2026-12-22'


def _load(path=FIXTURES):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _when(value):
    return datetime.fromisoformat(str(value).replace('Z', '+00:00'))


def _base(action):
    return {
        'action_id': action['id'], 'action': action['action'], 'at': action['at'],
        'decision': None, 'reasons': [], 'content_returned': False,
        'fields_returned': [], 'status_returned': None,
        'released_version_id': None, 'released_content_sha256': None,
        'released_at_utc': None, 'release_id': None,
        'new_version_id': None, 'superseded_version_id': None,
        'grant_status': None, 'new_release': None,
    }


def _deny(action, reasons):
    observation = _base(action)
    observation.update({'decision': 'deny', 'reasons': reasons, 'content_returned': False})
    return observation


def evaluate(action, state, fixtures):
    """Evaluate one action against the current synthetic state; never read expectations."""
    observation = _base(action)
    now = _when(action['at'])
    documents = state['documents']
    grants = state['grants']

    if action['action'] == 'status-check':
        document = documents.get(action.get('document_version_id'))
        reasons = []
        decision = 'status-only'
        if document is None:
            reasons.append('unknown-document')
            decision = 'deny'
        elif document.get('subject_id') != action.get('subject_id'):
            reasons.append('subject-mismatch')
            decision = 'deny'
        elif not action.get('claim_check_ref'):
            reasons.append('no-claim-check')
            decision = 'deny'
        elif action.get('channel') not in {'qr', 'file', 'paper', 'assisted'}:
            reasons.append('unsupported-channel')
            decision = 'deny'
        if decision == 'status-only':
            reasons = ['authorised-status-check']
            observation.update({
                'decision': decision, 'reasons': reasons,
                'fields_returned': ['issuance_status'],
                'status_returned': document['status'], 'content_returned': False,
            })
        else:
            observation.update({'decision': decision, 'reasons': reasons})
        return observation

    if action['action'] == 'read-clinical-record':
        return _deny(action, ['clinical-record-separate-authorization'])

    if action['action'] == 'release':
        document = documents.get(action.get('document_version_id'))
        grant = grants.get(action.get('grant_id')) if action.get('grant_id') else None
        reasons = []
        if document is None:
            reasons.append('unknown-document')
        elif document.get('subject_id') != action.get('subject_id'):
            reasons.append('subject-mismatch')
        if grant is None:
            reasons.append('no-matching-grant')
        else:
            if grant.get('requester_id') != action.get('actor_id'):
                reasons.append('requester-mismatch')
            if grant.get('subject_id') != action.get('subject_id'):
                reasons.append('subject-mismatch')
            if grant.get('version_id') != action.get('document_version_id'):
                reasons.append('document-version-mismatch')
            if grant.get('purpose') != action.get('purpose'):
                reasons.append('purpose-mismatch')
            if now < _when(grant['starts_at']):
                reasons.append('grant-not-yet-active')
            if now > _when(grant['expires_at']):
                reasons.append('grant-expired')
            if grant.get('status') == 'withdrawn':
                reasons.append('grant-withdrawn')
            elif grant.get('status') == 'revoked':
                reasons.append('grant-revoked')
            elif grant.get('status') != 'active':
                reasons.append('grant-not-active')
        if document is not None and document.get('status') == 'superseded':
            reasons.append('superseded-version-not-current')
        elif document is not None and document.get('status') != 'valid':
            reasons.append('document-not-valid')
        if reasons:
            reasons = list(dict.fromkeys(reasons))
            observation.update({'decision': 'deny', 'reasons': reasons, 'content_returned': False})
            return observation
        release_id = f'REL-{len(state["releases"]) + 1:04d}'
        release = {
            'release_id': release_id, 'action_id': action['id'],
            'requester_id': action['actor_id'], 'grant_ref': action['grant_id'],
            'released_at_utc': action['at'], 'document_version_id': document['version_id'],
        }
        state['releases'].append(release)
        observation.update({
            'decision': 'release', 'reasons': ['grant-valid'], 'content_returned': True,
            'released_version_id': document['version_id'],
            'released_content_sha256': document['content_sha256'],
            'released_at_utc': action['at'], 'release_id': release_id,
        })
        return observation

    if action['action'] == 'correct-document':
        old_id = action.get('document_version_id')
        new = copy.deepcopy(action.get('new_version') or {})
        old = documents.get(old_id)
        if old is None or new.get('version_id') in documents or not new.get('version_id'):
            return _deny(action, ['invalid-correction'])
        old['status'] = 'superseded'
        old['superseded_by'] = new['version_id']
        new['status'] = 'valid'
        new['supersedes'] = old_id
        documents[new['version_id']] = new
        observation.update({
            'decision': 'correction-recorded', 'reasons': ['correction-recorded'],
            'new_version_id': new['version_id'], 'superseded_version_id': old_id,
        })
        return observation

    if action['action'] == 'revoke-grant':
        grant = grants.get(action.get('grant_id'))
        if grant is None:
            return _deny(action, ['unknown-grant'])
        grant['status'] = 'revoked'
        grant['revoked_at'] = action['at']
        observation.update({
            'decision': 'grant-revoked', 'reasons': ['grant-revoked-recorded'],
            'grant_status': 'revoked',
        })
        return observation

    if action['action'] == 'retain-copy':
        prior = next((r for r in state['releases']
                      if r.get('requester_id') == action.get('actor_id')
                      and r.get('document_version_id') == action.get('document_version_id')), None)
        if prior is None:
            return _deny(action, ['no-prior-authorized-release'])
        if not any(c.get('holder_id') == action['actor_id']
                   and c.get('document_version_id') == action['document_version_id']
                   for c in state['retained_copies']):
            state['retained_copies'].append({
                'holder_id': action['actor_id'],
                'document_version_id': action['document_version_id'],
                'source_release_id': prior['release_id'],
                'recalled': False,
            })
        observation.update({
            'decision': 'retained-copy-allowed', 'reasons': ['previously-released-copy'],
            'new_release': False, 'content_returned': False,
        })
        return observation

    return _deny(action, ['unknown-action'])


def compare_expected(action, observation):
    """Compare one action's withheld expectation with its computed observation."""
    errors = []
    expected = action.get('expected') or {}
    for key, value in expected.items():
        if key == 'reasons_include':
            for reason in value:
                if reason not in (observation.get('reasons') or []):
                    errors.append(f'missing expected reason: {reason}')
            continue
        if key == 'fields_returned':
            if set(observation.get(key) or []) != set(value):
                errors.append(f'fields_returned: expected {value}, got {observation.get(key)}')
            continue
        if observation.get(key) != value:
            errors.append(f'{key}: expected {value!r}, got {observation.get(key)!r}')
    if observation.get('decision') == 'release' and not observation.get('content_returned'):
        errors.append('release decision without content')
    if observation.get('decision') != 'release' and observation.get('content_returned'):
        errors.append('non-release decision returned content')
    return errors


def report_errors(report, fixtures):
    """Check the release ledger and decisions, including wrong-version and denied-as-release."""
    errors = []
    action_by_id = {a['id']: a for a in fixtures['actions']}
    observations = {o['action_id']: o for o in report.get('cases', [])}
    releases = report.get('release_history') or []
    history_by_action = {}
    for release in releases:
        for field in ('release_id', 'requester_id', 'grant_ref', 'released_at_utc',
                      'document_version_id'):
            if not release.get(field):
                errors.append(f'release entry missing {field}: {release.get("release_id")}')
        history_by_action.setdefault(release.get('action_id'), []).append(release)
    for outcome in report.get('cases', []):
        action_id = outcome['action_id']
        action = action_by_id.get(action_id)
        if action is None:
            errors.append(f'unknown action in report: {action_id}')
            continue
        errors += [f'{action_id}: {e}' for e in compare_expected(action, outcome['observation'])]
        entries = history_by_action.get(action_id, [])
        if outcome['observation']['decision'] == 'release':
            if len(entries) != 1:
                errors.append(f'{action_id}: release decision must have exactly one history entry')
                continue
            entry = entries[0]
            if entry['document_version_id'] != outcome['observation']['released_version_id']:
                errors.append(f'{action_id}: release history version disagrees with observation')
            if entry['document_version_id'] != action.get('document_version_id'):
                errors.append(f'{action_id}: wrong version leaked into the release history')
            if entry['requester_id'] != action.get('actor_id'):
                errors.append(f'{action_id}: release history requester mismatch')
            if entry['grant_ref'] != action.get('grant_id'):
                errors.append(f'{action_id}: release history grant reference mismatch')
            if entry['released_at_utc'] != action.get('at'):
                errors.append(f'{action_id}: release history UTC timestamp mismatch')
        elif entries:
            errors.append(f'{action_id}: denied or non-release action is recorded as a release')
    for action_id in history_by_action:
        if action_id == 'initial-history':
            continue
        if action_id not in action_by_id:
            errors.append(f'release history has unknown action {action_id!r}')
    return errors


def _document_history(documents):
    by_series = {}
    for document in documents.values():
        by_series.setdefault(document['series_id'], []).append(document)
    out = []
    for series_id in sorted(by_series):
        items = sorted(by_series[series_id], key=lambda d: d.get('version', 0))
        out.append({
            'series_id': series_id,
            'versions': [{
                'version_id': d['version_id'], 'version': d.get('version'),
                'status': d.get('status'), 'issued_at': d.get('issued_at'),
                'superseded_by': d.get('superseded_by'), 'supersedes': d.get('supersedes'),
                'content_sha256': d.get('content_sha256'),
            } for d in items],
        })
    return out


def run_experiment(write=False):
    fixtures = _load()
    state = {
        'documents': {d['version_id']: copy.deepcopy(d) for d in fixtures['documents']},
        'grants': {g['id']: copy.deepcopy(g) for g in fixtures['grants']},
        'releases': [copy.deepcopy(r) for r in fixtures.get('initial_releases', [])],
        'retained_copies': [],
    }
    outcomes = []
    for action in fixtures['actions']:
        observation = evaluate(action, state, fixtures)
        differences = compare_expected(action, observation)
        outcomes.append({
            'action_id': action['id'], 'label': action['label'], 'action': action['action'],
            'at': action['at'], 'journey_refs': action['journey_refs'],
            'mapping_refs': action['mapping_refs'], 'gap_refs': action['gap_refs'],
            'expected_result': action['expected_result'], 'expected': action['expected'],
            'observation': observation, 'matches_expected': not differences,
            'differences': differences,
            'evidence_ref': f'demo/govstack-document-management/fixtures.json#{action["id"]}',
        })
    release_history = sorted(state['releases'],
                             key=lambda r: (r['released_at_utc'], r['release_id']))
    by_decision = {}
    for outcome in outcomes:
        d = outcome['observation']['decision']
        by_decision[d] = by_decision.get(d, 0) + 1
    report = {
        'schema_version': '1.0',
        'report_id': 'synthetic-govstack-document-management-2026-12-22',
        'status': 'executed-synthetic-simulation',
        'generated_at': REPORT_DATE,
        'synthetic_only': True,
        'clinical_validation_claimed': False,
        'wallet_validation_claimed': False,
        'document_management_validation_claimed': False,
        'accessibility_validation_claimed': False,
        'trust_network_validation_claimed': False,
        'production_readiness': 'not_assessed',
        'fixture_file_sha256': hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
        'policy_version': POLICY_VERSION,
        'shared_identifiers': fixtures['shared_identifiers'],
        'summary': {
            'actions': len(outcomes),
            'passed': sum(1 for x in outcomes if x['matches_expected']),
            'by_decision': dict(sorted(by_decision.items())),
            'release_history_entries': len(release_history),
            'denied_actions_not_in_release_history': True,
        },
        'cases': outcomes,
        'release_history': release_history,
        'document_history': _document_history(state['documents']),
        'retained_copies': state['retained_copies'],
        'limitations': [
            'Synthetic fixture and local state model only. No wallet, credential, issuer, trust network, document management service, API, phone, QR code, accessible interface or clinical record system was exercised.',
            'The fixed synthetic time sequence and grant times are test data, not a retention period, legal rule or clinical policy.',
            'The model checks requester, subject, exact document version and grant state. It does not establish identity proofing, cryptographic signatures, checksum implementation, real revocation propagation or legal authority.',
            'The release history is a metadata table. It is not an accessibility test or a subject-facing interface.',
            'Revoking a grant stops future service releases; it does not and cannot recall a copy already downloaded.',
            'No full clinical history or document content is logged. Only identifiers, decisions, hashes and metadata are recorded.',
        ],
        'not_demonstrated': fixtures.get('not_demonstrated', []),
    }
    errors = report_errors(report, fixtures)
    report['summary']['consistency_errors'] = errors
    report['summary']['consistent'] = not errors
    if write:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / 'document-access-report.json').write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        (EVIDENCE / 'document-access-report.md').write_text(
            render_markdown(report), encoding='utf-8')
    return report


def render_markdown(report):
    action_rows = '\n'.join(
        f"| {x['action_id']} | {x['label']} | {x['observation']['decision']} | "
        + (', '.join(x['observation']['reasons']) or '—')
        + f" | {'yes' if x['matches_expected'] else 'no'} |"
        for x in report['cases'])
    release_rows = '\n'.join(
        f"| {r['released_at_utc']} | {r['requester_id']} | {r['grant_ref']} | "
        f"{r['document_version_id']} | {r['release_id']} |"
        for r in report['release_history'])
    return f'''# Synthetic Document Management issued-certificate simulation

Status: executed synthetic simulation, {report['generated_at']}. Not a wallet,
Document Management, clinical, accessibility or trust-network validation.

- Synthetic only: **{str(report['synthetic_only']).lower()}**
- Clinical validation claimed: **{str(report['clinical_validation_claimed']).lower()}**
- Wallet validation claimed: **{str(report['wallet_validation_claimed']).lower()}**
- Document Management validation claimed: **{str(report['document_management_validation_claimed']).lower()}**
- Accessibility validation claimed: **{str(report['accessibility_validation_claimed']).lower()}**
- Trust-network validation claimed: **{str(report['trust_network_validation_claimed']).lower()}**
- Fixture SHA-256: `{report['fixture_file_sha256']}`
- Policy version: `{report['policy_version']}`

## Actions

The runner applies 18 synthetic actions one at a time in fixed time order. It uses
`{report['shared_identifiers']['subject_id']}`, credential
`{report['shared_identifiers']['credential_id']}`, certificate
`{report['shared_identifiers']['certificate_id']}`, issued document version
`{report['shared_identifiers']['issued_document_version_id']}`, clinical record
`{report['shared_identifiers']['clinical_record_id']}` and grant
`{report['shared_identifiers']['grant_id']}`.

{report['summary']['passed']} of {report['summary']['actions']} actions matched their
expectations. Decisions: {json.dumps(report['summary']['by_decision'], sort_keys=True)}.

| Action | Input | Decision | Reasons | Pass |
| --- | --- | --- | --- | --- |
{action_rows}

## Release history

Only permitted releases appear below. Denied and non-release actions are absent. No document
content is stored in the log; the table records metadata only. The section heading and column
names are semantic, but no accessibility test has been run.

| Released at (UTC) | Requester | Grant reference | Document version | Release ID |
| --- | --- | --- | --- | --- |
{release_rows}

## Retained copies

{chr(10).join('- ' + c['holder_id'] + ' holds ' + c['document_version_id'] + ' from ' + c['source_release_id'] + ' (not recalled)' for c in report['retained_copies']) or '- none'}

## What is not demonstrated

{chr(10).join('- ' + x for x in report['not_demonstrated'])}

## Limitations

{chr(10).join('- ' + x for x in report['limitations'])}

The machine-readable result is `document-access-report.json`; the fixture is `../fixtures.json`.
The local command is `python3 tools/govstack_document_experiment.py`.
'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='recompute in memory and fail if committed evidence is stale')
    args = parser.parse_args(argv)
    if args.check:
        report = run_experiment(write=False)
        current = json.loads((EVIDENCE / 'document-access-report.json').read_text(encoding='utf-8'))
        if current != report:
            print('Committed Document Management evidence differs from a fresh run; run the writer.', file=sys.stderr)
            return 1
        print(json.dumps(report['summary'], indent=2))
        return 0 if report['summary']['consistent'] else 1
    report = run_experiment(write=True)
    print(json.dumps(report['summary'], indent=2))
    return 0 if report['summary']['consistent'] and all(c['matches_expected'] for c in report['cases']) else 1


if __name__ == '__main__':
    raise SystemExit(main())
