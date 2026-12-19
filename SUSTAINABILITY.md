# SUSTAINABILITY.md

> Resource-use policy for occ. This is a starting point, not a measured
> sustainability score.

## Scope

Applies to the code, documentation, workflows, dependencies, and deployment of
this repository.

## Ownership

TODO: name the owner and the review cadence.

## Measurement boundaries

Keep these separate and do not add or average them:

- local process energy (optional measurement);
- CI/CD runtime;
- API or network request counts;
- remote AI inference, only when a model is actually called.

## Change checklist

- Is this change needed at all? What is the simplest implementation?
- Does it add a dependency, external script, font, or service? Why?
- Does it increase page weight, request count, or CI runtime?
- Does it add AI inference at runtime? If so, disclose and review it.
- Are cached data and conditional requests used correctly?

## Known limitations

TODO: list what is not measured and what remains uncertain. Do not fill gaps with zero.

## AI disclosure

TODO: state whether AI runs at runtime, and list AI-assisted development tools.


Format requirements: Output format: GitHub Flavored Markdown (GFM). Start with one level-1 heading (# Title), use ## and ### for sections, and use Markdown links, lists, and tables. Use fenced code blocks with a language tag only for literal code samples. Do not wrap the entire answer in a code fence and do not return HTML unless Markdown cannot express the content. Return only the finished file content, ready to paste into a GitHub file editor.
