# OCC-LHR-R001 assessment kit

This directory holds the shared fixture, protocol and local run evidence for the first software
assessment kit. The method is described in
[`docs/assurance/occ-lhr-r001-test-kit.md`](../../docs/assurance/occ-lhr-r001-test-kit.md).

All three local runs use the synthetic ANC blood-pressure contact SYN-ANC-01-C1. They check storage,
read-back, a correction, both retained versions and the openEHR audit records.

| Adapter | Software | Checks | Recorded result | Report |
| --- | --- | ---: | --- | --- |
| EHRbase openEHR REST | EHRbase 2.39.0 | 11 of 11 passed | pass | [`ehrbase-run.json`](evidence/ehrbase-run.json) |
| CaboLabs v1 REST | CaboLabs EHRServer 2.3 at `ca4088c6` | 13 of 14 passed | partial | [`cabolabs-run.json`](evidence/cabolabs-run.json) |
| FerroEHR openEHR REST | FerroEHR 5.7.0 | 11 of 11 passed | pass | [`ferroehr-run.json`](evidence/ferroehr-run.json) |

These are bounded, local automated API tests. They are not independent verification, clinical
validation, security or accessibility review, or product-wide conformance results.

The CaboLabs run found that after version 2 was accepted, `GET /rest/v1/compositions/{composition_uid}`
still returned version 1. The version index, contribution history and stored version files show
version 2. Read the [retrieval finding](../../docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md) and
its [storage corroboration](evidence/cabolabs-storage-check.json).

## EHRbase runbook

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
template deletion returned 405 in EHRbase 2.39.0. Check the plan without a server with
`python3 tools/lhr_assessment.py --dry-run`.

## CaboLabs runbook

The adapter was run against CaboLabs EHRServer 2.3 built from source commit
`ca4088c6e78fb458346e1591b542f79532690400`. The upstream repository is Apache-2.0 licensed. It is
a Grails 3.3.10 / Java 8 application with its own `/rest/v1` API and requires a separate adapter.

A local run was assembled from the upstream source:

1. Clone `https://github.com/ppazos/cabolabs-ehrserver` at that commit and build the WAR with Grails
   3.3.10 on Java 8. We used the Grails 3.3.10 distribution and `eclipse-temurin:8-jdk-jammy`; the
   build produced `build/libs/app-2.3.war` and `app-2.3.war.original`.
2. Start MySQL. Upstream's compose pins MySQL 5.7, which has no ARM64 image here; the local run used
   MySQL 8.0 with `create-drop`, the same schema values and a fresh database.
3. Copy
   [`fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt`](fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt)
   into the default organization's folder under the running server's `opts` repository, for example
   `docker-compose/opts/e9d13294-bce7-44e7-9635-8e906da0c914/occ_anc_blood_pressure_v0_1_0.opt`,
   and restart the server. The template then appears in `GET /rest/v1/templates`.
4. Run the adapter against the clean local server:

```zsh
python3 tools/lhr_assessment_cabolabs.py \
  --base-url http://127.0.0.1:8888 --wait 120 \
  --software-version 2.3+source.ca4088c6 \
  --out demo/lhr-assessment/evidence/cabolabs-run.json
```

The CaboLabs OPT adds one `xmlns:xs` declaration to the shared OPT so its XML Schema validator
accepts the existing `xsi:type="xs:string"` nodes; no model or value changed. The default local
credentials are CaboLabs's documented bootstrap test account; do not reuse its secret or expose the
server.

The adapter's source-derived commit response is written to
[`evidence/cabolabs-run.json`](evidence/cabolabs-run.json). The storage check is local corroboration
only, not part of the public API result. Use a disposable stack and remove it after capturing
evidence.

## FerroEHR runbook

FerroEHR 5.7.0 publishes a standalone quickstart Compose file and multi-arch images. Download the
release file and check its published SHA-256 before starting it:

```zsh
mkdir -p /tmp/occ-ferroehr-run && cd /tmp/occ-ferroehr-run
curl -fsSLO https://github.com/FerroHEALTH/FerroEHR/releases/download/v5.7.0/docker-compose.yml
curl -fsSLO https://github.com/FerroHEALTH/FerroEHR/releases/download/v5.7.0/docker-compose.yml.sha256sum
shasum -a 256 -c docker-compose.yml.sha256sum
FERROEHR_EHR_INDEX=local FERROEHR_PORT=8082 docker compose -p occ-ferroehr-lhr up -d --wait
python3 /path/to/occ/tools/lhr_assessment.py --adapter ferroehr \
  --ehrbase http://127.0.0.1:8082/ferroehr/rest/openehr/v1 \
  --auth ferroehr:ferroehr --wait 120 \
  --out /path/to/occ/demo/lhr-assessment/evidence/ferroehr-run.json
FERROEHR_EHR_INDEX=local FERROEHR_PORT=8082 docker compose -p occ-ferroehr-lhr down -v
```

The quickstart's development credentials are `ferroehr:ferroehr`; use only the loopback test
stack and remove its volumes after the run. The `local` index posture avoids using FerroPIX for
this check. The `ferroehr` adapter automatically selects the FerroEHR flat fixture and media type.
The recorded quickstart manifest SHA-256 is
`489a457aa7779d0471b2d4754b743867f666e81d480d78db53ebdfd522a9f9a2`; the record lives in the
protocol's `ferroehr` block. FerroEHR is source-available under BUSL-1.1, not unrestricted open
source. This is evaluation use only.

## Files

- [`protocol.json`](protocol.json): pinned fixtures, digests, correction and scope.
- [`fixtures/composition-v1.flat.json`](fixtures/composition-v1.flat.json): shared EHRbase flat input.
- [`fixtures/composition-v1.ferroehr.flat.json`](fixtures/composition-v1.ferroehr.flat.json): the same input without the FerroEHR-unsupported `blood_pressure/time` key.
- [`fixtures/composition-content.canonical.json`](fixtures/composition-content.canonical.json):
  the same synthetic content as openEHR canonical JSON.
- [`fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt`](fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt):
  the CaboLabs namespace-adjusted template.
- [`evidence/ehrbase-run.json`](evidence/ehrbase-run.json),
  [`evidence/cabolabs-run.json`](evidence/cabolabs-run.json) and
  [`evidence/ferroehr-run.json`](evidence/ferroehr-run.json): the cleaned local run reports.
- [`evidence/cabolabs-storage-check.json`](evidence/cabolabs-storage-check.json): local database
  and version-file corroboration.
- [`tools/lhr_assessment.py`](../../tools/lhr_assessment.py) and
  [`tools/lhr_assessment_cabolabs.py`](../../tools/lhr_assessment_cabolabs.py): runners and checks.
- [`tests/evidence/test_lhr_assessment.py`](../../tests/evidence/test_lhr_assessment.py) and
  [`tests/evidence/test_lhr_assessment_cabolabs.py`](../../tests/evidence/test_lhr_assessment_cabolabs.py):
  offline regression tests.

The template and fixture are derived from the existing synthetic ANC preflight. See
[its README](../anc-pilot/ehrbase/README.md) for template provenance and licence.
