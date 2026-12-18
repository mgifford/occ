# Handover: FOSDEM 2027 CARE and Open Hospital review

Date: 2026-12-18. Scope: the software-catalogue review from the FOSDEM 2027 Open Source Healthcare track. Status: merged in PR #140. This handover was added after the merge so the review has an explicit close-out and lessons record.

## What changed

PR #140 added two review-pending software records and two related organizations:

- `care-ohc` — CARE (Open Healthcare Network), an MIT-licensed EMR and hospital platform.
- `open-hospital` — Open Hospital, the GPL-3.0 hospital information management system from Informatici Senza Frontiere.
- `open-healthcare-network` and `informatici-senza-frontiere` in `data/organizations.json`.
- A [FOSDEM 2027 review note](../reviews/fosdem-2027-healthcare-track.md), linked from `README.md` and `llms.txt`.
- Candidate `workspace` mappings for both records and `workflow` for CARE; neither is mapped to `lhr`.
- Refreshed software-health and technical profiles, repository-role mappings, generated site/API output and evaluation snapshot pins.

The Public Health Action Network project also called CARE was **not** added as software. It is a separate patient-led research and engagement platform, and no public CARE repository or licence was found in its GitHub organization. It remains a research lead in the review note.

## Verification

- Catalogue valid: 30 blocks, 12 WHO components, 80 software records, 5 assessments.
- Schema validation passed.
- Evidence tests: 152 passed.
- Knowledge evaluation: 25 health, 17 governance and 10 research cases passed.
- MCP parity: 21 tools, 19 resources, 50 tool calls; local and Worker responses identical.
- Accessibility suite: 30 pages, 0 failures.
- After merge, `python3 tools/check_live.py` passed:

```text
site snapshot 2026-12-18 fingerprint 74b4b5898365
Worker occ-knowledge 0.6.0 · 21 tools · 19 resources · fingerprint 74b4b5898365
Live check passed.
```

The merged feature branch `feat/fosdem-2027-healthcare-review` was deleted locally and remotely; only `main` remains.

## Outstanding

- Both software records are review-pending. Their standards, deployment and coverage claims are upstream and self-reported; OCC did not install, execute or independently test either project.
- The counts in project sources disagree (for example, Open Hospital reports 23 installations in 13 countries on one page and 33 in 15 on another). The records say so.
- The Public Health Action Network CARE claim of open source needs a public repository and licence before it can become a software record.
- The FOSDEM track schedule is speaker-provided and future; no talk was attended.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#fosdem-2027-review-and-software-catalogue-lessons-2026-12-18). In short:

- A shared name is not a shared project; distinguish CARE by steward and repository.
- A talk description saying "open source" is not licence or source-code evidence.
- Record self-reported and conflicting figures with their source and date.
- New software records need their repository roles, health/technical snapshots and evaluation pins updated in the same change.
- Record the wrap-up and lessons in the change pull request, not a later cleanup. PR #140 merged without this handover; this note and the lessons entry correct that gap.

## Related records

- [FOSDEM 2027 review note](../reviews/fosdem-2027-healthcare-track.md)
- [December 2026 lessons](../lessons/2026-12.md)
- [Docs map](../README.md)
- [PR #140](https://github.com/mgifford/occ/pull/140)
