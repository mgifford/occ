# Lessons learned

This is the canonical home for durable lessons: what changed our practice, what failed, and what to do differently next time. A lesson records a practice, not a validated finding about clinical or digital health.

## Index

| Record | Scope |
| --- | --- |
| [govstack-revision-monitor](govstack-revision-monitor.md) | GovStack monitor: candidate check only, local reviewed MCP projection, source-scoped keys, separate fetch failures, managed issue with digest suppression and reviewed pin rollback. |
| [govstack-procurement-evidence](govstack-procurement-evidence.md) | GovStack procurement evidence: keep method/outcome/independence separate, no total score, no supplier qualified, generate HTML and Markdown from one set, leave accessibility scripts not-run. |
| [govstack-skill-routing-contract](govstack-skill-routing-contract.md) | OCC skills: keep five IDs, make the procedure contract explicit, hash shared dependencies, check declared routes separately from model behaviour, and keep untrusted install instructions out of the route. |
| [govstack-document-credential-separation](govstack-document-credential-separation.md) | Document Management research candidate: keep clinical record, issued version, credential and grant distinct; preserve DOC labels; exclude research blocks from the published count; ledger releases and separate revocation from recall. |
| [govstack-wallet-decision-simulation](govstack-wallet-decision-simulation.md) | Wallet decision simulation: keep synthetic claims separate from validation, compute from inputs not expectations, test both sides of an explicit freshness boundary, and treat unknown as an assisted route rather than exclusion. |
| [govstack-mapping-register](govstack-mapping-register.md) | GovStack candidate crosswalks: keep WHO derived_from separate, keep level/obligation/test outcome distinct, preserve blank ids provisionally, validate concept vocabulary, and supersede by explicit two-way records. |
| [govstack-draft-revision-register](govstack-draft-revision-register.md) | GovStack draft revisions: keep displayed revisions, full commits, snapshots and byte digests separate; state missingness explicitly; leave partial coverage in the gap; keep the reviewed baseline static. |
| [content-design-phase-1](content-design-phase-1.md) | Content-design Phase 1A/1B and close-out: lead with purpose, measure links and destinations separately, protect examples and anchors, scope component counters to direct children, and leave the preservation gate for human review. |
| [content-design-phase-1c](content-design-phase-1c.md) | Content-design Phase 1C navigation: progressive disclosure, responsive focus management, persistent Search, accessible button/current state, and explainable additive preservation changes. |
| [content-design-phase-1d1](content-design-phase-1d1.md) | Adoption page-navigation pilot: derive complete contents from generated sections, preserve indexed shortcut text, report block-kind changes honestly, measure real arrival positions after scrolling, regenerate conflicts from merged source, and re-check PR state before further pushes. |
| [atlas-repository-scope](atlas-repository-scope.md) | Atlas observation imports: scope identity by repository and metric, check failure state before no-previous shortcuts, and test the public scoped entry point with synthetic fixtures. |
| [content-design-phase-0](content-design-phase-0.md) | Content-design Phase 0 and 0.1: measure a reproducible baseline, preserve substantive content as well as identifiers, and require explicit review decisions for change. |
| [anc-pilot](anc-pilot.md) | Reviewed requirements-provenance and ANC pilot lessons, 2026-12-19; consolidates the dated entries in 2026-12. |
| [2026-12](2026-12.md) | General December 2026 cycle: catalogue, research, accessibility, deployment, governance and the 2026-12-18 FOSDEM review. |
| [mcp-contract](mcp-contract.md) | OCC MCP contract and agent-evaluation lessons, 2026-12-09. |
| [catalogue-phase-1](catalogue-phase-1.md) | Initial catalogue normalisation phase, 2026-12-04. |

## How lessons are recorded

- A new recurring lesson goes in the current cycle record, or a separate topic file if the record would become unwieldy. Add it to the index above.
- Each lesson points to its evidence or the handover that prompted it. Write the practice that should change, not only what happened.
- A dated handover or wrap-up must include `## Lessons learned` and link here, or state `No new durable lessons.` See [the handover guide](../handover/README.md).
- Put the lesson and the wrap-up in the same pull request as the change. Do not leave lessons only in a handover or commit message.
- Do not put durable lessons only in an issue or issue comment. An issue is not reviewed with the change and may close. If an issue needs the context, link to the lessons file.
- `docs/reviews/` holds point-in-time audits and `docs/assurance/` holds proposed assurance methods. Neither is the durable lessons archive.
- Earlier records were moved to this folder on 2026-12-18 from `docs/reviews/lessons-learned.md` and `docs/mcp/lessons-learned.md`; all current links use the paths above.
