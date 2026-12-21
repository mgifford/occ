# Software assessment programme

Status: programme and triage drafted 2026-12-21; five local automated API-test results are recorded
(EHRbase pass, CaboLabs partial, HAPI FHIR pass, FerroEHR pass, OpenCR partial). No independent verification has been completed. This page describes
the method; it is not a certification scheme or a claim that every project has been evaluated.

## The problem this fixes

At 2026-12-21 the catalogue has 82 software records. Seven assessment records cover the first wave:
five now record local automated API-test results and two remain proposed tests. No independent
verification has been completed. Most records used to say "OCC conformance has not been evaluated."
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

After a run, review its acceptance checks against the stated scope and record the result with its
limitations. A recorded automated result is still not independent verification. Passing this first
kit does not establish clinical safety, privacy, security, accessibility, interoperability or
procurement readiness.

## Four assessment routes

Every software record has one route in [`data/assessment-triage.json`](../../data/assessment-triage.json).
The counts below are the 2026-12-21 snapshot. Queue order is not a quality ranking.

| Route | Records | What it means |
| --- | ---: | --- |
| Requirement test | 38 | A runnable implementation or service can be tested against a named OCC requirement using a shared fixture and acceptance criteria. |
| Component test | 34 | The software is a supporting component or narrow capability. Test it in a defined integration context instead of as a complete OCC implementation. |
| Document review | 5 | A specification, model asset or training resource. Review its provenance, claims and requirement coverage; there is no runtime to test. |
| OCC requirements first | 5 | The record maps only to blocks with no testable OCC requirement yet. OCC must write the requirement first. This is not a finding about the project. |

At this snapshot, seven records are in the first wave, 70 are queued and five are waiting on an OCC
requirement. The first wave is the five existing starter plans plus the paired CaboLabs EHRServer
and FerroEHR LHR extensions. All routing is visible in the [triage data](../../data/assessment-triage.json) and validates
against [`schemas/assessment-triage.schema.json`](../../schemas/assessment-triage.schema.json).

## First wave and first kits

The first executable method is the
[OCC-LHR-R001 longitudinal-record test kit](occ-lhr-r001-test-kit.md). It uses the same synthetic
composition and checks against EHRbase, CaboLabs EHRServer and FerroEHR. A run against one implementation is
not a substitution result; the same protocol must be repeated against the other product.

The 2026-12-21 local runs use the same requirement and synthetic content:

- EHRbase 2.39.0 passed 11 of 11 checks; its recorded result is **pass**.
- CaboLabs EHRServer 2.3 at source commit `ca4088c6` passed 13 of 14 checks; its recorded result is
  **partial**. The correction was accepted as version 2 and both versions exist in storage, but a
  GET by composition UID still returned version 1. See the
  [CaboLabs retrieval finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md).
- FerroEHR 5.7.0 passed 11 of 11 checks. It used the shared template and content with one disclosed
  adapter fixture change: the shared `blood_pressure/time` FLAT key is omitted because FerroEHR does
  not expose that node; it derives `history_origin` from context start time. FerroEHR is source-available
  under BUSL-1.1 and this was a local evaluation deployment. See the
  [FerroEHR run](../../demo/lhr-assessment/evidence/ferroehr-run.json).

Read the [EHRbase run](../../demo/lhr-assessment/evidence/ehrbase-run.json),
[CaboLabs run](../../demo/lhr-assessment/evidence/cabolabs-run.json) and
[FerroEHR run](../../demo/lhr-assessment/evidence/ferroehr-run.json) and their limits before citing
them. None is independent verification.

The [OCC-EXCHANGE-R001 exchange kit](occ-exchange-r001-test-kit.md) now has a local HAPI FHIR
9.0.0 run. It passed all 14 checks: the valid synthetic Bundle validated and was accepted, the
invalid Bundle was rejected at `Observation.effective[x]` and was not persisted, and five mapping
limitations were recorded. Read the [HAPI FHIR run](../../demo/exchange-assessment/evidence/hapi-run.json)
and its limits. It is also a local automated result, not independent verification.

The [OCC-REGISTRY-R001 registry kit](occ-registry-r001-test-kit.md) now has an OpenCR run. It
passed 41 of 42 checks and is recorded as **partial**. Duplicate auto-match, potential match,
manual merge, break/unbreak and conflict outcomes worked. The manual merge is traceable through
Patient/golden resource history and a humanAdjudication tag, but wrote no new AuditEvent. That
fails the auditability acceptance criterion. Read the
[OpenCR run](../../demo/registry-assessment/evidence/opencr-run.json) and its limits.

The remaining proposed first-wave tests are Snowstorm terminology and X-Road information
mediation. Then reuse each requirement kit for other implementations in the same block before
creating a new kit.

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

The [independent reproduction brief](reproduction-brief.md) lists the four existing reports and
what an independent reviewer needs to record. [Read the open request](reproduction-brief.md).

A proposed test stays `not-tested` until it has been executed and the method and result reviewed. A
partial or failed result records what did not meet the test and the remediation status; it is not
a reason to hide the project. Unknown and failed are valid published states.

## First milestones

1. All 82 records have a route and a neutral assessment status. Done in the 2026-12-21 draft.
2. Run the shared longitudinal-record kit on EHRbase, CaboLabs EHRServer and FerroEHR. Local
   automated runs are recorded (pass, partial and pass); independent reproduction and resolution of
   the CaboLabs retrieval finding remain.
3. Run the exchange kit on HAPI FHIR. A local automated pass is recorded; independent reproduction
   remains. Complete the other two starter tests: Snowstorm and X-Road. OpenCR has a local partial
   result from the OCC-REGISTRY-R001 kit; independent reproduction remains.
4. Add reusable kits for the largest candidate groups (exchange, terminology, identity and mapping).
5. Report coverage as completed requirement–implementation pairs, not a single percentage of
   "conformant" products.

See also the [assurance page](../../assurance.html#assessment-programme), the
[starter review](../reviews/assessment-starter-review.md), the
[CaboLabs retrieval finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md), the
[OCC-EXCHANGE-R001 kit](occ-exchange-r001-test-kit.md) and
[`data/assessments.json`](../../data/assessments.json).
