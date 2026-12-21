# OCC-LHR-R001 test kit: store, read back and correct a composition

Status: method with two local automated runs on 2026-12-21 (EHRbase pass, CaboLabs partial). These
are not independent verification or product-wide conformance results.

This kit tests a narrow, observable part of
[OCC-LHR-R001](../../data/requirements.json) against an openEHR repository: can it store a synthetic
composition, return the same content, preserve provenance and audit metadata, and retain an earlier
version after a correction?

Two adapters implement the protocol: EHRbase over its openEHR REST API, and CaboLabs EHRServer's
v1 REST API. Both used the same synthetic content. A run on one implementation is not a
substitution result, and the CaboLabs run found a difference in what the composition endpoint
returns after a correction.

## Files and provenance

- [Protocol and fixture manifest](../../demo/lhr-assessment/protocol.json) — pinned IDs, SHA-256
  digests, the correction and scope.
- [Synthetic flat composition](../../demo/lhr-assessment/fixtures/composition-v1.flat.json) — the
  SYN-ANC-01-C1 synthetic contact from the existing ANC preflight. It is not patient data.
- [Operational template](../../demo/anc-pilot/ehrbase/template/occ-anc-blood-pressure.v0.1.0.opt) —
  the existing derived, MIT-licensed preflight template, unchanged. Its provenance and limits are in
  [the ANC preflight README](../../demo/anc-pilot/ehrbase/README.md).
- [Canonical content fixture](../../demo/lhr-assessment/fixtures/composition-content.canonical.json)
  — the same synthetic contact as openEHR canonical JSON, without the run-specific UID.
- [CaboLabs template copy](../../demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt)
  — the same OPT with one added `xmlns:xs` declaration for CaboLabs's XSD validator.
- [EHRbase runner](../../tools/lhr_assessment.py) and [CaboLabs adapter](../../tools/lhr_assessment_cabolabs.py)
  — standard-library Python.
- [Runbook](../../demo/lhr-assessment/README.md).
- [EHRbase 2.39.0 run](../../demo/lhr-assessment/evidence/ehrbase-run.json) — 11 checks passed on
  2026-12-21. This is a local automated run, not independent verification.
- [CaboLabs 2.3 run](../../demo/lhr-assessment/evidence/cabolabs-run.json) — 13 of 14 checks
  passed; one retrieval check failed. Read the
  [retrieval finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md).

## What the run does

1. Check the fixture and template SHA-256 digests.
2. Upload the template, create a synthetic EHR and commit the flat composition.
3. Retrieve version 1 as canonical openEHR JSON and check that the UID, systolic value (118 mm[Hg]),
   diastolic value (76 mm[Hg]) and composer are readable.
4. Retrieve the VERSION wrapper for version 1 and check the commit audit: time committed, system,
   contribution and change type `creation`.
5. Correct the systolic value to 120 mm[Hg] with `If-Match` set to the version 1 UID.
6. Check that the correction produced version 2 and that the VERSION wrapper records change type
   `modification` with an audit time.
7. Retrieve both versions again and check version 1 still contains 118 and version 2 contains 120.

The runners write a test-run report with each check's expected and observed value. The assessment
records in `data/assessments.json` were updated separately, with this result, date, assessor,
independence, artifacts and limits. A report is not independent verification.

## Run it

The run needs Docker with the images already available from the local EHRbase demonstrator. Do not
start the optional DHIS2 profile.

```zsh
cd demo/ehrbase-dhis2
docker compose down -v
docker compose up -d ehrdb ehrbase
cd ../..
python3 tools/lhr_assessment.py --software-version 2.39.0 --wait 120 \
  --out demo/lhr-assessment/evidence/ehrbase-run.json
cd demo/ehrbase-dhis2
docker compose down -v
```

The run requires a clean database because EHRbase 2.39.0 returned 405 for template deletion in the
earlier preflight. `--dry-run` checks the manifest without a server. Use `--ehrbase` and `--auth` to
target another EHRbase-compatible endpoint. Do not commit credentials or a run log from an
environment with real data.

## CaboLabs adapter and finding

The CaboLabs adapter converts the same canonical content to the Version XML accepted by
CaboLabs's commit endpoint. Its 2026-12-21 run passed creation, read-back, audit, correction to
version 2, the version index and the contribution history. The documented single-composition
endpoint still returned version 1 (systolic 118) after version 2 (systolic 120) was accepted.
A direct check of the local database and version files confirmed both versions exist. The recorded
result is **partial**; see the
[retrieval finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md) and
[storage corroboration](../../demo/lhr-assessment/evidence/cabolabs-storage-check.json).

## Acceptance checks and limits

The EHRbase pass means that this 2.39.0 instance stored and returned this synthetic composition,
created a correction as a new version, retained the first version and exposed creation/modification
audit metadata through the VERSION API. It does not establish:

- that the server meets every OCC-LHR-R001 or OCC-LHR-R002 obligation;
- that a second repository product behaves the same way;
- that any clinical content is correct or complete;
- authentication, authorization, access control, scale, backup or recovery;
- accessibility, security, privacy or production readiness;
- independence from the software supplier.

The runs used the repository's local EHRbase compose stack or a local CaboLabs test stack and the
synthetic fixture above. A named independent assessor has not reproduced either. A pass on this one
requirement is not a conformance certificate. See the
[assessment programme](assessment-programme.md) for how evidence is recorded.
