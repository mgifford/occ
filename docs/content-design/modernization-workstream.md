# Incremental modernization content workstream

Status: **Phase 0 inventory and framing**, 2026-12-19. The public-facing content
strategy and any case studies are later work and need review. This is not a claim
that OCC has a clinically validated implementation strategy.

Strangler Fig is an established software-modernization pattern. Martin Fowler
describes it at <https://martinfowler.com/bliki/StranglerFigApplication.html>.
OCC adapts the idea for exploration in healthcare. The adaptation is a proposal,
not evidence that a particular clinic or hospital can safely use it.

## Existing material to reuse

| Location | What it already provides | What it does not establish |
| --- | --- | --- |
| [Adoption: three ways to begin](../../adoption.html#starting-points) | Bounded entry points: extend an existing EHR, start a new service, replace one dependency | A tested deployment, cost estimate or local suitability |
| [Adoption: practical transition](../../adoption.html#transition) | Coexistence, authoritative source, provenance and fallback | A guarantee that a legacy system can be retired |
| [Adoption: transition principles](../../adoption.html#transition-principles) | Twelve principles and safeguards against an all-or-nothing change | Staff capacity, legal fitness or cost |
| [Adoption: Strangler Fig](../../adoption.html#strangler-fig-overview) | Candidate use of a familiar pattern; bounded replacement, authority, evidence and the possibility that some components remain | A clinical validation of Strangler Fig or a mandate to use it |
| [Adoption: data-first modernization](../../adoption.html#data-first) | A distinct entry point focused on profiling, mapping, validation and reconciliation before application replacement | Completion of a migration or clinical correctness |
| [Adoption: transition pattern library](../../adoption.html#pattern-library) | 13 complementary patterns and their conditions, risks and evidence needs | That every pattern is suitable, or that a project must use more than one |
| [Adoption: migration readiness](../../adoption.html#migration-readiness) | Readiness by clinical domain, with questions and warning signs | A single maturity score or a completed institutional assessment |
| [Adoption: reusable migration assets](../../adoption.html#migration-assets) | Assets, licensing, governance, maintenance and public-value considerations | That any asset is a recognised Digital Public Good |
| [Adoption: modular acquisition](../../adoption.html#modular-acquisition-packages) and [migration procurement](../../adoption.html#migration-procurement) | Procurement packages, deliverables, acceptance evidence, ownership, exit and upstream contribution | A recommendation for a particular supplier or a complete contract |
| [Adoption: supplier stewardship](../../adoption.html#supplier-stewardship-require-continuing-evidence) | Continuing review of maintenance, security, resourcing, operational independence and public value | Guaranteed supplier behaviour or an exit right by itself |
| [Architecture: coexistence with existing systems](../../architecture.html#coexistence-with-existing-systems) and [build on what exists](../../architecture.html#build-on-what-already-exists) | The technical boundary and the requirement that existing services can remain in place | A product compatibility claim |
| [Sandbox: substitution planner](../../sandbox.html#interactive-substitution-planner) | Candidate comparison as a proposed test plan | A validated swap or executable conformance test |
| [Sandbox: transition planner](../../sandbox.html#transition-planner) | Deterministic options from starting conditions and pattern candidates | An institution-specific migration plan |
| [Sandbox: synthetic migration](../../sandbox.html#openehr-on-sql) and [demo/migration](../../demo/migration/README.md) | A reproducible synthetic fixture, rejected/quarantined handling, reconciliation report and explicit non-demonstrated areas | Clinical fidelity, production scale or a real hospital migration |
| `data/transitions.json`, `schemas/transition.schema.json`, `schemas/transition-plan.schema.json` | Canonical principles, pattern library, planner rules, assurance dimensions, procurement packages, readiness dimensions and research questions | That any rule is a clinical guideline or legal requirement |
| `assets/transition-planner.js` and `tools/transition_planner.py` | Deterministic planner implementations over the same data | A production planning service or complete risk assessment |
| [Migration research guidance](../research/migration-research-guidance.md) | Claim types and required evidence; cautions for migrations, data contracts and pattern naming | Evidence that any specific migration worked |
| [Adoption: migration assets](../adoption/migration-assets.md) | Licensing, governance and reusable-asset questions | That an asset is approved for reuse |
| [Procurement guidance](../procurement/guidance.md) and [patient criteria](../procurement/patient-criteria.md) | Requirement and evidence routes, supplier-exit questions and patient-experience tests | A procurement recommendation or legal advice |
| Existing journeys and the public-health reporting evidence | The service-level problem, fallback, accessibility and evidence status for each scenario | Validated clinical workflows or a measured outcome |

The 13 patterns in the current library are Strangler Fig, anti-corruption layer,
parallel run, branch by abstraction, expand and contract, change data capture,
standards-based facade, UI composition, event-driven integration, canary
deployment, replatforming, historical archival and data-first modernization.

## Six separate decisions

A later case study should name which decision the institution actually made. These
decisions may be combined in one program, but they are not interchangeable.

| Decision | What changes | What does not necessarily change | Evidence that would support the claim |
| --- | --- | --- | --- |
| Improve a service | A workflow, access route or information quality measure | The clinical record platform or supplier | Before/after service evidence, patient and staff outcomes, access and safety review |
| Introduce an open standard | A model, interface contract, terminology binding or format | The deployed software or supplier | Versioned specification, conformation tests, mapping loss and review |
| Add open-source software | A component is added or deployed | Owned data, authority, copyright or supplier dependence by itself | Licence, security, accessibility, maintenance, operational and exit evidence |
| Replace a dependency | One capability, component or implementation is substituted | The whole record system or other services | Substitution test, semantic preservation, rollback, operational acceptance |
| Migrate clinical information | Records, meaning, history or identifiers move or are reconciled | The old record disappears; a copy is not a migration by itself | Source-to-target reconciliation, provenance, version/correction handling, clinical review |
| Retire a legacy system | A service or component is decommissioned | That every legacy component must be retired | Confirmed recovery/export, dependency closure, records retention and approved cutover |

“Improving a service” can be the first increment. “Introducing an open standard” is
not the same as buying software, and “adding open-source software” is not proof of
security, accessibility or clinical suitability. Data migration is not equivalent
to replacing an application. Retirement is a later, evidence-gated decision and is
not an inevitable end state.

## Future case-study programme

These are research briefs, not completed cases. No institution has been recruited,
visited or represented. Each needs consent, factual review and a named local owner.

| Candidate | Decision to study | Existing OCC material to reuse | Research still needed |
| --- | --- | --- | --- |
| An existing community clinic | Improve a bounded service, add software or replace one dependency while the current record system stays in place | The community clinic journey, offline care block, three adoption starting points, readiness questions, patient criteria and synthetic ANC work | Real workflow, current systems, connectivity, staffing, accessibility, local authority, cost and a safe evaluation design |
| An existing hospital | Improve part of a service, introduce a standard or migrate selected clinical information alongside a legacy EHR | Coexistence architecture, migration guidance, transition pattern library, synthetic migration and procurement assets | Actual legacy contracts, data boundaries, clinical safety, records retention, clinical review and rollback evidence |
| A regional health authority | Improve population reporting, shared infrastructure or supplier stewardship without mandatory consolidation | Home pathways A–E, adoption modular packages, governance, WHO DPI-H alignment and readiness dimensions | Legal authority, funding, procurement rules, cross-border data, access/consent and public-health measurement |
| A new clinical service that must coexist with legacy infrastructure | Start a bounded new service and exchange only necessary information | New-service starting point, FHIR boundary, consent/authorization, offline and accessibility material | Service design, record authority, terminology license, integration testing and real operational constraints |
| An institution seeking to reduce supplier dependence | Replace a dependency or improve portability, without assuming full system replacement | Supplier stewardship, exit requirements, reusable migration assets, governance and substitution evidence | Current contract rights, export paths, switching costs, accessibility, workforce capacity and independent acceptance evidence |

Each brief should record:

1. the people and service problem;
2. the current clinical and administrative systems, contract constraints and
   existing data authority;
3. which of the six decisions is in scope and which is explicitly out of scope;
4. the boundary, interface or routing layer, and who governs it;
5. the clinical model, terminology, identity and authorization constraints;
6. the coexistence period, fallback, correction and rollback plan;
7. accessibility, language, workforce and cost impact;
8. the evidence and independent review required before expansion or retirement;
9. what remained unchanged, what the institution decided not to do, and what
   evidence was missing.

## Naming and claim guardrails

- Do not infer that an institution used Strangler Fig merely because a change was
  incremental. Document the boundary, routing or interface introduced, the retained
  legacy component, the replacement scope and the evidence used before any
  retirement.
- A vendor upgrade, hosting change or internal rewrite may not be a Strangler Fig
  implementation. An adapter may be an anti-corruption layer, a facade or neither.
- “Modernization” is not a synonym for “replacement”. An institution may improve a
  service or introduce a standard while leaving the existing system in place.
- The synthetic migration and upstream ITS-SQL experiments are not clinical proof
  and do not establish lossless migration. The ANC preflight is a plumbing check.
- Case studies must preserve the evidence qualifications of the underlying records
  and cannot upgrade a synthetic fixture into a patient outcome.
- OCC should not name or publish an institution without permission, and should not
  imply endorsement or a partnership.

## Recommended next steps after Phase 0

1. Ask the maintainer to approve the workstream and choose whether its public face
   belongs first on Adoption or in a bounded section linked from it. No navigation
   change is made now.
2. Turn the three existing starting points into plain task pages or a clearer
   adoption entry, with a consistent “this is a proposed route” qualification.
3. Decide whether the 13-pattern library is too much detail for an entry page. The
   existing canonical data should stay; progressive presentation may help later.
4. Recruit one or two real, consenting case-study partners from different settings
   and write only what they can verify. Do not invent representative institutions.
5. Define the evaluation and evidence record for a case before collecting success
   stories: baseline, scope, outcome, safety, accessibility, cost, handover and
   unresolved questions.
6. Review the terms “modernization”, “migration”, “replacement”, “transition” and
   “retirement” together so the later public content uses them consistently.
