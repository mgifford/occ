# EHRbase preflight for the ANC blood-pressure pilot

Status: **executed preflight**, 2026-12-19. One bounded EHRbase run passed on synthetic data; see
[the evidence](../evidence/ehrbase-run.json) and the run result below. This is still a plumbing
preflight, not clinical or WHO-conformance evidence.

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

## Run result (2026-12-19)

Executed against `ehrbase/ehrbase:2.39.0` and `ehrbase/ehrbase-v2-postgres:16.2` from
[`demo/ehrbase-dhis2/compose.yaml`](../../ehrbase-dhis2/compose.yaml), with a clean database
(`docker compose down -v` before start). The evidence is
[`../evidence/ehrbase-run.json`](../evidence/ehrbase-run.json):

- template upload: **201**; web-template tree ID `occ-anc-blood-pressure.v0.1.0` matches the
  template ID;
- 6 EHRs created (201), 5 flat compositions created (201) for the five valid-measurement contacts;
- row query: **5 rows, 3 distinct EHRs**;
- draft ANC.IND.7 numerator AQL: **count 3** (HTTP 200);
- result: `"status": "executed-preflight"`, `"passed": true`; started `19:34:36Z`, finished
  `19:34:38Z` on 2026-12-19.

What the first live attempts exposed, now fixed in the template, runner and draft AQL:

1. EHRbase 2.39.0 needs the **flat media type** `application/openehr.wt.flat.schema+json`; sending
   the same object as `application/json` is parsed as canonical JSON and returns the misleading
   "Composition missing mandatory attribute: name".
2. A flat-JSON composition POST needs the **`?templateId=<id>` query parameter**; without it
   EHRbase reports a 500 `Template null not found`.
3. Flat paths use the **web-template `tree.id`** prefix. In this OPT that value came from the
   composition-root term text, which had to be renamed to the new template ID as well.
4. EHRbase 2.39.0's AQL parser rejects `IS NOT NULL`; the draft query now relies on template
   validity for required elements and units.
5. `DELETE /definition/template/adl1.4/{id}` returned 405 in this version, so the runner records it
   and a clean `docker compose down -v` before a rerun is the reliable reset.
6. `docker compose up -d` returns when the container starts, not when the app is ready. A run
   started immediately after `up` could hit `ConnectionResetError` at the first request (the
   template delete). The runner now waits up to `--wait` seconds for the EHRbase REST API before any
   request; `--wait 0` disables that wait.

## Template provenance and status

- File: [`template/occ-anc-blood-pressure.v0.1.0.opt`](template/occ-anc-blood-pressure.v0.1.0.opt)
  (SHA-256 `a711ccafb22669be580cdec8f2bcbc318db19d00bf224b772057cbb28c03975f`).
- Derived from the MIT-licensed `deak-ai/openehr-mcp-server` file
  `resources/vital_signs_basic.opt` at commit `8ead786f9486426beb5ede1f57fe139c32f89e83`
  (SHA-256 `2c8cebd75e361f132ab3d25ed22e79fc5e799f137679a14159ba82c020e715`).
  The upstream licence is copied at
  [`template/LICENSE-UPSTREAM-vital_signs_basic.txt`](template/LICENSE-UPSTREAM-vital_signs_basic.txt).
- Changes: removed the pulse, pulse-oximetry, height and body-weight observation children, leaving
  `openEHR-EHR-COMPOSITION.encounter.v1` with one `openEHR-EHR-OBSERVATION.blood_pressure.v2`;
  renamed the template ID, composition-root term text and UID; added derivation metadata. The
  original German term definitions were left in place. The composition-root term text was renamed
  because EHRbase derives the web-template tree ID (the flat-path prefix) from it; it must match the
  registered template ID for flat compositions to resolve.
- It is a preflight harness, **not the final ANC template** and not the
  [`template-contract.json`](../template-contract.json) candidate contract. It does not model
  ANC.B8.DE22–DE26 (not taken and reasons), encounter/pregnancy context, validation constraints or
  LOINC bindings. Building an ANC-specific OPT with openEHR tooling remains a separate step.
- The template was not validated with openEHR tooling; the 2026-12-19 EHRbase upload (201) accepted
  it as an operational template.

## Runbook

1. Start only the EHRbase half of the existing demonstrator (do **not** start DHIS2):

   ```zsh
   cd demo/ehrbase-dhis2
   docker compose up -d ehrdb ehrbase
   docker compose ps
   ```

2. From the repository root, run the check. It attempts to delete any template with this ID
   (EHRbase 2.39.0 returns 405 here; use a clean `down -v` before a rerun), uploads the template,
   creates the EHRs and compositions, runs the queries, and writes
   `demo/anc-pilot/evidence/ehrbase-run.json`:

   ```zsh
   cd ../..
   python3 tools/anc_ehrbase_check.py
   ```

   It waits up to 120 seconds for the EHRbase REST API before its first request, then runs the
   template upload, EHRs, compositions and queries. Defaults:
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

   `down -v` wipes the local EHRbase/DHIS2 data volumes. Use it before a rerun too; the template
   delete endpoint returned 405 in this EHRbase version.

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

## What this pass shows and does not show

The pass shows that the `blood_pressure.v2` archetype paths, the flat composition shape, the
encounter composition and the draft AQL syntax work in EHRbase 2.39.0 on synthetic data.

It does not show that:

- the mapping is clinically correct or terminology-bound;
- "blood pressure cannot be taken" can be represented (not in this template);
- repeats, the reporting cohort or the indicator denominator behave correctly;
- the ANC-specific template contract is valid;
- WHO has endorsed or verified anything.

## Failure handling

- If template upload fails, the response excerpt is recorded in `steps.template_upload.body_excerpt`.
  Do not hand-edit the OPT without re-deriving it from the upstream file and recording the change.
- If a composition fails, `steps.composition_create.results` shows the status and a response
  excerpt; the flat JSON is in the dry-run plan (`--dry-run --out ...`).
- If the draft AQL fails, `steps.draft_aql.error` has the server message; the row query result is
  kept separately. Adjust the draft query and record the change in the same PR as the evidence.
- If the script cannot connect, the containers or port 8080 are not ready; check `docker compose ps`
  and `docker compose logs ehrbase`.

## Files

- [`template/occ-anc-blood-pressure.v0.1.0.opt`](template/occ-anc-blood-pressure.v0.1.0.opt) — derived preflight OPT.
- [`template/LICENSE-UPSTREAM-vital_signs_basic.txt`](template/LICENSE-UPSTREAM-vital_signs_basic.txt) — upstream MIT licence.
- [`../../../tools/anc_ehrbase_check.py`](../../../tools/anc_ehrbase_check.py) — dry-run and EHRbase runner.
- [`../../../tests/evidence/test_anc_ehrbase_check.py`](../../../tests/evidence/test_anc_ehrbase_check.py) — offline regression tests.
- [`../evidence/ehrbase-run.json`](../evidence/ehrbase-run.json) — the executed run evidence.
- [`../mapping.json`](../mapping.json) and [`../README.md`](../README.md) — candidate ANC mapping and synthetic check.
