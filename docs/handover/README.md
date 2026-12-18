# Handover and wrap-up records

These are dated snapshots of a session or change. They answer "what is the state and what comes next?" They are not the canonical home for durable lessons.

## Required structure

A new handover or wrap-up uses a dated filename and contains:

1. **Date, scope and status** — repository, branch or PR, merged/unmerged state.
2. **What changed** — files, records, behaviour and any deliberate omissions.
3. **Verification** — commands, results and what was not tested.
4. **Outstanding** — human review, evidence gaps and follow-up.
5. **Lessons learned** — required; see below.
6. **Related records** — reviews, lessons, data and other handovers.

A short template:

```markdown
# Handover: <scope>

Date: YYYY-MM-DD. Status: <merged/in review/unmerged>. PR: <link or number>.
## What changed
...
## Verification
...
## Outstanding
...
## Lessons learned
- <one-sentence lesson> — [full entry](../lessons/README.md)
...
## Related records
...
```

## Lessons learned is mandatory

Every new handover or wrap-up must have `## Lessons learned`. It must link to the relevant entry in [docs/lessons/](../lessons/README.md) and summarize the new lesson in one sentence. If there is no new durable lesson, write exactly that in the section: `No new durable lessons.`

Do not use a "Reflections" heading as a substitute. Do not leave the lessons only inside the handover: add them to [`docs/lessons/`](../lessons/) and link from here. Put the handover and the lessons update in the same pull request as the change.

## Keeping records honest

- A handover is a snapshot. Do not rewrite an old handover to look current; add a dated new one and link back.
- Past states are historical, not present-tense claims. Check the latest handover and `git log` for current state.
- A handover is not an assessment, certification or endorsement. Use [docs/reviews/](../reviews/) for a review and [docs/assurance/](../assurance/) for a proposed assurance method.
- A merged PR without its own wrap-up leaves a gap. Add the dated handover as a reviewed follow-up and record the missed-close-out lesson rather than pretending it was present at merge.
- If the change affects the architecture, add or supersede an ADR and update [the ADR index](../adr/README.md), or state in the handover that no architectural decision changed.
