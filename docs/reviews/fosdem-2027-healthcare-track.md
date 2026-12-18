# FOSDEM 2027 Open Source Healthcare track: selected project review

Date: 2026-12-18. This is a review of a future conference programme and public project documentation, not a report of attendance, an endorsement or a procurement recommendation. The FOSDEM schedule is speaker-provided and may change.

## Scope

The [Open Source Healthcare track](https://fosdem.org/2027/schedule/track/open-source-healthcare/) is scheduled for Sunday 31 January 2027, 13:20–17:00, room AW1.120. It lists 13 talks. This review focused on the three projects named for review — Open Hospital, Public Health Action Network's CARE and Open Healthcare Network's CARE — and checked one other relevant data-quality talk.

The track includes hardware, diagnostics, accessibility, air quality, dental data and health-data-quality work as well as clinical systems. Those talks were not assessed for OCC catalogue inclusion in this pass.

## Disposition

### CARE (Open Healthcare Network) — added as `care-ohc`

[CARE](https://ohc.network/) is an open-source EMR and hospital platform stewarded by the [Open Healthcare Network Foundation](https://ohc.network/foundation/governance). Its public material describes a FHIR R5-aligned core, configurable forms, plugins, open APIs, self-hosting and use from hospital management through TeleICU and palliative care.

- **Record:** `care-ohc` in [`data/software.json`](../../data/software.json), with the Open Healthcare Network Foundation in [`data/organizations.json`](../../data/organizations.json).
- **Licence:** MIT, verified for the `care` backend and `care_fe` frontend repositories on 2026-12-18.
- **Registry:** the project is listed in the [Digital Public Goods Registry](https://www.digitalpublicgoods.net/r/care).
- **OCC mapping:** candidate `workspace` and `workflow` implementation, coverage `unknown`. It is **not** an openEHR repository and is not mapped to `lhr`.
- **FOSDEM session:** [One healthcare core, many clinical workflows: building CARE in the open](https://fosdem.org/2027/schedule/event/fosdem-2027-11565-one-healthcare-core-many-clinical-workflows-building-care-in-the-open/).

The record carries explicit limits. The FOSDEM abstract reports 2,900 facilities across 10 state governments and two countries; the website reports 3,456 facilities, 16 live deployments and 193 million people covered, with a source dated 3 December 2026. The figures are self-reported and not independently reconciled. FHIR R5 and terminology support are upstream claims, not OCC-tested conformance. Accessibility, security, clinical assurance and local regulatory fitness remain unassessed.

### Open Hospital (Informatici Senza Frontiere) — added as `open-hospital`

[Open Hospital](https://www.open-hospital.org/) is a GPL-3.0 hospital information management system created by [Informatici Senza Frontiere](https://www.informaticisenzafrontiere.org/en). It is a Java desktop application for low-resource facilities, with standalone single-user and client/server modes and a design goal of working without an internet connection. It records patients, visits, hospitalisations, medicines, laboratory results, vaccinations and births.

- **Record:** `open-hospital` in [`data/software.json`](../../data/software.json), with Informatici Senza Frontiere in [`data/organizations.json`](../../data/organizations.json).
- **Licence:** GPL-3.0 verified for the release, core, GUI, API and web UI repositories on 2026-12-18. The documentation repository has no GitHub-detected licence.
- **OCC mapping:** candidate `workspace` implementation, coverage `unknown`. It is not an openEHR repository and is not mapped to `lhr` or `offline`.
- **FOSDEM session:** [More Code, More Contributors… More Maintenance?](https://fosdem.org/2027/schedule/event/fosdem-2027-11705-more-code-more-contributors-more-maintenance/), described by the speaker as lessons from over 20 years of developing and maintaining Open Hospital.

The record carries explicit limits. The homepage reports 23 active installations in 13 countries and more than 900,000 patients served; the About page reports 33 installations in 15 countries. The counts are self-reported and differ across pages. No FHIR or openEHR support was found in the reviewed documentation; the REST API and web UI are marked work in progress. Accessibility, security, clinical assurance and local regulatory fitness remain unassessed.

### CARE (Public Health Action Network) — not added; research lead

The [Public Health Action Network CARE](https://publichealthactionnetwork.org/care/) is a **different project** with the same name. CARE stands for *Conversational AI for Research and Engagement*. Its page describes an evidence and engagement platform with Research CARE, My CARE and a planned Team CARE direction. It is an invitation-based beta and says it is a research and education tool, not a diagnosis or treatment service. The [FOSDEM session](https://fosdem.org/2027/schedule/event/fosdem-2027-13368-care-an-open-source-health-system-for-patient-led-research-and-care/) describes a catalogue of more than 100,000 research papers, patient-controlled encrypted vaults, chart-import pilots and a FHIR R4 prototype using the OHS Foundation Kotlin FHIR library.

It was **not added to the software catalogue** because no public CARE source repository or licence was found on 2026-12-18 in the [Public Health Action Network GitHub organization](https://github.com/Public-Health-Action-Network/). The organization then had only `AirAware` and `elementor-cc-republisher` public repositories. A talk describing a project as open source is not a licence or source-code grant. This should be tracked as a research lead for patient-controlled records, evidence access, consent and AI transparency, not as a verified open-source implementation.

### Other relevant track item

The [DataKind Data Observation Toolkit](https://github.com/datakind/Data-Observation-Toolkit) (DOT) talk, [From Missing Data to Missed Care](https://fosdem.org/2027/schedule/event/fosdem-2027-11741-from-missing-data-to-missed-care-open-source-data-quality-monitoring-in-frontline-health/), describes an MIT-licensed Digital Public Good for configurable health-data-quality tests. It is a plausible future OCC tooling or analysis record but was not added in this pass.

## Review limits

- All project claims were read from public websites, GitHub metadata and speaker abstracts on 2026-12-18. No project was installed, executed or independently tested.
- No FOSDEM talk had occurred yet at the time of review.
- The two records added are review-pending. Their block mappings are candidates, not conformance findings, and their capabilities are upstream-documented.
- The catalogue now has 80 software records and 6 organization records. The added records do not create an endorsement, partnership, deployment claim or recommendation to use either platform.

## Related records

- [FOSDEM review handover](../handover/2026-12-18-fosdem-review.md) — merge state, verification and outstanding work.
- [Durable lessons](../lessons/2026-12.md#fosdem-2027-review-and-software-catalogue-lessons-2026-12-18) — what the review changed in OCC practice.
