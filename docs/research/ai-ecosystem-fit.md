# Application and AI ecosystem fit: OHS, AI Commons, Isaree and Indigenous AI Commons

Status: source review, 2026-12-05. No integration has been tested and no partnership is claimed.

## OHS Foundation

The [Open Health Stack Software Foundation](https://ohs.foundation/) is a Linux Foundation project. Its
public projects include:

- **FHIR Foundations:** Kotlin Multiplatform FHIR libraries, Kotlin FHIRPath, Kotlin/Android FHIR SDKs,
  a FHIR Info Gateway for access control, and FHIR Data Pipes for analytics.
- **OHS Player:** a Kotlin Multiplatform reference runtime and Android/iOS/web starter applications.
- **AI Commons:** model-agnostic health AI evals, proposed Health MCPs and work described as
  “verifiable AI” with WHO and partners.

The repositories reviewed are mostly Apache-2.0; `fhir-gateway` has no detected SPDX licence. OHS is
**FHIR-native**. It does not provide the openEHR clinical foundation.

**Fit:** OHS can supply the patient/community-worker application edge, offline FHIR data capture, an
access-control gateway, and analytics plumbing. It cannot replace the openEHR record. An OHS client
would talk to a FHIR façade backed by the openEHR repository; the repository remains authoritative and
there is no second clinical record or dual write.

## AI Commons — two different things

The name is overloaded. Confirm the relationship before treating these as one programme:

- [OHS AI Commons](https://ohs.foundation/projects#ai) — health AI evaluations, benchmarks, Health MCPs
  and WHO-linked verifiable-AI work. The MCP work is marked **proposed**, not a conformance standard.
- [ai-commons.org](https://ai-commons.org/) — a broader knowledge-provenance and registry initiative
  focused on where training knowledge came from and how it can be used, not a clinical runtime.

**Fit:** OHS AI Commons is relevant as an **optional evaluation and tool-access layer**: evals for
synthetic clinical tasks and MCP connectors for standards-based health data. `ai-commons.org` is relevant
to provenance and licensing questions, not to clinical decision-making. Neither is a clinical authority.

## Isaree

[Isaree](https://www.isaree.ai/) describes an on-device/on-prem clinical AI workspace with scribes,
agents, MCP connectors, a patient-centric longitudinal context and a FHIR Gateway in its hub.

The public [Isaree-ai GitHub organisation](https://github.com/Isaree-ai) currently exposes a repository
with documentation and package placeholders, not an implementation. The repository has **no detected
licence file** even though its README displays an Apache-2.0 badge, and its own README says it is not
ready for clinical use. No FHIR or openEHR implementation was visible in the reviewed tree.

**Fit:** watchlist, not a candidate component. If it matures, it could be an optional clinician-facing AI
workspace over a FHIR façade. It must not become a separate patient record or receive patient data
without a lawful basis, consent, audit and exit plan. Claims about “patient-centric” context need
technical and clinical evidence.

## Indigenous AI Commons

[Indigenous AI Commons](https://indigenousaicommons.org/) is a living index of resources on Indigenous
AI, data and cultural sovereignty, governance and community technology. It is not a software component
or standards body.

**Fit:** a governance and engagement pathway, not a procurement shortcut. Any use requires community
invitation and authority, respect for collective data rights, and benefit-sharing. Do not scrape, extract
or present the index as an OCC partnership.

## Reference placement

```text
Patient / community-worker app   Optional clinician AI workspace
(OHS Player, Isaree)             (Isaree, only after evidence)
          |                                   |
          +-------- FHIR façade / gateway ----+
                          |
                 openEHR clinical record
                 (authoritative, versioned)
                          |
          FHIR Data Pipes / analytics
                          |
                 DHIS2 aggregate reporting

Optional AI evaluation and tool access: OHS AI Commons evals / Health MCPs
Governance: Indigenous AI Commons, community authority and data sovereignty
```

## Fit table

| Candidate | OCC layer | Use | Constraint |
| --- | --- | --- | --- |
| OHS Player / SDKs | Application edge | Offline-first patient/CHW apps, forms, local decision support | FHIR-native; needs FHIR façade to openEHR; no parallel record |
| OHS FHIR Gateway | Access boundary | Policy-based access to a FHIR store | No detected SPDX licence; test policy, audit and failure modes |
| OHS FHIR Data Pipes | Analytics | FHIR-to-analytics pipelines | Aggregate definitions and DHIS2 mapping still need clinical governance |
| OHS AI Commons | Optional AI assurance | Evals, benchmarks, Health MCP experiments | Proposed MCP work; evals are not clinical validation; no patient data without governance |
| Isaree | Optional AI workspace | On-device scribe/agent experiments | Docs-stage, no licence file, no FHIR/openEHR implementation; not clinical use |
| Indigenous AI Commons | Governance/engagement | Data sovereignty, consent and community review resources | Invitation and community authority required; not a software dependency |

## Red lines

- The openEHR repository remains the authoritative clinical record. A FHIR store, OHS app or AI workspace
  must not become a second record or silently write around the clinical model.
- No patient data in an AI tool without lawful basis, consent where required, audit, retention rules and a
  deletion/exit path. “On-device” reduces transfer risk; it does not remove governance.
- AI output is a draft or suggestion with provenance; a clinician remains accountable. Evals and benchmarks
  are not clinical validation.
- No claim of OHS, WHO, AI Commons, Isaree or Indigenous AI Commons partnership, endorsement or conformance.
- Do not contact Indigenous communities or use their resources without invitation and agreed benefit-sharing.

## Evaluation task

**P4-4:** evaluate OHS Player/SDK plus FHIR façade against a synthetic patient, with the openEHR record
authoritative; separately assess OHS AI Commons evals/Health MCPs on a synthetic task; keep Isaree on a
watchlist until code, licence, security and clinical evidence exist. Record licence, security, accessibility,
data-flow, failure and exit findings. No production or patient data.
