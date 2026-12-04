# Patient-experience audit of the current OCC site

Status: 2026-12-04. Review of the repository before Stage 1 changes.

## What already works

- Journeys start with a person and a scenario, and include failure, access and evidence status.
- The QR/SMART Health Link journey and IPS work address sharing without a standing central account.
- Accessibility is treated as a delivery requirement, with automated and manual caveats.
- The evidence model separates documented, tested and unknown claims.
- Adoption guidance starts small and avoids a national replacement programme.

## What was weak

1. **Homepage led with architecture.** "A different kind of health infrastructure" and platform cards
   appeared before the patient problem. Standards and building blocks were the organising idea.
2. **Patient language was not tied to requirements.** Journeys mentioned people, but few
   patient-oriented requirements or tests existed; "patient" could mean a data subject.
3. **Ideal conditions were assumed.** Connectivity, smartphone, literacy, stable identity, portal
   access and caregiver availability were implicit.
4. **Responsibility could shift to patients.** Multiple portals, repeated intake and referral chasing
   were described but not named as institutional failures.
5. **Populations were missing.** Caregivers, disability, rural/offline, sensitive care, children and
   adolescents, and people without digital access were not distinct journeys.
6. **Safety and privacy failures were thin.** Result follow-up, referral ownership, medication
   conflicts, correction, proxy access and outage were not first-class requirements.
7. **Demonstrations proved protocol behaviour, not patient outcomes.** EHRbase and DHIS2 evidence is
   valuable but does not show reduced burden, understanding or continuity.

## Stage 1 changes made

- Patient-first homepage with the four questions and a visible "what this does not prove" route.
- Evidence base with geography, method and limitations; no invented testimony.
- First-person design charter with explicit limits.
- Four structured journeys (chronic conditions, referral, results, offline care) with patient safety,
  fallback, evaluation and evidence status; existing journeys retained.
- Patient requirements and gaps linking needs to verification.
- Patient-burden method for future measurement.

## Still missing

- Patient and caregiver participation; no consultation has occurred.
- Illustrations of lived experience; the current set remains architecture-led.
- A patient-facing synthetic prototype.
- Any measured burden, comprehension or outcome data.
- Research from LMIC, Indigenous and disability-led sources beyond initial leads.

## Recommendation

Proceed with Stage 2 illustrations and a static synthetic prototype only after the charter and
requirements have been reviewed by patients, caregivers and clinicians. Do not claim co-design.
