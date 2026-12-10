# Patient experience evidence base

Status: 2026-12-10. A selective, sourced review. OCC has not conducted patient research. Findings are
not representative of every health system; geography, population, method and limitations are recorded.

## What the evidence suggests

### Access is not the same as use

The OCC record [`patient-portal-fragmentation`](../../assurance.html#research-patient-portal-fragmentation)
summarises the US HINTS 2024 data brief and holds the reported figures, with the survey's context and
limits. This note does not restate them: read the record before quoting a number. It measures access and
use, not understanding, accuracy or outcomes.
([Source](https://healthit.gov/data/data-briefs/individuals-access-and-use-patient-portals-and-smartphone-health-apps-2024/))

### People with chronic conditions are the test case

OECD PaRIS collects patient-reported experience and outcomes from people living with chronic
conditions across countries. The 2026 publications describe building people-centred digital health
systems and improving care quality through PaRIS. OCC uses this as a design direction, not as a
numeric claim. The record
[`patient-information-continuity`](../../assurance.html#research-patient-information-continuity) holds
the citation; the OECD page returned HTTP 403 when checked on 2026-12-10, so no figure is published and
the record has no verified date.
([Building people-centred digital health systems](https://doi.org/10.1787/a1df0046-en),
[PaRIS quality of care](https://doi.org/10.1787/2a9d5b13-en))

### Digital inclusion is a service requirement

The OCC record [`digital-health-inclusion`](../../assurance.html#research-digital-health-inclusion)
covers the NHS England inclusive digital healthcare framework. The page returned an access challenge
(HTTP 202) when checked on 2026-12-10, so the record is proposed, unverified, and carries no verified
date; this note describes it from the earlier reading. ITU-T F.780.2 (2023) addresses accessibility of
telehealth services. Both point to the same design rule: device, connectivity, skills, language, trust
and human support must be planned for, and an assisted route must remain.
([NHS framework](https://www.england.nhs.uk/long-read/inclusive-digital-healthcare-a-framework-for-nhs-action-on-digital-inclusion/),
[ITU-T F.780.2](https://www.itu.int/rec/T-REC-F.780.2-202304-I))

### Test results and communication are safety issues

The OCC record [`closed-loop-clinical-care`](../../assurance.html#research-closed-loop-clinical-care)
covers the AHRQ brief on test-result communication. The page returned an access challenge (HTTP 202) when
checked on 2026-12-10, so the record is proposed, unverified, and carries no verified date. A portal entry
is not evidence that follow-up happened.
([AHRQ](https://www.ahrq.gov/diagnostic-safety/resources/issue-briefs/dxsafety-test-result-communication4.html))

OpenNotes research examines what happens when patients read clinical notes: benefits for
understanding and participation, and the ability to notice errors. It does not establish that access
alone improves outcomes. ([OpenNotes research](https://www.opennotes.org/research/))

### Caregivers need separate, limited access

Two OCC records cover this.
[`caregiver-delegation`](../../assurance.html#research-caregiver-delegation) is the 2023 ethics analysis
arguing for separate proxy accounts, scope limits and multiple communication channels rather than
sharing the patient's credentials.
[`caregiver-proxy-older-adults`](../../assurance.html#research-caregiver-proxy-older-adults) is the 2018
qualitative study of older adults' perceptions of proxy access. Both are small or normative sources, not
population estimates, and neither was read in full.
([Ganta et al., J Med Ethics 2023](https://pubmed.ncbi.nlm.nih.gov/35437282/),
[Latulipe et al., JMIR 2018](https://pubmed.ncbi.nlm.nih.gov/30389654/))

### Constrained settings need coexistence, not a digital prerequisite

The World Bank's 2026 Pacific digital health academy is a programme announcement, not an outcome
study. It illustrates the policy attention to rural and resource-constrained settings. OCC therefore
treats paper, shared devices, intermittent connectivity and community health workers as first-class
conditions, and does not claim evidence from high-income countries generalises.

## Limits of this review

- Mostly English-language, high-income-country sources; no direct patient testimony.
- No systematic search, meta-analysis or GRADE assessment.
- Several primary pages were not retrievable in this environment: the NHS and AHRQ pages returned access
  challenges (HTTP 202) and the OECD page returned HTTP 403. Their records are marked `retrieval: blocked`
  and have no verified date.
- OECD 2026 abstracts were not available; no result is asserted and no figure is published.
- OCC has not interviewed patients, caregivers or clinicians.

## What OCC should test

1. Time and forms saved when authorised information is reused at intake.
2. Whether a person can state what happens next after a referral or result.
3. Whether a correction request is acknowledged, decided and visible.
4. Whether care continues without a smartphone or during an outage.
5. Whether caregivers can act with separate, limited, revocable access.
6. Whether disabled and low-connectivity participants complete the same tasks.

## Sources to add

Patient-led organisations, disability organisations, Indigenous health authorities and LMIC
implementation research, identified through OLN and verified against primary publications.
