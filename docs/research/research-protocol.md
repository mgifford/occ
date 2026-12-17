# OCC research method and publication protocol

> **OCC integration status (2026-12-16).** This is proposed editorial guidance integrated from the 2026-12-16 research package. No maintainer has adopted it, no named reviewer has approved it, and it creates no journal, certification or ethics-review claim. Archive source handles were mapped to `OCC-REF-*`; the [source register](../../research.html#source-register) retains the archive handles. See the [research agenda](../../research.html) and [reconciliation note](research-package-reconciliation.md).


Status: proposed editorial policy for maintainer approval, version 0.1, 2026-12-16.

## Research charter

OCC is an independent, public-interest technical research initiative, not a journal, health provider, certification body or standards organization. Its work should help institutions, individuals, communities and care teams make better-informed decisions about interoperable digital health infrastructure. Its architectural commitments are explicit and open to challenge.

Distinguish an original source claim, a documentary observation, OCC interpretation, hypothesis, proposed requirement, executed technical result, reproduction and clinical outcome. Reuse existing OCC research, evidence and gap records, not another parallel database. OLN supplies cross-domain discovery and links; OCC is canonical for OCC publications and implementation evidence.

## Methods by study type

- **Landscape review:** document selection rules, dates, source owners and roles; use primary sources, separate mandates from capabilities and deployment; seek omitted cases and primary-source counterexamples. The initial programme is a targeted landscape review, not a registered systematic or scoping review.
- **Standards study:** record normative URL, release, status (draft/trial/recommendation, etc.), profile/actor, sections and scope; test compatibility and document non-overlap. An optional or trial feature is not universally required.
- **Software study:** pin release/commit and licence scope; separately document code, model, content and dependencies, governance and funding. Bound claims to available evidence. No untested safety, clinical or procurement recommendation.
- **Formal scoping/literature review:** define question, sources (databases, standards repositories, grey literature), date/language scope, search strings, inclusion/exclusion, deduplication, selection, extraction, appraisal, two reviewers where appropriate, limitations and synthesis. Use PRISMA-ScR [OCC-REF-037](https://www.prisma-statement.org/scoping) as reporting guide and record deviations; preregister where suitable.
- **Implementation/country case:** verify dates, institutions, services, profiles, operating status and actual evidence; include local perspective and conflicting evidence; avoid a universal ranking.
- **Technical experiment:** publish a protocol before running, using synthetic data, frozen expected outcomes, pinned versions, permits/licences, exact commands, outputs and failures. Reproduction by an independent team is distinct from an experiment rerun by its creator.
- **Human research:** co-design with patient and community representatives and clinical specialists; apply institutional ethics and privacy requirements, informed consent and accessible participation. No real patient records, restricted community knowledge or individual-level human-subject data may enter the public OCC site/MCP. GRIPP2 [OCC-REF-043](https://equator-network.org/reporting-guidelines/gripp2/) informs reporting, not authorization.

## Study lifecycle

1. Identify a question and existing OCC IDs; determine whether existing upstream work already answers it.
2. Publish protocol, competing explanations and decision criteria; log changes to protocol.
3. Collect primary metadata and exact locators; distinguish full text, abstract, excerpt, blocked and not attempted. Prefer direct DOI or specification anchors. Mark source retrieval separately from citation and claim verification.
4. Extract structured data with denominator, unit, method, geography, date, limitations, and provenance. Record exclusions and counterevidence; do not generate numbers to fill blanks. An AI model may assist extraction, not serve as a human reviewer.
5. Freeze or pin referenced artifacts. Use SHA-256 manifest, code version and licence; include dependencies and environment. Document what may not be redistributed. FAIR [OCC-REF-029](https://doi.org/10.1038/sdata.2016.18) [OCC-REF-030](https://doi.org/10.1038/s41597-022-01710-x) is not permission to reveal protected information; respect CARE [OCC-REF-044](https://www.data.cam.ac.uk/policies-ethics-legal/care-principles).
6. Interpret with domain experts. Every material claim has a source or a clear hypothesis/interpretation label. Keep negative outcomes and alternative explanations.
7. Submit proposal to editorial review and, where practical, external review; provide affected projects right of response without veto.
8. Publish approved version and permanent canonical URL with status and actual dates, attribution, limitations, correction route and metadata. Make unreviewed working papers visibly proposed and enforce existing quantitative gate.
9. Link practical implications to OCC requirements, gaps, test evidence and software, update canonical records and generated outputs. Send corrections and test assets upstream.
10. Schedule review by source volatility or substantive event, not arbitrary updates. Archive superseded versions and retraction notes; preserve IDs.

## Research data and review semantics

A source document in the register may be an official announcement, specification, descriptive case, working paper, published study, test result or repository record. A DOI and metadata match do not establish claim support. For each publication, distinguish:
- Retrieval: what was read and when.
- Identity verification: publication/version and locator match.
- Claim assessment: supports/partly supports/contradicts/insufficient evidence.
- Interpretation approval: named, dated, accountable reviewer.
- External review: independent person or organization, scope and conflict disclosure.
- Reproduction: run ID, software/data versions and artefact hashes.
- Applicability: context, jurisdiction, population and unresolved safety or governance questions.

Use the current OCC schema's proposed/reviewed distinction and publication gate. External review and reproduction, if added, are orthogonal evidence dimensions and should not contaminate the existing status enum. Review metadata must be demonstrably true and have consent to publish names. Review pending is not proof of error; citation metadata checked is not approval.

## Minimum research package for executable evidence

Use existing demo/evidence records before extending. The optional protocol example below specifies portable metadata, not a new normative OCC schema. The installation agent should map it to current schemas and eliminate redundant fields.

- Stable study, question and requirement IDs and versions; protocol URL.
- Research question, hypothesis, alternatives, scope and falsifier.
- Standards with version, profile, status and section.
- Software and environment release/hash, licence, dependencies, commands and reproducibility instructions.
- Fixture schema, purpose, synthetic flag, provenance, code system edition, data rights, expected invariants, checksum.
- Executed dates and results with denominator, failed, skipped/not-executed, measured limits and uncertainty. Never treat skipped as pass.
- Review status, authors/contributor roles, conflicts, funding disclosure, independent reproduction references and corrections.
- Accessible human-readable paper plus machine-readable JSON/CSV and open formats. Archive versions where permitted.

The integrated programme contains no patient records, no new clinical tests, no actual human approval, and no data obtained from any restricted consultation draft.

## Editorial focus

Prefer a small number of high-value, cited research outputs. Research must invite falsification, including evidence against OCC's openEHR foundation or technical assumptions. Do not equate ratings, repository metrics, tests or tool output with clinical benefit. Use WHO monitoring/evaluation guidance [OCC-REF-038](https://www.who.int/publications/i/item/9789241511766) and CRediT [OCC-REF-039](https://credit.niso.org/) where appropriate. Archive substantial approved releases via Zenodo [OCC-REF-040](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/) only with maintainer approval and rights checks. Use public version histories, not silent edits.

## Review frequency (proposal)

- Standards and software/version claims: when upstream changes or before relying on them; scheduled stale checks reuse existing monitoring.
- Institution governance: on substantive change, with dated evidence.
- Research findings: recheck on material counterevidence, corrections or substantial new studies. Record what changed, not artificially refreshing dateModified.
- Evidence from running tests: retain old version; new run is a new result.