# Phase 1A/1B provisional expert walkthrough

Date: 2026-12-20. This is a **desk-based expert walkthrough of the generated
pages**, using the visible links and headings after the final rebuild. It is not
a think-aloud test, a measured comprehension study or a claim to represent the
listed organizations. The click paths are reproducible from the current built
pages; the clarity judgments are provisional.

## Hospital technology or clinical leader

**Click path:** Home → primary action "Find your institution's starting point" →
`adoption.html#adoption-entry` (plain-language orientation and a visible
four-step pathway link) → `#first-step-pathway` → "Incremental implementation
playbook" (or, for the three starting points, `#starting-points` → "Extend your
existing EHR" card and its "Before clinical use" line).

- **What is OCC trying to achieve?** The home headline and first paragraph name
  continuity, clinical knowledge, modernization and control of technology before
  the standards; the lifelong-information section explains why. **Understood in
  this review.**
- **Would we need to replace our existing EHR?** No. The adoption lede says so
  directly and the first card places a new workflow alongside the current
  system. **Clear.**
- **What could be a useful first increment?** The four-step pathway and the
  illustrative community follow-up assessment give a bounded answer. Its risks
  and the need for local evidence are visible.
- **What must be verified before clinical use?** The first-step step 4 and the
  existing playbook list clinical meaning, safety, authorization, quality,
  security, accessibility, workflow, training, costs and rollback.
- **Clarity issues:** the path cards still use openEHR/FHIR language in their
  detail. The intro now gives a short terminology orientation and a direct
  four-step pathway link, but the buttons are at 1.34 viewport heights at
  1366 × 768 and `#starting-points` is at 1.62. The page offers a route, not a
  cost or staffing estimate.
- **Unanswered / next research:** Which local roles own each decision? What
  budget and capacity are realistic? Which incumbent interfaces and contracts
  permit each option? No completed institutional case study exists.

## Regional health authority

**Click path:** Home → `#institutional-starting-points` → the Regional health
authorities card → `architecture.html#federate-authority-and-information`; then
the home `#four-freedoms-one-goal` section and adoption `#transition`.

- **Can independent institutions participate?** Yes: federation is described as
  authority and information held across independent organizations; the four
  freedoms and the existing architecture detail remain.
- **Does everyone need the same application?** No. "Many possible solutions" and
  the architecture's standards/roles sections distinguish the shared clinical
  model from replaceable applications. **Clear.**
- **How could we preserve information when suppliers change?** The
  lifelong-information principle, information-continuity anchor and the
  coexistence section answer this at the architectural level; no procurement
  guarantee is implied.
- **Clarity issues:** the regional card leads into technical architecture rather
  than a regional case study; terms such as federation, repository and exchange
  appear quickly. It is a route for a technical reader, not a complete brief for
  a board.
- **Unanswered / next research:** Legal authority across organizations, funding
  and data-sharing rules, and a consented regional example. No regional
  representative validated the wording.

## Indigenous health authority or community organization

**Click path:** Home → `#institutional-starting-points` → "Indigenous nations
and communities" → `architecture.html#local-adaptations-must-remain-possible`;
then home `#six-commitments` ("Federation, not uniformity") and architecture
`#authorization-model`; the adoption route's `#what-to-investigate-first`
points to the existing governance and participation guidance.

- **Does OCC allow locally determined governance?** The new card says locally
  determined priorities, data sovereignty, appropriate governance and culturally
  relevant care. The accompanying note states that distinct governance
  arrangements and rights exist and that no consultation or endorsement is
  implied. **Visible but needs community review.**
- **Does it imply centralizing all clinical information?** No. The
  lifelong-information section says patient-centred information does not require
  one central database; the federation material says authority stays distributed.
- **Where can authorization, sovereignty and local requirements be
  investigated?** `architecture.html#authorization-model`,
  `#local-adaptations-must-remain-possible`, the patient-governance anchor, and
  the new `#what-to-investigate-first` routes.
- **Clarity issues:** "data sovereignty" is not defined in the new card, and
  "Indigenous" spans very different jurisdictions and governance systems. The
  site is one English-language draft and the new material does not name an
  Indigenous reviewer or a protocol for engagement.
- **Unanswered / next research:** Direct review with Indigenous communities and
  authorities; jurisdiction-specific language, consent and data-governance
  requirements; whether linking a broad architecture section is the right first
  step for a community. This review does not claim their participation.

## Procurement professional

**Click path:** Home → `#institutional-starting-points` → "Health ministries and
public healthcare networks" → `adoption.html#modular-acquisition-packages`; home
`#open-source-limits` → software catalogue and assurance evidence;
`#what-to-investigate-first` → procurement, migration assurance and continuing
supplier evidence.

- **How can we evaluate existing software?** The open-source section links the
  software catalogue and the evidence-strength explanation; entries distinguish
  licensing, community signals, capabilities and limitations.
- **What is the difference between open source and verified suitability?** The
  new section says a licence is not a guarantee of security, community health,
  accessibility, sustainability, standards compliance or clinical suitability.
  **Clear; useful qualification.**
- **How can we avoid creating a new dependency?** The section names shared
  investment and supplier choice as possibilities without a guarantee; the
  existing acquisition packages include exit and portability conditions.
- **Clarity issues:** the early benefit card links to modular acquisition, but
  its detail is still many viewports down. Procurement-specific evidence is
  distributed across adoption, assurance and software. The new page is a route,
  not a procurement framework.
- **Unanswered / next research:** Actual contract clauses, local law, total
  ownership cost and supplier references. Test with procurement staff.

## Healthcare researcher or technical architect

**Click path:** Home → visible "Explore the technical architecture" link (or
"Explore the proposed ecosystem" → Specify) → `architecture.html`; home
`#what-institutions-can-work-towards` → interoperability or future-readiness
anchors; navigation → Requirements/Assurance/Research; adoption
`#what-to-investigate-first` → implementation evidence.

- **Where are the standards, architecture and clinical models?** The existing
  architecture page, its standards/role anchors and openEHR clinical-model
  section remain. The new home text link is at 746–768 px (0.97–1.00 viewport
  heights) at 1366 × 768, ending exactly at the viewport boundary and after the
  primary action. It is fully inside the initial viewport at 1363 × 936 and
  768 × 1024, and below at 390 × 844 and 320 × 800.
- **Where are the requirements and evidence?** Navigation retains Requirements
  and Assurance; the six objectives link to evidence strength and the AI
  assurance anchor. The original references and qualification text remain.
- **How can documented capability, synthetic experiment and independent
  assessment be distinguished?** The existing assurance labels and evidence
  anchors remain; the new copy explicitly avoids upgrading the synthetic
  examples into clinical evidence.
- **Clarity issues:** the homepage is now longer (9,834 → 13,965 px at
  1366 × 768), so returning experts need the jump links and navigation more than
  newcomers do. Terms such as federated, interoperability and data sovereignty
  are explained only by following links.
- **Unanswered / next research:** Reviewer validation of new plain-language
  definitions, a direct "current standards edition" orientation and whether long
  analytical sections should get an on-page contents list in a later phase.

## Cross-cutting provisional findings

- The introductory order is now human purpose → institutional context →
  objectives → problems and journeys → architecture/standards/WHO context. It
  works as a reading-order outline, but comprehension has not been tested.
- The unchanged 15-item header still takes 379 px on mobile. At 320 × 800 the
  primary home action top edge is 846 px, so it remains just below the initial
  viewport; at 390 × 844 it is visible at 760 px.
- The old in-content "Search OCC" text link moved later. The persistent header
  Search link remains at the same position and the search area is unchanged.
- Questions for subsequent research with real participants: whether the approved
  headline reads as a claim or an invitation; whether "modernize one useful
  service" is clear without technical vocabulary; which of the four
  institutional descriptions people recognise; whether "data sovereignty" needs
  a definition or jurisdiction-specific route; and whether the new
  "what to investigate first" list helps a real decision meeting.
