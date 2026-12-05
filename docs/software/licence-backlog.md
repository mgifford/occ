# Licence evidence backlog

Status: 2026-12-04. Eight software records remain `unknown`. This file records what was checked and
what would resolve each one, so unknown is a dated, reviewable state rather than an omission.

## Method

- GitHub API repository metadata and licence detection.
- Raw `LICENSE` / `LICENSE.md` / `COPYING` files where detected.
- Official project sites and repository search for the canonical project.
- No legal interpretation is offered; classification is technical evidence only.

## Parked records

| Record | Checked | Finding | Next action |
| --- | --- | --- | --- |
| `diia-engine` | GitHub org, documentation, architecture and component repositories; GovStack candidate fit-gap | Engine sample is mostly Apache-2.0; no EUPL detected. The separate `diia-open-source` app is EUPL-1.2. No consolidated engine distribution or complete dependency-licence set was verified | Confirm the official distribution, bundled components and third-party licences with the maintainers |
| `fhir-bridge` | Repository metadata and licence files | Archived; no licence file detected | Treat as unmaintained; do not rely on it for a new integration |
| `igrant-io` | Site and repository search | No authoritative repository or licence identified | Ask iGrant.io for the applicable edition and licence |
| `lhc-forms` | `LICENSE.md` | Custom NLM/LOINC terms, not an OSI licence; LOINC content conditions apply | Legal review of the terms before redistribution or hosted use |
| `ohs-fhir-foundations` | Project documentation | Specification/documentation resource, not executable software; licence not verified | Check the Open Health Stack documentation licence |
| `opencr` | Site returned 403 to automated requests; repository search | No authoritative repository identified | Ask the OpenCR maintainers for the canonical source and licence |
| `prozorro-sale` | Repository search | Only third-party forks found, no official repository | Obtain the official source from Prozorro.Sale |
| `sovereign-cloud-stack` | GitHub repository and docs | The linked repository contains standards documents (CC-BY-SA); deployable components have separate licences | Evaluate the specific SCS components to be deployed, not the ecosystem as a whole |

## What this means

- None of these records is treated as open source or included in the verified open-source filter.
- The records stay visible with their limitations; they are not deleted.
- Gap G14 remains open until each item either gains a verified licence or is removed for lack of a
  canonical source.

## Registry listings

GovStack marketplace, the Digital Public Goods registry and the openEHR tooling catalogue were not
checked mechanically: the first two do not expose a stable public API for this purpose, and listing
does not establish conformance. Registry checks remain manual and are recorded per software record
when performed. This is not a blocker for the licence backlog, but it is not claimed as done.

## Review

Re-check quarterly or when a maintainer supplies a canonical source. Record the date and the source
URL; do not infer a licence from a repository badge or marketing page.
