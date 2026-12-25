# Synthetic Wallet immunization decision simulation

Status: bounded, deterministic, synthetic simulation. It is not a wallet, a credential issuer, a
trust network, an openEHR or FHIR system, an accessibility test, a clinical service or a
conformance result.

## Purpose

Turn the existing
[`cross-border-childhood-immunization`](../../data/journeys.json) journey stage 3 (plus the
guardian stage 4 and low-connectivity stage 5 where relevant) into a repeatable local test of the
decision boundary in `OCC-GOVSTACK-WALLET-R001`. The simulation asks whether a verifier may receive
only the requested vaccination-status claim and when an unknown result must be offered as a
fallback instead of a positive decision.

The profile is [`docs/profiles/wallet.md`](../../docs/profiles/wallet.md). The candidate crosswalk
is [`data/govstack-mappings.json`](../../data/govstack-mappings.json) (mapping rows
`GVM-WALLET-001` to `GVM-WALLET-007`).

## Files

- `fixtures.json` — the fixed synthetic clock, illustrative freshness rule, shared synthetic
  identifiers and 16 input cases with separately stated expected results.
- `evidence/wallet-decision-report.json` — machine-readable actual observations.
- `evidence/wallet-decision-report.md` — the matching human-readable report.
- [`tools/govstack_wallet_experiment.py`](../../tools/govstack_wallet_experiment.py) — the
  deterministic evaluator and report writer.
- [`tests/evidence/test_govstack_wallet_experiment.py`](../../tests/evidence/test_govstack_wallet_experiment.py)
  — the offline regression tests.

The fictional identifiers shared with the future Document Management profile are in
`fixtures.json` under `synthetic_identifiers`: subject `synthetic-child-001`, credential
`synthetic-immunization-credential-001`, certificate `synthetic-immunization-certificate-001`,
issued document version `synthetic-certificate-version-001`, clinical record
`synthetic-immunization-record-001` and grant `synthetic-document-grant-001`. They are fictional
and must stay linked to that meaning in later phases.

## Inputs and output

Each input defines: subject, actor, authority period (actor, subject, start, end, purposes and
claims), purpose, requested claims, issuer identity and trust, credential issue/expiry timestamps,
status result and checked-at timestamp, connection, channel and desired resource. The evaluator does
not read the expected result; it compares after computing an observation.

Each observation returns: decision (`permit-minimum-disclosure`, `deny` or `unknown`), reason codes,
`fields_actually_disclosed`, an evidence reference added by the report, and a fallback. A denied or
unknown decision discloses an empty field list. The report records claim names, never clinical
values or a full clinical history.

The fixed synthetic clock is **2026-10-15T12:00:00Z**. The freshness interval is parameterized in
`freshness_rule.freshness_interval_seconds`: **3600 seconds**, with the explicitly illustrative
boundary rule that age ≤ 3600 is fresh (including exactly 3600), while 3601 seconds or more is stale
and becomes **unknown**. This is test data, not a clinical, legal or vendor policy.

## Cases

The 16 cases cover the expected table in issue #181:

- authorised school verifier requests only `vaccination_status`;
- the same presentation used for the longitudinal record or unrelated insurance data is denied with
  no extra disclosure;
- expired and revoked credentials produce no positive verification;
- a trusted cached status just inside, exactly at and one second outside the freshness limit;
- unknown issuer trust and unavailable status produce an assisted route, not a fabricated decision;
- a former guardian and an age transition require a fresh authority decision;
- no smartphone, no QR code and inaccessible presentation use an equivalent paper/assisted route
  with the same minimum-claim constraint.

Every case links to journey stage(s), mapping row(s) and/or explicit gap(s), expected result and
actual observation in the report. `WALLET-CASE-002` and `WALLET-CASE-003` are the deliberate denial
controls. A control adds `batch_lot` to the first observation's disclosed fields and requires the
comparison to fail.

## Run

From the repository root:

```zsh
python3 tools/govstack_wallet_experiment.py
python3 tools/govstack_wallet_experiment.py --check
python3 -m unittest tests.evidence.test_govstack_wallet_experiment -v
```

The writer is deterministic: it uses the fixed clock, a constant report date and the fixture hash.
It needs only Python's standard library. `--check` recomputes in memory and fails if the committed
JSON differs.

## What this proves and does not prove

It proves only that the local decision model returns the recorded observations for these synthetic
inputs. It does not exercise cryptography, OpenID4VCI/OpenID4VP, ISO/IEC 18013-5, a status list, an
issuer signature, a W3C VC, a wallet implementation, a real device, a trust network, a clinical
workflow, a translation or an accessible interface. Accessibility is represented only by choosing
an alternate channel; the [manual checks](../../docs/profiles/wallet-manual-checks.md) are not run.
Unknown is never an automatic exclusion from care or school.

Gap G31 records this simulation scope. The local result is not an independent reproduction and is
not added to any software product result. No patient, clinician, accessibility participant or
software supplier was involved.
