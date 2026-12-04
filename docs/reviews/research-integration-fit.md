# Fit review: patient-experience research integration

Status: 2026-12-04. Assessment against the existing phases, not a new roadmap.

## Summary

About two-thirds of the brief extends work already planned in Phase 8 (patient experience), Phase 7
(terminology), Phase 3 (demonstration) and Phase 5 (procurement). Three artefacts are genuinely new:

1. A **canonical research evidence registry** with its own schema and publication path.
2. A public **Patient Experience and Evidence** section organised by need, not by paper.
3. A **patient-reported outcome and correction demonstrator** that needs a clinical environment.

No phase renumbering is needed. The research roadmap in the brief maps onto existing IDs.

## Mapping

| Brief element | Existing home | Fit | Action |
| --- | --- | --- | --- |
| Research evidence registry | None; scattered bibliographies | New canonical data + schema | Add under PE-1; separate from assessments |
| Four freedoms | Principles and commitments | Framing, not a new architecture | Add to homepage and evidence section (PE-2) |
| Patient Experience and Evidence section | Assurance covers evidence; no patient synthesis | New public section | PE-2 |
| Homepage revision | Patient-first homepage already in PR #30 | Extend, do not rewrite | PE-2 |
| Research-linked journeys | Four structured journeys in PR #30 | Add research IDs and burden fields | PE-2 |
| Patient-burden assessment | Method draft exists | Add worksheet and indicators | PE-1 |
| Research-derived requirements | `OCC-PATIENT-R001`–`R008` exist | Add only distinct R009–R011 | PE-3 |
| Gap register | G15–G19 exist | Add G20–G21 only | PE-3 |
| New illustration | Diagram pipeline exists | One priority illustration | PE-4 |
| PROM demonstrator | EHRbase and DHIS2 demos | New clinical configuration | PE-6, after P3-2 |
| Correction workflow | EHRbase versioning; G19 | Extend the existing demo | PE-6 |
| Closed-loop coordination | G15/G16, workflow block | Guidance, not a new standard | PE-3 |
| Reference configurations | Adoption pathways and profiles | New implementation guide | Phase 5, later |
| Procurement criteria | P5-1 and PE-5 | Extend existing guidance | PE-5 |
| Participation | PE-5 | Needs people and budget | PE-5 |
| Research phases 1–5 | Programme phases 1–8 | Do not duplicate | Map to PE/Phase 3/7 |

## Conflicts and risks

- **Do not publish unverified statistics.** The OECD ~20/15 percentage-point figures, OpenNotes 21/42
  and Catalonia 78.5% figures were not independently verified in this review. Record them as reported
  claims with limits, or omit the numbers until checked.
- **Do not create a second roadmap.** The brief's five phases are the same work as PE-1–PE-6, Phase 3
  and Phase 7.
- **Do not invent a PROM.** Use a validated instrument, its licence, approved translations and scoring.
  Channel equivalence is an open question.
- **Do not build a portal.** The PROM demonstration is a synthetic, isolated configuration, not a
  public clinical service.
- **OLN boundary.** OLN discovers research; OCC records architectural implications and tests. OCC should
  not mirror OLN's whole collection.
- **Four freedoms can conflict.** Patient access can conflict with institutional substitution or
  community authority; the framework needs explicit trade-off rules, not slogans.

## Recommended sequence

1. Finish and merge PR #30 (homepage, journeys, requirements, gaps).
2. **PE-1 extension:** research registry, schema, validation, evidence section, four freedoms.
3. **PE-2:** research-linked journeys, burden worksheet, one illustration.
4. **PE-6:** PROM and correction demonstrations only after Docker, a validated instrument and a
   synthetic environment exist.
5. **PE-5:** participation, procurement criteria and independent review.

## Decisions needed

- RV-09: approve the research registry schema and publication rules.
- RV-10: approve the PROM/correction demonstration scope (synthetic, isolated, licensed instrument).
