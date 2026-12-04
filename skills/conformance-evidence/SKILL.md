---
name: conformance-evidence
description: Turn an OCC requirement into admissible evidence, choose the evidence tier, and record results without equating connectivity with interoperability. Use when planning or recording an assessment.
---

# Conformance evidence

## Procedure

1. Start from a requirement ID in `data/requirements.json` and state its scope.
2. Define the implementation, version, specification version, fixtures and method.
3. Choose an evidence tier:
   `documented-capability`, `maintainer-claim`, `community-report`, `automated-test`,
   `manual-assessment`, `independent-verification`, `production-deployment`, `unknown`, `failed`.
4. Record the result separately: `pass`, `fail`, `partial`, `not-tested`, `not-applicable` or
   `inconclusive`.
5. Independent verification requires an assessor independent of the supplier, a date and a method.
6. A failed result requires limitations and a remediation status.
7. Link artifacts and state what the evidence does not establish.

## Guardrails

- API connectivity is not semantic interoperability or clinical safety.
- A clean automated scan is not a conformance verdict.
- Never invent a result, assessor, date or artifact.
- Unknown and failed are valid published states.

## Outputs

An assessment record validating against `schemas/assessment.schema.json`.

## References

- `schemas/assessment.schema.json`
- `data/assessments.json`
- `docs/data-format.md`
