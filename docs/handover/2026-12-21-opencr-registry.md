# Handover: OpenCR registry kit, partial result and MIT licence correction

Date: 2026-12-21. Branch: `assessment/opencr-registry-kit`, opened from `origin/main` at `892c159f`
(PR #177 merged); merged `origin/main` at `223c9d56` (PR #186, Phase 1C navigation) and rebuilt.
PR: [#187](https://github.com/mgifford/occ/pull/187).
Worktree: `/private/tmp/occ-assessment-opencr`.

## What changed

- **Licence corrected.** OpenCR's upstream repository `intrahealth/client-registry` has a MIT
  `LICENSE` at commit `7569452` (SHA-256 `2fe471e4…`). The software record now says open-source /
  MIT, verified 2026-12-21. G14 drops from 16 to 15 unknown-licence records, and the licence
  backlog moves OpenCR to the resolved table. Dependency licences for the full HAPI/OpenSearch
  stack are still not reviewed.
- **New OCC-REGISTRY-R001 kit.** Added the protocol, five synthetic patient fixtures, the
  standard-library runner, an offline test file, the method and the runbook under
  `demo/registry-assessment/` and `docs/assurance/occ-registry-r001-test-kit.md`.
- **Local OpenCR run: 41 of 42 checks, result partial.** OpenCR's default deterministic matching
  rule (potential threshold 4, automatic 6) produced the expected outcomes:
  - two clients agreeing on five fields scored 5, each got its own golden record, and the second
    was flagged `potentialMatches`;
  - the `resolve-match-issue` payload merged them, cleared the flag, kept both identifiers and
    made the old golden `replaced-by`;
  - `break-match` split them and wrote `brokenMatch` extensions plus an AuditEvent; later
    break/unbreak of a score-6 automatic match restored the original link;
  - exact duplicate clients auto-linked at score 6;
  - after splitting two similar golden groups, a third client got `conflictMatches` with audit
    detail naming one auto and one distinct conflict candidate.
- **Failed acceptance check.** `resolve-match-issue` did not write a new AuditEvent: the event
  count stayed at 2. The merge is traceable through Patient/golden version history and the
  `humanAdjudication` tag, but that is not a dedicated audit event and identifies no actor.
  The acceptance criterion "unresolved matches, merges and corrections are auditable" is
  therefore only partly met; the recorded result is **partial** (not pass).
- **Audit time observation.** All 11 AuditEvents had `recorded` timestamps 12 hours earlier than
  HAPI's `meta.lastUpdated`. This was recorded, not separately scored.
- **Deployment/provenance limits.** The latest published `intrahealth/opencr` image contains
  source commit `bb06e1a9` (2024-05-28), older than repository HEAD `7569452` (2025-04-01).
  The run targets that image, not HEAD. HAPI FHIR 5.1.0, OpenSearch 2.1.0 and OpenCR are
  linux/amd64 images run through emulation on an arm64 Docker host. The bundled server and
  client HTTPS test certificates expired 2024-05-29; the runner disables local TLS verification
  and first uses the documented development admin login. This is not a security assessment.
- Updated assessment summaries to 3 pass, 2 partial, 2 not tested; OpenCR is no longer
  `proposed-test` / `not-tested`. Updated the programme, runbook links, data format, README,
  llms, knowledge summaries and reproduction brief. Published the new kit link in assessment
  documentation.
- Preservation baseline `occ-preservation-2026-12-21-opencr-registry` was promoted. The G14
  anchor moved from `…for-16-records` to `…for-15-records` because its title includes the
  count; the removed OpenCR link was only the old G14 list entry. No unrelated page or anchor
  was removed. Comparison is empty after promotion.

## Verification

- OpenCR clean run — 42 checks, 41 pass, 1 fail (`merge_resolution_writes_audit_event`).
  The run started from 0 patients and 0 audit events, and every identifier stayed unchanged.
- `python3 tools/build.py`, `python3 tools/validate_catalogue.py`, `python3 tools/check.py` — pass.
- Schema validation — 229 records across 23 schemas; catalogue has 7 assessments.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 323 tests pass after the merge.
- Node knowledge evaluation, discovery, search, planner, MCP worker/parity and server card — pass.
- The loopback OpenCR stack (HAPI, OpenSearch and OpenCR) was removed after the run.
- After merging Phase 1C (`223c9d56`), `tools/build.py`, Pagefind, catalogue, schema, checks and
  Node suites pass; the evidence suite is 323 tests. The OpenCR comparison was re-run against
  main's Phase 1C baseline and re-promoted before the merge commit.
- Not run: independent reproduction, Snowstorm, X-Road, browser accessibility suite or any
  production deployment. No upstream contact was made.

## Outstanding

- The merge AuditEvent gap is a finding for the OpenCR maintainers. Do not contact upstream
  without maintainer approval. A follow-up should check whether a newer source build (HEAD or a
  future published image) writes an explicit adjudication event.
- Independent reproduction remains open in issue #178 and the reproduction brief.
- Snowstorm still requires a licensed SNOMED CT edition; X-Road needs a multi-party environment.
- The older published OpenCR image was tested even though repository HEAD has later commits.
  Re-test HEAD only as a separately recorded software version.
- Re-test if OpenCR publishes a new image or fixes the merge audit event.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#a-total-check-count-can-still-be-a-partial-result-2026-12-21).
Do not turn 41 passing checks into a pass when an acceptance criterion is unmet; verify the
merge action, not only storage history; start from a genuinely clean deployment; pin the source
inside the published image; and record timestamp anomalies instead of hiding them.

## Related records

- [OCC-REGISTRY-R001 test kit](../assurance/occ-registry-r001-test-kit.md)
- [OpenCR registry run](../../demo/registry-assessment/evidence/opencr-run.json)
- [OpenCR runbook](../../demo/registry-assessment/README.md)
- [Independent reproduction brief](../assurance/reproduction-brief.md)
- [Assessment programme](../assurance/assessment-programme.md)
- [Licence backlog](../software/licence-backlog.md)
