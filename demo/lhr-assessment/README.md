# OCC-LHR-R001 assessment kit: EHRbase adapter

This directory holds the fixture, protocol and local run evidence for the first shared software
assessment kit. The method is described in
[`docs/assurance/occ-lhr-r001-test-kit.md`](../../docs/assurance/occ-lhr-r001-test-kit.md).

The first run used EHRbase 2.39.0 with the existing synthetic ANC blood-pressure template and the
SYN-ANC-01-C1 synthetic contact. It checked storage, read-back, a correction, both retained versions,
and the openEHR VERSION audit records. The report is at
[`evidence/ehrbase-run.json`](evidence/ehrbase-run.json): 11 checks passed on 2026-12-21.

This is a bounded automated test run. It is not independent verification, clinical validation,
security or accessibility review, or a product-wide conformance result. The kit has not yet been
run against CaboLabs EHRServer; that run is the next step for the paired longitudinal-record test.

## Runbook

Start the existing local EHRbase stack with a clean database. Do not start the DHIS2 profile.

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

The default endpoint is `http://127.0.0.1:8080` with the demo credentials from the compose file.
Override with `--ehrbase` and `--auth`. A clean database is required for this adapter because
template deletion returned 405 in EHRbase 2.39.0.

Check the plan without a server:

```zsh
python3 tools/lhr_assessment.py --dry-run
```

## Files

- [`protocol.json`](protocol.json): pinned template, fixture digests, correction and scope.
- [`fixtures/composition-v1.flat.json`](fixtures/composition-v1.flat.json): synthetic composition.
- [`evidence/ehrbase-run.json`](evidence/ehrbase-run.json): the 2026-12-21 local run report.
- [`tools/lhr_assessment.py`](../../tools/lhr_assessment.py): runner and checks.
- [`tests/evidence/test_lhr_assessment.py`](../../tests/evidence/test_lhr_assessment.py): offline
  regression tests.

The template and fixture are derived from the existing synthetic ANC preflight. See
[its README](../anc-pilot/ehrbase/README.md) for template provenance and licence.
