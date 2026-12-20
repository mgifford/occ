# Confirmed factual corrections

Status: **applied in the Phase 0 change set**, 2026-12-19.

These are small, verified factual corrections kept separate from the Phase 0
baseline and documentation. They do not redesign or rewrite the public information
architecture, and they do not change the established evidence model, record IDs,
URLs or anchors. Generated HTML and API output were regenerated from canonical
sources with `python3 tools/build.py`.

## C01 — G14 did not reference all unknown-license records

**Verified before:** `data/gaps.json` G14 listed seven software IDs and said
“seven records”. `data/software.json` had 16 records with
`licensing.classification: "unknown"`.

**Correction:** G14 now lists all 16 IDs and says “16 records”.
[`docs/software/licence-backlog.md`](../software/licence-backlog.md) records the
original seven-record history and gives every current record a checked date,
finding and next action. `docs/roadmap.md` and the `llms.txt` count were changed
from seven to 16.

**Why seven was wrong:** The seven-item backlog was accurate when it was created on
2026-12-05. Nine later records added on 2026-12-15 also had unverified licensing,
but G14 was not updated. No record was deliberately excluded from a bounded
historical scope.

**Guard added:** `tools/validate_catalogue.py` now requires G14's `software_ids`
and name to match the complete set and count derived from `data/software.json`.
The set is currently:

`fhir-bridge`, `igrant-io`, `lhc-forms`, `medblocks-ehr-analytics-dlt`,
`medblocks-ehrbase-vitals`, `medblocks-epic-integration-course`,
`medblocks-fhir-benchmarking`, `medblocks-skills`, `medblocks-smart-on-fhir`,
`medblocks-sync-service`, `ohdsi-data-quality-dashboard`, `ohdsi-usagi`,
`ohs-fhir-foundations`, `opencr`, `prozorro-sale` and `sovereign-cloud-stack`.

No license classification was changed.

## C02 — WHO SMART Guidelines was expanded as SMART on FHIR

**Verified before:** generated `building-blocks.html`, `community.html` and
`who-dpi-h.html` applied the SMART on FHIR expansion to “WHO SMART Guidelines” and
nearby phrases. The explanation was generated from the generic `SMART` entry in
`data/glossary.json`.

**Correction:**

- added a separate `SMART Guidelines` glossary entry with the WHO expansion
  “Standards-based, Machine-readable, Adaptive, Requirements-based and Testable”;
- kept the existing `SMART` entry and its `glossary.html#smart` anchor for the
  SMART on FHIR sense;
- added a guard so generic `SMART` auto-expansion is skipped before “Guidelines”;
- normalized the source phrases to “WHO SMART Guidelines assets” and “SMART
  Guidelines content” where the source meant the WHO programme;
- regenerated the affected pages and added regression tests for both senses.

The canonical source is the [WHO SMART Guidelines page](https://www.who.int/teams/digital-health-and-innovation/smart-guidelines/).
The change is in the glossary data and generator, not in three HTML files.

## C03 — openEHR-on-SQL experiment was described as not executed

**Verified before:** `tools/build.py` generated a Sandbox paragraph saying OCC had
not executed the upstream openEHR-on-SQL CLI or DuckDB. The bounded experiment on
2026-12-15 executed it on DuckDB at a pinned commit.

**Correction:** the paragraph now records the narrow run: an upstream quickstart
Blood Pressure template, 3-table ODCS contract, 88/88 checks, a named 87/88
negative control and one dry-run composition export. It also states that PostgreSQL,
a live CDR commit, clinical fidelity and other templates were not tested. The
separate synthetic migration experiment remains distinct.

**Evidence:** [`demo/its-sql-experiment/README.md`](../../demo/its-sql-experiment/README.md)
and the [openEHR on SQL research note](../research/openehr-on-sql.md).

## C04 — openEHR standard assessment outdated by the authorization experiment

**Verified before:** one `data/governance.json` standard record said no
authorization experiment had been run. The local synthetic authorization experiment
was subsequently executed.

**Correction:** the record now says the separate synthetic experiment tests only a
local deterministic policy model and does not exercise openEHR access control or
establish authorization interoperability.

**Evidence:** [`sandbox.html#authorization-experiment`](../../sandbox.html#authorization-experiment)
and [`demo/authorization/README.md`](../../demo/authorization/README.md).

## C05 — assessment documentation still called the collection empty

**Verified before:** `docs/data-format.md` called `data/assessments.json` empty in
two places. It contains five proposed test plans, all `result: not-tested`.

**Correction:** the two statements now say that five proposed test plans exist and
that no OCC assessment has been executed. No result or review status was promoted.

**Evidence:** [`data/assessments.json`](../../data/assessments.json) and the
[assurance page](../../assurance.html#assessment-starter-pack).

## C06 — wording precision for the old migration diagram

**Finding:** the migration architecture diagram description used the present-tense
“the EHRbase import was not tested because the Docker daemon was unavailable”.
That remains true for the migration experiment, but the sentence did not say it
was limited to that experiment or time.

**Correction:** it now says that the import was not tested in this migration
experiment and that Docker was unavailable at the time. This does not claim that
EHRbase was generally untested; the separate EHRbase demonstrator and ANC preflight
are recorded elsewhere.

## What did not change

- No substantive content was deleted.
- No public URL, existing anchor or stable record ID was removed or renamed.
- No existing evidence qualification was weakened.
- No license classification was changed.
- No formal assessment result was created.
- No clinical validation, WHO endorsement, conformance or production claim was
  added.
- No navigation structure, brand, framework, tracking, analytics or remote
  dependency was introduced.

The complete generated output and protection baseline are recorded in
[baseline.md](baseline.md), [content-inventory.json](content-inventory.json) and
[the preservation baseline and observation](content-preservation.md).
