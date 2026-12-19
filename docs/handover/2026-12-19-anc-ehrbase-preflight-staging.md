# Handover: ANC EHRbase preflight staging

Date: 2026-12-19. Scope: prepare the bounded EHRbase run for the ANC blood-pressure pilot without
starting Docker. Status: in review. PR: [#152](https://github.com/mgifford/occ/pull/152).

## What changed

- Added `demo/anc-pilot/ehrbase/`:
  - `template/occ-anc-blood-pressure.v0.1.0.opt` — an operational template derived from the
    MIT-licensed `deak-ai/openehr-mcp-server` `resources/vital_signs_basic.opt` at commit
    `8ead786f9486426beb5ede1f57fe139c32f89e83` (SHA-256 `2c8cebd7…`). It keeps
    `openEHR-EHR-COMPOSITION.encounter.v1` and one `openEHR-EHR-OBSERVATION.blood_pressure.v2`,
    removes the other observation children, renames the template ID and UID, and adds derivation
    metadata.
  - `template/LICENSE-UPSTREAM-vital_signs_basic.txt` — the upstream MIT licence.
  - `README.md` — the Docker runbook: start only `ehrdb` + `ehrbase` from
    `demo/ehrbase-dhis2/compose.yaml`, run the check, stop with `down -v`; includes expected results,
    failure handling and what a pass would not show.
- Added `tools/anc_ehrbase_check.py`: standard-library runner and dry-run. It reads the synthetic
  check, builds flat compositions for the five valid-measurement contacts, creates six EHRs, commits
  the compositions, runs a row query and the draft ANC.IND.7 numerator query, and records evidence.
  Expected: 6 EHRs, 5 compositions, 5 query rows over 3 distinct EHRs, draft AQL count 3.
- Added `tests/evidence/test_anc_ehrbase_check.py`: 7 offline tests covering the plan, flat payloads
  (initial reading only), query scoping, derived template attribution and the dry run.
- Updated `demo/anc-pilot/README.md` with the staged-preflight section, the root `README.md` demo
  entry, and `THIRD-PARTY-NOTICES.md` with the included derived template entry.
- Does not start Docker, run EHRbase, import a template, commit a composition, execute AQL, or
  create `demo/anc-pilot/evidence/ehrbase-run.json`.
- Does not change the requirements, WHO alignment, review register, gaps, generated HTML/API output
  or any existing evidence.

## Why a derived preflight template

The ANC-specific OPT still needs openEHR template tooling and unresolved model decisions
(ANC.B8.DE22–DE26, context, cohort). The preflight uses a public MIT vital-signs template trimmed to
the encounter and blood-pressure archetypes so the EHRbase mechanics can be tested now. It is not the
final ANC template and is not clinically reviewed. The candidate `template-contract.json` remains
the ANC mapping contract.

## Verification

- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 199 tests passed (7 new).
- `python3 tools/anc_ehrbase_check.py --dry-run --out /tmp/anc-ehrbase-plan.json`: 6 EHRs,
  5 compositions, 3 distinct EHRs with blood pressure expected; no network used.
- `python3 tools/build.py` twice: deterministic; 432 knowledge documents, 5,380 relationships, 0
  orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local
  targets resolve.
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 81 software, 5
  assessments).
- `python3 tools/validate_schemas.py` with `jsonschema`: 225 records across 22 schemas passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs`,
  `node tests/knowledge/search_test.mjs` and `node tests/knowledge/eval_test.mjs`: passed.
- Not run: Docker, EHRbase template upload, composition commits, AQL execution, openEHR tooling
  validation of the derived OPT, accessibility suite (no HTML/API change), FHIR/terminology
  validation and clinical review.

## Outstanding

- When a quiet Docker window is available, follow
  [the preflight README](../../demo/anc-pilot/ehrbase/README.md): start `ehrdb` + `ehrbase`, run
  `python3 tools/anc_ehrbase_check.py`, save the evidence, then `docker compose down -v`.
- The first upload is the template's validation. If it fails, record the server response; do not
  hand-edit the OPT without re-deriving and recording the change.
- The preflight tests the measured-pair happy path only: it emits initial readings, not repeats;
  the synthetic ANC.IND.7 numerator after cohort closure is 2, while the preflight expects 3 distinct
  EHRs with blood pressure. The difference is recorded in the evidence `notes`.
- A real ANC-specific OPT, not-taken representation, LOINC bindings, validation ranges and cohort
  context remain separately unresolved.
- The named-reviewer gap for the WHO/ITU DPI-H Appendix C crosswalk is unchanged: 63 rows
  `not-reviewed`, six decisions `proposed`, 25 rows unmapped, nine components unreviewed.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#anc-ehrbase-preflight-staging-2026-12-19). In short:

- Stage the Docker run before starting it: a pinned upstream template, a dry-run plan, expected
  counts and a stop step make the Docker window short.
- A preflight harness is not the clinical template. Say what it is trimmed from and what it omits.
- Count what the query can actually express. The preflight counts EHRs with blood pressure (3), not
  the cohort-restricted ANC.IND.7 numerator (2).
- Keep attribution with a derived artefact: upstream commit, SHA-256, MIT licence and change note.

## Related records

- [EHRbase preflight execution and fixes](2026-12-19-anc-ehrbase-preflight-run.md) — the follow-up run
- [EHRbase preflight README](../../demo/anc-pilot/ehrbase/README.md)
- [ANC blood-pressure pilot handover](2026-12-19-anc-blood-pressure-pilot.md)
- [ANC pilot demo](../../demo/anc-pilot/README.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [December 2026 lessons](../lessons/2026-12.md)
