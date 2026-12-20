# Glossary and first-use definitions

Status: implemented 2026-12-07.

- [Glossary page](https://mgifford.github.io/occ/glossary.html)
- Source: `data/glossary.json`

Every generated page is processed before publication. The first visible use of a known acronym in
main content is expanded and linked to its glossary entry, for example “Archetype Query Language
(AQL)”. Later mentions stay short. The glossary records alternative senses where an acronym is
ambiguous.

## Scope and limits

The processor skips code, preformatted text, links, buttons, navigation, tags, existing abbreviations,
hidden screen-reader text and SVG. It also avoids duplicating an expansion that is already written as
“Expansion (ACR)”. A term used only inside a link, image, SVG or code sample may therefore remain
unexpanded; the glossary remains the index for those forms.

## Data shape

Each entry has:

- `id`: stable glossary fragment;
- `term`: the acronym or term;
- `expansion`: the primary expansion used at first use;
- `definition`: the OCC explanation;
- `senses`: one or more meanings, each with a context and definition;
- `category`: a navigation label;
- `auto`: whether first-use processing may expand it.

Adding a term to `data/glossary.json` makes it available to the glossary page and the first-use
processor. Do not use the glossary to imply product conformance or certification.

For an acronym with a distinct programme sense, add the longer specific term (for example
`SMART Guidelines`) before the generic abbreviation. A generic entry may also set
`do_not_expand_before` to a list of following words that must block its automatic expansion.
The current `SMART` entry uses this for “Guidelines”, preventing the SMART on FHIR expansion from
being applied to the separate WHO programme. The longer term still expands and links to its own
glossary anchor.
