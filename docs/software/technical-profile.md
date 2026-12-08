# Technical Profile

Status: first measured batch, 2026-12-08. Forty-three of 47 software records have a measured or partial profile; four are explicitly
`not-measured` because the documented repository has no language or manifest evidence.

## What it is

A bounded technical observation set for each software record:

- GitHub language byte counts and percentages;
- a fixed set of manifests and deployment descriptors;
- build tools, package ecosystems and deployment signals detected from those files;
- documented standards already recorded in the OCC software record.

It is **not** a runtime inventory, SBOM, security review, conformance claim or clinical assessment.
A missing dependency does not prove that the technology is unused.

## Dataset

- `data/software-technical.json`
- `schemas/software-technical.schema.json`
- `api/software-technical.json`
- `api/technologies.json` — technology identifiers and the software records that use them.

Each technology assertion has a canonical id, category, technical role, optional version, software and
repository scope, source URL, detection method, observation date and evidence status.

## Method

GitHub:

```text
GET /repos/{owner}/{repo}/languages
GET /repos/{owner}/{repo}/contents/{path}
```

Bounded manifest list: `package.json`, `composer.json`, `pyproject.toml`, `requirements.txt`,
`pom.xml`, `build.gradle`, `build.gradle.kts`, `gradle.properties`, `go.mod`, `Cargo.toml`, `Gemfile`,
`pubspec.yaml`, `Dockerfile`, Compose files and `Chart.yaml`.

`.github/workflows` presence is recorded as GitHub Actions deployment evidence.

The collector never executes upstream software, installs dependencies, resolves lockfiles or scans the
whole repository. Bounded, tested rules map known dependency names to technology ids. Unknown names are
left out rather than guessed.

## Scheduled refresh

`.github/workflows/snapshot.yml` runs the technical collector monthly with the workflow `GITHUB_TOKEN` and
opens a review PR. The monthly run is a full bounded refresh; `--software` remains the targeted path when
a repository revision or manifest changes between runs.

## Commands

```zsh
python3 tools/technical_snapshot.py --seed-only
python3 tools/technical_snapshot.py --software apache-kafka
python3 tools/build.py
```

`--seed-only` creates explicit unmeasured records. A targeted run preserves every other record.

## Current limits

- GitHub languages are byte estimates, not runtime or deployment evidence.
- Forty-three records have collected profiles. Diia.engine, Mosip, OHS FHIR foundations and the openEHR CKM
  mirror remain `not-measured` where the documented repository has no code/manifest evidence.
- GitHub's unauthenticated rate limit can leave individual manifest observations `rate-limited`; the
  observation is retained, not converted to absence.
- Manifest absence is not proof of absence of a technology.
- Dependency roles are heuristic: a PostgreSQL client does not prove a mandatory PostgreSQL deployment.
- No version resolution, vulnerability data or SBOM generation yet.
- OCC implementation assurance remains a separate evidence category.

## Apache Kafka

The current profile records Java, Scala and Python language bytes, Gradle as the build tool, and Kafka
client and Kafka Streams dependencies from `build.gradle`. Coverage is `partial`; some manifest paths were
rate-limited.

Kafka is an event-streaming substrate. This profile does not demonstrate openEHR, FHIR, consent,
clinical terminology or clinical semantics.

## Presentation and filters

The software card exposes the profile in a disclosure with an evidence/provenance table. The catalogue
can filter by programming language and detected technology. Those filters match only records with a
measured profile; records without a profile remain visible when no technical filter is applied.
