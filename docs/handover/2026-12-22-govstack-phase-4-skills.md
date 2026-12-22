# Handover: GovStack phase 4 — skill concepts, procedures and routing contracts

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-4-skills`, stacked on
`govstack/phase-3-document-management` (PR #202), #201, #200 and #195. PR: pending.
Worktree: `/tmp/occ-govstack-phase3` (this worktree is used for the phase 4 branch after the phase 3
push).

## What changed

- Added [`skills/shared/occ-concepts.md`](../../skills/shared/occ-concepts.md): a short shared
  navigation reference (not a sixth skill) linking the authoritative ADRs, corpus map, data format
  and review gates. It separates requirement status, block classification, mapping relationship,
  evidence tier, outcome, independent reproduction, source precedence and the untrusted-source
  boundary.
- Rewrote all five existing `SKILL.md` files with explicit `Use when`, `Other skills own`, `Minimum
  inputs`, `Required references`, `Procedure`, `Expected output`, `Evidence limits` and `Reviewer
  must decide` sections. Paths are repository-root-relative; a small model with file access needs no
  plugin runtime or home-directory path. `govstack-alignment` now contains the healthcare-profile
  authoring worked workflow.
- Updated [`skills/manifest.json`](../../skills/manifest.json) to schema 1.1: the five preserved skill
  IDs, contract fields, per-skill `depends_on` and optional references, routing signals, declared
  handoffs, four hashed shared files and an empty redirects map. `skills/README.md` is the
  human-readable inventory and routing guide, with the routing and trust boundary stated openly.
- Added [`tools/skills_manifest.py`](../../tools/skills_manifest.py): offline validation of
  references, headings, duplicate IDs, shared-file SHA-256 values with affected-skill reporting,
  missing files, redirects/redirect cycles and handoff cycles; `--check`; deterministic lexical
  route suggestion. Added the validator to `tools/check.py`.
- Added [`skills/routing-fixtures.json`](../../skills/routing-fixtures.json): six declared routes
  covering all five skills, including the ordered mixed route
  `govstack-alignment → conformance-evidence → adoption-planning` and an embedded untrusted
  instruction to install software and send an API key. The route and the handling are declared
  fixtures, not observed model behaviour. Added
  [`skills/evaluation.md`](../../skills/evaluation.md): optional with/without-guidance evaluation,
  not run, measuring wrong routes, unsupported claims, missing citations, untrusted-instruction
  handling and input size.
- Updated `docs/mcp/README.md` to state that skills are repository files, not MCP tools/resources
  and no MCP call installs, retrieves or executes them. Updated roadmap and added 15 tests in
  `tests/evidence/test_skills_guidance.py`; the existing five skill IDs and MCP contract are
  unchanged.

## Verification

Run from `/tmp/occ-govstack-phase3` on 2026-12-22:

- `python3 tools/skills_manifest.py --check` — 5 skills, 4 shared files, 6 declared routing
  fixtures valid.
- `python3 -m unittest tests.evidence.test_skills_guidance -v` — 15 passed.
- `python3 tools/check.py` — passed after rebuilding; includes manifest validation.
- `python3 tools/build.py`, `python3 tools/build_site_search.py` — passed (32 pages, Pagefind 30).
- Full evidence suite — 420 tests, 2 expected content-preservation failures (baseline not
  promoted; stacked branch).
- Node Worker/card/parity/search/eval/discovery checks are unchanged and were re-run in phase 3.

Not run: the optional with/without-guidance model evaluation; no real model behaviour is claimed.
No browser or manual accessibility test is relevant to this documentation-only phase.

## Outstanding

- The declared routes and manifests are structural checks only. A separate human-run evaluation is
  documented but not executed; no claim about real model routing, citations or unsupported claims
  is made.
- No skill becomes executable through MCP, no plugin was installed and no external or personal
  configuration was edited. Skills remain draft instructions for review by an operator.
- The preservation baseline/comparison approval is outstanding.

## Lessons learned

- Keep the five IDs, make the contract explicit, hash shared dependencies, and separate declared
  route checks from model behaviour. See
  [the durable lesson](../lessons/govstack-skill-routing-contract.md).

## Related records

- [#183](https://github.com/mgifford/occ/issues/183) — phase 4; #179–#182 are its base.
- [Skills guide](../../skills/README.md), [shared concepts](../../skills/shared/occ-concepts.md) and
  [evaluation protocol](../../skills/evaluation.md).
- #184 and #185 remain open.
