# OCC-LHR-R001 test kit: store, read back and correct a composition

Status: proposed method, with a local automated run on 2026-12-21. It is not independent
verification or a product-wide conformance result.

This kit tests a narrow, observable part of
[OCC-LHR-R001](../../data/requirements.json) against an openEHR repository: can it store a synthetic
composition, return the same content, preserve provenance and audit metadata, and retain an earlier
version after a correction?

The current adapter targets EHRbase over its openEHR REST API. The same protocol must be repeated
against a second repository product before claiming a substitution result.

## Files and provenance

- [Protocol and fixture manifest](../../demo/lhr-assessment/protocol.json) — pinned IDs, SHA-256
  digests, the correction and scope.
- [Synthetic flat composition](../../demo/lhr-assessment/fixtures/composition-v1.flat.json) — the
  SYN-ANC-01-C1 synthetic contact from the existing ANC preflight. It is not patient data.
- [Operational template](../../demo/anc-pilot/ehrbase/template/occ-anc-blood-pressure.v0.1.0.opt) —
  the existing derived, MIT-licensed preflight template, unchanged. Its provenance and limits are in
  [the ANC preflight README](../../demo/anc-pilot/ehrbase/README.md).
- [Runner](../../tools/lhr_assessment.py) — standard library Python.
- [Runbook](../../demo/lhr-assessment/README.md).
- [EHRbase 2.39.0 run](../../demo/lhr-assessment/evidence/ehrbase-run.json) — 11 checks passed on
  2026-12-21. This is a local automated run, not independent verification.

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

The runner writes a test-run report with each check's expected and observed value. It does not
write to `data/assessments.json` and does not create an accepted assessment result.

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

## Acceptance checks and limits

The pass means that this EHRbase 2.39.0 instance stored and returned this synthetic composition,
created a correction as a new version, retained the first version and exposed creation/modification
audit metadata through the VERSION API. It does not establish:

- that the server meets every OCC-LHR-R001 or OCC-LHR-R002 obligation;
- that a second repository product behaves the same way;
- that any clinical content is correct or complete;
- authentication, authorization, access control, scale, backup or recovery;
- accessibility, security, privacy or production readiness;
- independence from the software supplier.

The run used the repository's local EHRbase compose stack and the synthetic fixture above. A named,
independent assessor has not reproduced it. A pass on this one requirement is not a conformance
certificate. See the [assessment programme](assessment-programme.md) for how evidence is recorded.
