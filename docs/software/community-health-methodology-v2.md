# Community Health methodology v2 (draft)

Status: **draft for discussion**, 2026-12-08. No v2 score is published. The legacy score remains the
only scored Community Health value until the evidence thresholds, weights and Atlas alignment are agreed.

## Why a new methodology

The legacy score counts repository file presence, contributors, recency, stars, forks and GitHub release
downloads. It is transparent but mixes adoption, maintenance and documentation signals, scores an
unknown repository fact as zero, and cannot describe responsiveness or contributor resilience.

V2 separates:

1. **Activity** — commits over the previous 12 months, active weeks, last substantive commit.
2. **Contributor resilience** — active contributors, lifetime reported contributors, concentration,
   contributor absence.
3. **Responsiveness** — human first response time, response proportion, issue closure and PR review
   evidence, with sample size, window, unanswered count and bot exclusions.
4. **Governance and documentation** — code of conduct, security policy, contribution guidance,
   release notes.
5. **Adoption context** — stars, forks, GitHub downloads and external release channels. These are
   context, not maintenance health.
6. **Evidence coverage** — measured, partial, stale, not-measured and external-tracker states.

DPG status, OHS/AIC status, accessibility assessment and OCC implementation assurance remain outside the
score.

## Rules

- An unmeasured signal never contributes zero points. It is named and excluded from the denominator.
- A verified zero or `False` is a measured value.
- A previous measured value survives a failed refresh, with `last_attempt` and a freshness state.
- Low activity is not automatically poor maintenance; mature software can be quiet.
- Commit volume is not a quality target. V2 does not reward more commits by itself.
- GitHub stars and downloads are adoption context. Apache Kafka, for example, distributes through Apache
  mirrors, so a GitHub download count is not its release or adoption measure.
- The issue tracker must be authoritative. Apache Kafka uses Apache Jira; GitHub Issues is not assumed
  to be the primary workflow.
- Response sampling excludes bots and the issue author's own comments.
- Every measure reports its window, sample size, cap and unanswered count.
- A score requires a minimum evidence threshold and is labelled provisional until met.
- Every profile carries a methodology version and observation date.

## Evidence states

`measured`, `cached`, `stale`, `partial`, `rate-limited`, `timeout`, `pending`, `not-found`,
`permission-denied`, `unsupported`, `invalid-url`, `not-applicable`, `not-measured`, `collection-error`.

Validity, freshness and latest-attempt status are separate fields. A stale value is still evidence; a
failed attempt is not a zero.

## Dry-run calculator

The proposed weights, normalization and 60% evidence gate are implemented in `tools/health_v2.py` and
documented in `docs/software/community-health-v2-scoring.md`. Nothing is published automatically.

## Preview endpoint

`api/community-health-v2-preview.json` publishes the v2 evidence dimensions per software record with
`status: preview-not-scored`. It deliberately contains no composite score or ranking.

## Current implementation status

- The health collector already stores per-metric observations and retains measured values through
  failures.
- Release cadence is collected from GitHub releases only where GitHub is the documented release channel.
  Kafka's external Apache channel is recorded as `not-measured`, not zero.
- Commit counts over 12 months are sampled with an explicit cap; the sample is labelled `partial`.
- External issue trackers can be declared on a software record. Kafka declares Apache Jira; its issue
  responsiveness is `not-measured`, not zero.
- The public score is still v1. The v2 measures are evidence, not a ranking.
- GitHub issue first-response and closure sampling is implemented for records whose authoritative
  tracker is GitHub Issues; external trackers are `not measured`.
- Contributor concentration uses GitHub contributor statistics; a 202 pending computation is recorded
  as `pending`, not zero. PR review and merge sampling is implemented for GitHub-tracked records; author and bot reviews are excluded.

## Acceptance before publishing a v2 score

1. Each measure has a documented definition, window and denominator.
2. Bot and author-comment exclusions are applied and tested.
3. Sample caps, unanswered counts and partial pagination are published.
4. Missing and external-tracker states are excluded from the score, not zeroed.
5. Weights and thresholds are agreed with the DPI Ecosystem Atlas/CHAOSS discussion.
6. The Atlas can import the observation schema without losing provenance.
7. Kafka's external release and issue-tracker evidence is recorded accurately.
8. A result can be explained from its observations without reading the collector code.
