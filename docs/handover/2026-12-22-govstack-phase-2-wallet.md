# Handover: GovStack phase 2 — Wallet healthcare profile and immunization simulation

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-2-wallet`, stacked on
`govstack/phase-1-mappings` (PR #200), itself stacked on PR #195. PR: [#201](https://github.com/mgifford/occ/pull/201). Worktree: `/tmp/occ-govstack-phase1` (branch `govstack/phase-2-wallet`).

## What changed

- Added [`docs/profiles/wallet.md`](../../docs/profiles/wallet.md). It separates subject, holder,
  guardian, issuer, verifier, clinician and assisted service; explains that holding a credential is
  not access to the longitudinal record; separates the Credential Wallet core from the Verifiable
  Credentials, Remote Presentation and Proximity Presentation extensions; records the extension
  dependencies; maps selective disclosure into the Verifiable Credentials extension; and marks
  offline freshness unresolved. Linked the profile from the profile index and as the
  `govstack-wallet` block's `profile_document`.
- Added [`docs/profiles/wallet-manual-checks.md`](../../docs/profiles/wallet-manual-checks.md):
  unexecuted keyboard, screen-reader, understandable-disclosure, language-change and assisted/paper
  scripts. No accessibility claim is made.
- Added [`demo/govstack-wallet/`](../../demo/govstack-wallet/README.md) with `fixtures.json` and the
  generated `evidence/wallet-decision-report.{json,md}` plus
  [`tools/govstack_wallet_experiment.py`](../../tools/govstack_wallet_experiment.py). Sixteen
  synthetic cases use the fixed clock `2026-10-15T12:00:00Z` and an illustrative 3600-second
  freshness limit (age ≤ 3600 fresh including exactly 3600; 3601 seconds stale → unknown). Inputs
  include subject, actor, authority period, purpose, requested claims, issuer trust, credential
  and status timestamps, connection, channel and desired resource. Observations return decision,
  reasons, `fields_actually_disclosed`, evidence reference and fallback.
- Cases cover the issue table: authorized school status with minimum disclosure; full-record and
  unrelated-data denial; expired and revoked credential; just-inside, exactly-at and outside
  freshness boundary; unknown issuer and unavailable status with assisted fallback; former guardian
  and age transition plus a new self-authority decision; no phone, no QR and inaccessible
  presentation with equivalent paper/assisted routes. Every case links valid journey stage(s),
  mapping row(s) and/or explicit gap(s).
- The runner computes from the input and only then compares with the separately stored expectation.
  A deliberate extra `batch_lot` disclosure fails the exact-field comparison; changing an input
  changes the decision; expected values are not passed to the evaluator.
- Shared fictional identifiers are explicit: subject `synthetic-child-001`, credential
  `synthetic-immunization-credential-001`, certificate `synthetic-immunization-certificate-001`,
  issued document version `synthetic-certificate-version-001`, clinical record
  `synthetic-immunization-record-001`, grant `synthetic-document-grant-001`, plus issuer, verifier,
  guardian, clinician and assisted-service ids. The Document Management phase can reuse them.
- Updated G31 with `progress` and `residual_work` (rendered on `gaps.html`). The gap stays open and
  says the simulation covers only a local decision model. Updated the P4-1 roadmap note. No product
  assessment, requirement, WHO trace or independent-reproduction claim changed; no new OCC
  requirement IDs were added.

## Verification

Run from `/tmp/occ-govstack-phase1` on 2026-12-22:

- `python3 tools/govstack_wallet_experiment.py` — 16/16 expectations matched; summary
  `by_decision`: 6 deny, 7 permit-minimum-disclosure, 3 unknown; extra-field control rejected.
- `python3 tools/govstack_wallet_experiment.py --check` — committed JSON equals a fresh run.
- `python3 -m unittest tests.evidence.test_govstack_wallet_experiment -v` — 14 tests passed.
- `python3 tools/validate_catalogue.py` — passed; `python3 tools/validate_schemas.py` — 231
  records across 25 schemas passed.
- `python3 tools/build.py`, `python3 tools/build_site_search.py`, `python3 tools/check.py` — passed
  (32 pages); Pagefind 30 pages.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 388 tests, 2 expected
  content-preservation failures (baseline not promoted; 33 review items on the stacked branch).
- Node tests cover the same unchanged MCP contract as the phase 1 handover.

Not run: browser/axe/Playwright suites and the manual scripts. Accessibility was represented only
as an alternate channel choice; no screen-reader, keyboard, language, paper or assisted-service
test was executed. No wallet, cryptography, issuer signature, status-list, trust-network or
clinical test was run.

## Outstanding

- Human review of the Wallet profile, mapping rows and 16 cases. All mapping rows remain proposed
  and untested. No wallet, clinical, accessibility or trust-network validation is claimed.
- G31 and G29 remain open. Offline freshness has no located Wallet requirement. Manual accessibility
  scripts need participants and named reviewers. No independent reproduction exists.
- Preservation baseline approval is outstanding.

## Lessons learned

- A synthetic decision model is not a wallet test; compute from inputs, test the inclusive boundary
  and make unknown an assisted route rather than an exclusion. See
  [the durable lesson](../lessons/govstack-wallet-decision-simulation.md).

## Related records

- [#181](https://github.com/mgifford/occ/issues/181) — phase 2; #180 and #179 are its base.
- [Wallet profile](../../docs/profiles/wallet.md), [manual checks](../../docs/profiles/wallet-manual-checks.md),
  [experiment](../../demo/govstack-wallet/README.md), and G31 in `data/gaps.json`.
- #182–#185 remain open.
