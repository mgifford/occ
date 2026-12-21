# Licence evidence backlog

Status: 2026-12-21. Fifteen software records remain `unknown`. OpenCR was verified on 2026-12-21. This file records what was checked and
what would resolve each one, so unknown is a dated, reviewable state rather than an omission.

The original backlog began with seven records on 2026-12-05. Nine later records added on
2026-12-15 also had no verified license. Gap G14 still named only the original seven until the
Phase 0 audit: that was a stale count and list, not a deliberately bounded historical scope.
G14 now lists all fifteen unknown-license records. `tools/validate_catalogue.py` derives the expected
membership and count from `data/software.json`; do not update the gap by hand without changing the
software evidence.

## Method

- GitHub API repository metadata and licence detection.
- Raw `LICENSE` / `LICENSE.md` / `COPYING` files where detected.
- Official project sites and repository search for the canonical project.
- No legal interpretation is offered; classification is technical evidence only.

## Parked records

| Record | Checked | Finding | Next action |
| --- | --- | --- | --- |
| `fhir-bridge` | Repository metadata and licence files | Archived; no licence file detected | Treat as unmaintained; do not rely on it for a new integration |
| `igrant-io` | Site and repository search | No authoritative repository or licence identified | Ask iGrant.io for the applicable edition and licence |
| `lhc-forms` | `LICENSE.md` | Custom NLM/LOINC terms, not an OSI licence; LOINC content conditions apply | Legal review of the terms before redistribution or hosted use |
| `ohs-fhir-foundations` | Project documentation | Specification/documentation resource, not executable software; licence not verified | Check the Open Health Stack documentation licence |
| `prozorro-sale` | Repository search | Only third-party forks found, no official repository | Obtain the official source from Prozorro.Sale |
| `sovereign-cloud-stack` | GitHub repository and docs | The linked repository contains standards documents (CC-BY-SA); deployable components have separate licences | Evaluate the specific SCS components to be deployed, not the ecosystem as a whole |
| `medblocks-sync-service` | Repository root, 2026-12-15 | No license file found; licensing and reuse rights unverified | Ask Medblocks for the applicable license and terms before reuse |
| `medblocks-ehrbase-vitals` | Repository root, 2026-12-15 | No license file found; example configuration only | Ask Medblocks for a license; do not treat the example as a validated template |
| `medblocks-smart-on-fhir` | Repository root, 2026-12-15 | No license file found; educational demonstration | Ask Medblocks for the applicable license and reuse terms |
| `medblocks-epic-integration-course` | Repository root, 2026-12-15 | No license file found; course material | Ask Medblocks for the course material's license and terms |
| `medblocks-fhir-benchmarking` | Repository root, 2026-12-15 | No license file found; benchmark methodology not reviewed | Ask Medblocks for the applicable license and reuse terms |
| `medblocks-ehr-analytics-dlt` | Repository root, 2026-12-15 | No license file found; educational pipeline | Ask Medblocks for the applicable license and terms before reuse |
| `medblocks-skills` | Repository root, 2026-12-15 | No license file found; agent skills are not clinical decision support | Ask Medblocks for the applicable license and reuse terms |
| `ohdsi-usagi` | Repository root, 2026-12-15 | No license file found at the repository root | Check the upstream license metadata or a tagged release; do not infer a license |
| `ohdsi-data-quality-dashboard` | Repository root, 2026-12-15 | No license file found at the repository root | Check the upstream license metadata or a tagged release; do not infer a license |

## Resolved after review

| Record | Date | Evidence | Remaining limit |
| --- | --- | --- | --- |
| `diia-engine` | 2026-12-05 | Interoperable Europe describes Diia.Engine as open source; public engine/component repositories are predominantly Apache-2.0 | Complete distribution and all dependency licences still need confirmation; the separate Diia app is EUPL-1.2 |
| `opencr` | 2026-12-21 | Repository LICENSE at commit 7569452 is MIT; GitHub also detects MIT. The repository is intrahealth/client-registry. | Source licence verified; licences of all HAPI FHIR/OpenSearch dependencies were not reviewed. |

## What this means

- None of these records is treated as open source or included in the verified open-source filter.
- The records stay visible with their limitations; they are not deleted.
- Gap G14 remains open until each item either gains a verified license or is removed for lack of a
  canonical source.

## Registry listings

GovStack marketplace, the Digital Public Goods registry and the openEHR tooling catalogue were not
checked mechanically: the first two do not expose a stable public API for this purpose, and listing
does not establish conformance. Registry checks remain manual and are recorded per software record
when performed. This is not a blocker for the licence backlog, but it is not claimed as done.

## Review

Re-check quarterly or when a maintainer supplies a canonical source. Record the date and the source
URL; do not infer a licence from a repository badge or marketing page.
