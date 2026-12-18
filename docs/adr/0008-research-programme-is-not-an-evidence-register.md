# 0008 — The research programme is not an empirical evidence register

Status: accepted (2026-12-16).

## Context

The 2026-12-16 research package introduced an agenda, working papers, source references, methods and questions. OCC already has `data/research.json`, a strict one-source-per-record empirical evidence register, and existing blocks, requirements, gaps, software, journeys and governance questions. Copying the package into a second evidence catalogue would duplicate identifiers, repeat unverified claims and confuse an agenda with evidence.

## Decision

`data/research.json` remains OCC's empirical evidence register. `data/research-programme.json` is a separate proposed research layer containing agenda questions, working-paper metadata, cited contextual references, methods and a register of pending package elements.

The programme points to existing OCC records rather than replacing them. Working papers that have not been reviewed are explicit stubs, not findings. Programme records are not a systematic review, clinical guideline, legal opinion or results register. Old package counts and source handles are reconciled against current OCC records and are not published as current measurements.

## Consequences

- New empirical evidence still follows the one-record-one-source rules and empirical verification rules.
- A research question, publication stub or reference is not evidence that a claim is verified.
- Research-package integration reuses existing blocks, gaps, requirements, software and governance questions before adding a new collection.
- Human review of the research agenda, papers, methods and reviewer role remains outstanding.

## Related records

- [Research programme data](../../data/research-programme.json)
- [Research integration handover](../handover/2026-12-16-research-programme.md)
- [Research package reconciliation](../research/research-package-reconciliation.md)
- [Research protocol](../research/research-protocol.md)
