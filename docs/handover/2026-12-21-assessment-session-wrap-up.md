# Handover: first-wave software assessment session wrap-up

Date: 2026-12-21. Status: the session results are merged in `origin/main` at `2c2c29af`
(PR [#189](https://github.com/mgifford/occ/pull/189)); this wrap-up document is in PR
[#190](https://github.com/mgifford/occ/pull/190).
Scope: the OCC software-assessment session on 2026-12-21. This is a session snapshot, not a new
review or certification. No independent reproduction has been completed.

## What changed

The session moved all 82 software records from a blanket “not evaluated” statement to neutral,
scoped assessment states and routes, then executed all seven first-wave assessment plans.

| Merged PR | Change |
| --- | --- |
| [#172](https://github.com/mgifford/occ/pull/172) | Neutral assessment status and routes for every software record; `data/assessment-triage.json`; OCC-LHR-R001 method and first EHRbase pass. |
| [#174](https://github.com/mgifford/occ/pull/174) | Shared OCC-LHR-R001 kit run on CaboLabs EHRServer: 13/14, **partial**; stale post-correction read recorded as a finding. |
| [#175](https://github.com/mgifford/occ/pull/175) | OCC-EXCHANGE-R001 kit; HAPI FHIR 9.0.0 **pass**, 14/14. |
| [#177](https://github.com/mgifford/occ/pull/177) | FerroEHR 5.7.0 OCC-LHR-R001 **pass**, 11/11, with a disclosed adapter fixture delta; independent-reproduction brief and issue #178. |
| [#187](https://github.com/mgifford/occ/pull/187) | OCC-REGISTRY-R001 kit; OpenCR **partial**, 41/42, and verified MIT licence correction; G14 reduced from 16 to 15 unknown records. |
| [#189](https://github.com/mgifford/occ/pull/189) | OCC-TERMINOLOGY-R002 Snowstorm **pass**, 10/10; OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 X-Road **partial**, 21/23. |

### Final first-wave results

| Software | Version tested | Requirement kit | Result |
| --- | --- | --- | --- |
| EHRbase | 2.39.0 | OCC-LHR-R001 | pass (11 checks) |
| CaboLabs EHRServer | 2.3 at `ca4088c6` | OCC-LHR-R001 | partial (13 of 14) |
| FerroEHR | 5.7.0 | OCC-LHR-R001 | pass (11 checks) |
| HAPI FHIR | 9.0.0 | OCC-EXCHANGE-R001 | pass (14 checks) |
| OpenCR | published image, source `bb06e1a9` | OCC-REGISTRY-R001 | partial (41 of 42) |
| Snowstorm | 12.0.1 | OCC-TERMINOLOGY-R002 | pass (10 checks) |
| X-Road | 7.8.1-0.ubuntu22.04 | OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 | partial (21 of 23) |

`data/assessments.json` holds seven records: **4 pass, 3 partial, 0 not tested**. All have
`assessor_independence: none`. The triage has 7 first-wave, 70 queued and 5 waiting on an OCC
requirement. The active preservation baseline is `occ-preservation-2026-12-21-snowstorm-xroad`;
the comparison is empty after promotion.

### Carry-forward findings

- **CaboLabs — stale read after correction.** Version 2 was accepted and both versions exist in
  storage, but GET by composition UID still returned version 1. Confirm an upstream fix before a
  re-test.
- **OpenCR — no dedicated merge AuditEvent.** `resolve-match-issue` changed Patient/golden history
  and added a `humanAdjudication` tag, but AuditEvent count stayed at 2. The merge is traceable
  through resource history, not a dedicated event. The published image source is older than
  repository HEAD.
- **Snowstorm — microtest only.** The run used Snowstorm's small SNOMED CT International Edition
  microtest subset, not a full licensed edition. Its Readme says it remains subject to the SNOMED
  CT Affiliate License. It did not test a later release or historical-meaning behavior, and its
  filename date differs from the server-reported 2025-12-19 release.
- **X-Road — purpose and clinical-profile validation are missing.** Authorized exchange,
  provenance and signed audit records worked; an ungranted endpoint was access-denied with an
  audited reason. However the REST protocol has no purpose claim field, and a profile-invalid
  Observation was delivered with HTTP 200. This is a requirement-level partial, not a transport
  failure.
- The OpenCR AuditEvent `recorded` timestamps were 12 hours earlier than HAPI's `lastUpdated`;
  preserve that observation when comparing chronology. No equivalent claim is made for X-Road.

## Verification

- All six PRs merged with green required CI. Latest merged main: `2c2c29af`.
- At merge, local evidence suite passed **333 tests**, schema validation passed **229 records /
  23 schemas**, catalogue has **82 software / 7 assessments**, `tools/check.py` passed 32 pages,
  and the Node knowledge/MCP suites and MCP card matched.
- Preservation comparison was empty after each promoted baseline; the active baseline is
  `occ-preservation-2026-12-21-snowstorm-xroad`.
- Local Docker stacks were stopped and their volumes removed. No independent reproduction, full
  SNOMED CT edition, production deployment, browser accessibility pass or upstream contact was
  made. PR #188 (Phase 1D.1 navigation pilot) was open and unrelated during this wrap-up.

## Outstanding / how to resume

1. **Independent reproduction:** [issue #178](https://github.com/mgifford/occ/issues/178) and the
   [reproduction brief](../assurance/reproduction-brief.md) now list all seven results. No
   reviewer has responded. Share the issue; do not call any result independent until a reviewer
   records one.
2. **X-Road:** decide whether an application/policy layer plus a FHIR validator can be part of a
   future mediator assessment. The current kit records the default mediator gap; do not relabel
   access control as purpose validation.
3. **Snowstorm:** if a full licensed SNOMED CT edition is available, run OCC-TERMINOLOGY-R002
   again for a full edition and later-release/history behavior. The current pass is scoped to
   the microtest lookup only.
4. **OpenCR and CaboLabs:** re-test after upstream fixes/new image. Do not contact upstream
   projects without maintainer approval.
5. **Next new work:** choose a queued requirement–implementation pair. A low-friction option is
   the existing OCC-EXCHANGE-R001 kit against Medplum (self-hosted pinned version); extend an
   existing kit to another implementation before inventing new methods.
6. Optional hygiene: open PR #188 (Phase 1D.1 navigation pilot) is unrelated to this session;
   check it separately.

## Lessons learned

No new durable lessons. The session's durable entries are in
[December 2026 lessons](../lessons/2026-12.md): [software assessment states and the first LHR
kit](../lessons/2026-12.md#software-assessment-states-and-the-first-lhr-kit-2026-12-21),
[verifying a correction](../lessons/2026-12.md#verify-a-correction-through-a-fresh-read-and-the-version-history-2026-12-21),
[acceptance and rejection paths](../lessons/2026-12.md#validate-both-acceptance-and-rejection-paths-2026-12-21),
[implementation differences](../lessons/2026-12.md#implementation-differences-are-part-of-the-evidence-2026-12-21),
[partial results](../lessons/2026-12.md#a-total-check-count-can-still-be-a-partial-result-2026-12-21) and
[transport vs purpose/profile](../lessons/2026-12.md#a-transport-pass-is-not-purpose-or-profile-validation-2026-12-21).
The required wrap-up format and this snapshot are recorded here; no new lesson is added.

## Related records

- [Assessment programme](../assurance/assessment-programme.md) and [assessment records](../../data/assessments.json)
- [Independent reproduction brief](../assurance/reproduction-brief.md)
- The per-change handovers: [assessment programme](2026-12-21-assessment-programme.md),
  [CaboLabs LHR](2026-12-21-cabolabs-lhr.md), [HAPI FHIR exchange](2026-12-21-hapi-fhir-exchange.md),
  [FerroEHR LHR and reproduction](2026-12-21-ferroehr-lhr-and-reproduction.md),
  [OpenCR registry](2026-12-21-opencr-registry.md),
  [Snowstorm and X-Road](2026-12-21-snowstorm-xroad-assessments.md)
- [Lessons index](../lessons/README.md)
