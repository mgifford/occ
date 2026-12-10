# Clinically led design and the national public-health strategy

Status: draft position, 2026-12-05. Not a clinical guideline or an evaluation of OCC.

## The principle

> If the data isn't meaningful to the clinician recording it, it won't be safe for the clinician receiving it.

Data entry is a clinical act. A form, code, default or alert changes what a clinician notices, records and
hands over. If the data model serves reporting rather than care, clinicians work around it, and the
resulting record is less complete and less trustworthy for the next clinician and for public health.

## What clinically led design means

1. **Start from the care decision.** Define the information a clinician needs at the point of care and
   the handover, then the data elements. Do not start from the indicator or the database schema.
2. **Clinicians and patients co-design.** Clinical leads, frontline staff, patients and caregivers review
   fields, terminology, defaults, alerts, summaries and correction routes. Sign-off is clinical, not only
   technical.
3. **Meaning before storage.** Every coded field has a definition, a code system, an allowable unknown,
   and a reason to exist. Free text is not a failure; a false choice is.
4. **Design for the handover.** The record must support a structured transfer of information,
   responsibility and accountability — not only a data export.
5. **Close the loop.** Clinicians see what happened to the data they recorded: corrections, quality
   feedback, aggregate results and safety signals. Data extraction without feedback erodes quality.
6. **Measure fitness for purpose.** Completeness, accuracy, timeliness, consistency, provenance and
   usability are assessed against the clinical task, not against a generic dashboard.

## What the evidence supports — and does not

- A 2025 review of 15 studies on structured nursing documentation frameworks (SBAR, SOAP, PIE) reports
  improved communication clarity, fewer omissions, better documentation accuracy and fewer handoff-related
  errors. The authors rate the included studies moderate quality with high heterogeneity, small samples and
  single-centre settings; they call for stronger multi-centre trials. This supports structured recording and
  handover design, not a claim that any one framework is universally best.
  ([Cureus review, PMC12431931](https://pmc.ncbi.nlm.nih.gov/articles/PMC12431931/))
- Handover guidance describes the risk directly: if the next clinician does not receive the right
  observations, medicines, results or follow-up actions, care can be missed; safe handover combines
  preparation, identification, structured communication, active listening and documentation. This is a
  training vendor's blog and practitioner guidance, not a controlled study or independent evidence.
  ([Clinical handover overview](https://australiancompliancetraining.com/blogs/news/clinical-handover-communication-risks))
- The UK Code of Conduct for data-driven health and care technology sets out twelve areas including
  clinical safety, usability and accessibility, data protection, interoperability and open standards, and
  evidence that the product achieves clinical, social or economic benefits. It is a governance framework,
  not evidence that any product meets it.
  ([GOV.UK code of conduct](https://www.gov.uk/government/publications/code-of-conduct-for-data-driven-health-and-care-technology/initial-code-of-conduct-for-data-driven-health-and-care-technology))
- Patient-centred design principles — trust, inclusion, control, plain language, standard patterns and
  attention to detail — are useful for the recording experience. They do not transfer clinical
  accountability to patients or replace clinical safety review. This is a software vendor's blog, listed
  as practitioner material, not independent evidence.
  ([Medidata, 10 principles](https://www.medidata.com/en/life-science-resources/medidata-blog/10-principles-of-patient-centered-design/))
- Clinical evidence expectations depend on intended use and risk. A software function that informs care can
  be a medical device; "it is only software" is not an evidence strategy. This is a consultancy's guidance,
  not independent evidence or regulatory advice.
  ([4BetterDevices, clinical evidence](https://4betterdevices.com/guidances/clinical-evidence-part-i))
- Secondary explainers on clinical data quality are widely available, but definitions vary. This note uses
  fitness for purpose rather than treating one vendor's score as truth.

## What a national public-health strategy needs

A national strategy that treats clinical data as infrastructure, not as a by-product:

1. **A clinically defined minimum data set.** Derived from care pathways and handovers; mapped to
   indicators, not invented for them. Each element has an owner, definition, code system and unknown value.
2. **One recording, multiple uses.** The clinical record supports care; FHIR exchange supports authorised
   sharing; DHIS2 receives governed aggregates. Avoid parallel reporting forms that duplicate clinical work.
3. **Clinical governance with national authority.** A national clinical informatics group, supported by
   terminologists, public-health specialists, privacy/security and community representatives, approves
   data definitions, indicators and changes.
4. **Terminology and model stewardship.** Versioned openEHR templates, terminology editions and value sets;
   no silent rebinding of historical records.
5. **Local adaptation with shared meaning.** National standards define the minimum; regions adapt workflows,
   language and templates without forking the clinical model.
6. **Workforce and feedback.** Train clinicians to record for care and use the data; feed aggregate results
   and data-quality findings back to the teams that recorded them.
7. **Procurement for evidence.** Require clinical usability, safety, accessibility and data-quality evidence,
   not feature lists; test handover and correction, not only dashboards.
8. **Evaluation that separates layers.** Technical conformance, semantic fidelity, workflow completion,
   patient experience, burden and outcomes are different claims with different tests.
9. **Equity.** Missing data often reflects missing access, not missing need. Report coverage and missingness
   alongside indicators; do not punish under-served services for the data they could not collect.

## Failure modes

- Reporting-first forms that clinicians complete twice.
- Coded fields with no clinical meaning, forcing false precision.
- Alerts and defaults that encode policy rather than care.
- Aggregates published without denominators, missingness or feedback.
- A national dashboard that cannot be traced to a clinical definition.
- Procurement that rewards a demo but not maintenance, usability or safety.
- Treating patient-entered data as equivalent to clinical assessment without review.

## What to test

- Handover simulation: does the receiving clinician get the medicines, results, allergies and next actions?
- Data-quality audit against clinical definitions: completeness, accuracy, timeliness, unknowns.
- Clinician usability and cognitive load; patient comprehension and correction.
- Duplicate-entry measurement before and after a reporting change.
- Aggregate reconciliation: does the indicator match the underlying clinical records?
- Correction propagation to downstream summaries and public-health returns.

## Limits

- The evidence base is moderate and heterogeneous; no single framework is proven superior.
- OCC has not run a clinical usability, handover or data-quality study.
- National strategy varies by law, governance and capacity; this is a design position, not a template.
