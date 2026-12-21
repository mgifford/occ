# Handover: Snowstorm terminology pass and X-Road mediator partial

Date: 2026-12-21. Branch: `assessment/snowstorm-xroad`, based on `origin/main` at `9efa24a1`
(PR #187 merged). PR: [#189](https://github.com/mgifford/occ/pull/189).
Worktree: `/private/tmp/occ-assessment-completion`.

## What changed

- **OCC-TERMINOLOGY-R002: Snowstorm 12.0.1 — pass, 10/10 checks.** Added
  `tools/terminology_assessment.py`, protocol, pinned Compose and run evidence. The run imported
  Snowstorm v12.0.1's 27 KB `SnomedCT_InternationalRF2_MICROTEST_20250301T120000Z.zip` fixture and
  queried FHIR R4. It returned system `http://snomed.info/sct`, version
  `http://snomed.info/sct/900000000000207008/version/20251219` (CodeSystem title
  `SNOMED CT release 2025-12-19`), display `Clinical finding`, FSN `Clinical finding (finding)`,
  and a version-pinned lookup. Unknown code `999999999999` returned 404 OperationOutcome
  `not-found`, not a fabricated concept.
  - The fixture is a SNOMED CT microtest subset shipped in Snowstorm's Apache-2.0 repository, not
    a full International Edition. Its own `RF2/Readme.txt` says it remains subject to the
    SNOMED CT Affiliate License; OCC does not redistribute the zip or claim affiliate membership.
  - The zip filename says 20250301 while the files and loaded CodeSystem say release 2025-12-19.
    Both are recorded; the server-reported version is used for the result.
  - The import job reached COMPLETED; a later GET of that job returned HTTP 500 while the loaded
    CodeSystem and all lookups still worked. The immediate completion capture is preserved in
    `demo/terminology-assessment/evidence/snowstorm-import-status.json`.
  - This tests lookup metadata only. It does not test a later release, redefinition/history,
    $validate-code, expansion, mapping or clinical content.
- **OCC-GOVSTACK-INFORMATION-MEDIATOR-R001: X-Road 7.8.1-0.ubuntu22.04 — partial, 21/23 checks.**
  Added `tools/xroad_assessment.py`, protocol, two fixtures, runbook and run evidence. The official
  X-Road dev stack had CS, SS0, SS1, test CA and test services; the synthetic client was
  `DEV/COM/4321/TestClient` at SS1.
  - An authorized FHIR Observation (118/76 mm[Hg]) went through the mock1 route, returned 200 and
    was echoed exactly. The response had client, service, `DEV-…` id, request id and request hash.
  - Message-log request/response rows exist and are signed, include client/request id, hash chain,
    and contained no payload marker, Authorization, Cookie or password text. Operational
    monitoring records success. The invalid profile payload and denied request were also absent
    from message-log text.
  - An ungranted endpoint request (POST `/restapi/api/members`) returned HTTP 500 with
    `X-Road-Error: server.serverproxy.access_denied`. Operational monitoring recorded the false
    outcome, fault code and `Request is not allowed: SERVICE:DEV/COM/1234/TestService/restapi`.
  - **Failed:** X-Road has no purpose claim in its REST protocol, so this is endpoint access
    control, not purpose validation. **Failed:** the profile-invalid Observation (the same shape
    HAPI rejected for missing `effectiveDateTime`) was routed to the mock with HTTP 200 and
    echoed; X-Road did not validate clinical profile. The result is **partial**.
  - The official Hurl 8.1 setup scenario needed two `nth 0` removals; the script then stopped at
    entry 91 because its filter returned GET and POST `/api/members`. The runner was not changed
    to grant access; setup was completed via SS0 admin API with only endpoint 67 GET granted and
    service description 61 enabled. Full details and image digests are in protocol/runbook.
- Assessment counts are now **4 pass, 3 partial, 0 not tested**. All seven first-wave records
  have local automated API-test results. Updated the assessment programme, summaries, kit links
  and reproduction brief to seven. No independent reproduction exists yet.
- Preserved source/output and promoted preservation baseline
  `occ-preservation-2026-12-21-snowstorm-xroad` after review. No anchor was removed; the two
  removed structured artifacts fields were old empty lists replaced by result artifact lists.
- Added two durable lessons, method pages and offline tests.

## Verification

- `python3 tools/build.py`, `python3 tools/validate_catalogue.py`, `python3 tools/check.py` — pass.
- Schema validation — 229 records across 23 schemas; 82 software, 7 assessments.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 333 tests passed.
- Node knowledge evaluation, discovery, search, planner, MCP worker/parity and server card — pass.
- Snowstorm run — 10/10; X-Road run — 21/23 with two explicit failed checks.
- Source and generated output comparison — 86 additions, 71 modifications, 2 removals, 0
  relocations; no anchors removed. Baseline promoted and comparison empty.
- X-Road and Snowstorm development stacks were stopped and removed after their runs.

## Outstanding

- Independent reproduction remains open (issue #178; now seven results).
- Snowstorm: full licensed SNOMED CT edition and later-release/history behavior not tested; the
  microtest content remains subject to the SNOMED CT Affiliate License.
- X-Road: no purpose claim or clinical-profile validation in the tested default mediator flow.
  X-Road would need an application/policy layer and a profile validator; this is a finding for
  maintainers, not an upstream contact.
- Re-test if the provider changes the version or offers a new pattern.
- One local host, all amd64 images under emulation on arm64, no production/security/accessibility
  or clinical-safety claim.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#a-transport-pass-is-not-purpose-or-profile-validation-2026-12-21).
Validate the whole requirement, not just the happy path; test both accepted and rejected inputs;
inspect the audit channel without copying payloads; record fixture licences/versions even when
the software is open source; and don't overcount checks when an acceptance criterion is unmet.

## Related records

- [OCC-TERMINOLOGY-R002 test kit](../assurance/occ-terminology-r002-test-kit.md)
- [OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 test kit](../assurance/occ-information-mediator-r001-test-kit.md)
- [Snowstorm run](../../demo/terminology-assessment/evidence/snowstorm-run.json)
- [X-Road run](../../demo/xroad-assessment/evidence/xroad-run.json)
- [Assessment programme](../assurance/assessment-programme.md)
- [Independent reproduction brief](../assurance/reproduction-brief.md)
