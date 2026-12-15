# Ecosystem concentration: Medblocks, CRS4 and FerroHEALTH

Date: 2026-12-15. This review applies the ecosystem-concentration lens from
`docs/software/maturity-pathway.md` to the organizations added in this pass. It records shared
originating organizations, maintainers, release infrastructure, runtime dependencies, licensing and
security responsibilities. It is an operational and procurement consideration, not a personal ranking.

Method: authenticated GitHub API, repositories and LICENSE/MAINTAINERS/CODEOWNERS files read at the
commits named in the software records, organization sites and archived pages. Contributor lists are
GitHub signals; no employment, availability or affiliation is inferred from names or email domains.

## Summary

| Organization | OCC software records | Concentration finding |
| --- | ---: | --- |
| Medblocks | 12 | Founder-led, small-core company. 7 of the 12 focus repositories list one human contributor; only 2 of 12 have GitHub Releases; 40 of 70 public repositories have no detected licence. Shared `medblocks-ui` dependency across several repositories. |
| CRS4 | 3 | Public research centre with individually concentrated projects: `openEHRTool-v2` and `FLATEHR` each have one substantive contributor, while `hl7apy` has 24 contributor entries with a small core. No shared release infrastructure or governance across the projects. |
| FerroHEALTH | 3 (FerroFED is a research reference) | Clearest concentration: one public organization member, one named maintainer and "bus factor one" in the main products' MAINTAINERS.md, shared BUSL-1.1 licensor (Cadasto B.V.), shared crates and CI/release practice. |

No direct maintainer overlap was found between the three organizations' focus projects. They share
independently governed upstreams (openEHR, HL7 FHIR/v2, SNOMED CT, EHRbase/openEHR SDK lineage).

## Medblocks

- GitHub organization created 2019-03-04; **70 public repositories** on 2026-12-15: 20 forks, one
  archived, 40 with no detected licence, 2 with GitHub Releases, 16 with a 2026 default-branch commit.
  All 12 Medblocks focus projects already have OCC records. Evidence:
  <https://github.com/medblocks>.
- Maintainer concentration: 7 of the 12 focus repositories list one human contributor. `openehr-on-sql`
  has 55 commits by one contributor and no releases or tags; `medblocks-ui` has seven lifetime
  contributors but the last 100 commits are dominated by one contributor. The organization exposes no
  public members, CODEOWNERS or governance documents; the public site self-reports a 24-person team
  (self-description, not verified employment). Treat this as founder-led small-core company maintenance.
  Evidence: <https://github.com/medblocks/openehr-on-sql/graphs/contributors>,
  <https://github.com/medblocks/medblocks-ui/graphs/contributors>, <https://medblocks.com/about>.
- Shared release and runtime infrastructure: only `medblocks-ui` publishes to npm (200 versions, latest
  0.0.217 on 2025-04-29) and it is consumed by at least seven other Medblocks repositories; no shared
  reusable workflows or shared crates were found. Licences are mixed: Apache-2.0 (`openehr-on-sql`,
  `medblocks-ui`), MIT (several examples), and unknown for 8 of the 12 focus repositories.
- Procurement consequence: several records from one company are not several independent maintenance
  communities. Require exit, export and support arrangements for the shared dependency and check each
  repository's licence separately.

## CRS4

- CRS4 (Centro di Ricerca, Sviluppo e Studi Superiori in Sardegna) is a public research centre founded
  in 1990, participated by the regional agency Sardegna Ricerche. The live site was unreachable from the
  research environment; figures are from documented Wayback snapshots. Evidence:
  <https://web.archive.org/web/20260721192750/https://www.crs4.it/chi-siamo/>,
  <https://github.com/crs4>.
- Its three OCC projects are individually concentrated: `openEHRTool-v2` has one contributor and 130
  commits; `FLATEHR` has one substantive contributor and has been dormant since its 2022 release;
  `hl7apy` has 24 contributor entries (20 named accounts and 4 anonymous) with a long-standing core.
  There is no shared release infrastructure: `hl7apy` and `flatehr` publish to PyPI, `openEHRTool-v2`
  has no releases. Licences are mixed (MIT for `hl7apy`; GPL-3.0 for the other two).
- `openEHRTool-v2` supports FerroEHR as a second platform and documents implementation-specific
  limitations; this is a project-level interoperability link, not shared ownership or shared maintainers.

## FerroHEALTH

- GitHub organization created 2026-10-01 with **15 public repositories** and one public member. The
  product family's MAINTAINERS.md files name one maintainer for FerroEHR, FerroBRIDGE, FerroFED and
  FerroTERM and state "bus factor one"; CODEOWNERS names the same person. A vendor conformance instrument
  (Veredictum) is in a separate organization and licence but is maintained by the same owner; it is
  0.x and not approved by the openEHR SEC. Evidence:
  <https://github.com/FerroHEALTH>, <https://github.com/FerroHEALTH/FerroEHR/blob/main/MAINTAINERS.md>.
- Shared infrastructure and dependencies: the products share the MIT/Apache-2.0 `openehr-*` crates
  published by FerroEHR (0.19.0), shared CI/release practice, `FerroAUDIT`/`FerroUI`/`FerroSYS`, the
  BUSL-1.1 licence with Cadasto B.V. as Licensor, and a security/access model tied to FerroSMART and
  FerroAUDIT. FerroBRIDGE and FerroFED depend on the same crates, so a single supply-chain component is
  shared across several OCC records.
- Licensing: FerroEHR, FerroBRIDGE, FerroFED and FerroTERM server code is BUSL-1.1 with a non-commercial
  production grant and a four-year conversion to Apache-2.0 per version; selected library crates are
  MIT/Apache-2.0. FerroTERM serves code-system content that is licensed separately by its owners.
  FerroHEALTH cannot be described as open source.
- Cadasto B.V. is Licensor, copyright holder and manufacturer in the licences and describes a partnership
  with FerroHEALTH; the legal relationship between the product family and the company remains unresolved
  in public sources. FerroFED (0.0.26, implementing an openEHR Federation Tier proposal, not a released
  standard) is retained as a research reference rather than a software record. Veredictum is retained as
  an assurance-instrument reference, not an independent assessment.

## Shared upstreams and cross-organisation links

- All three depend on independently governed openEHR specifications and models (openEHR International),
  HL7 FHIR and HL7 v2 (HL7 International), SNOMED CT (SNOMED International), and the EHRbase/openEHR SDK
  project. Medblocks and CRS4 both maintain EHRbase forks; FerroEHR began as an EHRbase fork; openFHIR
  depends on `org.ehrbase.openehr.sdk`.
- No direct shared maintainers across the three focus-product sets were found. Indirect links include
  openFHIR and FerroBRIDGE both implementing the FHIRconnect research specification and CRS4's
  `openEHRTool-v2` interoperating with FerroEHR/FerroTERM. These are project dependencies, not
  shared governance.

## What remains unknown

- Independent production deployments for any project; independent reproduction of any conformance run.
- Private organization membership, employment and funding relationships.
- Whether any single-maintainer project has unpublished co-maintainers or succession arrangements.
- Accessibility audits for the software products (FerroTERM documents automated console checks only).

Report only named, primary-source evidence here; personal availability is not assessed.
