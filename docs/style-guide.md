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

## Links

The build applies these rules (`tools/links.py`). Do not add the icon or a source link
by hand, except in `404.html`, which the build does not generate.

- **External link:** any `http` or `https` link that leaves `mgifford.github.io/occ/`. There are no
  exceptions: the OCC repository on GitHub and the OLN site are external.
- **Name the destination in the link text.** The icon supplements the text and never replaces it. If
  several links would read the same, add the missing words, visually hidden if space is short:
  "Visit *Snowstorm at* github.com".
- **Icon:** one inline SVG with the text alternative "external site". Do not put `aria-label` on an
  external link, because it hides that text alternative.
- **Same tab:** do not set `target`.
- **Source links:** the first suitable mention of a standard, terminology, specification or
  organization, with or without an acronym, on a page gets one link to its `official_source` in `data/glossary.json`. Later
  mentions stay plain.
- A source link is not added in headings, navigation, buttons, table headers, captions, diagram labels, code,
  SVG, existing links or software records; inside a longer name such as "HL7 FHIR" or "WCAG 2.2"; or when
  the author already links to the same address earlier on the page or in the same paragraph or list
  item. Some pages therefore mention a standard without a source link.

## Process

- Apply a mechanical pass, then review every changed line for proper names and quotations.
- Add a check for common UK variants in generated HTML and docs, with an allowlist for exceptions.
- Do not combine the spelling pass with content or claim changes; keep the diff reviewable.
- Record any deliberate exception in this guide.

## Open decision

Whether to migrate `licence_*` JSON keys and schema fields in a future schema version. Until then, machine
identifiers remain stable and only display text changes.
