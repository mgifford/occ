# Terminology capability profiles and T2 acceptance criteria

Status: draft, 2026-12-04. Specification and fixtures only. No server has been deployed or called.

## Scope

This defines the minimum and optional capabilities for the `terminology` block, the FHIR interface
surface to test, and the evidence required before claiming conformance. It does not choose a product.

**FHIR version is pinned to R4 for these fixtures.** A deployment using R5 must say so and re-run the
equivalent cases; results are not interchangeable.

## Minimum interoperability profile

| Capability | Interface | Acceptance |
| --- | --- | --- |
| Code-system and version metadata | `CodeSystem` read / capabilities | System URL, version and content mode are explicit |
| Concept lookup | `$lookup` | Code, system and version return the recorded display and active status |
| Code validation | `$validate-code` | Valid, invalid, wrong-system and wrong-version outcomes are explicit |
| Value-set expansion | `$expand` | Reviewed value set expands to the expected active concepts |
| Concept translation | `$translate` | One-to-one and one-to-many mappings return equivalence, not a single guessed match |
| Historical binding | stored record | Code, system, version and display as recorded survive a release change |
| Outage behaviour | failure test | Explicit unknown or cached binding; no invented code |

`$subsumes`, ECL, reference sets, authoring and offline caching are **optional advanced** capabilities.
They must not be mandatory for a first deployment without a clinical requirement.

## Error semantics

A terminology service must distinguish:

- unknown code;
- unknown code system;
- version mismatch;
- inactive concept;
- missing translation (fallback, not an error by itself);
- ambiguous or one-to-many mapping;
- service unavailable;
- stale cache.

Returning `false` for every failure is not acceptable: the caller cannot tell a wrong system from an
outage or an inactive code.

## Binding lifecycle

Store, for each coded fact:

1. code and code-system URL;
2. code-system version or edition;
3. display term as recorded, with language;
4. value-set or mapping version used;
5. validation status and the service/version that answered;
6. correction and provenance.

A later release may change the display, inactivate a concept or alter a mapping. The historical record
must retain what was recorded; it is not silently rewritten.

## Fixtures

`demo/terminology/fixtures/synthetic-terminology.json` defines two synthetic code systems, one value
set and one concept map. `cases.json` defines 13 protocol cases:

- valid lookup, validation, expansion and translation;
- missing code, wrong system, wrong version;
- inactive concept;
- ambiguous one-to-many mapping;
- French display and missing German fallback;
- service unavailable and stale cache.

Run `python3 tools/check_terminology_fixtures.py` to validate fixture integrity and coverage. This
checks the fixtures, **not** a server.

## T2 acceptance criteria

- [x] Minimum and optional capability profiles defined.
- [x] FHIR version pinned (R4) for fixtures.
- [x] Synthetic fixtures with no restricted content.
- [x] Cases cover success, client error, version, inactive, translation, ambiguity, outage and stale cache.
- [x] Expected outcomes distinguish errors rather than collapsing to `false`.
- [ ] Reviewed by a clinical terminologist.
- [ ] Executed against OCL, Snowstorm or another service on the same fixture data.
- [ ] Results recorded in `data/assessments.json`.

T2 is therefore **specification-complete, execution-incomplete**. Do not describe it as conformance.

## Evidence rules

- Record software and specification versions, fixture version, commands and sanitized responses.
- Distinguish documented capability, maintainer claim, executed test and independent verification.
- Do not publish restricted SNOMED CT or national-extension content; use synthetic fixtures for public
  protocol tests.
- Matching identifiers or HTTP 200 is not clinical equivalence.
