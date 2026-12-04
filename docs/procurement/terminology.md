# Procuring terminology capabilities

Status: draft, 2026-12-04. Functional requirements, not a product shortlist. Do not require OCL or
Snowstorm by name where a standards-based requirement is sufficient.

## Mandatory

1. **Standard interface.** FHIR terminology operations for lookup, validation and expansion, with a
   pinned FHIR version and documented supported operations.
2. **Versioned code systems.** Every stored code identifies its code system and version or edition.
3. **Value sets.** Create, version, validate and expand reviewed value sets.
4. **Mappings.** Versioned, directional mappings with provenance, equivalence and declared loss.
5. **Local terminology.** Create and govern local concepts without losing the link to external codes.
6. **Export.** Export local dictionaries, mappings and value sets in a documented format on request
   and at contract end.
7. **Licensing transparency.** Disclose every content licence, territory restriction and fee that
   affects use, hosting, redistribution or translation.
8. **Continuity.** A documented fallback when the terminology service is unavailable, including
   cached validated bindings and explicit unknown states.
9. **Audit.** Record who changed a concept, mapping or value set, when and why.
10. **Accessibility and languages.** Keyboard access, screen-reader support and reviewed translations
    for authoring interfaces; do not claim WCAG conformance without evidence.

## Desirable

- ECL and subsumption where SNOMED CT is licensed and clinically needed.
- Offline or intermittently connected operation.
- Bulk distribution and local caching.
- Reference sets and national extensions.
- AI-assisted mapping with mandatory human review.
- Terminology release comparison and rollback.

## Contract clauses

- Content rights and restrictions, including the right to host and redistribute.
- Named systems, territories and user limits.
- Statement of Usage and renewal obligations.
- Export and transition assistance; no withholding of local terminology.
- Security, availability and incident notification.
- Independent conformance evidence and the right to test.
- Exit plan and deletion of restricted content.

## Evaluation questions

- Which operations are implemented, tested and documented, and on which versions?
- What happens on an invalid code, wrong system, inactive concept or stale cache?
- Who reviews mappings, and how are disagreements recorded?
- Can the institution keep its local dictionary if it changes supplier?
- Which capabilities depend on licensed content that the institution does not hold?
