# Software assessment programme

Status: programme and triage drafted 2026-12-21. The first bounded automated test run is recorded in
[`demo/lhr-assessment/evidence/ehrbase-run.json`](../../demo/lhr-assessment/evidence/ehrbase-run.json).
No independent OCC assessment result has been accepted yet. This page describes the method; it is
not a certification scheme or a claim that every project has been evaluated.

## The problem this fixes

At 2026-12-21 the catalogue has 82 software records. Six have a proposed assessment test and none
has an accepted assessment result. Most records used to say "OCC conformance has not been evaluated."
That sentence made an ordinary gap in OCC's work sound like a criticism of each project.

Assessment status describes what OCC has done. It does not rate the project. A missing assessment
means OCC has not yet done that work. It is not a failed test, a poor score or a reason to avoid a
project. The catalogue now shows a neutral status and an assessment route on every software record.

We do not use one binary "OCC conformant" label. OCC is a discussion draft, not a standards body or
certification authority. A result is evidence about one or more named requirements, for a stated
software version, specification version, fixture and method.

## What "assessed" means

Assessment follows the existing [evidence model](README.md) and goes in small, accumulative steps:

1. **Triage.** Give every record a route and say why. Triage is planning, not evidence.
2. **Document review.** Check a specification, model asset or training resource against the relevant
   requirement text. No runtime claim follows.
3. **Reproducible test.** Run a pinned fixture against a named requirement in a stated environment.
   Record the version, digests, method, result, limitations and artifacts.
4. **Independent reproduction.** A party independent of the software supplier repeats the test with
   the same method. This is stronger than the original run and is still limited to its scope.
5. **Keep it current.** A new software or specification version makes an earlier result a candidate
   for re-testing. Do not silently carry a pass forward.

A successful test run is a test-run artifact, not an accepted assessment by itself. An assessment
result needs a dated review of what the run does and does not establish. Passing this first kit does
not establish clinical safety, privacy, security, accessibility, interoperability or procurement
readiness.

## Four assessment routes

Every software record has one route in [`data/assessment-triage.json`](../../data/assessment-triage.json).
The counts below are the 2026-12-21 snapshot. Queue order is not a quality ranking.

| Route | Records | What it means |
| --- | ---: | --- |
| Requirement test | 38 | A runnable implementation or service can be tested against a named OCC requirement using a shared fixture and acceptance criteria. |
| Component test | 34 | The software is a supporting component or narrow capability. Test it in a defined integration context instead of as a complete OCC implementation. |
| Document review | 5 | A specification, model asset or training resource. Review its provenance, claims and requirement coverage; there is no runtime to test. |
| OCC requirements first | 5 | The record maps only to blocks with no testable OCC requirement yet. OCC must write the requirement first. This is not a finding about the project. |

At this snapshot, six records are in the first wave, 71 are queued and five are waiting on an OCC
requirement. The first wave is the five existing starter plans plus the paired CaboLabs EHRServer
plan. All routing is visible in the [triage data](../../data/assessment-triage.json) and validates
against [`schemas/assessment-triage.schema.json`](../../schemas/assessment-triage.schema.json).

## First wave and first kit

The first executable method is the
[OCC-LHR-R001 longitudinal-record test kit](occ-lhr-r001-test-kit.md). It uses the same synthetic
composition and checks against EHRbase and CaboLabs EHRServer. A run against one implementation is
not a substitution result; the same protocol must be repeated against the other product. The kit
now has a local EHRbase 2.39.0 run dated 2026-12-21: 11 checks passed. Read the
[run artifact](../../demo/lhr-assessment/evidence/ehrbase-run.json) and its limits before citing it.

After the longitudinal-record pair, complete the other four proposed first-wave tests: Snowstorm
terminology, HAPI FHIR exchange, OpenCR registry matching and X-Road information mediation. Then
reuse each requirement kit for other implementations in the same block before creating a new kit.

The five blocks with no OCC requirement need a reviewed requirement before their five software
records can be tested. That is a gap in OCC, not evidence that the software is unsuitable.

## Requirements for a useful kit

Each kit must state:

- the requirement ID and the source specification and version;
- the software, release and environment under test;
- synthetic fixtures, their source and SHA-256 digests;
- the method, including a negative case where it applies;
- observable acceptance criteria and the exact checks performed;
- the result, date, assessor and independence;
- artifacts (runner, configuration, report, logs) and their limitations;
- the scope not covered, and when the result becomes stale.

The kit, fixture and test run live in the repository so anyone can rerun them. Do not use patient
data, credentials or restricted terminology content as public test artifacts. OCC will not contact
software projects about evidence without the maintainer's approval.

## How evidence arrives

A maintainer or assessor can propose evidence through the
[assessment evidence form](../../.github/ISSUE_TEMPLATE/assessment-evidence.yml). A maintainer can
also submit a pull request with a test kit, reproducible run and assessment record. Label a
supplier's own evidence as self-assessment. Existing third-party results, such as an openEHR or
FHIR test report, remain third-party evidence and need their own assessor, date, version and scope.

A proposed test stays `not-tested` until it has been executed and reviewed. A failed test records
what failed and the remediation status; it is not a reason to hide the project. Unknown and failed
are valid published states.

## First milestones

1. All 82 records have a route and a neutral assessment status. Done in the 2026-12-21 draft.
2. Complete the EHRbase/CaboLabs longitudinal-record pair with one shared fixture.
3. Complete the other four starter tests.
4. Add reusable kits for the largest candidate groups (exchange, terminology, identity and mapping).
5. Report coverage as completed requirement–implementation pairs, not a single percentage of
   "conformant" products.

See also the [assurance page](../../assurance.html#assessment-programme), the
[starter review](../reviews/assessment-starter-review.md) and
[`data/assessments.json`](../../data/assessments.json).
