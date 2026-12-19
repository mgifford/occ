# EHRbase preflight for the ANC blood-pressure pilot

Status: **staged, not executed**, 2026-12-19. This folder holds everything needed for one bounded
EHRbase run. No EHRbase/CDR run has been performed yet; the evidence file does not exist until the
run.

## What this is for

The synthetic check in [`tools/anc_pilot.py`](../../../tools/anc_pilot.py) tests our own mapping
logic. This preflight is the independent check:

1. upload one operational template (OPT) to a real openEHR CDR;
2. create six EHRs (one per fictional woman);
3. commit five flat-JSON compositions for the valid blood-pressure contacts;
4. run two AQL queries: a row query that should return 5 rows over 3 distinct EHRs, and the draft
   ANC.IND.7 numerator query, which should return `3`.

It is a **plumbing preflight**. A pass means the template imports, the compositions conform and the
query returns what the fixtures predict. It is not clinical validation, not a WHO conformance result
and not the full ANC.IND.7 indicator (the cohort denominator is not modelled).

## Template provenance and status

- File: [`template/occ-anc-blood-pressure.v0.1.0.opt`](template/occ-anc-blood-pressure.v0.1.0.opt)
  (SHA-256 `a844096cff9512231a3ac506368f819ddfa0fafa32433430338d27ff42f31a4f`).
- Derived from the MIT-licensed `deak-ai/openehr-mcp-server` file
  `resources/vital_signs_basic.opt` at commit `8ead786f9486426beb5ede1f57fe139c32f89e83`
  (SHA-256 `2c8cebd75e361f132ab3d25ed22e79fc5e799f137679a14159ba82c020e715`).
  The upstream licence is copied at
  [`template/LICENSE-UPSTREAM-vital_signs_basic.txt`](template/LICENSE-UPSTREAM-vital_signs_basic.txt).
- Changes: removed the pulse, pulse-oximetry, height and body-weight observation children, leaving
  `openEHR-EHR-COMPOSITION.encounter.v1` with one `openEHR-EHR-OBSERVATION.blood_pressure.v2`;
  renamed the template ID and UID; added derivation metadata. The original German term definitions
  were left in place.
- It is a preflight harness, **not the final ANC template** and not the
  [`template-contract.json`](../template-contract.json) candidate contract. It does not model
  ANC.B8.DE22–DE26 (not taken and reasons), encounter/pregnancy context, validation constraints or
  LOINC bindings. Building an ANC-specific OPT with openEHR tooling remains a separate step.
- The template was not validated with openEHR tooling. The first EHRbase upload is its validation.

## Runbook

1. Start only the EHRbase half of the existing demonstrator (do **not** start DHIS2):

   ```zsh
   cd demo/ehrbase-dhis2
   docker compose up -d ehrdb ehrbase
   docker compose ps
   ```

2. From the repository root, run the staged check. It deletes any template with this ID, uploads the
   template, creates the EHRs and compositions, runs the queries, and writes
   `demo/anc-pilot/evidence/ehrbase-run.json`:

   ```zsh
   cd ../..
   python3 tools/anc_ehrbase_check.py
   ```

   It retries the template endpoint for up to 120 seconds while EHRbase starts. Defaults:
   `http://127.0.0.1:8080`, `ehrbase-user:SuperSecretPassword`, from
   [`demo/ehrbase-dhis2/compose.yaml`](../../ehrbase-dhis2/compose.yaml). Override with `--ehrbase`
   and `--auth`.

3. Check the printed summary and `demo/anc-pilot/evidence/ehrbase-run.json`. A pass has
   `"passed": true` and `"status": "executed-preflight"` with:

   - template upload `2xx`;
   - 6 EHRs created, 5 compositions created;
   - row query: 5 rows, 3 distinct EHRs;
   - draft AQL: count `3`.

4. Stop and remove the local containers and data so the laptop is not left running a database:

   ```zsh
   cd demo/ehrbase-dhis2
   docker compose down -v
   ```

   `down -v` wipes the local EHRbase/DHIS2 data volumes. Use it before a rerun too: the script
   deletes the template first, but existing compositions may block template replacement.

No-Docker dry run (checks the plan, payloads and queries only):

```zsh
python3 tools/anc_ehrbase_check.py --dry-run --out /tmp/anc-ehrbase-plan.json
```

## Why 3 rather than 2

The synthetic report has 6 women and 8 contacts: 5 valid-measurement contacts across 3 women
(`SYN-ANC-01`, `SYN-ANC-02`, `SYN-ANC-05`), plus one not-measured, two rejected, and one still open.
The row query counts distinct EHRs with a blood-pressure composition → 3. The synthetic ANC.IND.7
numerator, after applying the "closed in the reporting period" computation, is 2 (only SYN-ANC-01
and SYN-ANC-02). The preflight does not model the cohort closure, so it expects 3 and records the
difference in `notes`.

## What a pass would and would not show

A pass would show that the `blood_pressure.v2` archetype paths, the flat composition shape, the
encounter composition and the draft AQL syntax work in EHRbase 2.39.0 on synthetic data.

It would not show that:

- the mapping is clinically correct or terminology-bound;
- "blood pressure cannot be taken" can be represented (not in this template);
- repeats, the reporting cohort or the indicator denominator behave correctly;
- the ANC-specific template contract is valid;
- WHO has endorsed or verified anything.

## Failure handling

- If template upload fails, the response excerpt is recorded in `steps.template_upload.body_excerpt`.
  Do not hand-edit the OPT without re-deriving it from the upstream file and recording the change.
- If a composition fails, `steps.composition_create.results` shows the status; the flat JSON is in
  the dry-run plan (`--dry-run --out ...`).
- If the draft AQL fails, `steps.draft_aql.error` has the server message; the row query result is
  kept separately. Adjust the draft query and record the change in the same PR as the evidence.
- If the script cannot connect, the containers or port 8080 are not ready; check `docker compose ps`
  and `docker compose logs ehrbase`.

## Files

- [`template/occ-anc-blood-pressure.v0.1.0.opt`](template/occ-anc-blood-pressure.v0.1.0.opt) — derived preflight OPT.
- [`template/LICENSE-UPSTREAM-vital_signs_basic.txt`](template/LICENSE-UPSTREAM-vital_signs_basic.txt) — upstream MIT licence.
- [`../../../tools/anc_ehrbase_check.py`](../../../tools/anc_ehrbase_check.py) — dry-run and EHRbase runner.
- [`../../../tests/evidence/test_anc_ehrbase_check.py`](../../../tests/evidence/test_anc_ehrbase_check.py) — offline regression tests.
- [`../mapping.json`](../mapping.json) and [`../README.md`](../README.md) — candidate ANC mapping and synthetic check.
