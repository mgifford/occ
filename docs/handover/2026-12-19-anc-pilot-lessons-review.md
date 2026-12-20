# Handover: ANC pilot lessons review and environment record

Date: 2026-12-19. Scope: the final review of lessons from the requirements-provenance and ANC pilot
work, plus the macOS/zsh environment notes. Status: in review. PR: [#158](https://github.com/mgifford/occ/pull/158).

## What changed

- Added [`docs/lessons/anc-pilot.md`](../lessons/anc-pilot.md): a reviewed, consolidated record of the
  durable lessons from issue #139, ADR 0010, the ANC mapping and synthetic check, the EHRbase
  preflight and the stop point. It links to the dated detailed sections rather than replacing them.
- Added the cross-cutting lessons that the dated sections did not cover: interactive zsh treats
  inline `#` comments as arguments; check the branch/commit before diagnosing a failure; shared
  checkouts need a worktree; a rerun changes the evidence file; stop when the remaining questions
  need a clinician, terminologist or named reviewer.
- Added [`AGENTS.md`](../AGENTS.md): macOS/zsh command rules, the Docker preflight and cleanup
  steps, checkout checks, evidence rules, and links to the authoritative README, CONTRIBUTING,
  GOVERNANCE and documentation map. Root `README.md` and `docs/README.md` now point to it.
- Added the new topic record to the [`docs/lessons/README.md`](../lessons/README.md) index and added a
  pointer from [the December cycle](2026-12.md) to the reviewed consolidation.
- Corrected one wording in the dated execution lesson: the failed first run exposed the concrete
  fixes, not three of them.
- No data, template, AQL, evidence, requirements, WHO alignment, generated HTML/API or review status
  changed.

## Why this review

Six dated lesson sections had been added across PRs #147, #148, #151, #152, #153 and #155. They
captured the technical findings, but there was no consolidated view and several operational lessons
were missing from the record:

- the user had to point out that the machine is macOS with zsh and that inline comments fail;
- a stale branch (based on #152 but missing #153) produced a convincing false `failed-preflight`
  result before the checkout was updated;
- the prompt-driven Docker run initially crashed before the readiness wait, which was only on the
  later upload;
- rerunning the preflight rewrote the committed evidence file with new timestamps and EHR IDs;
- the work ended at a human-review boundary, not at a technical completion.

The review confirmed the earlier technical lessons remain accurate and actionable; it corrected one
count wording and added the missing cross-cutting practices.

## Verification

- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 206 tests passed.
- `python3 tools/build.py` twice: deterministic; 432 knowledge documents, 5,384 relationships, 0
  orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local
  targets resolve (including the new handover and lessons links).
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 81 software, 5
  assessments).
- No generated HTML/API output changed. No Docker run was needed for this documentation-only change;
  the preflight evidence and containers state are unchanged.

## Outstanding

- The lessons review does not change the reviewer gap: a clinician, terminologist or named reviewer
  is still needed for the ANC mapping, the five open model questions and the 63-row WHO Appendix C
  crosswalk (25 unmapped rows, six proposed decisions, nine unreviewed components).
- Issue #139 remains open as the place for that review. Do not close it as "done".
- `AGENTS.md` records the environment; the user-level `~/.ai/INSTRUCTIONS.md` may also want the
  macOS/zsh and inline-comment note if it is meant to be authoritative across repositories.
- No further Docker run is needed until a real ANC-specific OPT exists.

## Lessons learned

The reviewed durable lessons are in [`docs/lessons/anc-pilot.md`](../lessons/anc-pilot.md). In short:

- Record the environment where agents will see it; interactive zsh does not strip inline comments.
- Check the checkout's branch and commit before diagnosing a failure; a stale branch looks like a
  broken system.
- Wait for the REST API, not the container; test the exact failing sequence.
- Keep evidence run-specific decisions explicit; do not leave a rewritten evidence file dangling.
- Stop at the human-review boundary and record the reviewer ask instead of filling it with
  unreviewed content.

## Related records

- [Reviewed ANC pilot lessons](../lessons/anc-pilot.md)
- [AGENTS.md](../../AGENTS.md)
- [Requirements provenance handover](2026-12-19-requirements-provenance.md)
- [ANC blood-pressure pilot handover](2026-12-19-anc-blood-pressure-pilot.md)
- [EHRbase preflight execution handover](2026-12-19-anc-ehrbase-preflight-run.md)
- [EHRbase startup-wait handover](2026-12-19-anc-ehrbase-startup-wait.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)

## Addendum (same day): lesson placement

A user correction after this PR made the placement rule explicit: durable lessons belong in
`docs/lessons/` in the same PR, not in issue bodies or issue comments. `docs/lessons/README.md`,
`AGENTS.md` and `docs/lessons/anc-pilot.md` now say this. The lessons record remains
`docs/lessons/anc-pilot.md` and the dated sections in `docs/lessons/2026-12.md`; the issue comments
are status and links only.
