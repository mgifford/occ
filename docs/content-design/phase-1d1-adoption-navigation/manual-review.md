# Phase 1D.1 Adoption page navigation manual review

Date: 2026-12-21. This record separates automated browser evidence from manual
checks that were not performed. It is not a WCAG 2.2 conformance claim.

No new manual assistive-technology, physical-device, real-browser-zoom or
real-OS-high-contrast testing was performed for this pilot. The new
`On this page` landmark, its native details disclosure, the contextual asides
and the focus indicator were exercised by Playwright and axe-core only.

## Completed automated browser evidence

- **`tests/page_navigation_test.mjs` — 105 checks, 0 failures.** At
  1366×768, 1363×936, 768×1024, 390×844 and 320×800 it checks:
  the single `navigation[aria-label="On this page"]` landmark; global
  navigation and heading/breadcrumb preservation; primary link visibility;
  all 25 complete-list links in document order; every fragment target exactly
  once; every shortcut reaches its section; real Tab/Shift+Tab order; native
  native `summary` operation with Enter and Space; closed details descendants
  skipped; expanded focus order and leaving the details at its end; following a
  link and Tab continuation into the target section; Back/Forward and direct
  fragment reloads; the home `adoption.html#adoption-entry` link; no overflow;
  text-spacing, 200% root text and combined stress; no-JavaScript and blocked
  script.js fallback; dark and forced-colours emulation; the `/occ/` prefix;
  and absence of the component from the other sitemap pages.
- **axe-core 4.14.1:** 0 violations in the expanded page-contents state in
  light and dark at 390×844. Forced-colours is checked as a usable state, not
  as an axe contrast oracle; its contrast findings are not treated as
  inapplicable because system colours replace author colours.
- **Existing `tests/a11y.mjs`: 31 pages, 0 failures.** Existing global
  navigation, contrast, reflow and site-search checks remain green.
- **Existing `tests/navigation_test.mjs`: 689 checks, 0 failures.** The Phase
  1C global navigation contract still passes, including disclosure groups,
  mobile control order, text stress, no-script fallback and `/occ/`.
- **`tests/usability.mjs`**: the five established viewports were rerun on
  starting main and candidate with no horizontal overflow in either state.
  `tests/page_navigation_metrics.mjs` records visibility and expansion
  measurements; see [usability-report.md](usability-report.md).

The page-navigation report is
[page-navigation-test.json](page-navigation-test.json). The complete automated
results, including failure details, are retained rather than summarized only
as pass/fail.

## Partially completed or proxy checks

| Check | Status | What was actually done |
| --- | --- | --- |
| Text spacing | Automated proxy passed | WCAG-style line/letter/word/paragraph overrides injected at 320, 390 and 768 px, closed and expanded; 0 px horizontal overflow. |
| 200% text size | Automated proxy passed | Root font-size override at the same widths and states; not a browser-zoom session. |
| Forced colours | Emulated only | Chromium `forcedColors: active`; visible focus and disclosure usability checked; no real OS setting. |
| Keyboard | Automated real key events passed | Playwright Tab, Shift+Tab, Enter and Space; no physical keyboard or AT. |

## Outstanding manual checks

These checks have **not** passed and remain open; no new one is marked complete:

- VoiceOver with Safari on macOS: landmark list, “On this page” name, native
  summary state, link list announcement, focus after following a link.
- VoiceOver on iOS, NVDA with Chrome/Firefox, and TalkBack with Chrome.
- Real browser zoom at 200% and 400% (not only viewport resizing or root-text
  enlargement).
- A real OS high-contrast / forced-colours setting.
- Physical touch devices at 320, 390 and 768 CSS-pixel widths: target size,
  scroll position and one-handed operation of the disclosure.
- Representative participant task walkthroughs, if a later evaluation is
  authorised.

The existing follow-up list is
[issue #173](https://github.com/mgifford/occ/issues/173). This pilot also adds
the new local navigation and contextual asides to the manual-review surface;
those combinations were not tested here. The automated checks above are not a
replacement for screen-reader, magnification, high-contrast or participant
evidence.

## Limits

The automated checks use Chromium 159.0.8154.6 at 100% browser zoom with
desktop UA and no touch hardware. The forced-colours result is emulation.
The task walkthrough is an expert desk check, not representative-user research.
No clinical, procurement or accessibility stakeholder validated the wording.
