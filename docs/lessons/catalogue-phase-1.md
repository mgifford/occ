# Lessons from the catalogue phase

Recorded 2026-12-04.

## What was learned

- Normalising the legacy catalogue exposed duplicated software candidates and made block-to-software relationships explicit.
- Most GovStack pages do not expose a verifiable specification version; marking them `unknown` is more useful than guessing.
- EHRbase can demonstrate template upload, composition storage, AQL, correction and version retrieval with upstream fixtures.
- EHRbase 2.39.0 has no FHIR clinical resource API; FHIR exchange needs an external mapping or facade.
- DHIS2 could not be executed in the available environment; the documentation and harness are useful, but no result is claimed.

## Assumptions corrected

- A single `blocks.json` file with software references was sufficient; per-record directories added complexity without benefit.
- "Open source" could not be inferred from project reputation; five licences were resolved, eight remain genuinely unknown.
- The GovStack architecture baseline is not a deployable block and needs a separate `kind`.

## What remains unverified

- GovStack per-block versions and maturity.
- DHIS2 submission, validation and correction audit.
- FHIR mapping validity with an official validator.
- Clinical safety, accessibility with assistive technology and performance.

## Upstream opportunities

- Contribute the pinned EHRbase Compose/fixture profile and update-contract example.
- Contribute a DHIS2 metadata bootstrap example once executed.
- Ask GovStack for a machine-readable version manifest rather than scraping pages.

## What can return to OLN

- The distinction between standards, implementations and evidence.
- The unresolved-licence pattern and the cost of assuming open source.
