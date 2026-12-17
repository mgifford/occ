# Research package reconciliation

Date: 2026-12-16. This note records how the `occ-research-package-2026-12-16` archive was reconciled with
current OCC. It is an integration record, not a research result.

## Source

- Archive: `occ-research-package-2026-12-16.zip` (SHA-256
  `d42af2def2acb36d3d88470b69362ebe6207f1e6e9c12dcdddfb8ed8f89ae18f`).
- Observed OCC snapshot in the archive: `8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393`.
- Integration branch base: OCC main after the patient-centred governance release and Worker deployment
  (`c12ddfa`). The archive predates that work, so its counts and crosswalks were reconciled rather than
  copied as current measurement.

## Integrated

- **20 research questions** (`OCC-RQ-*`) in `data/research-programme.json`, with existing OCC links
  preserved and new governance, journey, experiment and protocol links added where they apply.
- **6 working-paper records** (`OCC-WP-01`–`OCC-WP-06`) with proposed status and empty author/reviewer
  fields. Only two papers are published in OCC:
  - `OCC-WP-03` → [continuity-without-permanent-access.md](continuity-without-permanent-access.md)
  - `OCC-WP-06` → [reproducible-evidence.md](reproducible-evidence.md)
  The other four remain planning records; their full text is not published here.
- **53 cited contextual references**, mapped from the archive handles `S01`–`S53` to canonical
  `OCC-REF-001`–`OCC-REF-053`. Both handles are retained in the source register. Existing OCC empirical
  research records are linked rather than duplicated where they match:
  - `S27` (`OCC-REF-027`) → `catalonia-openehr-implementation`
  - `S28` (`OCC-REF-028`) → `patient-information-continuity`
- **Three methods documents** as proposed editorial guidance:
  [research-protocol.md](research-protocol.md),
  [review-and-corrections.md](review-and-corrections.md) and
  [collaboration-plan.md](collaboration-plan.md).
- The research agenda and source register are rendered on `research.html`, indexed by the shared
  knowledge service and available as `data/research-programme.json`.

## Reused, not duplicated

- Existing `data/research.json` remains the home for one-source empirical research records. The
  programme references it rather than creating a second evidence register.
- Existing gaps, requirements, blocks, software, journeys, migration questions and governance questions
  remain canonical. Questions link to them by ID.
- Existing `data/governance.json` and `demo/authorization/` already cover part of the archive's proposed
  `OCC-AUTH-01` experiment. The programme links `OCC-RQ-P01` to that experiment rather than creating a
  second one.
- Existing site, Markdown documentation convention, search, MCP read-only contract, evidence review
  gates and licensing were reused.
- OLN remains the external knowledge-discovery and synthesis layer; no OLN code or records were copied.

## Deliberately not integrated yet

- Working papers `OCC-WP-01`, `OCC-WP-02`, `OCC-WP-04` and `OCC-WP-05` remain unpublished planning
  records pending review. They are marked as stubs in the data and on `research.html`; their titles,
  summaries, linked questions and provenance remain visible, but their full text is not published.
- `data/research-programme.json#pending_elements` tracks the other unincorporated items: source figures,
  the claims-review queue, crosswalk tables, AEO answer-quality evaluation and the implementation
  prompt/acceptance notes. The source package remains the archive; stubs are not substitute findings.
- The source package's figures and renderer are not imported. The two published papers include the
  textual equivalents of their figures and state that the SVGs are not yet integrated. Any future
  visual integration should use the existing OCC theme/asset pipeline and must not import the archive's
  stale counts as current site metrics.
- The package's 10 proposed AEO cases are not measured scores. A subset is used as retrieval regression
  cases only after the new records exist; they do not evaluate answer quality or legal/clinical
  correctness.
- The package's `INSTALL-PROMPT.md`, `ACCEPTANCE.md` and recommendations for external collaboration were
  treated as proposals, not executed instructions.
- No maintainer has adopted the proposed editorial policy, and no named reviewer has approved any paper
  or question.

## Known limits and items for human review

- Most references were consulted at excerpt level, not full text; the source register preserves the
  retrieval status and limitation for each. Some are prior-turn leads requiring verification.
- The archive's counts (for example 76 software records and 41 requirements) describe the old snapshot.
  Current OCC has additional records; do not present the old counts as current.
- The programme moves from an archive-authored snapshot to public research documentation. A maintainer
  should check tone, titles, bibliographic metadata, right-of-response wording and licensing before
  treating any item as reviewed.
- The proposed review and correction process includes response-time suggestions and an issue route.
  These are proposals and do not create a service guarantee.
- No patient data, private transcripts, credentials or restricted consultation-draft content was
  imported. The restricted draft and feedback are outside this work.
- The package was authored with AI assistance; authors and reviewers are deliberately unassigned in
  the records. A named human must take responsibility before any item is described as reviewed.
