# Software catalogue redesign

Status: implemented 2026-12-05.

## Before and after

The old card used a separate, absolutely positioned score badge and inline repository-health paragraphs.

![Before: old software card with a floating score badge](catalogue-redesign/before-desktop.png)

The new card uses one reusable Community Health panel in normal flow. Capabilities describe functions;
building blocks describe possible fit; DPG status and assurance remain separate.

![After: card with capability list and Community Health panel](catalogue-redesign/after-desktop-light.png)

Narrow screens stack the internal columns. The panel remains in the reading order after the details.

![After: narrow card with stacked Community Health panel](catalogue-redesign/after-mobile-light.png)

![After: dark theme card](catalogue-redesign/after-desktop-dark.png)

![After: Community Health panel in forced-colours mode](catalogue-redesign/after-forced-colors-health.png)

Screenshots are from the generated site at the current snapshot. They are evidence of the design, not a
substitute for manual assistive-technology testing.

## Separation of information

| Section | Question answered | Source |
| --- | --- | --- |
| Capabilities | What does the software do? | Upstream documentation and repository READMEs |
| Building blocks | Where might it fit in OCC? | OCC mapping, coverage not conformance |
| Community Health | What public maintenance signals are visible? | Repository health snapshot |
| DPG and assurance | What independent recognition or evaluation exists? | DPG registry and review record |

A payment capability is not GovStack Payments conformance. A strong Community Health score is not
clinical suitability, accessibility or security. DPG recognition is not included in the score.

## Implementation

- `software_card()` renders one card structure for every record.
- `software_capabilities_html()` renders the short list and an evidence/details area.
- `render_community_health()` renders the score, band and metric rows.
- `software-catalogue-grid` is a one-column catalogue; the card uses container queries, not viewport
  assumptions.
- The score methodology, weights and snapshot data are unchanged.
- `data/software.json` supports an optional `capabilities` array; `schemas/software.schema.json` and the
  validator enforce the evidence shape.
- Capabilities are included in website text search, `api/software.json`, the knowledge API and MCP
  software/search results.

## Community Health evidence quality

The panel now distinguishes repository facts from assessments. It shows evidence coverage, names
unmeasured signals, records the GitHub source and retrieval date, and gives accessibility a separate
assessment state. Missing values are never treated as zero. The score and methodology are unchanged;
the new metadata makes their limits visible rather than pretending the score is a complete community
assessment.

## Current capability coverage

Researched first batch: Apache Fineract, Keycloak, EHRbase, HAPI FHIR, Open Concept Lab, DHIS2, Open
Policy Agent and Apache Kafka. Second batch: Snowstorm, Medplum, X-Road, MOSIP, OpenCR, openIMIS,
OpenLMIS and iHRIS. Third batch: Archie, CaboLabs EHRServer, FerroEHR, openFHIR, OHS Player, OHS FHIR
foundations, iGrant.io and the Community Health Toolkit. Twenty-four records now have capabilities;
23 explicitly say capabilities have not yet been documented. No generic capability claims were added
merely to make the cards look consistent.
