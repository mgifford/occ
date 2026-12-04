# 0005 — Dark mode as a first-class theme

Status: accepted (2026-12-04). Implementation not started.

## Context

The site uses fixed light tokens and nine commissioned SVGs plus nine diagrams with light
backgrounds and fixed fills. A dark theme is not a CSS filter: `<img>`-referenced SVGs cannot inherit
page CSS variables, so each asset needs its own theme strategy. Users may also rely on forced-colors
and high-contrast modes, which must not be broken.

## Decision

1. Respect the operating system with `prefers-color-scheme` and `color-scheme: light dark`; no
   JavaScript is required to get a dark theme.
2. Define a dark token set alongside the light tokens in `assets/site.css` (surface, elevated surface,
   text, muted text, borders, teal, lime, navy, focus).
3. Theme SVG assets inside each file with a `<style>` block and a
   `@media (prefers-color-scheme: dark)` mapping of the existing fills and strokes. Do not use CSS
   `filter` or invert hacks.
4. Keep meaning independent of colour: diagrams must remain readable in dark and forced-colors modes.
5. A visible toggle and saved preference are deferred. If added, it must persist, expose an accessible
   name and not override the OS silently.

## Consequences

- Every palette pair needs contrast evidence in both schemes; automated scans cannot verify dark
  contrast, so a manual matrix and later AT review are required.
- Each new SVG must ship with both themes from the start.
- The brand mark and any future imagery need the same treatment.
- Print and forced-colors remain light/UA-controlled and must be tested.

## Phases

1. CSS tokens and page chrome.
2. SVG illustrations and diagrams, including text and border colours.
3. Contrast matrix, forced-colors and print checks; manual AT later.

## Open questions

- Is a user-facing toggle required, or is OS preference enough?
- Should dark SVGs be generated variants or self-theming files?
