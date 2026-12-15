# Bounded upstream ITS-SQL experiment

Status: evidence note, 2026-12-15. This is a bounded execution of the **upstream**
`medblocks/openehr-on-sql` reference implementation (`ehrsql`). It is not the hand-authored synthetic
baseline in `demo/migration/`, and it is not an independent clinical or conformance assessment.

The experiment exists to answer a narrow question: does the pinned upstream implementation compile the
upstream quickstart template, validate the upstream example rows, reject a known invalid value, and
export a composition in the way its documentation describes? It does **not** test clinical fidelity,
institutional migration, PostgreSQL, or any CDR.

## Pinned inputs

| Item | Value |
| --- | --- |
| Repository | `https://github.com/medblocks/openehr-on-sql` |
| Commit | `e8b2ebe54057d3ba489d8111f4248ff0312c8f4a` (2026-12-11) |
| Package version | `openehr-on-sql` 0.1.0 (no release/tag at the pin) |
| `ehrsql` | 0.1.0 (`ehrsql version`) |
| Data Contract CLI | 1.2.12 (`datacontract --version`) |
| DuckDB | 1.5.6 (Python driver) |
| Python | 3.14.5 |
| Upstream examples | `examples/quickstart/blood_pressure.opt`, `data.sql`, `servers.yaml` |
| Specification status | `DEVELOPMENT` (not an adopted openEHR standard) |

The upstream clone was shallow (`git clone --depth 1`) and installed into a temporary virtual
environment outside the OCC repository. No upstream code was modified.

## Commands and observations

Run from the upstream `examples/quickstart` directory with the pinned commit checked out.

1. **Compile** the upstream Blood Pressure operational template:

   ```sh
   ehrsql compile blood_pressure.opt -o blood_pressure.yaml
   ```

   Observed: `3 tables` written; the contract identifies itself as `apiVersion: v3.2.0`,
   `id: openehr-on-sql:Blood Pressure`, `version: 0.1.0`, `status: draft`.

2. Generate SQL DDL from the ODCS contract with the Data Contract CLI, and load the upstream example
   rows into DuckDB:

   ```sh
   datacontract export sql --dialect postgres blood_pressure.yaml --output tables.sql
   # load tables.sql and examples/quickstart/data.sql into quickstart.duckdb
   ```

   Observed: 2 rows loaded into `blood_pressure`.

3. **Validate** the example rows against the contract:

   ```sh
   ehrsql test blood_pressure.yaml --servers servers.yaml
   ```

   Observed:

   ```text
   passed: 88 of 88 checks passed
   ```

4. **Negative control**: change one `position` value to one the template does not allow
   (`'Seated'`), rerun `ehrsql test`, then restore it. Observed:

   ```text
   failed  blood_pressure.position: Check that field position has invalid_count = 0  (Actual invalid_count(position) was 1, expected = 0)
   failed: 87 of 88 checks passed
   ```

   The failure names the table, column, rule and count. This confirms the documented negative path on
   this fixture; it does not establish that every validation rule is correct.

5. **Export** to canonical openEHR composition JSON in dry-run mode:

   ```sh
   ehrsql export blood_pressure.yaml blood_pressure.opt --servers servers.yaml --dry-run out/
   ```

   Observed: `1 built` (`visit-1.json`). The two readings in one visit became one composition. The
   exported object carried `language: en` (`ISO_639-1`) and `territory: US` (`ISO_3166-1`), category
   `event`, a `PARTY_IDENTIFIED` composer name from the fixture, an `EVENT_CONTEXT` start time
   normalised to UTC (`2026-03-01T08:00:00+00:00`), and `other care` (`openehr` code `238`) as the
   setting. No `feeder_audit` object was present.

## What the experiment supports

- The pinned upstream CLI compiles the upstream example template and produces an ODCS v3.2.0 contract.
- The generated contract validates the upstream example rows in DuckDB through the Data Contract CLI
  (88 of 88 checks) and reports a deliberately invalid value with a named failing rule (87 of 88).
- The upstream export path produces canonical openEHR composition JSON from validated rows without a
  CDR, using defaults observed above.
- The experiment adds a small amount of **execution evidence** to what was previously documentation-only
  in `docs/research/openehr-on-sql.md`.

## Blockers and what was not attempted

- **PostgreSQL** was not exercised; only DuckDB is reported here (the upstream tests DuckDB and
  PostgreSQL; this run used DuckDB only).
- **CDR commit** (`--cdr`) was not attempted: no isolated EHRbase or FerroEHR environment was available
  in this run, and no free-text production use of FerroEHR (BUSL 1.1) was set up. Docker was not
  reachable from the environment (`docker info` did not return).
- **Changed-source-row behaviour**, concurrent writers, template evolution and multiple contracts were
  not tested.
- **Clinical fidelity** was not assessed; the template and rows are synthetic quickstart examples.
- **Accessibility and security** of the browser demo and CLI were not tested.
- The upstream quickstart's documented exact output may differ for other commits; pin before repeating.

## Relation to other OCC material

- `docs/research/openehr-on-sql.md` records the specification study, limits and the experiment result.
- `demo/migration/` is a separate OCC hand-authored contract baseline; do not describe it as an ITS-SQL
  reproduction.
- `docs/research/migration-research-guidance.md` states the claim-type cautions that still apply:
  contract validation is not clinical correctness, and export is not lossless migration.
