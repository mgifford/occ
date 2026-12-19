# Content lifecycle proposal

Status: **assessment and proposal for later implementation**, 2026-12-19. No new
schema, field or universal status was introduced in Phase 0.

OCC already has more lifecycle vocabulary than a single “reviewed” flag. The right
next step is to use the existing meaning precisely and add a small optional field
only where the current structure cannot carry the fact.

## What exists now

| Collection or model | Dates and provenance | Review and interpretation | Limits, relationships and replacement |
| --- | --- | --- | --- |
| Software (`data/software.json`) | Source URLs; `licensing.verified_at`; `maturity.assessed_at`; `migration.evidence_date`; snapshot dates in separate health/technical data | `review.status`: `pending`, `reviewed` or `rejected`; `review.reviewed_at` | `review.limitations`, licensing limitations, implementation mappings and typed related-software relationships. `lifecycle.status` includes archived and superseded; `related_software.relationship` includes `supersedes`. No reviewer identity or review scope in the current review schema. |
| Research (`data/research.json`) | Original `published`; optional source `updated`; source `verified_at`; DOI/PMID/PMCID and source URL | Required `review_status` (`proposed` or `reviewed`); optional `reviewed_by`; `review_note`; recorded assistance | Required limitations and optional counterevidence; journeys, blocks, requirements and gaps create graph edges. Source verification is explicitly not interpretation approval. |
| Research programme | `checked_at`, source-package digest/commit, question versions and review fields, publication `draft_date`/`published_at`, reference `observed_date` | Per-item review fields vary by type; several are `proposed` or `pending`; published papers are not peer reviewed | Per-question limits, reference claim scope and limitation, relationship IDs; methods currently have a path and summary but little lifecycle metadata. |
| Requirements | `source` object and verification expectation | `status`: `proposed`, `accepted`, `superseded` or `withdrawn` | `derived_from`, block relationship and verification. No record-level reviewer, review date or review scope. |
| Blocks and gaps | Source URLs and specification `checked_at`; current block status is an origin/role state, not a review state | No uniform review object or reviewer field | Known gaps, software/requirement relationships and gap evidence requirements. |
| Journeys | `data/journeys.json`; no general review date | A descriptive `status` string carries evidence state | Scenario, failure, access, block and research links; no reviewer or review scope. |
| WHO DPI-H records | Source register records publisher, edition, retrieval/verification date, digest and document status | Reviewer status and reviewer/review date exist; most are `not-reviewed`; Appendix C lists unreviewed scope explicitly | Source edition, relationship type, rationale, limits, unresolved scope. This is the strongest explicit review register in the repository. |
| Formal assessments | `assessment_date`, assessor and source report link are present but null for proposed plans; specification version is part of the plan | `assessment_type`, `result`, `evidence_type`, independence | Limitations, acceptance criteria, requirement IDs and artifacts. A proposed test is not evidence. |
| Organizations | Top-level `checked_at` and source evidence dates | `review.status`, optional `reviewed_by` and `reviewed_at` | Limitations and roles/evidence relationships. |
| Transition, governance and other snapshots | `checked_at`, source `checked_at`, evidence dates | Collection status is not a per-record review promise | Many per-record limitations and typed relationships exist. |

## Capability assessment

| Lifecycle capability | Current support | Proposed treatment |
| --- | --- | --- |
| Creation date | **Partial.** Publication, draft, observation and check dates exist with different meanings. There is no common record-creation date. | Do not overload `checked_at` or `published`. Where a future need is real, define a collection-specific creation date before adding a field. Git history is not a reliable public “authored on” claim. |
| Update date | **Partial.** Research has an optional `updated` for a later revision of the same source. Other data has snapshot dates, not per-record editorial revision dates. | Keep source-revision dates separate. If an editorial date is later exposed, add it only with a precise definition after a review workflow exists. Do not label every regeneration as an update. |
| Source provenance | **Well supported.** Software, research, WHO, assessments and governance carry URLs, source objects, versions and retrieval dates; some other collections are thinner. | Continue using the existing `sources` and source fields. Make the field semantics visible in `docs/data-format.md`; do not create a parallel provenance object. |
| Interpretation status | **Supported, but vocabulary differs by collection.** Research uses `review_status`; software uses `review.status`; requirements use lifecycle status; assessments use `assessment_type`, `result` and `evidence_type`; WHO uses reviewer status. | Keep the domain vocabulary and explain it in presentation. A universal renamed status would lose meaning and break consumers. Never flatten “documented”, “tested” and “independently verified” into one value. |
| Review status | **Broad but not universal.** Strong in WHO, research and software (software only pending/reviewed/rejected); absent for requirements, blocks, journeys and gaps. | Add an optional existing-style review object only where a real review process will populate it. Do not add an empty `review` field to every record just for uniformity. |
| Reviewer identity | **Partial.** Research, organizations and parts of the WHO data have fields; the current software review schema has no `reviewed_by`. | Add optional `reviewed_by` beside an existing `reviewed_at` in schemas that already have a review object, and require it only when a stated review is claimed. Do not put names in public data without the reviewer's authorisation. |
| Review scope | **Mostly free text or absent.** `review_note` in research is useful; other models rarely state what was and was not checked. | Prefer a short scope statement in the existing note where one exists. If a structured field is needed later, add optional `review_scope` inside the existing review object, not a new top-level system. |
| Limitations | **Strong for software, research, WHO, organizations and assessments; uneven for blocks, gaps and journeys.** | Preserve the existing limitation language with the record. Do not replace a limitation with a generic “for information only” sentence. |
| Evidence relationships | **Strong.** The generated graph has 5,384 typed explicit or inferred edges with a basis; source records also retain direct relationships. | Keep the existing IDs and typed relationships. Use the graph for navigation and evidence traceability; do not create a second cross-collection relation table. |
| Review due date | **Absent as a record field.** The research protocol says schedule review by source volatility or a substantive event; review cadence exists in other method docs. | First represent review asks and cadence in the existing review registers or a plan owned by a person. Add a due field only when there is a real schedule, owner and reassessment process. Do not fabricate dates for unfilled reviews. |
| Deprecation and replacement | **Partial.** Requirements have `superseded`/`withdrawn`; WHO sources/goals/reviews have `superseded`; software lifecycle has `superseded` and a related-software `supersedes` edge. There is no single replacement field across collections. | Reuse the existing status plus relationship vocabulary where it is available. Add an optional replacement reference only where the existing vocabulary cannot name the successor. Never delete the stable ID; keep an alias, compatibility page or redirect according to the preservation policy. |

## Minimal proposal for later implementation

1. **Document the existing semantics before adding fields.** In
   `docs/data-format.md`, state what each date means for each affected collection:
   source publication, source revision, source check, interpretation review,
   assessment execution, snapshot generation and editorial change are different
   events.
2. **Extend existing review objects sparingly.** Where a collection already has a
   review object, consider optional `reviewed_by`, a short `review_scope` and a
   review-due convention. Software is the clearest candidate because it has review
   status and a date but no reviewer/scope. Requirements and journeys need a real
   review workflow before any field is justified.
3. **Use the existing evidence model.** Keep software maturity, Community Health,
   formal assessment results, synthetic experiment results and source verification
   separate. Do not add a combined “confidence” score.
4. **Keep review due and replacement in owned registers first.** A human owner and a
   review policy must exist before due dates become data. Replacement should use the
   existing status and relation vocabulary and a retained public path where needed.
5. **Add validation only with the data change.** For example, if a future schema adds
   `reviewed_by` and a record claims `reviewed`, the validator should require a
   named reviewer and date. Do not backfill names or dates.
6. **Do not create a universal record envelope.** A repeated `created_at`,
   `updated_at`, `review` and `deprecated_by` wrapper across all datasets would
   duplicate existing fields and break stable keys. The evidence model already
   carries the distinctions; extend it by collection.

## Public display rule

Show the date label with its event, for example “source checked 2026-12-19” or
“data snapshot 2026-12-19”. Do not show a build time as editorial freshness. A
“Draft v0.3, 4 December 2026” footer is a document label; it is not the date a
page was last meaningfully changed or independently reviewed.

## Open questions

- Who can approve the optional lifecycle fields, and who maintains the process
  that fills them?
- Is a page-level “last meaningful editorial revision” date needed, or are the
  existing document version, source verification and data snapshot dates enough?
- Which collections are expected to undergo human review at all? An empty review
  field is preferable to pretending a generated or synthetic record was reviewed.
- What deprecation and redirect mechanism will GitHub Pages support when a stable
  page or anchor is truly retired?
- Does the current `review.reviewed_at` value on some pending software records mean
  the date of assessment activity or the date of approval? Its name should be
  clarified in documentation before it is surfaced as a review date.
