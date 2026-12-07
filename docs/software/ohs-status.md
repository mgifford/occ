# Open Health Stack Foundation status (OHS, AIC)

Status: 2026-12-07. A point-in-time match, not an assessment.

## What the flags mean

| Flag | Meaning |
| ---- | ------- |
| OHS  | Software from the [Open Health Stack Software Foundation](https://ohs.foundation/): it lives in the foundation's GitHub organisation, is linked from its projects page, or is documented on an ohs.foundation site. |
| AIC  | Software in the foundation's **AI Commons** pillar. Every AIC record is also OHS. |

AIC means the OHS AI Commons pillar only. It does not mean [ai-commons.org](https://ai-commons.org/),
which is a separate knowledge-provenance initiative; see
[the AI ecosystem fit note](../research/ai-ecosystem-fit.md) for the difference.

OHS is affiliation with a foundation, like a DPG listing is a registry entry. Neither is clinical,
security or procurement approval, and neither is part of the health score.

## AI work is experimental

Treat everything under AI Commons and OHS Labs as experimental. It is early and it changes quickly: the
projects page marks Health MCPs as proposed, and `ohs-labs` describes itself as a repository for quick
AI experiments. An AIC flag points to experimental work, not to a stable component, and the software
card says so. For the same reason OCC does not catalogue `ohs-labs` as a component; the scan keeps
listing it so it stays in view.

The foundation itself is new. Its pillars, repository names and pages may change, and the monthly
scan is how OCC keeps up with them.

## Sources

`tools/ohs_snapshot.py` reads two things the foundation publishes itself:

1. **Its list of tools**: the cards on <https://ohs.foundation/projects>, grouped by pillar (FHIR
   Foundations, OHS Player, AI Commons). A card links one repository, a GitHub topic collection (the
   Kotlin Multiplatform FHIR SDK links `topic:kmp-fhir-sdk`), or, for AI Commons work without code yet,
   a page on the foundation's site. Contact cards (the open call for initiatives) are skipped and
   nothing from them is stored.
2. **Its GitHub organisation**, <https://github.com/ohs-foundation>, through the GitHub search API:
   each repository's topics and archived state. The foundation marks pillars with topics
   (`ohs-fhir-foundations`, `kmp-fhir-sdk`, `ohs-player`, `ai-commons`, `ohs-labs`). The organisation
   profile (`.github`) and the website repository (`ohs-sf-website`) are not software and are skipped.

## Matching

A software record is OHS when:

1. one of its repository URLs is a foundation repository. Repositories that moved into the
   organisation are followed: `google/android-fhir`, `google/fhir-gateway` and
   `google/fhir-data-pipes` are now under `ohs-foundation`, and the page's
   `ohs-player-reference-client-app` link is now `player-reference`. On 2026-12-06 each old and new
   name returned the same HEAD commit; or
2. its homepage is on `ohs.foundation`, `docs.ohs.foundation` or `labs.ohs.foundation`. A path segment
   naming a pillar (`docs.ohs.foundation/fhir-foundations/`) gives the pillar, and such a record counts
   as covering every tool in that pillar.

The record gets AIC when a matched repository is in the AI Commons pillar: tagged `ai-commons`, or
linked from the AI Commons section of the projects page.

“Not found” does not prove a project has no OHS components: OCC may list it under another repository.

## On the software page

Each OHS record shows an **OHS** tag that links to its pillar on the foundation's projects page, an
**AIC** tag when it applies, and a card line naming the pillar and the date checked. The “Open Health
Stack” filter shows OHS records, AIC records, or records that are not OHS. The tag colours meet
WCAG 2.2 AA contrast in the light, dark and system themes.

The MCP servers return the match in `get_software` (`ohs`) and the whole file as the
`occ://ohs-status` resource. The knowledge graph adds an `ohs:<id>` node per OHS record.

## Result

**2 of 47** software records matched on 2026-12-07, none of them AIC:

- **OHS FHIR foundations**: by website (`docs.ohs.foundation/fhir-foundations/`); covers the six
  FHIR Foundations tools on the projects page.
- **OHS Player**: by repository: `ohs-foundation/ohs-player` and, added on 2026-12-07, the three
  reference apps (`player-reference`, `ohs-player-reference-web-portal`,
  `ohs-player-reference-backend`). GitHub detects Apache-2.0 for the apps; their licence files have
  not been read.

The projects page listed 13 tools: 6 in FHIR Foundations, 4 in OHS Player and 3 AI Commons
initiatives with no code linked yet (Verifiable AI with WHO, Evals and Benchmarks, and Health MCPs,
which the page marks “Proposed”). The organisation had 25 software repositories.

## Foundation tools that are not in the catalogue

`not_in_catalogue` lists foundation repositories that the projects page links, or that are in the AI
Commons pillar, and that no record covers. On 2026-12-07 one remained:

- `ohs-foundation/ohs-labs`: the AI Commons repository (topic `ai-commons`). It is experimental (see
  above) and is not catalogued as a component. A record for it would be flagged OHS and AIC.

The OHS Player reference apps were listed here on 2026-12-06 and were then added to the OHS Player
record, which is their pillar's reference toolkit.

The scan never adds records. Software records are reviewed, so add one of these only through the
usual record review, with its licence and limitations. Once a record links the repository, the next
scan flags it.

Other OHS Labs repositories, such as `labs-ohs-agent` and `fhir-pipes-rs`, are not on the projects
page and are not tagged `ai-commons`. They appear under `repositories`, not `not_in_catalogue`.

## The same data in the DPI Ecosystem Atlas

The [DPI Ecosystem Atlas](https://github.com/mgifford/dpg-dpi-govstack-map) runs its own scan of the
same two sources (`scripts/ingest-ohs.ts`, documented in its `docs/OHS_INTAKE.md`) and flags its
projects OHS and AIC the same way. Unlike OCC, the Atlas adds the foundation's tools as projects
automatically. The two scans keep separate lists of moved repositories and pillar topics: when the
foundation renames or moves a repository, update `ALIASES` in `tools/ohs_snapshot.py` here and
`aliases` in the Atlas's `data/manual/ohs-sources.yml`.

## Limits

- The projects page is HTML, not an API. If a redesign leaves no tools with code, the scan keeps the
  previous file rather than removing flags.
- Pillars come from the foundation's own topics and page sections. A repository the foundation has not
  tagged yet is OHS without a pillar until it does.
- The committed snapshot can age between monthly runs; the site shows the date checked.

## Refresh

The monthly workflow (`.github/workflows/snapshot.yml`) runs the scan with the health and DPG
snapshots and opens a pull request for review. By hand:

```zsh
python3 tools/ohs_snapshot.py
python3 tools/build.py
python3 tools/validate_catalogue.py
python3 tools/check.py
```

`GITHUB_TOKEN`, when set, raises the GitHub API rate limit. If a source cannot be read, the script
keeps `data/ohs-status.json` and exits 0, so the other snapshots still refresh. To test with saved
copies: `python3 tools/ohs_snapshot.py --page-html projects.html --github-json search.json`.
