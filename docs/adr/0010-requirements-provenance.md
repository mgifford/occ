# 0010 — Requirements provenance: patient journeys lead and upstream sources are traced

Status: accepted (2026-12-19).

## Context

[Issue #139](https://github.com/mgifford/occ/issues/139) proposed using WHO SMART Guidelines Digital
Adaptation Kits, their logical models and the WHO DPI-H Logical Information Model Repository as OCC's
requirements baseline. It also set out two alternatives: source-agnostic traceability (B) and
patient-first prioritisation (C). At the time, every requirement in `data/requirements.json` had
`source.kind: "occ"`.

The subsequent WHO/ITU DPI-H alignment (PRs #142 and #143) added a dated, candidate reading of Draft
V1.0: twelve component mappings and a first-pass comparison of 63 Appendix C functional requirements
from three components. Of those, 23 propose an existing OCC requirement and 40 are `unmapped`; six
proposed decisions cover 15 of the unmapped rows and add six proposed OCC requirements. All 63 rows
and all six decisions remain `not-reviewed` or `proposed`, nine components remain unreviewed, and the
WHO/ITU draft is a draft for public comment. WHO SMART Guidelines artefacts differ in date, status and
licence.

OCC is patient-led and independent. Its distinguishing requirements are patient control, consent
continuity, accessibility, replaceability and vendor exit. Those are not supplied by WHO and cannot be
derived from a WHO baseline.

## Decision

OCC adopts the combination of options B and C from issue #139:

- Patient journeys and the patient charter remain the primary baseline for what OCC is for.
- OCC requirements remain OCC-authored proposals. WHO/ITU DPI-H, WHO SMART Guidelines DAKs and logical
  models, national ministry requirements and other authoritative sources are candidate upstream
  sources; they are not a single normative baseline for OCC.
- `source.kind: "occ"` remains correct for OCC-authored requirements, including requirements written in
  response to an upstream obligation. `source.kind: "upstream"` is used only where a requirement is
  reproduced from an upstream source, with that source's reference, URL and version.
  `why_occ_specific` remains required for OCC-specific normative requirements.
- An OCC requirement that answers specific WHO/ITU DPI-H Appendix C rows carries a `derived_from` list
  of those local WHO review row IDs. This is a candidate trace, not adoption, conformance or a review
  outcome. Coverage decisions and `derived_from` must link to the same rows in both directions.
- The WHO/ITU alignment record remains a candidate crosswalk. Nothing in this decision makes WHO
  requirements normative for OCC or changes the status of any requirement, decision or review row.

## Consequences

- The six proposed requirements from the first coverage batch carry `derived_from` row IDs; the
  validator checks the bidirectional link with `data/who-dpi-h-adjudication.json`.
- A future requirement can cite a national requirement or another authoritative source without changing
  OCC's patient-led baseline. The trace format must be extended deliberately and documented.
- Extending Appendix C to the other nine components or adopting a WHO logical model is not required by
  this decision. A bounded ANC logical-model to openEHR template mapping may proceed as a candidate
  experiment, with sources, versions, licences and limits recorded.
- Review remains the bottleneck: the 63 rows, six decisions and six requirements stay
  `not-reviewed` or `proposed` until a named reviewer records a decision.
- No change to the openEHR foundation ([ADR 0001](0001-openehr-foundation.md)), FHIR boundary
  ([ADR 0002](0002-fhir-boundary.md)) or GovStack dependency
  ([ADR 0003](0003-govstack-dependency.md)).

## Related records

- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [WHO DPI-H handoff review](../reviews/2026-12-18-who-dpi-h-handoff-review.md)
- [Requirements data](../../data/requirements.json)
- [WHO Appendix C requirement review](../../data/who-dpi-h-review.json)
- [WHO coverage decisions](../../data/who-dpi-h-adjudication.json)
- [Data format: requirements](../data-format.md#requirements)
- [Handover: requirements provenance](../handover/2026-12-19-requirements-provenance.md)
