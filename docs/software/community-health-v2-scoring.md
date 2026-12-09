# Community Health v2 dry-run scoring

Status: **internal dry run**, 2026-12-08. No v2 score is published on the website or API. The legacy
Community Health score remains authoritative.

The dry-run calculator is [`tools/health_v2.py`](../../tools/health_v2.py). It produces per-signal
normalized values and provenance so the result can be reviewed before any score is adopted.

```sh
python3 tools/health_v2.py --software apache-kafka --software hapi-fhir
python3 tools/health_v2.py --json > /tmp/health-v2.json
```

## Weights

| Dimension | Weight | Signals |
| --- | ---: | --- |
| Activity | 25% | 12-month commits (log scale, capped at 1,000), active weeks / 52 |
| Contributor resilience | 30% | active contributors (log scale, capped at 50), inverse top-contributor share, inverse HHI |
| Responsiveness | 30% | issue closure, issue response proportion, median issue response, PR review proportion, median PR review |
| Governance | 15% | security policy, code of conduct, documentation |
| Adoption context | 0% | stars, forks, GitHub release downloads — displayed, never scored |

## Normalization

- Commits: `log1p(commits) / log1p(1000)`, capped to 1.
- Active contributors: `log1p(contributors) / log1p(50)`, capped to 1.
- Top-contributor share and HHI: `1 - value`, capped to 1.
- Proportions: used directly, capped to 1.
- Hours: 24 hours or less = 1; 168 hours or more = 0; linear between.
- Governance booleans: true = 1, false = 0. A measured `false` is a value, not missing evidence.

## Evidence gate

Each dimension has a coverage fraction: measured signals / declared signals. Overall coverage is the
weighted sum of dimension coverage.

- Below **60%** coverage: `insufficient-evidence`, no score and no band.
- At or above 60%: `provisional` score, with dimension weights renormalized over dimensions that have at
  least one measured signal.
- A dimension with no measured signals does not contribute and is not zero-filled.
- An external tracker remains unmeasured unless its observations are imported; GitHub Issues is not
  substituted for Apache Jira.

## Bands

`strong` 80–100, `adequate` 60–79.9, `watch` 40–59.9, `limited` below 40.

Bands describe maintenance evidence only. They are not clinical suitability, security, conformance or
procurement advice.

A review of the first refreshed batch is in `docs/reviews/2026-12-08-v2-dry-run.md`. Fifteen records are provisional; the other 32 are insufficient-evidence.

## What would make this publishable

1. Review of the weights and thresholds by the Atlas/CHAOSS discussion.
2. A published disagreement report for shared observations.
3. A minimum number of records with each dimension measured.
4. A stable methodology version and changelog.
5. A separate decision to replace or supplement the legacy score.

Until then, [`api/community-health-v2-preview.json`](../../api/community-health-v2-preview.json) exposes
dimensions with `preview-not-scored`; it contains no composite value.
