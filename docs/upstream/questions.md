# Questions for upstream communities

These are intended as concrete collaboration requests, not general feedback.

## GovStack

1. Which building blocks are intended to support health-sector use directly, and which expect sector profiles?
2. Under GovSpecs 2.0, how should a sector profile reference upstream requirement identifiers without forking the specification?
3. What is the preferred contribution path for test fixtures and conformance evidence from a healthcare implementation?
4. Can healthcare implementations participate in the existing testing infrastructure, and at what version?
5. How are building block versions and maturity published so that external catalogues can pin them mechanically?

## openEHR and EHRbase

1. Which surrounding infrastructure integrations (identity, consent, audit) have established patterns?
2. How should external consent and authorization decisions be represented without duplicating them in the clinical record?
3. What interoperability gaps remain between openEHR compositions and FHIR resources in practice?
4. Are there public demonstration environments and fixtures that OCC can reuse instead of maintaining its own?
5. How should an update contract (object UUID plus `If-Match`) be documented for integrators?

## DHIS2

1. What established approaches exist for feeding aggregate indicators from clinical repositories?
2. Which interoperability specifications should a clinical-to-public-health integration prioritise?
3. How should corrections and repeat submissions be represented so that audit history is preserved?
4. What reference implementations already demonstrate clinical-to-DHIS2 reporting?
5. How should individual-level and aggregate exchange be separated to avoid sending identifiers by default?
