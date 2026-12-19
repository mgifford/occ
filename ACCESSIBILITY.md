Create an ACCESSIBILITY.md file for mgifford/occ. This repository is detected as: web-ui.
Detected technology: JavaScript/Node.js.
Detected infrastructure: GitHub Actions, GitHub Pages.
Cover the following, adapted to that technology:
Record the WCAG 2.2 AA target, scope, and conformance status (target, partial, or unknown) rather than claiming conformance. Document keyboard-only operation, visible focus, zoom/reflow at 200%, screen-reader checks, and light/dark/forced-colors review. Add an automated accessibility check for the rendered pages and list any manual checks that remain.

Record the conformance status as target, partial, or unknown. Do not claim conformance that was not tested.

Start from this deterministic starter file and adapt it to the repository. Keep the TODO markers that need human input; do not invent commands, contacts, versions, or measurements.

# Accessibility

## Target

WCAG 2.2 Level AA is the target. This is a target, not a claim of conformance.

## Scope

Detected context: **web-ui**; stack: **JavaScript/Node.js**; infrastructure:
**GitHub Actions, GitHub Pages**. TODO: confirm the scope and list any pages, generated content, or third-party content that are out of scope.

## Conformance status

TODO: record target, partial, or unknown. Do not claim conformance that was not tested.

## Testing

- Keyboard-only operation and visible focus.
- Zoom/reflow at 200% and a 320 CSS-pixel viewport.
- At least one screen reader (NVDA, JAWS, VoiceOver, or Orca).
- Light, dark, and forced-colors modes.
- Automated checks (for example axe), including any incomplete results.

TODO: record who tested, on which commit, and what remains untested.

## Known limitations

TODO: list the barriers that are known and not yet fixed.

## Reporting a barrier

TODO: add the reporting channel and what information helps reproduce the barrier.


Format requirements: Output format: GitHub Flavored Markdown (GFM). Start with one level-1 heading (# Title), use ## and ### for sections, and use Markdown links, lists, and tables. Use fenced code blocks with a language tag only for literal code samples. Do not wrap the entire answer in a code fence and do not return HTML unless Markdown cannot express the content. Return only the finished file content, ready to paste into a GitHub file editor.
