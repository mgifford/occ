# Initial user needs register

Status: **provisional**. These needs were proposed from the Phase 0 brief and a
reading of the current site. They are not findings from interviews, usability tests,
surveys or completed user research. A named human reviewer must validate them before
later work treats them as evidence of what any group actually needs.

The groups overlap. A caregiver can also be a clinician; a small clinic leader can
also be a procurement lead. The labels are routes into the workstream, not a model
of identity.

## Patients and caregivers

Current candidate entry points: the
[four freedoms](../../index.html#four-freedoms-one-goal), the
[fragmentation examples](../../index.html#what-makes-care-feel-fragmented) and the
[accessible interaction guidance](../../journeys.html#where-accessibility-meets-clinical-risk).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| PAT-01 | Understand the basic idea without knowing what openEHR or FHIR are. | Can a reader explain the purpose of shared clinical information in their own words without the standard names? |
| PAT-02 | Understand what better continuity of care might mean in an ordinary care experience. | Can a reader match the promise to a real moment such as a move, referral, result or repeat-history request? |
| PAT-03 | Understand what OCC does not promise. | Can a reader tell that OCC is not a service, does not guarantee access, does not certify software and does not remove every risk? |
| PAT-04 | Find information about accessibility, privacy and patient agency. | Can a person using a phone, assistive technology or a spoken-language preference find a route without first learning technical vocabulary? |

The site currently expresses these ideas in several places. That is a discoverability
question for later validation, not evidence that the needs have already been met.

## Healthcare professionals

Current candidate entry points: the [journey overview](../../journeys.html),
[care coordination and decision support](../../building-blocks.html#workflow) and
the [evidence boundaries](../../assurance.html#evidence-strength).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| HCP-01 | Understand how OCC could reduce administrative burdens. | Which burdens do care teams actually experience, and does the site describe them without inventing a workflow or a benefit? |
| HCP-02 | Identify a workflow that could be improved. | Can a care team recognise its own handover, referral, result or documentation problem in a described scenario? |
| HCP-03 | Understand how care can continue during a transition. | Can a clinician describe the fallback, reconciliation, ownership and rollback steps without reading an architecture document first? |
| HCP-04 | Evaluate the consequences for clinical practice. | Can a clinician see what changes, what stays the same, who is accountable and what evidence is missing? |

The journey pages are design scenarios, not validated clinical workflows or
observations of care teams. Their value as a needs test is still unproven.

## Clinic and hospital leaders

Current candidate entry points: [the three ways to begin](../../adoption.html#starting-points),
[incremental transition](../../adoption.html#strangler-fig-overview) and the
[implementation playbook](../../adoption.html#an-incremental-implementation-playbook).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| LDR-01 | Understand how to begin without replacing the existing electronic health record system. | Can a leader repeat that a bounded service can start alongside the current system, and name one example? |
| LDR-02 | Identify a bounded, independently useful starting point. | Can a leader explain the smallest useful increment and what would make it worth continuing? |
| LDR-03 | Understand costs, risks, responsibilities and necessary expertise. | Can a leader name the people, governance decisions and whole-life costs that remain unresolved? |
| LDR-04 | Understand how institutions can reduce supplier dependence. | Can a leader explain the difference between owning data, controlling a standard and controlling the software or supplier? |

“Start small” is a claim about a possible adoption route, not evidence that a
particular institution can safely or affordably do so. Those details need local
validation.

## Technical architects

Current candidate entry points: [the architecture](../../architecture.html),
[standards and their responsibilities](../../architecture.html#standards-and-their-responsibilities),
[requirements](../../requirements.html) and
[migration evidence](../../adoption.html#transition).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| ARC-01 | Locate the full architecture. | Can a new architect find the boundaries, fixed decisions and replaceable components from one obvious route? |
| ARC-02 | Understand the distinct roles of standards. | Can they separate the clinical record, exchange, terminology, identity, authorization and public-infrastructure responsibilities without treating the names as interchangeable? |
| ARC-03 | Find relevant requirements, specifications and implementation candidates. | Can they trace a need to a stable requirement, an upstream specification, candidate software and the evidence that is missing? |
| ARC-04 | Locate interoperability and migration evidence. | Can they tell a documented capability from an executed synthetic check from a formal assessment? |

The graph and registry already expose these relationships, but discoverability and
terminology remain part of the validation question.

## Procurement professionals

Current candidate entry points: [modular acquisition packages](../../adoption.html#modular-acquisition-packages),
[supplier stewardship](../../adoption.html#supplier-stewardship-require-continuing-evidence)
and the [software licensing classification](../../software.html#open-source).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| PRO-01 | Identify modular acquisition options. | Can a procurement team describe what can be bought separately and what must remain compatible? |
| PRO-02 | Find supplier exit requirements. | Can they find export, portability, transition, rollback and knowledge-transfer conditions without searching the whole site? |
| PRO-03 | Understand open-source licensing and governance. | Can they distinguish a license from maintenance, security, accessibility, clinical suitability and third-party recognition? |
| PRO-04 | Locate verification and acceptance requirements. | Can they turn a need into a requirement, a test method, acceptance evidence and a limitation? |

The site explicitly says its examples are not procurement recommendations. Any
validated need or future template must keep that limit.

## Researchers and software maintainers

Current candidate entry points: [research questions](../../research.html#research-agenda),
[gaps](../../gaps.html#open-gap-register),
the [software catalogue](../../software.html) and
[contributing](../../CONTRIBUTING.md).

| ID | Provisional need | Validation question |
| --- | --- | --- |
| RES-01 | Locate research questions, gaps and evidence. | Can a researcher find a question, its linked gaps, its evidence limits and its current status without reading every collection? |
| RES-02 | Find existing projects and their documented capabilities. | Can a maintainer find the canonical project, licence evidence, implementation mappings and known limitations for a candidate? |
| RES-03 | Understand how to submit corrections and additional evidence. | Can a contributor find the contribution route and tell what evidence, permissions and review status are required? |

## How these provisional needs should be tested

The next review should not convert these statements into “validated needs” because a
page already exists. Suitable validation would include:

- task-based interviews with a small, mixed group of patients, caregivers and care
  teams, including people who use assistive technology or lower-bandwidth channels;
- a find-and-explain task for each audience using representative pages, observed
  without coaching;
- review of wording with clinical, accessibility and plain-language reviewers;
- confirmation with procurement and technical practitioners about actual decisions
  and documents they use;
- recording which needs change, merge, split or cannot be validated, and why.

Until that happens, the register is a guide for framing questions and future
research. It is not a prioritization score or a claim that OCC already understands
its audience.
