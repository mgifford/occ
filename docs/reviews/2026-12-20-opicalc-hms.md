# OpiCalc HMS software submission review

Reviewed: 2026-12-20. Submission: [issue #163](https://github.com/mgifford/occ/issues/163).
Status: triage review for a pending software record. This is not an OCC assessment, endorsement,
procurement recommendation or certification.

## Sources checked

- The [OpiCalc HMS product page](https://www.opicalc.com/hms/), read on 2026-12-20.
- The [OpiCalc terms and conditions](https://www.opicalc.com/terms), effective 1 February 2026,
  read on 2026-12-20.
- Public GitHub repository searches for `OpiCalc HMS` and OpiCalc repositories on 2026-12-20. No
  repository for the HMS application was found. The author's visible OpiCalc repositories cover
  API SDKs, examples, integrations and an OpenEMR module, not the HMS workspace. An older
  `hospital-management-emr` repository describes OmniCare/Danphe EMR and was not linked to this
  submission; it was not treated as OpiCalc HMS.

## Observations

- The product page is vendor-authored. It describes patient registration, triage, outpatient and
  inpatient workflows, clinical encounters, laboratory and radiology orders, pharmacy, billing and
  facility operations. It is the only substantive source supplied by the submission.
- No public OpiCalc HMS source repository was found. The product is therefore recorded without a
  repository URL. This is a dated observation, not a permanent claim; a repository appearing later
  should be recorded with its date and role.
- The terms reserve rights in the website content and restrict copying, reverse engineering and
  systematic retrieval. They state that the public terms do not apply to users inside a customer
  organisation with an executed service agreement. Customer-specific terms were not reviewed.
- The product page says all HMS features are free for now and that no payment is connected. This
  does not grant an open-source licence or establish future pricing.
- The page warns that the full HMS workspace is designed for a larger screen. Accessibility has
  not been assessed.
- I found no public FHIR, openEHR, terminology or conformance claim on the HMS product page and no
  independent deployment or assessment evidence in the submission. The record therefore has no
  standards entries or external registries.

## Disposition

- Add `opicalc-hms` to `data/software.json` as an `application` with `review.status: pending`.
- Classify its licence as `proprietary`, with no SPDX expression. It is not counted as verified
  open source. A public source repository, if one appears, would be a separate visibility
  observation and would not change the licence classification without licence evidence.
- Retain one candidate block mapping: `workspace` at `coverage: unknown`. The block's governed
  openEHR and portable-configuration contract remains unverified.
- Do not map `lhr`, `registry`, `benefits`, `workflow`, `products` or `facility`. The first three
  conflict with the block purposes or require evidence of openEHR, identity resolution or benefit
  rules; the last three are only loose module-name leads, not evidence for those registry or
  decision-support contracts.
- Record the developer's disclosed commercial interest. Pending status is not approval; a
  reviewer with a direct commercial interest must recuse themselves.

## Limits and next step

The public feature list does not establish that every module is implemented, usable or safe.
Clinical safety, security, privacy, accessibility, deployment readiness, data portability,
interoperability and jurisdiction-specific compliance remain unassessed. Any later promotion from
pending needs an independent reviewer, source-linked evidence and a scoped review.

Related records: [handover](../handover/2026-12-20-opicalc-hms.md),
[December 2026 lessons](../lessons/2026-12.md#proprietary-software-records-and-source-visibility-2026-12-20).
