# Software maturity and discovery: implementation inventory

Date: 2026-12-15. Before changing anything for the software-maturity and discovery extension, this
inventory records what the repository already does, what will be reused, extended, corrected or left
unchanged, and where the generators and collectors live.

## Generators and collectors

| Concern | Canonical source | Generator or collector | Output |
| --- | --- | --- | --- |
| Software records | `data/software.json`, `schemas/software.schema.json` | `tools/build.py` (`software_card`, `software_capabilities_html`, `render_community_health`, `software_migration_html`) and `tools/knowledge.py` | `software.html`, `api/software.json`, `api/knowledge.json`, `api/search-index.json`, `api/related.json` |
| Repository inventory | `data/software-repositories.json` | `tools/repository_inventory.py` (via build) | `data/software-repositories.json`, `api/software-repositories.json` |
| Community Health v1 | `data/software-health.json` | `tools/health_snapshot.py` | cards and health table; `api/community-health-v2-preview.json` is separate |
| Community Health v2 (draft) | `tools/health_v2.py` | `tools/build.py` | preview only, no score |
| Technical Profiles | `data/software-technical.json` | `tools/technical_snapshot.py` | `api/software-technical.json`, `api/technologies.json`, card details |
| DPG / OHS status | `data/dpg-status.json`, `data/ohs-status.json` | `tools/dpg_snapshot.py`, `tools/ohs_snapshot.py` | card details, filters |
| Research records | `data/research.json` | `tools/build.py`, `tools/knowledge.py` | `assurance.html`, `api/research.json` |
| Transitions and migration guidance | `data/transitions.json` | `tools/build.py`, `tools/knowledge.py`, `tools/transition_planner.py` (also `assets/transition-planner.js`) | `adoption.html`, `sandbox.html`, `api/transitions.json` |
| Migration evidence | `demo/migration/fixtures`, `demo/migration/contract` | `tools/migration_experiment.py` | `demo/migration/evidence/`, validated against `schemas/migration-evidence.schema.json` |
| Knowledge graph and search | `data/*.json`, `tools/knowledge.py`, `assets/knowledge-search.js` | `tools/knowledge.py` builds documents and typed edges; both the Python `tools/occ_mcp.py` (Node host) and `workers/occ-mcp/src/service.js` read the same outputs | `api/knowledge.json`, `api/related.json`, `api/search-index.json`, MCP |
| Filters | generated markup in `tools/build.py` | `assets/site.js` progressive enhancement | `building-blocks.html`, `software.html` |

## Reused

- The single software record, capability and licence shapes and the existing stable identifiers.
- Existing renderers: one card per software record, Community Health panel, capability list, migration
  profile, technical profile, DPG/OHS details, issue tracker, release channel.
- Existing relationship engine (`tools/knowledge.py`: `add_edge`, reverse-edge map, explicit vs inferred
  basis) and its tests.
- Existing search engine (`assets/knowledge-search.js`), search UI, vocabulary and deterministic ranking.
- Existing collectors and their unknown/stale/freshness semantics; Community Health v2 remains a draft
  preview, not a score.
- Existing software filters on `software.html` with `assets/site.js` and URL query parameters.
- Existing migration experiment, fixtures and evidence; the hand-authored contract remains a baseline
  and is not described as an ITS-SQL reproduction.
- Existing accessibility tests (axe/Playwright) and content conventions.

## To extend

- `schemas/software.schema.json`: optional `maturity`, `lifecycle`, `organizations`, `related_software`
  and `aliases`.
- `data/organizations.json` and `schemas/organization.schema.json`: stable organization identifiers and
  roles, with evidence and limitations.
- `tools/knowledge.py`: organization documents, organization/standard/technology edges, migration-pattern
  associations, explicit software-to-software edges, and search fields for aliases, organizations,
  standards, languages, frameworks, capabilities, maturity and limitations.
- `software.html` / `assets/site.js`: compact and detailed views, grouping, extended facet filters with
  AND/OR rules and URL state including history navigation, result counts and empty states, a comparison
  view with shareable URLs, and related-software lists with labelled reasons.
- `tools/validate_catalogue.py`: maturity/lifecycle/organization/reference validation and negative rules
  (no automatic `reviewed`, source-available never open source, stage 5 requires open-source licensing).
- API/MCP: expose maturity, organizations and relationships through existing tool responses and filters;
  preserve read-only behaviour and parity.
- Adoption/procurement guidance: connect maturity stages to procurement evidence and the existing gap
  IDs, rather than adding a second framework.

## Corrected or clarified

- Software discovery is currently card-only and licence/kind/role/DPG/OHS/language/technology filters are
  ANDed with a free-text card search; URL changes use `replaceState`, so back/forward does not restore
  filter state. Grouping, comparison, maturity/organization filters and accessible result announcements
  are absent.
- The knowledge graph has no organization, standard or technology nodes; software links stop at blocks,
  limitations, DPG/OHS and gap candidates. Shared organization, language or standard does not currently
  relate records.
- The transition patterns name candidate software but create no pattern-to-software edge.
- The published software page has no maturity classification. `migration.maturity` is a migration-only
  label and is not the five-stage pathway.
- Documentation (technical profile, catalogue redesign, Community Health v2) states the boundaries that
  must remain: no composite score, unknown is not zero, v1 score preserved.

## Left unchanged

- Community Health v1 scores, methodology, snapshot and publishing gate.
- Community Health v2 preview and its non-scored status.
- Existing software IDs, anchors, MCP tool names and resource URIs; no new MCP tool unless the existing
  tools cannot express the operation.
- The synthetic migration experiment's fixtures, hand-authored contract and reported limits.
- The static-site architecture: no hosted search, graph database, new framework or external service.

## Sequence

1. Phase A: methodology (`docs/software/maturity-pathway.md`), this inventory, schema and validator.
2. Phase B: priority software research (Medblocks, CRS4, FerroHEALTH, FerroEHR reassessment), maturity
   classifications and organization records.
3. Phase C: catalogue discovery, facets, compact view, comparison, related software, organization views,
   search fields and API/MCP metadata.
4. Phase D: ITS-SQL research, adoption guidance and a bounded upstream experiment attempt with blockers
   recorded; the hand-authored experiment remains a separate baseline.
5. Phase E: generated-site integration, tests, accessibility, and a handover. Changes are kept in
   reviewable PRs and are not merged or deployed without the established review process.
