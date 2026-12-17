# Standards, software, data and processes as research infrastructure

Working paper ID: OCC-WP-06 | Version 0.1 | 2026-12-16 | Status: proposed

> **OCC integration note (2026-12-16).** This paper was drafted against OCC main `8f2ed23`. It is published as a proposed research document, not a peer-reviewed result. Current OCC examples include the [bounded authorization experiment](../../demo/authorization/README.md), its [machine-readable evidence](../../demo/authorization/evidence/authorization-report.json), and the [governance evidence model](../../assurance.html#governance-evidence). The source package's figures are not yet integrated; textual equivalents are given below. No named reviewer has approved this paper. Source handles were converted to `OCC-REF-*`; the [source register](../../research.html#source-register) retains the archive handles.

**Answer in brief.** Scientific progress depends on the ability to inspect, transfer, reproduce, challenge and extend evidence. Open standards establish shared representations; open-source research software supports scrutiny; well-described data and executable protocols make analyses reproducible. These capabilities are complementary. None guarantees truth or clinical usefulness by itself, and responsible data access is not equivalent to unrestricted publication.

## Foundations

The FAIR principles paper emphasizes stewardship of research outputs, including tools and workflows, so they can be located and reused [OCC-REF-029](https://doi.org/10.1038/sdata.2016.18). FAIR4RS extends that thinking to research software and versioned dependencies [OCC-REF-030](https://doi.org/10.1038/s41597-022-01710-x). FAIR accessibility can involve authorization, and FAIR should not be confused with making protected clinical data public. CARE adds attention to collective benefit, community authority, responsibility and ethics [OCC-REF-044](https://www.data.cam.ac.uk/policies-ethics-legal/care-principles).

OHDSI's distributed research model offers a concrete practical example: research teams develop protocols and analysis packages, and participating data partners run them locally and share permitted aggregate outputs [OCC-REF-014](https://www.ohdsi.org/about-ohdsi/). OMOP CDM structures observational data for analysis [OCC-REF-015](https://ohdsi.github.io/CommonDataModel/). The model does not remove selection bias, coding differences, missing data or legal requirements. It allows certain questions to be asked consistently without requiring universal access to source records. Whether results can be interpreted across different populations remains a scientific question.

IHE Connectathon publishes scoped results [OCC-REF-013](https://connectathon-results.ihe.net/); Inferno offers portable test kits for FHIR APIs [OCC-REF-047](https://inferno-framework.github.io/about/). Neither is an OCC certification service. Together they suggest an efficient alternative to creating a new general testing framework.

## Distinguish research artefacts

| Artefact | Why it matters | Example in OCC |
|---|---|---|
| Research question and prior protocol | Reduces retrospective reinterpretation | OCC-RQ-A02 asks what mapping loss occurs |
| Specification and profile | Defines a shared contract | openEHR release, FHIR R4 profile, terminology edition |
| Data and fixture manifest | Enables the same inputs to be tested | Synthetic compositions, IPS examples, hand-authored edge cases |
| Mappings and workflows | Preserves transformations and decisions | FHIRconnect mapping, template, rule and validation config |
| Software and environment | Pins executable interpretation | Repository commit, release, dependency lock, deployment config |
| Expected result/oracle | Specifies what counts as success or failure | Clinically reviewed semantic invariants and test policy |
| Actual output and limitations | Records failures, uncertainty and provenance | Test logs, counts, quarantined records, explicit untested cases |
| Independent reproduction | Reveals hidden environment or process dependencies | Another team reruns package without original developer |
| Replication and external validation | Tests broader applicability | Different settings, institutions and clinically appropriate studies |

**Reproducibility** here means another analyst can execute the declared procedure on the same permitted inputs and obtain the expected results within predefined tolerance. **Replication** means investigating whether findings hold using new data, settings or independent implementations under a comparable protocol. Clinical effectiveness requires appropriate study designs and specialist governance. A successful synthetic test makes no claim of benefit in real populations.

## Proposed minimum evidence package

Each executable OCC study should include:
- Stable question, protocol, revision, authors/contributor roles and source locators, date and study scope.
- Hypothesis, alternative explanation, criteria that would disconfirm the claim, planned analysis and exclusions before running.
- Input data description, schema and version, data dictionary, source, applicable licence/access conditions, inclusion/exclusion and quality characteristics. Public artefacts must be synthetic or lawful non-sensitive materials.
- Standards and profiles with normative version, scope and maturity; separate terminology content rights from tools.
- Software repository/release/commit, licence scope, dependency lock and environment, deterministic or stochastic parameters and seeds.
- Executable instructions, expected outcomes, actual outputs, failed/blocked/skipped cases, timing/configuration data and uncertainty.
- Separate quality dimensions: clinical review, security, accessibility, semantic fidelity, operational reliability, reproducibility.
- Review status, independent reproduction contact and changes since publication; explicit corrections and retractions.
- Open, machine-readable metadata even if underlying data are restricted; clear lawful access and governance where needed. Never assert open access to a protected source.

This structure complements existing OCC evidence files and schemas [OCC-REF-049](https://github.com/mgifford/occ/tree/8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393). Use the existing demo/migration, demo/terminology and evidence test infrastructure. Add only missing metadata. Adopt portable output formats such as JSON/CSV for summary data, UTF-8 Markdown and HTML for interpretation, and SVG with text equivalents for diagrams. OCC's `demo/authorization/` experiment is an example of a bounded executable package: synthetic fixtures, a deterministic policy evaluator, a committed report, tests and explicit limitations.

## A bounded collaboration: two independent runs

For OCC-RQ-S01 and OCC-RQ-S02 invite independent teams to run a published synthetic-data mapping experiment. Both use the same pinned fixture set and specification versions, but separate environments and maintainers. Supply a manifest and result JSON format. Compare mandatory invariants and execution differences, and publish the non-sensitive results without concealing failures. If disagreement is due to a test fixture or mapping bug, correct upstream and version the result. If teams disagree on clinical equivalence, preserve dissent and obtain subject-matter review.

A follow-on study may ask whether equivalent cohort definitions calculated across independently governed observational platforms yield comparable results; use OHDSI practices as a candidate. Real-world studies require ethics, data governance, study design, assessment of privacy risk in aggregate outputs and appropriate approvals. Synthetic datasets cannot establish clinical or demographic validity.

## What could prove OCC wrong?

An architecture can be standards-based and still impede learning: mappings may be proprietary, exports may omit versions, clinical workflows may be locked into tools, authorization policies may be inaccessible, evaluation data may be unusable, and two projects may share a single dependency. Open-source code can be unmaintained or impossible to reproduce. A closed implementation may outperform an open one in a particular scoped task. Publish these findings and explain what they can and cannot establish.

The aim is not to maximize citations, number of supported standards or number of passing tests. It is to make claims falsifiable, findings reusable, and uncertainty explicit. WHO's research agenda on translating evidence to policy [OCC-REF-046](https://www.who.int/publications/i/item/9789240118867) reinforces the importance of moving from findings to decisions. OCC can link every research question to an existing gap, requirement, building block, software candidate, dataset and experiment. OLN discovers relevant knowledge across domains and receives canonical links and public results, rather than copying all study artefacts.

Questions: OCC-RQ-S01–S03, OCC-RQ-A01–A03, OCC-RQ-AI01, OCC-RQ-G03. See [research-protocol.md](research-protocol.md) and [review-and-corrections.md](review-and-corrections.md). This paper proposes a method; no independent study has been run within this programme.

## Figure: Reproducible evidence

**Figure: reproducible evidence (text equivalent).** Standards, data, software and processes jointly form an executable evidence package. Independent review and reproduction lead to corrections and upstream contributions. The source package's SVG is not yet integrated into OCC.

## Figure: Research retrieval

**Figure: research retrieval (text equivalent).** Of the 14 proposed empirical research records at the observed snapshot, 12 were tagged full text or page read and 2 abstract-only. Retrieval state is not interpretation approval. The source package's SVG is not yet integrated into OCC.

## References and provenance

- OCC-REF-013: IHE. [IHE Connectathon global results](https://connectathon-results.ihe.net/). Retrieval: official-page-excerpt. Specific tested actors, profiles and editions do not establish clinical readiness.
- OCC-REF-014: OHDSI. [About OHDSI](https://www.ohdsi.org/about-ohdsi/). Retrieval: official-page-excerpt. Self-description; not all studies or settings necessarily reproduce results.
- OCC-REF-015: OHDSI. [OMOP Common Data Model](https://ohdsi.github.io/CommonDataModel/). Retrieval: official-page-excerpt. Not designed as a point-of-care longitudinal record or authorization engine.
- OCC-REF-029: Wilkinson et al., Scientific Data. [FAIR Guiding Principles for scientific data management and stewardship](https://doi.org/10.1038/sdata.2016.18). Retrieval: article-excerpt. FAIR does not imply public access to protected data.
- OCC-REF-030: FAIR4RS Working Group, Scientific Data. [Introducing the FAIR Principles for research software](https://doi.org/10.1038/s41597-022-01710-x). Retrieval: article-excerpt. Not proof of methodological validity or safe software.
- OCC-REF-044: University of Cambridge / GIDA. [CARE principles for Indigenous data governance](https://www.data.cam.ac.uk/policies-ethics-legal/care-principles). Retrieval: official-page-excerpt. Engagement is community-specific; not permission to collect or release Indigenous data.
- OCC-REF-046: WHO. [Global research agenda on knowledge translation and evidence-informed policy-making](https://www.who.int/publications/i/item/9789240118867). Retrieval: official-page-excerpt. Does not prescribe OCC or demonstrate its impact.
- OCC-REF-047: Inferno. [Inferno Framework overview](https://inferno-framework.github.io/about/). Retrieval: official-page-excerpt. Do not equate test kit success with clinical validation or repository fidelity.
- OCC-REF-049: OCC. [Open Care Commons repository, observed main](https://github.com/mgifford/occ/tree/8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393). Retrieval: direct-connector. Counts of records, not independent product, deployment or patient measures.

[Complete source register](../../research.html#source-register).
