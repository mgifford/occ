# Software maturity pathway

Status: methodology 1.0, 2026-12-15. This is a classification framework, not a score, ranking or
certification. It complements Community Health and the assurance evidence model and does not replace
either.

## What it answers

Community Health describes visible repository activity and maintenance signals. The maturity pathway
answers a different question: **what has this project demonstrably reached, in what role, and what
evidence would justify the next stage?** A project can score highly on Community Health and still be at
organisational experimentation; a quiet, mature project can be in maintenance mode.

Maturity is relative to the project's role and criticality. A small focused library is not required to
become a multi-vendor platform to be mature for its purpose.

## Stages

| Id | Stage | Typical evidence | Evidence that would support advancement |
| --- | --- | --- | --- |
| 1 | `individual-experimentation` | Individual-led proof of concept or early implementation; limited independent review; unstable interfaces or incomplete documentation; no maintenance commitment; no verified production adoption. A legitimate stage of innovation. | An organisation with a defined technical or research objective adopts it; repeatable build/test instructions; a public issue tracker. |
| 2 | `organizational-experimentation` | Supported by a company, research institution or government; defined objectives; demonstrations, prototypes or early pilots; some repeatable testing and documentation; maintenance concentrated in the originating organisation. Organisational support is not independent community governance. | Repeatable releases and installation; documented contribution process; evidence of external contributors or collaboration; public issue management; growing interoperability evidence. |
| 3 | `developing-shared-software` | Repeatable installation and releases; documented contribution process; external contributors or credible emerging collaboration; public issue management and technical direction; growing interoperability and operational evidence; developing support arrangements. Distinguish a project inviting participation from one with demonstrated independent participation. | Documented production deployments; operational maintenance and security processes; supported release policy; upgrade and recovery documentation; sustained use; defined technical direction; established support arrangements. A single-vendor project can reach this stage. |
| 4 | `established-production-software` | Documented production deployments; operational maintenance and security processes; supported release policy; upgrade and recovery documentation; evidence of sustained use; defined technical direction; established support. Production adoption does not establish clinical safety or regulatory compliance. | Multiple independent organisations actively maintain it; meaningful distribution of review and release authority; transparent governance; public roadmap or planning process; sustainable funding and maintenance; documented security response and release support; credible succession; independent production deployments; reusable interoperability and assurance evidence; licensing that permits continuing institutional choice; demonstrated ability for new organisations to participate. |
| 5 | `sustainable-shared-infrastructure` | All of stage 4 plus the stronger evidence above. Unrestricted open-source licensing is a prerequisite for claiming that the current release constitutes open shared infrastructure. Source-available software can demonstrate considerable technical maturity without meeting this requirement. | Not a terminal claim: reassess when governance, funding, licensing or maintainership changes. |

Source-available software can reach stage 4 but cannot be classified as stage 5 open shared
infrastructure while its licence restricts continuing institutional choice. That is a licensing
qualification, not a claim that the technical work is immature.

## Lifecycle states

Lifecycle is separate from maturity. Use one of: `active`, `maintenance-mode`, `dormant`, `discontinued`,
`archived`, `superseded`, `unknown`. A mature project may be in maintenance mode; low commit frequency is
not sufficient evidence of abandonment. Record the evidence and date. Archived upstream repositories are
not counted as active even when OCC still links to them.

## Assessment status

`not-assessed`, `insufficient-evidence`, `provisional`, `reviewed`, `stale`. Distinguish absence of
evidence from verified absence of a capability. A `reviewed` maturity assessment requires the existing
owner review process (`review.status: reviewed` with `reviewed_by`); OCC must not promote records
automatically. An assessment older than the documented review window should be marked `stale` rather
than silently retained.

## Separate evidence dimensions

Do not combine these into a numerical composite. They are recorded in existing fields and in the
maturity rationale; a pass in one is not evidence for another:

| Dimension | Where evidence lives |
| --- | --- |
| Development maturity | `maturity`, releases, tests, CI, documentation |
| Maintenance resilience | `software-health.json`, `api/community-health-v2-preview.json` observations, lifecycle |
| Governance maturity | `governance`, `organizations`, contribution/roadmap documents |
| Operational deployment evidence | `migration.operational_deployment_evidence`, public deployment statements |
| Security support | `governance.security_policy_url`, release/security policy evidence |
| Interoperability evidence | `standards`, capabilities, `implementations`, conformance evidence |
| Clinical assurance | `independent_clinical_assurance`, assessments collection |
| Accessibility | accessibility evidence fields and assessment records |
| Licensing | `licensing`, `organizations`, licence files |
| Sustainability | funding, succession, maintainer distribution, governance evidence |

Community Health observations (contributors, reviews, release cadence, evidence coverage) are inputs to
the maturity rationale, not a substitute for governance or deployment evidence. GitHub contributor
counts cannot establish how many independent maintainers can review, merge or release software. Do not
infer employer affiliation from names, email domains or profiles without reliable public evidence. Do
not reward commit volume, AI-generated activity, stars or forks as evidence of sustainable governance.

## Ecosystem concentration

Individual repository records can hide shared dependencies. When several records in the OCC catalogue
share an originating organisation, maintainers, release infrastructure, runtime dependencies, licence
restrictions, security responsibilities, governance or funding, record that as an institutional
concentration finding (see `docs/reviews/ecosystem-concentration.md`). This is an operational and
procurement consideration, not a personal ranking or a claim about anyone's availability.

## Assessment workflow

1. Start from the identifier, version or commit examined; record it in `maturity.evidence_ids` and in
   the record's `sources`.
2. Read the primary sources; separate project claims from OCC observations and independently reproduced
   evidence.
3. Assign the stage that the evidence supports. If the evidence is insufficient, say so rather than
   guessing.
4. Write a rationale, limitations, advancement opportunities and the evidence that would justify the
   next stage.
5. Leave `assessment_status` as `provisional` unless an owner has reviewed it.
6. Reassess on the documented cadence or when governance, licensing or maintainership changes.

## Relationship to Community Health and assurance

- Community Health v1 scores remain published and unchanged; v2 remains a draft preview. Maturity never
  changes either.
- Maturity is not clinical safety, regulatory compliance, accessibility conformance, certification or
  procurement approval.
- Licensing classification remains in `licensing`; stage 5's open-source prerequisite uses it, but does
  not reclassify source-available software as open source.
