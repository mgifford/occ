# ANC pilot and requirements provenance — reviewed lessons (2026-12-19)

Scope: the durable practice from the issue #139 work — the requirements-provenance decision, the
ANC blood-pressure candidate mapping and synthetic check, the EHRbase preflight, and the stop point
at clinician/terminology review. This is the **reviewed, consolidated record**. The dated sections in
[the December 2026 cycle](2026-12.md) remain the detailed record and keep their existing anchors.

The review added the cross-cutting lessons from the last integration failures (interactive zsh,
stale checkout, run-specific evidence) and the boundary where the engineering work stops.

## Upstream evidence and provenance

- **A crosswalk is not a baseline.** Keep a candidate alignment in a dated review register with source
  edition and reviewer status; do not change requirement sources or make it normative without an
  explicit decision. See [ADR 0010](../adr/0010-requirements-provenance.md).
- **Trace provenance in both directions.** A WHO review row that names a requirement, and a decision
  that proposes one, do not tell a reader of the requirement where its obligation came from. Record
  `derived_from` on the requirement and validate it against the decision's rows as a set.
- **Check that the artefact exists and what type it is before naming a next step.** In DPI-H Draft
  V1.0 the LIMR is a component requirement set, not a WHO-hosted repository of ANC logical models;
  `smart-anc` is an L3 FHIR IG of Observation profiles, Questionnaires and PlanDefinition/Library
  resources, not a logical-model catalogue. The DAK spreadsheets remain the L2 source.
- **Retrieve before declaring unavailable; record the route, date and digest.** The legacy
  `apps.who.int` links returned a DSpace application shell, while the IRIS DSpace API resolved the
  same WHO handles to the workbook bitstreams (2026-12-19).
- **Record the licence before reusing an upstream artefact.** The ANC DAK is CC BY-NC-SA 3.0 IGO:
  do not redistribute the workbooks; quote only the needed facts and identifiers. The derived
  preflight OPT is MIT, with the upstream commit, SHA-256 and licence text kept alongside it.
- **Preserve ambiguity in the source rather than resolving it silently.** ANC.IND.7's denominator
  definition and computation disagree; the DAK gives 60–260 mmHg for diastolic as well as systolic.
  Record both, state which one a calculation uses, and flag the range for clinical review.

## Mapping and synthetic evidence

- **"Not measured" is not "missing data".** ANC.B8.DE22–DE26 have no mapped target in the
  blood-pressure archetype; keep that unresolved instead of leaving nulls ambiguous.
- **A synthetic proportion is a fixture check, not an estimate.** State the construction, denominator
  choice and scope so a 40.0% fixture result cannot be read as ANC.IND.7 performance.
- **A preflight harness is not the clinical template.** Say what it was derived from and what it
  omits; do not let a passing harness be read as validation of the ANC model.
- **Count what the query can actually express.** The preflight counts 3 EHRs with blood pressure,
  not the cohort-restricted ANC.IND.7 numerator of 2. Record the difference in the evidence notes.
- **Stage the Docker run before starting it.** A pinned template, a dry-run plan, expected counts,
  evidence paths and a stop step make the Docker window short and keep the laptop cost bounded.
- **Check the artefact counts you report.** The synthetic check accounts for 6 women, 8 contacts,
  5 valid-measurement contacts, 6 measurement events, 1 not measured and 2 rejected; state these
  alongside any percentage.

## Running it in EHRbase

- **Test integration assumptions against the actual engine.** EHRbase 2.39.0 needed the flat media
  type `application/openehr.wt.flat.schema+json` and the `?templateId=<id>` query parameter on flat
  composition POSTs. Sending flat JSON as `application/json` produced a misleading "Composition
  missing mandatory attribute: name"; omitting `templateId` produced a 500 `Template null not found`.
- **The flat-path prefix is the served web-template `tree.id`, which may come from term text rather
  than `<template_id>`.** After renaming a derived template, check the served web template and align
  the tree ID before building flat payloads.
- **AQL grammar support is version-specific.** EHRbase 2.39.0 rejected `IS NOT NULL`; test queries
  against the engine and simplify rather than assuming syntax. Keep the row query and the draft
  count query separate.
- **Treat a failed first execution as evidence.** Keep the response excerpts; they identified the
  concrete fixes. Reset the disposable database with `docker compose down -v`, rerun, and commit the
  clean pass rather than the failure.
- **`docker compose up -d` means the container started, not that the app accepts connections.** Wait
  for the REST API before the first request; do not put retry logic only on a later step. Guard
  non-essential calls (the 405 template delete) so one expected rejection cannot abort a run.
- **Verify the fix with the exact failing sequence** — immediate `up` then the script — not only
  against a pre-warmed server. Record the readiness result (attempts, waited seconds) in the
  evidence.
- **Stop the containers and remove the disposable data after the evidence is captured.** The
  runbook uses `docker compose down -v` from `demo/ehrbase-dhis2`; do not leave a database running
  on the laptop.
- **A rerun changes the evidence file** (timestamps, EHR IDs, readiness). Decide whether the file is
  a committed exemplar or a latest-state record; restore the exemplar or commit the new run
  deliberately, do not leave it dangling.

## Checkout, shell and environment

- **The shell is part of the runbook.** Primary development is macOS with interactive zsh; inline
  `# ...` comments become arguments there (`interactive_comments` is not set). Put explanation
  outside copy-paste command blocks. This is now recorded in [AGENTS.md](../../AGENTS.md).
- **Check the checkout before diagnosing a failure.** A stale branch (based on #152 but missing the
  #153 fixes) produced a convincing but false "preflight failed" result. Check
  `git branch --show-current`, `git status --short` and the files' hashes against `origin/main`
  before debugging the service.
- **Shared checkout: use a worktree.** When another session is on a different branch with
  uncommitted work, create a worktree for new work and do not switch branches or discard changes.
- **Record environment constraints where agents will see them.** If the user has to say "I use a
  Mac with zsh" or "Docker is heavy on this laptop" more than once, write it in `AGENTS.md` and the
  relevant runbook rather than relying on memory.

## Stop boundary

- **Engineering evidence is not clinical review.** The anchor, AQL and flat-format work can be
  finished and verified; deciding whether the diastolic range is right, how not-taken is modelled,
  how LOINC binds in a template, or what the reporting cohort is needs a clinician, terminologist
  or named reviewer.
- **Record the reviewer ask and stop.** Leave the issue open, point to the specific open questions
  and the handover's Outstanding section, and do not fill the gap with more unreviewed content.
  "All checks pass" does not move a `proposed` or `candidate` record to reviewed.

## Recording the lesson

- **Write durable lessons in `docs/lessons/` in the same PR as the change** — not only in an issue,
  an issue comment or a handover. Issues and comments are status and discussion; they are not
  reviewed with the change and may close.
- **Cross-project practice goes in the user-level `~/.ai` reflection record.** That record is
  written from the template and consolidated later; its `lessons.md` is owner-curated and must not
  be edited by agents.
- **Point to the lesson; do not copy it into the issue.** An issue or PR can link to the indexed
  lessons entry for context.

## Detailed records

- [Requirements provenance and WHO alignment](2026-12.md#requirements-provenance-and-who-alignment-2026-12-19)
- [ANC pilot scoping and upstream availability](2026-12.md#anc-pilot-scoping-and-upstream-availability-2026-12-19)
- [ANC mapping and synthetic check](2026-12.md#anc-mapping-and-synthetic-check-2026-12-19)
- [ANC EHRbase preflight staging](2026-12.md#anc-ehrbase-preflight-staging-2026-12-19)
- [ANC EHRbase preflight execution](2026-12.md#anc-ehrbase-preflight-execution-2026-12-19)
- [ANC EHRbase startup race](2026-12.md#anc-ehrbase-startup-race-2026-12-19)
- [ANC pilot demo](../../demo/anc-pilot/README.md) and [EHRbase preflight](../../demo/anc-pilot/ehrbase/README.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
