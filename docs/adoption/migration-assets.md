# Migration assets as shared public infrastructure

Status: draft guidance, 2026-12-15. This extends the existing adoption and procurement guidance. It is
not a certification scheme, and it does not claim that any asset is a recognised Digital Public Good.

## Potential shared assets

- clinical information models (openEHR archetypes and templates, with governance records);
- generic schema mapping patterns and reviewed terminology crosswalks;
- executable data contracts and validation rules;
- synthetic test fixtures, including rejected, quarantined and unsupported cases;
- transformation libraries and reconciliation tools;
- accessible interface components and accessibility test evidence;
- procurement acceptance tests and evidence templates;
- deployment, recovery and exit documentation;
- training materials.

## Licensing questions to settle before sharing

- Is code under an OSI-approved licence? Is documentation under an open content licence?
- Are terminology content and value sets separately licensed? Restricted SNOMED CT or national
  content must not be redistributed without permission.
- Do generated contracts or templates inherit restrictions from the source specification? The
  openEHR on SQL specification documents, for example, are CC BY-ND 3.0, while its implementation is
  Apache-2.0. Check each artefact's licence independently.
- Are patient-identifiable data, confidential schemas or security-sensitive operational details
  excluded?
- Is attribution and contribution provenance preserved?

## Governance and maintenance

- Name an accountable maintainer and a funding model beyond the initial project.
- Define contribution, review, versioning, deprecation and succession processes.
- Keep institution-specific mappings separate from generic reusable assets.
- Record clinical review status; a structurally valid mapping is not clinically approved.
- Publish known limitations and do not imply endorsement by upstream communities.

## Digital Public Goods Standard

The Digital Public Goods Standard is relevant to some software, content and data assets, but
recognition is a separate third-party assessment. OCC does not claim that any migration asset,
software project or pattern is a recognised Digital Public Good. Check the current DPG registry and
the standard's scope before making that claim.

## Relationship to OCC

OCC's own content is dual-licensed: code under AGPL-3.0-only and prose, generated HTML, JSON and SVG
artwork under CC BY-SA 4.0 (see `README.md` and `THIRD-PARTY-NOTICES.md`). Third-party assets keep
their own licences. OCC provides a place to describe and test migration patterns; it does not own
upstream software, terminology or clinical models.
