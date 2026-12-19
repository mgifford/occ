# Content design workstream

Status: **Phase 0 preparation for review**, 2026-12-19. This is not a redesign brief,
an approved information architecture or authorisation for Phase 1.

This folder is the durable home for the Open Care Commons content-design workstream.
It records what the public site contains now, what must be preserved, what users appear
to need, and the questions that need human decisions before any restructuring begins.

The [Phase 0 handover](../handover/2026-12-19-content-design-phase-0.md) is the
point-in-time summary. The [documentation map](../README.md) links here.

## Read in this order

| Document | What it answers |
| --- | --- |
| [Baseline](baseline.md) | What was measured, when, against which commit and snapshot, with which commands and limits. |
| [Content inventory](content-inventory.md) | Which pages and structured records exist, what they are for, where they live and how the counts are produced. |
| [Content preservation](content-preservation.md) | What must not disappear, how the manifest works and how deliberate changes are handled. |
| [Usability baseline](usability-baseline.md) | What the current layout and task-position measurements show across desktop, tablet, mobile and 320 CSS pixels. |
| [Initial user needs](user-needs.md) | Six provisional audience groups and the jobs they may need OCC to support. These are not research findings. |
| [Editorial issues](editorial-issues.md) | Verified inconsistencies, terminology findings, date and attribution risks, and small confirmed corrections. |
| [Canonical ownership](canonical-ownership.md) | The proposed preferred home for each major concept and where the topic is repeated now. |
| [Content lifecycle](content-lifecycle.md) | How existing records represent dates, review, provenance, limitations, deprecation and replacement. |
| [Modernization workstream](modernization-workstream.md) | Existing material for incremental, Strangler Fig-informed adoption and the case studies still to research. |
| [Implementation roadmap](implementation-roadmap.md) | A prioritized, review-gated sequence for later phases. No item is authorised merely by appearing there. |
| [Confirmed corrections](confirmed-corrections.md) | The small factual corrections made separately from the baseline, with their source evidence. |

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
- The [preservation manifest](preservation-manifest.json) is a reviewed baseline
  snapshot. It is not an editable catalogue.

## Reproduce the baseline

From the repository root:

```zsh
python3 tools/build.py
python3 tools/content_inventory.py
python3 tools/check.py
python3 tools/validate_catalogue.py
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

The inventory and usability commands are documented in
[baseline.md](baseline.md#environment-and-commands). Playwright is development
only; the published site still needs no package manager or runtime dependency.

## Changing the baseline later

Ordinary additions are allowed. A removed page, anchor, record ID, API operation,
MCP resource, evidence limitation or relationship fails the preservation tests.
That is deliberate.

When a reviewed change intentionally removes or renames something, update the
baseline in the same pull request and explain the change in the handover. Use a
valid compatibility or redirect mechanism where a URL is retained. Do not waive a
failure by deleting a test.

Run `python3 tools/content_inventory.py` after a deliberate change and review the
diff to both JSON files. Do not freeze volatile observation data such as contributor
counts or snapshot scores; those remain in their source snapshots and are not copied
into the preservation manifest.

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

Phase 0 ends with this reviewable change set. The next phase must be selected after
the baseline and its open questions are reviewed. Do not merge or deploy without the
maintainer's approval.
