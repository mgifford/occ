# Handover: FerroEHR LHR pass and independent reproduction request

Date: 2026-12-21. Branch: `assessment/ferroehr-lhr-and-reproduction`, based on `origin/main` at
`0af9981d` (PR #175 merged). PR: [#177](https://github.com/mgifford/occ/pull/177); public
independent-reproduction request: [#178](https://github.com/mgifford/occ/issues/178).
Worktree: `/private/tmp/occ-assessment-ferroehr`.

## What changed

- Extended the shared OCC-LHR-R001 runner with a `ferroehr` adapter option. FerroEHR 5.7.0 passed
  **11 of 11** checks against the same requirement and synthetic blood-pressure contact used for
  EHRbase and CaboLabs: template upload, EHR creation, composition creation and read-back,
  provenance/audit, correction to version 2, and retrieval of both versions.
- Added a [FerroEHR-specific flat fixture](../../demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json)
  and its digest. It removes one key, `occ-anc-blood-pressure.v0.1.0/blood_pressure/time`, because
  the FerroEHR 5.7.0 WebTemplate has no such node and derives `history_origin` from context start
  time. All other keys and values are unchanged. This is disclosed in the protocol and kit method.
- Updated the shared runner for ITS-REST differences: required EHR_STATUS `archetype_details`, a
  `Location` header when a create response has no JSON body, `openehr-template-id` on FLAT commits,
  and a selectable FLAT media type. The default EHRbase path is unchanged; EHRbase 2.39.0 was
  rerun after these edits and still passed 11 of 11 checks.
- Added the FerroEHR [run report](../../demo/lhr-assessment/evidence/ferroehr-run.json) and
  recorded a scoped automated API-test **pass** for `extended-ferroehr-lhr` at FerroEHR 5.7.0 with
  `assessor_independence: none`, date, artifacts and limitations. The triage now has seven records
  in the first wave. The public summary is four local automated results (EHRbase pass, CaboLabs
  partial, HAPI FHIR pass, FerroEHR pass) and three proposed tests.
- Ran FerroEHR's upstream v5.7.0 standalone quickstart with its local index posture and loopback
  port 8082. The compose manifest SHA-256 and upstream URL are recorded in the protocol's
  `ferroehr` block. FerroEHR is source-available under BUSL-1.1; this was an evaluation
  deployment with the documented development credentials, not production use.
- Added the [independent reproduction brief](../assurance/reproduction-brief.md), linked it from
  assurance documentation, and published issue [#178](https://github.com/mgifford/occ/issues/178).
  The brief lists the four reports, what an independent reviewer should do, what to submit and
  the conflict-of-interest rule. No independent reproduction has been accepted.
- Updated the LHR method, runbook, programme counts, data-format, README, llms and knowledge
  summaries. The session did not run Snowstorm because no licensed SNOMED CT edition was supplied.

## Verification

- FerroEHR 5.7.0: 11/11 checks passed from a clean quickstart database.
- EHRbase 2.39.0 regression after sharing the runner: 11/11 checks passed from a clean stack.
- `python3 tools/build.py`, `python3 tools/validate_catalogue.py`, `python3 tools/check.py` — pass.
- Schema validation — 229 records across 23 schemas; catalogue has 7 assessments.
- Evidence tests — 307 tests passed after baseline promotion.
- Node knowledge and MCP suites — pass.
- Preservation baseline `occ-preservation-2026-12-21-ferroehr-lhr` was promoted after review; the
  regenerated comparison is empty. No existing page or anchor was removed. The one link wording
  change is the FerroEHR card moving from a proposed assessment to its recorded pass.
- Containers stopped: `occ-ferroehr-lhr` stack and the EHRbase `ehrdb`/`ehrbase` services.

## Outstanding

- Independent reproduction by a party independent of each named supplier; the brief asks for one
  or more reviewers. Do not call any result independent until that is recorded.
- Snowstorm, OpenCR and X-Road remain `proposed-test` / `not-tested`.
- FerroEHR v6 is a release candidate; this result covers v5.7.0 only. FerroEHR and the other
  results have no product-wide conformance claim.
- A FerroEHR adapter run needs a fresh FerroEHR quickstart database; the v5.7.0 quickstart's
  development credentials are loopback-local only.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#implementation-differences-are-part-of-the-evidence-2026-12-21):
standards do not make implementations interchangeable, disclose any adapter fixture delta,
and regression-test earlier adapters after changing the shared runner.

## Related records

- [OCC-LHR-R001 test kit](../assurance/occ-lhr-r001-test-kit.md)
- [FerroEHR run report](../../demo/lhr-assessment/evidence/ferroehr-run.json)
- [Independent reproduction brief](../assurance/reproduction-brief.md)
- [Assessment programme](../assurance/assessment-programme.md)
- [HAPI FHIR exchange handover](2026-12-21-hapi-fhir-exchange.md)
