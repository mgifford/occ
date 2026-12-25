---
name: conformance-evidence
description: Turn an OCC requirement into admissible evidence, choose the evidence tier, and record results without equating connectivity with interoperability. Use when planning or recording an assessment or answering what an independent run proves.
---

# Conformance evidence

Read [`skills/shared/occ-concepts.md`](../shared/occ-concepts.md) first. Resolve every path below
from the repository root (the directory containing `AGENTS.md`).

## Use when

- Planning or recording an assessment against an OCC requirement.
- Choosing an evidence tier or defining what would count as evidence.
- Explaining the difference between a local run, a supplier assertion and an independent
  reproduction.

## Other skills own

- Adding or reviewing the software record, licence or supplier capabilities →
  `software-evaluation`.
- Classifying a capability or writing a GovStack profile → `govstack-alignment`.
- Designing a migration, validation and rollback plan → `adoption-planning`.
- A repository-wide architecture decision → `occ-architecture`.

## Minimum inputs

- A requirement ID and the scope being tested.
- The implementation, version, specification revision and fixtures.
- The method and acceptance or rejection criteria, fixed before seeing the result.
- The assessor's relationship to the supplier and whether the run is local or independent.

## Required references

- `skills/shared/occ-concepts.md`
- `docs/data-format.md`
- `schemas/assessment.schema.json`
- `data/assessments.json`

## Optional references

- `docs/assurance/README.md`, `docs/assurance/assessment-programme.md`
- `docs/upstream/corpus-map.md`
- `docs/mcp/README.md`, `tests/knowledge/eval.json`
- the source specification at its pinned revision and any test protocol.

## Procedure

1. Start from a requirement ID in `data/requirements.json` and state its scope. Do not invent a
   requirement to fit a test.
2. Define the implementation, version, specification version, fixtures, method and date.
3. Choose an evidence tier:
   `documented-capability`, `maintainer-claim`, `community-report`, `automated-test`,
   `manual-assessment`, `independent-verification`, `production-deployment`, `unknown`, `failed`.
4. Record the result separately: `pass`, `fail`, `partial`, `not-tested`, `not-applicable` or
   `inconclusive`. Do not fold the tier, result and independence into one word.
5. Independent verification requires an assessor independent of the supplier, a date and a
   method. A local OCC run is not independent verification. Record a reproduction request as a
   separate claim or evidence record; never rewrite the original result.
6. A failed or partial result requires limitations and a remediation status. Leave unknown
   evidence unknown.
7. Link artifacts and state what the evidence does not establish. State the sample, environment,
   licence or access limitation, and whether the result is reproducible.

## Expected output

An assessment record validating against `schemas/assessment.schema.json`, plus a plain-language
summary of the claim, evidence tier, outcome, independence and limits.

## Evidence limits

- API connectivity is not semantic interoperability or clinical safety. A clean automated scan is
  not a conformance verdict.
- A test result applies only to the tested requirement, version, fixtures and environment.
- Never invent a result, reviewer, date or artifact. Do not treat an OCC summary as a primary
  citation.
- Accessibility, security and clinical validation each need their own evidence; a synthetic test
  cannot stand in for any of them.

## Reviewer must decide

- Accepting a claim of independent verification or conformance.
- Changing the evidence tier, applicability or scope after seeing a result.
- Closing a failed or partial finding, or declaring a test non-applicable for a real population.
