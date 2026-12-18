# Lessons learned: December 2026 cycle

Status: retrospective, 2026-12-07; a research-source entry was added 2026-12-10, process lessons on 2026-12-15, and a session wrap-up on 2026-12-16. This records project lessons, not validated findings about OCC.

## What worked

### Separate the information types

The software catalogue improved when four questions became separate:

- What can the software do?
- Where might it fit in OCC?
- What repository signals are visible?
- What has been assessed?

Keeping capabilities, building-block mappings, Community Health and assurance separate prevented a
strong repository score from looking like clinical, security or accessibility approval.

### Make absence visible

The DPI Ecosystem Atlas comparison showed why `0` is a poor default for missing information. OCC now
shows coverage, names unmeasured signals and uses `Not assessed` for accessibility assessment. Missing
evidence must be named, and any scoring rule for an unknown must be stated.

### Use one reusable component

Building the Community Health panel once and rendering it for every software record was more reliable
than styling individual cards. It made consistency, responsive behaviour, provenance and accessibility
checks possible in one place.

### Generate the static site and test the output

The dependency-free build continued to pay off. The build, catalogue validator, search regressions,
MCP smoke test, axe checks and reflow checks caught real defects:

- duplicate Community Health landmarks;
- low-contrast glossary links on dark diagrams;
- missing keyboard focus on scrollable tables;
- stale health counts and missing assessment acceptance criteria.

### Treat accessibility as part of the work

The anchor links, H3 permalinks, table sorting, skip link, focus states, no-JavaScript behaviour,
forced-colours treatment and glossary definitions improved usability for everyone, not only disabled
people. Automated checks were useful, but the contrast and landmark defects still required interpreting
the rendered page.

### Record review limits

The assessment starter pack now states what has not been done: no environment, fixture, assessor,
date or result. That is more trustworthy than an empty “passed” claim.

### Guard the deploy target before deploying (2026-12-16)

The new Worker deployment workflow greps the Worker `name` from `workers/occ-mcp/wrangler.jsonc` and
fails before install or deploy if it is not `occ-mcp`. It also pins the working directory to the config
directory and leaves production deployment to pushes to `main` and manual dispatch; pull requests only
upload a preview version with `wrangler versions upload`. A config or directory mistake becomes a failed
guard instead of a deployment to the wrong Worker.

## What caused friction

### Long-lived branches

Many branches remained after their PRs merged. Several features were branched from other open features,
so merging one PR made the next one conflict. This cost time and produced a large local branch list.

### Generated files in merge conflicts

HTML, API and catalogue files conflict whenever source data or the generator changes. Resolve the
source, rebuild, then regenerate. Do not hand-merge generated output unless the source cannot be rebuilt.

### Roadmap drift

The roadmap said “45 of 47” after the scoring change had reduced the number to 44. It also lagged behind
the glossary and Community Health work. Counts and progress statements need a check whenever the
underlying snapshot changes.

### Mixing a visual refactor with data research

The catalogue redesign and capability research were both valuable, but combining them in one review
made the diff large. Keep data model, visual component and research batches separate when possible.

### Automatic definitions need context

First-use acronym expansion improves comprehension, but automatic text replacement needs exclusions for
links, code, tags, SVG and existing expansions. The glossary is the authority; the page treatment is a
convenience.

### Research sources can look reviewed (2026-12-10)

Five research records merged several papers under one `url`, one `authors` line and one year, so a
citation could be wrong while the record still read as reviewed. One identifier resolved to a different
paper than the authors named. An Indigenous record credited an anonymous "team", the wrong year and no
country. A caregiver record dated a 2018 study to 2023. All ten records shared one `verified_at` date
although two of the pages had returned bot challenges.

The cause was procedural, not technical. Nothing required one record to mean one source, nothing
required an identifier, and `verified_at` recorded when a record was edited rather than when a source
was read. A validator cannot supply a missing read; a plausible citation can survive every automated
check.

What changed: one source per record; `pmid`, `pmcid`, `retrieval` and a nullable `verified_at` in the
schema; figures published only for reviewed records; `tools/check_citations.py` for identifier-backed
checks; and the seven-step research checklist in `GOVERNANCE.md`, `CONTRIBUTING.md` and
`docs/data-format.md`. A blocked page is recorded as blocked, without a verified date.

### Data invariants live outside the validator (2026-12-15)

The research-source pass was green on every check in its own done-when list, then failed in CI twice.
`tests/knowledge/search_test.mjs` requires `counterevidence` on every research record; two split records
held an empty array, and the generated document omits empty values, so they published with no stated
limit. Fixing that exposed `tests/knowledge/eval_test.mjs`, which still required `verified_at` on every
record even though the new schema allows none for a blocked page.

Three things generalise:

- A schema-valid record is not invariant-valid. Run every step of the MCP workflow for a data-shape
  change, not only the Python suite and the task's own test list.
- An empty array in a source record can be absent from the published document. If a field is part of
  the evidence contract, state the limit rather than leaving it empty.
- Adding the validator rule before correcting the data was worth it: the rule immediately caught three
  blocked records that still carried a date from the previous pass.

Two smaller traps from the same pass. A `review_note` that explained which figures had been removed
republished those figures through the API; keep figures out of notes or out of the published view.
Identifier lookups need conventions: PubMed gives the issue year where Crossref gives the online-first
year, a shortened title does not compare equal to the source title, and a PMCID can resolve to a
different paper than the attribution claims. `tools/check_citations.py` now encodes those.

### Deployment toolchain and credentials (2026-12-16)

The Worker deployment work produced three failures that looked like code problems but were not:

- **Wrangler version versus config format.** `cloudflare/wrangler-action@v3` defaulted to Wrangler 3.90.0,
  which does not read `wrangler.jsonc`; it ignored the config and failed with `Missing entry-point`.
  The config was correct. Pinning Wrangler 4 made the same config bundle. Check which config formats the
  tool supports and pin a compatible version in CI instead of relying on an action default.
- **Node version versus Wrangler version.** Wrangler 4.173+ requires Node.js 22.19.0 or newer and exits
  on Node 20.19.5 with an explicit message; Node 20 is also end-of-life. A workflow can be internally
  consistent and still fail at CLI startup. Check the CLI's `engines` range before choosing the Node
  version, and pin a current LTS and a Wrangler version together.
- **OAuth token versus API token.** `wrangler login` stores a short-lived OAuth token (about an hour)
  for local use; it is not a Cloudflare API token. A CI secret named `CLOUDFLARE_API_TOKEN` must contain
  a long-lived API token with **Workers Scripts: Edit**, scoped to the account; the account ID is a
  separate secret. An expired or wrong token gives `Authentication error [code: 10000]` and
  `Invalid access token [code: 9109]`. Replacing the secret, not the workflow, fixed it.

Two verification lessons:

- **A green run is not a deployment.** Before credentials were configured, a Worker deploy run was
  reported as successful with its deploy step skipped. Later, a local OAuth deploy made
  `check_live.py` pass while the CI path was still broken. Read the job's step log for `Uploaded` and
  `Deployed` and a new Version ID, and run `check_live.py` after the workflow.
- **Propagation is not instant.** `check_live.py` can see the new data fingerprint before the Worker
  reports all resources; it retried once (16 → 17) before passing. Keep the retry and re-run after a
  short wait rather than treating the first mismatch as a failed deploy.
### Read the methods, not only the abstract (2026-12-16)

The working paper's abstract rounded 3.7% and 11.3% to 4% and 11% and did not make clear that the
figures referred to different groups of patients. Reading the full paper was needed to distinguish
charges from costs, transfer patients from referral patients, relative percentages from percentage
points, and same-vendor status as a proxy for interoperability. Evidence that challenged OCC's
architectural preference was recorded and examined, not dismissed; it did not become proof that vendor
consolidation is superior.

### A blocked page is not always a permanently blocked source (2026-12-16)

The OECD PaRIS brief was read through the official oecd.org PDF and the AHRQ issue brief through a
public-data mirror of ahrq.gov after their canonical pages were blocked. The NHS framework was read
through a browser. Keep the canonical citation, record the actual access route, and do not leave a
record marked `blocked` when a legitimate route allowed reading. The Ganta et al. paper remained
paywalled and stayed `abstract-only`.

### Source access, citation verification and interpretation review are separate (2026-12-16)

A record can be read and still be `proposed`. A citation can match and still not support the claim.
A reviewer can be named only when that person has authorized it. Review notes are public, so
verification notes must not become a back door for figures that are withheld until interpretation
review; quantitative fields stay gated and generated outputs must be checked for lost qualifications.

### Do not keep an end-of-life toolchain in CI (2026-12-16)

The Worker deployment needed a supported Node LTS and an explicit Wrangler version. The final setup
uses Node 24 in CI, pins Wrangler 4.174.0 in both `workers/occ-mcp/package.json` and the deploy
workflow, and records the Node engine requirement. Package metadata, workflow comments and current
guidance must agree; historical handovers keep their dated statements.

## Practices to keep

1. Start from a short-lived branch created from current `main`.
2. Rebase or merge `main` before the final push.
3. Keep evidence, capability, community health and assurance claims separate.
4. Never present missing data as a measured zero. Exclude the four unread signals, label an unreadable repository fact `Unknown`, and publish the rule when an unknown still contributes zero to a score.
5. Publish source, date, method and coverage for every scored profile.
6. Add an acceptance criterion before adding a test.
7. Run the smallest meaningful check and record what was not tested.
8. Rebuild generated HTML and API artifacts after every source merge.
9. Update roadmap counts from the generated data, not memory.
10. Delete merged local branches and prune worktrees regularly.
11. Keep accessibility defects and manual review gaps visible.
12. Prefer static HTML, native controls and no new runtime dependency.
13. For a data-shape change, run every step of the MCP workflow; a schema-valid record is not
    invariant-valid.
14. Do not leave a required evidence field as an empty array; the generated document may omit it.
15. Keep figures out of review notes, or keep review notes out of the published view.
16. Check the identifier first: a plausible citation can survive every automated check.
17. Pin the CLI and Node versions together and check the CLI's `engines` range; an action's default
    version may not read your config or may not start on the Node version you chose.
18. Use a long-lived Cloudflare API token for CI, not the short-lived `wrangler login` OAuth token; keep
    the token value separate from the GitHub secret name and the account ID.
19. A green workflow is not a deployment: inspect the deploy step log and run `check_live.py`.
20. Guard the deploy target (Worker name and config directory) before building or deploying.
21. When another session shares the checkout, do documentation and cleanup in a separate Git worktree and
    delete only branches and files you created.

## Cleanup status

- Local merged branches were deleted and remote-tracking branches pruned.
- No extra Git worktrees remain.
- Four pre-existing unmerged local branches were retained for review:
  `feat/glossary-first-use`, `feat/patient-assurance`, `feat/software-health` and `feat/terminology`.
  `feat/seo-aeo-task` was merged but not deleted; remove it after a final check.
- Remote branches were not mass-deleted. Review merged remote branches before removing them.
- 2026-12-16: the three merged branches from the maturity/discovery and Worker deployment work
  (`feat/software-maturity-discovery`, `fix/deploy-worker-wrangler4`, `ci/deploy-workflow`) were removed
  locally and on origin. The scratch notes under `local/`, temporary experiment environments and the
  local test server were also removed. `chore/wrangler-node-lts` (PR #134) and the older branches listed
  above were left for the sessions using them.
17. Read the methods and full text when numbers or causal interpretation matter; keep charges versus costs and relative percentages versus percentage points explicit.
18. Try legitimate alternate access routes before accepting `blocked`; keep the canonical citation and record the route.
19. Do not publish figures through a review note; keep quantitative fields gated and check generated output for lost qualifications.
20. Pin the CI toolchain to a supported Node LTS and an explicit Wrangler version; keep package.json and the workflow in sync.
21. Before closing a session, delete only merged local branches, keep open PR branches and unmerged work, and record what remains.

## Cleanup status (2026-12-16)

- Merged local branches were deleted except `main` and the open PR #134 branch
  `chore/wrangler-node-lts`; no extra Git worktrees remain.
- Unmerged local branches retained for review: `feat/glossary-first-use`,
  `feat/patient-assurance`, `feat/software-health`, `feat/terminology` and
  `fix/mcp-null-results-and-handover`. `feat/seo-aeo-task` is merged into `main` but
  `git branch -d` refused because it is ahead of its own remote branch; it was not force-deleted.
- Remote branches were not mass-deleted. Review merged remote branches before removing them.
- Research-quality PR #122, the transition work, software-maturity/discovery work #131 and the
  deployment workflow #133 are merged. Node/Wrangler updates and this wrap-up are in PR #134.
- Historical handover documents retain their dated Node 20 references; current guidance and
  `.github/workflows/deploy.yml` use Node 24 and pinned Wrangler 4.174.0.

## Open work

The next constraints are human and external:

- owner review of the 14 proposed research records, including the withheld OECD figures, the
  interoperability working-paper interpretation, the NHS/ITU accessibility recommendations, the AHRQ
  source-use decision and the abstract-only Ganta record;
- manual screen-reader and assistive-technology review; clinical and terminology review;
- owner review of organization profiles and provisional software maturity assessments from PR #131;
- EHRbase/Docker import, ITS-SQL PostgreSQL and live CDR checks, migration failure and recovery tests,
  coexistence cost measurement, procurement acceptance criteria and primary-source case studies;
- Search Console and crawler-policy verification;
- seven parked software licences;
- the remaining 19 capability records;
- owner review of the 13 proposed research records: `reviewed_by`, the four blocked sources (NHS,
  AHRQ, OECD, JMIR), and the carried-over findings flagged in `review_note`;
- keep the Worker deployment toolchain and Cloudflare API token current: Wrangler and Node engine
  requirements change, and an expired API token fails the deploy workflow.
- DHIS2 execution, remaining licences and shared maintenance;
- merge decision for PR #134.

The build phase is substantially complete. The next phase is evidence, review and accountable claims.

## Governance, research integration and release reflections (2026-12-17)

The detailed state and outstanding-work list are in
[the 2026-12-17 wrap-up](../handover/2026-12-17-wrap-up.md). The short lessons are:

1. Extend existing canonical collections before creating another registry. The research programme points
   to existing gaps, requirements, blocks, software, journeys and governance questions rather than
   duplicating them.
2. A stub is a planning record, not a finding. Four unreviewed papers and the source figures remain visible
   as stubs or pending elements without being represented as published or validated.
3. Verify the branch tip, not just the PR's check run, before merging. The research stub commit was
   pushed after PR #137 merged and needed follow-up PR #138.
4. Record the actual deployment sequence and final live fingerprint. A green workflow is not proof that
   the card, Worker and data agree.
5. Snapshot-based research needs a reconciliation step. Counts, crosswalks and source handles from an
   older repository state must not become current site metrics.
6. Retrieval is not verification. Most integrated research references were read as excerpts; a broken
   link was corrected and three sources remained blocked or rate-limited.
7. One additive MCP contract with one tool and a small number of resources is easier to maintain and
   test than a tool per topic.
8. Delete only branches that are merged or whose post-merge commits are confirmed obsolete. At cleanup,
   all non-main branches had merged pull-request history; 11 local and 114 remote branches were removed.

### Cleanup status (2026-12-17)

- Local branches other than `main`: none. Remote branches other than `main`: none.
- No open PRs or issues; working tree clean.
- Worker `occ-knowledge` `0.6.0`, 21 tools, 19 resources; live check passed at snapshot 2026-12-16,
  fingerprint `e9d62588ee6b`.
- The restricted consultation draft remains excluded from OCC and its public services.
