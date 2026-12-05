# OCC style guide: US English

Status: draft, 2026-12-05. Applies to OCC-authored prose, not quoted sources.

## Standard

Use US English spelling in public pages, documentation and user-facing messages.

| UK | US |
| --- | --- |
| organisation, organise | organization, organize |
| licence (noun) | license |
| colour, behaviour | color, behavior |
| centre | center |
| programme | program |
| prioritise, recognise, analyse | prioritize, recognize, analyze |
| modelling, labelled, cancelled | modeling, labeled, canceled |
| defence | defense |
| practise (verb) | practice |
| metre | meter |
| enrol, fulfil | enroll, fulfill |
| judgement | judgment |

## Do not change

- **Proper names and quoted titles**, including organisation names and source titles.
- **URLs, file names, JSON keys, code identifiers and schema fields.** `licence_url`, `licensing`
  and similar machine names stay until a versioned data migration; changing them silently would break
  the catalogue, validator and consumers.
- **Licence texts and legal terms** where the source uses a specific form.
- **SPDX identifiers and license URLs.**
- **Historical records or quotations.** A quoted "programme" remains "programme".

## Scope

1. Public HTML copy and captions.
2. `docs/` prose and README/llms.
3. User-facing JSON strings (summaries, statements, limitations).
4. Not code, keys, URLs or cited titles.

## Process

- Apply a mechanical pass, then review every changed line for proper names and quotations.
- Add a check for common UK variants in generated HTML and docs, with an allowlist for exceptions.
- Do not combine the spelling pass with content or claim changes; keep the diff reviewable.
- Record any deliberate exception in this guide.

## Open decision

Whether to migrate `licence_*` JSON keys and schema fields in a future schema version. Until then, machine
identifiers remain stable and only display text changes.
