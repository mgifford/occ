# CMS “Kill the Clipboard”, QR codes and patient-controlled sharing

Research note, 2026-12-04. US-specific campaign; not an OCC standard or endorsement. No implementation
has been built or tested.

## What the campaign is

“Kill the Clipboard” is a voluntary CMS-led pledge to stop patients re-entering the same history at
every visit. Pledgees commit to let patients retrieve records from CMS-aligned networks or personal
health record apps and share them with providers using **QR codes or SMART Health Cards/Links with
FHIR bundles**, and where possible return visit records in the same format
([CMS pledge](https://www.cms.gov/health-tech-ecosystem/early-adopters/kill-the-clipboard)).

CMS describes the mechanism as a **SMART Health Link (SHL)** presented at check-in so verified
history, medications, allergies and insurance arrive structured
([provider guide](https://www.cms.gov/initiatives/health-technology-ecosystem/overview/health-tech-ecosystem-categories/provider-kill-clipboard-guide)).
Demonstrations include Google, b.well, MEDITECH and Ozarks Healthcare using a SMART Health Link from a
wallet, with the receiving system ingesting a summary — in that case as a PDF
([Google](https://www.cms.gov/initiatives/health-technology-ecosystem/overview/pledge-demo-showcase/google),
[MEDITECH](https://www.cms.gov/es/node/2119691)).

## Standards involved

- **SMART Health Cards and Links**, HL7 FHIR IG v1.0.0 (STU 1, FHIR R4)
  ([IG](https://hl7.org/fhir/uv/smart-health-cards-and-links/)).
- **SMART Health Cards** — signed FHIR content in a QR code that can be stored digitally or printed.
- **SMART Health Links** — cloud-hosted content reached by a link; supports limited-time or ongoing
  access and optional PIN communicated out of band.
- **International Patient Summary (IPS)** and FHIR Bundles as the shared content shape.
- JWS/JWK/JWT and TLS underpin signing and transport.

## How the flow works

1. The patient retrieves a record or summary from a provider, network or personal health record app.
2. The app issues a QR code (Health Card) or a link (SHL), optionally with a PIN and expiry.
3. The provider scans the code or opens the link and imports the FHIR content.
4. The receiving system stores or displays the content; some demonstrations convert it to PDF.

## OCC fit

- This is a **patient-access and check-in interface**, not a new record. openEHR remains the
  longitudinal record; the FHIR summary is a bounded view; the QR/link is a consent-and-transport token.
- It maps to the patient-access journey and could reduce repeated form filling.
- It creates a concrete test for the OCC FHIR boundary: how much clinical meaning survives an
  openEHR → FHIR IPS → receiving-system round trip.

## Hazards

- **Bearer token.** Anyone who scans or screenshots the code may obtain the content. Expiry,
  one-time use, revocation, PIN and audit are required; a printed card is inherently copyable.
- **Lost devices and shoulder-surfing.** The patient may not be able to present a code; staff may see
  more than the patient intended.
- **Structure loss.** A PDF import discards structured data; even FHIR import is a partial view.
- **Mapping loss.** An IPS bundle is not a lossless export of an openEHR record.
- **Equity and accessibility.** A smartphone and camera cannot be prerequisites. Printed cards and an
  assisted desk process are needed, with plain language and local languages.
- **Scope and claims.** US-specific and voluntary. Participation is not conformance or clinical safety.

## What OCC should do next

1. Add patient-share requirements: time-limited, purpose-bound, revocable, audited tokens; an
   assisted/printed path with no smartphone dependency.
2. Extend the patient-access and check-in journeys with the QR flow, failure modes and fallback.
3. Assess openEHR → FHIR IPS mapping quality with fixtures before any demonstrator.
4. Consider a demonstrator only after the consent, revocation and audit model is specified.
5. Do not claim SHL/SHC conformance; cite the IG version used.

## Sources

- [CMS Kill the Clipboard pledge](https://www.cms.gov/health-tech-ecosystem/early-adopters/kill-the-clipboard)
- [CMS provider guide](https://www.cms.gov/initiatives/health-technology-ecosystem/overview/health-tech-ecosystem-categories/provider-kill-clipboard-guide)
- [Google demonstration](https://www.cms.gov/initiatives/health-technology-ecosystem/overview/pledge-demo-showcase/google)
- [MEDITECH demonstration](https://www.cms.gov/es/node/2119691)
- [SMART Health Cards and Links IG v1.0.0](https://hl7.org/fhir/uv/smart-health-cards-and-links/)
- [From Pandemic Response to Kill the Clipboard (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13354518/)
