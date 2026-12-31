# Content design workstream

Status: **Phase 0, 0.1, 1A, 1B, 1C and 1D.1 complete; the Phase 1D.1 Adoption
page-navigation pilot merged as `18543da7` and its reviewed preservation
baseline promoted**, 2026-12-21. Phase
1A/1B was published through
[PR #168](https://github.com/mgifford/occ/pull/168). The close-out numbering
correction and final preservation decision were approved, and baseline
`occ-preservation-2026-12-20-main-168` was promoted. On 2026-12-21 the
assessment-programme review promoted
`occ-preservation-2026-12-21-assessment-programme`. On 2026-12-21 the CaboLabs LHR
results review promoted `occ-preservation-2026-12-21-cabolabs-lhr-results`. On
2026-12-21 the HAPI FHIR exchange review promoted
`occ-preservation-2026-12-21-hapi-fhir-exchange`. On 2026-12-21 the FerroEHR LHR
and reproduction review promoted `occ-preservation-2026-12-21-ferroehr-lhr`.
Mike Gifford approved the Phase 1C navigation against earlier baselines,
including CaboLabs and HAPI. After merging the FerroEHR-updated main, he
approved the fresh comparison. PR [#171](https://github.com/mgifford/occ/pull/171)
was merged as `b8e2b4c5` on 2026-12-21 and the reviewed observation was then
promoted as the active baseline `occ-preservation-2026-12-21-phase-1c-navigation`.

On 2026-12-21 the OpenCR registry review promoted `occ-preservation-2026-12-21-opencr-registry`. On
2026-12-21 the Snowstorm/X-Road review promoted `occ-preservation-2026-12-21-snowstorm-xroad`.
On 2026-12-21 PR [#188](https://github.com/mgifford/occ/pull/188) merged as
`18543da7` and the reviewed Phase 1D.1 observation was promoted as
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation`. On 2026-12-25, after the
GovStack phase 0–5 PRs merged and during PR #205 review, Mike Gifford approved the
post-GovStack-series observation as the baseline
`occ-preservation-2026-12-25-govstack-series`. On 2026-12-29, during PR
[#209](https://github.com/mgifford/occ/pull/209) review, Mike Gifford approved the glossary
official-sources observation as `occ-preservation-2026-12-29-glossary-official-sources`.
After PR [#210](https://github.com/mgifford/occ/pull/210) merged that day, he approved the
link-behavior observation as `occ-preservation-2026-12-29-link-behavior`.
On 2026-12-30, after PR [#212](https://github.com/mgifford/occ/pull/212) merged, he approved the
names and diagram links observation as `occ-preservation-2026-12-30-names-and-diagram-links`.
Later that day, after PR [#216](https://github.com/mgifford/occ/pull/216) merged, he approved the
broken link replacements observation as `occ-preservation-2026-12-30-broken-link-replacements`.
On 2026-12-31 he approved the PR [#218](https://github.com/mgifford/occ/pull/218) observation, before
merging, as `occ-preservation-2026-12-31-document-management-1-0-rc`.

This folder is the durable home for the Open Care Commons content-design workstream.
It records what the public site contains now, what must be preserved, what users appear
to need, and the questions that need human decisions before any restructuring begins.

The [Phase 1A/1B close-out report](phase-1a-1b-closeout/README.md) and its
[handover](../handover/2026-12-20-content-design-phase-1a-1b-closeout.md) are
the close-out summary. The [Phase 1C navigation report](phase-1c-navigation/README.md)
and its [handover](../handover/2026-12-21-content-design-phase-1c-navigation.md)
are the merged Phase 1C implementation record. The
[Phase 1A/1B report](phase-1a-1b/README.md) and
[handover](../handover/2026-12-20-content-design-phase-1a-1b.md) remain the
historical PR #168 review record with its original digests. The
[Phase 0.1 handover](../handover/2026-12-20-content-design-phase-0-1.md) and
[Phase 0 handover](../handover/2026-12-19-content-design-phase-0.md) remain the
earlier records. The [documentation map](../README.md) links here.

## Phase status

| Phase | Status |
| --- | --- |
| Phase 0 | Complete — inventory, baseline, provisional needs and ownership work. |
| Phase 0.1 | Complete — preservation model, decisions and explicit baseline approval. |
| Phase 1A | Implemented and published — home-page introduction. |
| Phase 1B | Implemented and published — existing-institution adoption pathway. |
| Phase 1A/1B preservation close-out | **Complete** — approved by Mike Gifford on 2026-12-20; baseline `occ-preservation-2026-12-20-main-168` promoted. |
| Phase 1C | **Complete — merged as `b8e2b4c5` in PR #171; baseline `occ-preservation-2026-12-21-phase-1c-navigation` promoted** — hierarchical global navigation and supporting evidence. |
| Phase 1D.1 | **Complete — merged as `18543da7` in PR #188; baseline `occ-preservation-2026-12-21-phase-1d1-adoption-navigation` promoted** — Adoption page-navigation pilot. |

## Read in this order

| Document | What it answers |
| --- | --- |
| [Baseline](baseline.md) | What was measured, when, against which commit and snapshot, with which commands and limits. |
| [Content inventory](content-inventory.md) | Which pages and structured records exist, what they are for, where they live and how the counts are produced. |
| [Content preservation](content-preservation.md) | Which substantive content is protected, how the baseline differs from a current observation, and how review decisions and baseline approvals work. |
| [Usability baseline](usability-baseline.md) | What the current layout and task-position measurements show across desktop, tablet, mobile and 320 CSS pixels. |
| [Initial user needs](user-needs.md) | Six provisional audience groups and the jobs they may need OCC to support. These are not research findings. |
| [Editorial issues](editorial-issues.md) | Verified inconsistencies, terminology findings, date and attribution risks, and small confirmed corrections. |
| [Canonical ownership](canonical-ownership.md) | The proposed preferred home for each major concept and where the topic is repeated now. |
| [Content lifecycle](content-lifecycle.md) | How existing records represent dates, review, provenance, limitations, deprecation and replacement. |
| [Modernization workstream](modernization-workstream.md) | Existing material for incremental, Strangler Fig-informed adoption and the case studies still to research. |
| [Implementation roadmap](implementation-roadmap.md) | A prioritized, review-gated sequence for later phases. No item is authorised merely by appearing there. |
| [Confirmed corrections](confirmed-corrections.md) | The small factual corrections made separately from the baseline, with their source evidence. |
| [Phase 1A/1B report](phase-1a-1b/README.md) | Historical PR #168 review record of the home-page introduction and existing-institution adoption route. |
| [Phase 1A/1B close-out report](phase-1a-1b-closeout/README.md) | The numbering repair, final verification, three preservation states and proposed Phase 1C scope. |
| [Phase 1C navigation report](phase-1c-navigation/README.md) | The hierarchical navigation implementation, before/after evidence, preservation comparison and review questions. |
| [Phase 1D.1 Adoption page-navigation pilot](phase-1d1-adoption-navigation/README.md) | Merged local task shortcuts, complete contents list, contextual guidance, before/after measurements and the approved comparison. |

## Scope and guardrails

Phase 0 is preparation. It does not replace the current information architecture,
redesign the brand, migrate frameworks, rewrite public content wholesale, or begin
Phase 1. It does not weaken an evidence qualification or assign a license without
evidence. It does not add tracking, analytics or a remote dependency.

The canonical content remains the existing data, source generator and templates:

- `data/*.json` is the structured source of truth.
- `tools/build.py`, `tools/knowledge.py` and the other generators produce HTML and
  API output. Do not hand-edit generated HTML.
- `api/knowledge.json`, `api/search-index.json` and `api/related.json` are derived
  views. A derived view never becomes a second content database.
- The [active preservation baseline](preservation-baseline.json)
  (`occ-preservation-2026-12-31-document-management-1-0-rc`) is the approved comparison
  target. The prior `occ-preservation-2026-12-30-broken-link-replacements` is archived. Earlier snapshots, including the Phase 0 baseline, are retained under
  `preservation-baselines/`. Neither is an editable catalogue, and normal
  inventory regeneration does not rewrite them.
- The close-out decision is archived at
  [`preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json`](preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json)
  and its baseline approval at
  [`baseline-approvals/2026-12-20-phase-1a-1b-closeout.json`](baseline-approvals/2026-12-20-phase-1a-1b-closeout.json).
- The Phase 1C final review decision is archived at
  [`preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json`](preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json)
  and its baseline approval at
  [`baseline-approvals/2026-12-21-phase-1c-navigation.json`](baseline-approvals/2026-12-21-phase-1c-navigation.json).
- The Phase 1D.1 final review decision is archived at
  [`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json)
  and its baseline approval at
  [`baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json`](baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json).
- The GovStack-series baseline approval is archived at
  [`baseline-approvals/2026-12-25-govstack-series.json`](baseline-approvals/2026-12-25-govstack-series.json); its
  [approval record](baseline-approvals/2026-12-25-govstack-series.json) approved 310 additions and 40
  modifications with 0 removals and 0 relocations.
- The glossary official-sources baseline approval is archived at
  [`baseline-approvals/2026-12-29-glossary-official-sources.json`](baseline-approvals/2026-12-29-glossary-official-sources.json).
- The link-behavior baseline approval is archived at
  [`baseline-approvals/2026-12-29-link-behavior.json`](baseline-approvals/2026-12-29-link-behavior.json).
- The names and diagram links baseline approval is archived at
  [`baseline-approvals/2026-12-30-names-and-diagram-links.json`](baseline-approvals/2026-12-30-names-and-diagram-links.json).
- The broken link replacements baseline approval is archived at
  [`baseline-approvals/2026-12-30-broken-link-replacements.json`](baseline-approvals/2026-12-30-broken-link-replacements.json).
- The Document Management 1.0-rc baseline approval is archived at
  [`baseline-approvals/2026-12-31-document-management-1-0-rc.json`](baseline-approvals/2026-12-31-document-management-1-0-rc.json).
- The [preservation observation](preservation-observation.json) and
  [comparison](preservation-comparison.json) are current derived views. Their hashes
  cover content, not Git commit identity.

## Reproduce the baseline

From the repository root:

```zsh
python3 tools/build.py
python3 tools/build_site_search.py
python3 tools/content_inventory.py
python3 tools/check.py
python3 tools/validate_catalogue.py
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

The Pagefind rebuild uses the existing Node/npx development path introduced on main;
it is not a runtime dependency. The inventory, preservation and usability commands are documented in
[baseline.md](baseline.md#environment-and-commands). Playwright is development
only; the published site still needs no package manager or runtime dependency.

## Changing the baseline later

Ordinary additions and formatting changes are allowed. A removed page, anchor, record
ID, prose block, table row, evidence qualification, source reference, license detail,
linked resource, API contract, MCP destination or relationship is reported for
review. Tests require a documented review decision for each changed observation
digest; they do not silently overwrite the baseline.

When a reviewed change intentionally removes or renames something, add a decision to
[`preservation-review-decisions.json`](preservation-review-decisions.json) that
names the exact baseline and observation, and explain the justification in the
handover. Keep a valid compatibility or redirect mechanism where a URL is retained.
Do not waive a failure by deleting a test.

Run `python3 tools/content_inventory.py` to refresh the inventory, observation and
comparison. It never changes `preservation-baseline.json`. Promoting a new baseline
is a separate, explicit command with a documented approval file; see
[content-preservation.md](content-preservation.md#review-decisions-and-deliberate-changes).
Do not freeze volatile observation data such as contributor counts or snapshot
scores; those remain in their source snapshots and are not copied into the
preservation observation.

## Working vocabulary

Use these labels when adding to this workstream:

- **Verified finding** — observed in the repository or generated output and linked
  to its evidence.
- **Historical observation** — a dated statement from an earlier audit or handover;
  it is not automatically a current count.
- **Editorial recommendation** — a proposed content or terminology change awaiting
  review.
- **Technical proposal** — a proposed generator, schema or validation change.
- **Open question** — a decision that needs a named human reviewer or owner.

The distinction between proposed, documented, reviewed, tested and independently
verified is preserved throughout. A synthetic experiment is not a formal assessment,
clinical validation, conformance or endorsement.

## Initial content design principles

These principles are provisional and intended to help evaluate later proposals.
They are not a mandate to rewrite the site now.

1. People and healthcare problems come before technology.
2. Explain the purpose before naming the standard.
3. Support newcomers without obstructing experts.
4. Provide multiple ways to enter the knowledge base.
5. Present practical actions before extensive theoretical explanations.
6. Make complexity available progressively.
7. Preserve meaningful qualifications.
8. Keep structured data as the canonical source.
9. Preserve durable links.
10. Improve usability without reducing accessibility or sustainability.
11. Avoid implying that open-source software is automatically secure, accessible or
    clinically suitable.
12. Make incremental modernization a prominent adoption pathway.
13. Do not assume complete replacement of an existing clinical system is necessary.

## Stop point

Phase 1A/1B is published and its close-out is approved and promoted. The
2026-12-21 FerroEHR LHR and reproduction review promoted
`occ-preservation-2026-12-21-ferroehr-lhr`. Phase 1C navigation was merged in
PR #171 as `b8e2b4c5` and its reviewed observation was promoted as
`occ-preservation-2026-12-21-phase-1c-navigation`; see the
[Phase 1C report](phase-1c-navigation/README.md). The Phase 1D.1 Adoption
page-navigation pilot merged in PR #188 as `18543da7`, and its reviewed
observation was promoted as
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation`; see the
[Phase 1D.1 report](phase-1d1-adoption-navigation/README.md). Search redesign
and broader content consolidation remain out of scope until a later explicit
decision. Phase 1D.2 and 1D.3 are not authorised.
