# Patient experience evidence base

Status: 2026-12-15. A selective, sourced review. OCC has not conducted patient research. Findings are
not representative of every health system; geography, population, method and limitations are recorded.

## What the evidence suggests

### Access is not the same as use

The OCC record [`patient-portal-fragmentation`](../../assurance.html#research-patient-portal-fragmentation)
summarises the US HINTS 2024 data brief and holds the reported figures, with the survey's context and
limits. This note does not restate them: read the record before quoting a number. It measures access and
use, not understanding, accuracy or outcomes.
([Source](https://healthit.gov/data/data-briefs/individuals-access-and-use-patient-portals-and-smartphone-health-apps-2024/))

### People with chronic conditions are the test case

OECD PaRIS collects patient-reported experience and outcomes from people aged 45 and older living with
chronic conditions across countries. The 2026 policy brief
[`patient-information-continuity`](../../assurance.html#research-patient-information-continuity) was read
on 2026-12-15 (published 2026-03-25, updated 2026-04-03). It reports that technical infrastructure alone
does not ensure patient awareness or use of records, and that patients who have to repeat information
report worse trust, experienced quality of care and person-centred care. The record holds the
percentage-point figures and their limits; the brief reports associations, not a causal estimate. The
record remains proposed because no accountable human reviewer has approved the interpretation.
([Building people-centred digital health systems: Lessons from PaRIS](https://doi.org/10.1787/a1df0046-en))

### Digital inclusion is a service requirement

The OCC record [`digital-health-inclusion`](../../assurance.html#research-digital-health-inclusion)
holds the NHS England framework, read on 2026-12-15 (published 2023-09-28, updated 2026-10-29). It is
an England-specific policy and implementation framework. Its five domains are access to devices and
data, accessibility and ease of use, skills and capability, beliefs and trust, and leadership and
partnerships; non-digital support must remain available. The framework does not state WCAG or ATAG
requirements. OCC's accessibility recommendation is a separate OCC position: WCAG 2.2 AA as the web
baseline, relevant AAA improvements where practical, ATAG for authoring tools, and broader inclusion
requirements for assisted, offline and non-web services. No single standard establishes accessibility
across an entire healthcare service.
([NHS framework](https://www.england.nhs.uk/long-read/inclusive-digital-healthcare-a-framework-for-nhs-action-on-digital-inclusion/))

The separate standards record
[`itu-t-f7802-telehealth-accessibility`](../../assurance.html#research-itu-t-f7802-telehealth-accessibility)
covers ITU-T F.780.2 (approved 2023-04-29, in force). It defines accessibility requirements for
telehealth platforms and services, including vision, hearing, speech, mobility, mental health and
cognitive requirements, plus planning-phase and security requirements. A standard sets requirements;
it does not establish implementation or improved outcomes.
([ITU-T F.780.2](https://www.itu.int/rec/T-REC-F.780.2-202304-I))

### Test results and communication are safety issues

The OCC record [`closed-loop-clinical-care`](../../assurance.html#research-closed-loop-clinical-care)
covers the AHRQ issue brief *Electronic Test Result Communication in the Era of the 21st Century Cures
Act* (July 2024). The canonical AHRQ pages were blocked in this environment; the issue brief was read on
2026-12-15 through a public-data mirror of ahrq.gov. It is a scoping review of 125 publications plus
interviews with 11 subject-matter experts. It reports that patients value portal access but generally do
not view the portal as a substitute for clinician communication, and that the literature is dominated by
attitudes and experiences rather than implementation or patient outcomes. OCC's design requirements
about clinical review, accountable follow-up and escalation are OCC implications, not findings claimed
by the brief.
([AHRQ issue brief](https://www.ahrq.gov/diagnostic-safety/resources/issue-briefs/dxsafety-test-result-communication.html))

OpenNotes research examines what happens when patients read clinical notes: benefits for
understanding and participation, and the ability to notice errors. It does not establish that access
alone improves outcomes. ([OpenNotes research](https://www.opennotes.org/research/))

### Same-vendor coordination is evidence, not a verdict

The record [`interoperability-outcomes`](../../assurance.html#research-interoperability-outcomes) reports
a US working paper on hospital pairs that switch to the same EHR vendor. The authors report lower charges
for transfer patients, lower 60-day readmission rates for referral patients, more shared transfers and
referrals, and effects on patient outcomes through patient reallocation. The figures are relative
percentages, not percentage-point differences; charges are not actual costs or savings. The paper is a
working paper, not peer reviewed, and same-vendor status is a proxy for interoperability. It does not
compare vendor consolidation with independently governed, standards-based infrastructure. OCC should not
dismiss this evidence, and should not treat it as proof that vendor consolidation is superior. The
research question is whether independently governed infrastructure can deliver comparable or better
coordination without unnecessary vendor dependency. OCC-specific tests include information availability
at the point of care, semantic fidelity, reduced duplicate entry, reduced unnecessary investigations,
effective referrals and transfers, clinical coordination, patient continuity and appropriate clinical
outcomes. The study addresses technical information exchange and patient allocation; it does not
separately measure semantic interoperability, organizational coordination, use of information in
clinical decisions or all patient outcomes.
([Dix, Moran and Nguyen working paper](https://cowles.yale.edu/sites/default/files/2025-05/moran_jmp.pdf))

### Caregivers need separate, limited access

Two OCC records cover this.
[`caregiver-delegation`](../../assurance.html#research-caregiver-delegation) is a 2023 ethical framework
arguing for separate proxy accounts, scope limits and multiple communication channels rather than
sharing the patient's credentials. Only the abstract and article metadata were accessible; the record is
abstract-only and its methodology is ethical framework and policy analysis, not qualitative research.
[`caregiver-proxy-older-adults`](../../assurance.html#research-caregiver-proxy-older-adults) is a 2018
qualitative study of 10 older adults' perceptions of proxy access; the full text was read. Both are small
or normative sources, not population estimates.
([Ganta et al., J Med Ethics 2023](https://pubmed.ncbi.nlm.nih.gov/35437282/),
[Latulipe et al., JMIR 2018](https://pubmed.ncbi.nlm.nih.gov/30389654/))

### Treatment burden and migration

The records [`treatment-burden`](../../assurance.html#research-treatment-burden),
[`burden-of-treatment-theory`](../../assurance.html#research-burden-of-treatment-theory) and
[`cumulative-complexity-model`](../../assurance.html#research-cumulative-complexity-model) describe
measurement, a conceptual model and a narrative review, not migration trials. They support a general
concern that healthcare can delegate work to patients and social networks, and that this work competes
with capacity and daily life. They do not measure whether phased modernization increases burden.

OCC reads that evidence as a reason to test the migration-specific burden listed in
[`docs/adoption/patient-burden.md`](../adoption/patient-burden.md): multiple portals, repeated
authentication and identity verification, duplicate entry, conflicting histories, additional consent
requests, conflicting notifications, unclear correction responsibility and repeated accessibility
accommodation requests. Institutions must not transfer the operational burden of migration to patients
and caregivers. That principle and the proposed design requirements are OCC positions, not findings of
the three sources.

### Constrained settings need coexistence, not a digital prerequisite

The World Bank's 2026 Pacific digital health academy is a programme announcement, not an outcome
study. It illustrates the policy attention to rural and resource-constrained settings. OCC therefore
treats paper, shared devices, intermittent connectivity and community health workers as first-class
conditions, and does not claim evidence from high-income countries generalises.

## Limits of this review

- Mostly English-language, high-income-country sources; no direct patient testimony.
- No systematic search, meta-analysis or GRADE assessment.
- The canonical AHRQ and OECD pages were blocked in this environment. The AHRQ issue brief was read
  through a public-data mirror of ahrq.gov and the OECD brief through the official oecd.org PDF on
  2026-12-15. The NHS framework was read through a browser. Ganta et al. (2023) remained abstract-only
  because the full text is behind a paywall/Cloudflare.
- OECD 2026 figures are reported in the record with their percentage-point context; they remain
  withheld from public summaries until interpretation review is recorded.
- OCC has not interviewed patients, caregivers or clinicians.
- Reading a source is not clinical validation; citation checks are not claim checks; AI-assisted review
  is not independent human approval.

## What OCC should test

1. Time and forms saved when authorised information is reused at intake.
2. Whether a person can state what happens next after a referral or result.
3. Whether a correction request is acknowledged, decided and visible.
4. Whether care continues without a smartphone or during an outage.
5. Whether caregivers can act with separate, limited, revocable access.
6. Whether disabled and low-connectivity participants complete the same tasks.
7. Whether phased modernization adds portals, accounts, authentication, identity verification, duplicate
   entry, consent requests, notifications, correction work or repeated accessibility accommodation
   requests for patients and caregivers.
8. Whether information availability, semantic fidelity, duplicate entry, unnecessary investigations,
   referral and transfer coordination, patient continuity and clinical outcomes are comparable under
   independently governed infrastructure and same-vendor coordination.

## Sources to add

Patient-led organisations, disability organisations, Indigenous health authorities and LMIC
implementation research, identified through OLN and verified against primary publications.
