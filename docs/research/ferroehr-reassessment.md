# FerroEHR reassessment and FerroHEALTH product-family review

Status: research note, 2026-12-15. This reassesses the existing FerroEHR record against current
primary sources and records the disposition of FerroBRIDGE, FerroFED, FerroTERM, the shared
`openehr-*` crates and Veredictum. It is not an endorsement, a conformance statement or a clinical
approval. Software records are in `data/software.json`; the ecosystem view is in
`docs/reviews/ecosystem-concentration.md`.

## Pinned observations

| Product | Repo head (2026-12-15) | Latest stable | Latest prerelease | Licence |
| --- | --- | --- | --- | --- |
| FerroEHR | `894f24f` | v5.7.0 (2026-11-11) | v6.0.0-rc10 (2026-12-12) | BUSL-1.1 server; 11 `openehr-*` crates MIT OR Apache-2.0 |
| FerroBRIDGE | `9bdbe4d` | v0.0.36 (2026-12-11) | vendor-mirror tags | BUSL-1.1 server; 10 library crates MIT OR Apache-2.0 after 2026-12-12 |
| FerroFED | `92e31c2` | v0.0.26 (2026-12-12) | — | all BUSL-1.1 |
| FerroTERM | `ccd8f7a` | v0.6.1 (2026-12-12) | — | BUSL-1.1 server; 10 reader crates MIT OR Apache-2.0; code-system content licensed separately |

Full SHAs are in the software records. The GitHub API reports the Ferro licences as `NOASSERTION`
because BUSL-1.1 is not an OSI licence; the LICENSE files identify BUSL-1.1 explicitly.

## FerroEHR: what changed since the earlier record

- **Licence and reuse.** Root LICENSE is Business Source License 1.1 with Licensor **Cadasto B.V.**,
  Licensed Work "FerroEHR, each version as published", an Additional Use Grant covering non-commercial
  production only, a **four-year Change Date per version** and Change License **Apache-2.0**. Production
  healthcare use needs a commercial licence. The earlier "BSL 1.1" shorthand and "check edition-specific
  terms" limitation were inaccurate and are replaced in the record. The project is **source-available,
  not open source**, and cannot reach the pathway's stage 5.
- **Component boundary.** The 11 published `openehr-*` crates are MIT OR Apache-2.0 (`openehr-term`
  adds CC-BY-SA-3.0 for embedded terminology data); the server and some components remain BUSL-1.1.
  Component licence and version messaging in the repository was reported as inconsistent at the review
  date (9 vs 11 crates); the record uses the verified count and notes this.
- **Capabilities.** The record now includes the openEHR REST API (ITS-REST 1.1.0 / AQL 1.1), terminology
  validation through a FHIR terminology server, EHDS access logging/audit via FerroAUDIT, and
  SMART App Launch resource-server token checks via FerroSMART, alongside the existing CDR, AQL,
  template, versioning and EHR Extract capabilities. All are upstream-documented; OCC has not executed
  them.
- **Conformance is self-tested.** The committed released-profile conformance record is a Veredictum
  0.4.1 run: **2871 passed, 3 failed, 1 errored, 199 skipped of 3074 rows**. The four non-passing rows
  are described upstream as a deliberate authenticated-committer deviation. No independent reproduction,
  independent assessment or certification was found. Nothing in the record should be read as
  "independently verified" or "procurement-ready".
- **Maintenance and AI practices.** FerroEHR, FerroBRIDGE, FerroFED and FerroTERM each name one
  maintainer and state "bus factor one" in MAINTAINERS.md; CODEOWNERS names the same person and the only
  public organization member is that maintainer. Each repository has an `AI_STATEMENT.md` disclosing
  Claude Code agentic assistance with AI-generated application code, tests, conformance catalogue and
  documentation, with the maintainer accountable and no AI in the shipped product. This is transparent,
  but it is not independent human review. One external documentation pull request and external issue
  reporters were found; no external code contributor or independent reviewer was found.
- **Maturity and lifecycle.** Lifecycle `active`. Maturity is recorded as
  `organizational-experimentation` rather than `developing-shared-software`: releases, governance,
  contribution and security documents exist, but independent participation is not demonstrated and the
  conformance instrument shares the same owner. Advancement requires an independent deployment or
  reproduction, a second maintainer/reviewer and published sizing/performance evidence.

## Veredictum: separate artefact, not independent assurance

- The actual repository is `Vernum-Projecten/Veredictum` (Apache-2.0), owned by Vernum Projecten B.V.;
  it is separate in repository, organization and licence from FerroHEALTH and was split out of FerroEHR
  on 2026-08-26.
- It is **not independent in practice**: the same person is the maintainer/owner of both FerroEHR and
  Veredictum, FerroEHR pins and runs Veredictum, and Veredictum has one area maintainer (AQL workflows)
  with no authored commits found.
- Veredictum's own documentation says version 1.0.0 will mark openEHR SEC approval; at 0.x it is not SEC
  approved, states that it is not a conformity-assessment body and has no ISO 17025/17065 accreditation.
- Disposition: retained as a **research/assurance-instrument reference**, not a software record and not
  evidence of independent assurance. OCC treats the conformance result as self-tested with a disclosed
  conflict of interest.

## FerroBRIDGE, FerroFED, FerroTERM and the shared crates

- **FerroBRIDGE** is a full OCC software record (`adapter`): openEHR to HL7 FHIR via FHIRconnect and to
  OMOP CDM 5.4 via OMOCL, HL7 v2 over MLLP, FHIR R4 facade with `$tofhir`/`$toopenehr` and a change
  feed/outbox. Its conformance is self-tested and partial (for example FHIRconnect mapping 32/129
  passing with 97 held upstream; OMOCL 200/208). It is 0.0.x, 3.5 months old at review, with one
  maintainer and no independent deployment found. Maturity `organizational-experimentation`; lifecycle
  `active`.
- **FerroTERM** is a full OCC software record (`terminology-service`): FHIR terminology operations across
  multiple FHIR versions, code-system loaders, and a single-binary memory-mapped index. Code-system
  content is licensed by its owners and is not distributed. Its accessibility evidence is automated
  console design checks, not an audit. Maturity `organizational-experimentation`; lifecycle `active`.
- **FerroFED** is retained as a **research reference**, not a software record in this pass. It is a
  0.0.26 openEHR federation gateway implementing the openEHR Federation Working Group's *Federation
  Tier with AQL* release 1.1.0, which is a working-group proposal, not a released openEHR standard. It
  shares the single maintainer, BUSL-1.1 licensing, crates and self-tests; low adoption and the proposal
  status make it better suited to a future record once there is more independent evidence.
- **Shared crates** are a supply-chain concern: the `openehr-*` crates (0.19.0 published 2026-12-14)
  are MIT/Apache-2.0 and are shared by the Ferro products; FerroBRIDGE and FerroFED carry library crates
  under the open licences while the server/app layers remain BUSL-1.1. Record only this component
  boundary; no separate OCC software record is created for the crates.

## Limits and open questions

- No independent production deployment, independent conformance reproduction, security assessment or
  accessibility audit (VPAT/ACR) was found for any product.
- No published Veredictum performance record or minimum resource sizing beyond a reference 8 vCPU/8 GB
  host and a 4-vCPU gate runner; the PostgreSQL 18/19 description is inconsistent in places.
- Roadmap boards were not fetched; GitHub Projects/tracker is described upstream as the roadmap.
- Third-party code-system licence terms (SNOMED CT, LOINC, ICD, etc.) were not individually verified.
- OpenSSF Scorecard, CodeQL, SLSA and similar badges are self-reported and were not independently re-run.
- FerroHEALTH's legal relationship to Cadasto B.V. and the meaning of "made by Cadasto B.V." remain
  unresolved; see `docs/reviews/ecosystem-concentration.md`.
