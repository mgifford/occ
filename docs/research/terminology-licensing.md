# Terminology licensing evidence

Status: 2026-12-04. Technical evidence, not legal advice. Verify with the rights holder for the
specific territory, edition and deployment.

## Verified this pass

### SNOMED CT

- SNOMED International members: no charge for use in member countries; register with the National
  Release Center or MLDS. ([Get SNOMED CT](https://www.snomed.org/snomed-ct/get-snomed))
- Non-member territories: annual licence via MLDS and an annual Statement of Usage. Published fees
  (USD, per data processing system) include low-income Band 0 at no fee, lower-middle Band C 652,
  upper-middle Band B 1,303 and high-income Band A 1,954. Web, mobile and browser deployments may
  need special permission and fees. ([Licensing](https://www.snomed.org/licensing))
- Fees and bands change; record the date and the territory when applying them.

### SNOMED CT Global Patient Set (GPS)

- Free and openly accessible; contains all SNOMED CT identifiers, fully specified names, preferred
  terms in international English, and active/inactive indicators.
- **Does not include** relationships, hierarchies or the remaining descriptions. Systems should
  treat GPS codes as opaque and store the GPS version alongside them.
- GPS is not a substitute for full SNOMED CT where subsumption, ECL or formal relationships are
  required. ([GPS](https://www.snomed.org/gps))

### Open Concept Lab

- Code is MPL-2.0 **with the OCL Healthcare Disclaimer**; documentation is CC BY 4.0.
  ([Hosting options](https://docs.openconceptlab.org/en/latest/ocl/hosting-options.html))
- The hosted FHIR service is documented as beta. ([OCL FHIR](https://docs.openconceptlab.org/en/latest/oclfhir/overview.html))
- Content imported into OCL keeps its own licence; OCL does not grant rights to SNOMED CT or other
  content.

### Snowstorm

- Apache-2.0, verified from `LICENSE.md`; latest release checked 11.0.0.
- The software licence does not grant rights to SNOMED CT content. Loading an edition requires the
  applicable content licence. ([Snowstorm](https://github.com/IHTSDO/snowstorm))

## Not verified this pass

| Content | Status | Note |
| --- | --- | --- |
| LOINC | unknown | LOINC licence terms must be checked before redistribution |
| ICD-10 / ICD-11 | unknown | WHO and national licences differ |
| UCUM | unknown | Check the current UCUM terms |
| CIEL | unknown | Check CIEL and source-dictionary terms |
| National SNOMED extensions | unknown | Each member country sets release and reuse conditions |
| Local dictionaries and mappings | unknown | Governed by the owning institution |

Do not infer permission from public accessibility, a repository licence badge or a registry listing.

## Rights checklist

For each code system and edition, record:

- Territory and membership status.
- Edition/release identifier and date.
- Rights to access, use, host, redistribute, modify, translate, extend, publish mappings and use in a
  public demonstration.
- Attribution and notice requirements.
- Named users, systems or processing limits.
- Statement of Usage or reporting obligations.
- Expiry, renewal and termination.
- Whether derived value sets and mappings may be published.
- Who is accountable for the decision.

## Public demonstrators

- Do not publish restricted SNOMED CT content, national extensions or licensed translations.
- Prefer synthetic code systems or explicitly redistributable fixtures for protocol tests.
- If real content is essential, obtain written permission and record the scope.
- Distinguish protocol conformance from clinical interoperability; both can be tested, but they are
  not the same claim.

## Open questions

- Which GPS release licences permit mirrored public test fixtures?
- Can national extensions be used in cross-border demonstrations?
- What rights apply to mappings derived from licensed content?
