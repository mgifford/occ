# Phase 1C navigation manual review

Date: 2026-12-21. This record separates automated browser evidence from performed
manual testing and unavailable checks. It does not claim WCAG 2.2 conformance
or representative-user research.

## Environment recorded

- macOS 27.3, Node.js 22.23.5, Python 3.14.5.
- Playwright Chromium 159.0.8154.6, desktop viewport and mobile-width emulation.
- No physical phone, screen reader, switch device or high-contrast OS setting
  was available in this session.

## Completed checks

| Check | How performed | Outcome |
| --- | --- | --- |
| Keyboard operation | Automated Playwright keyboard: Enter, Space, Tab, Shift+Tab, Escape | Passed: 397 navigation checks with 0 failures. Native buttons/links, no arrow-key trap. |
| Visible focus and focus restoration | Automated computed focus / active-element checks | Passed: disclosure, menu, outside-focus and breakpoint moves return or preserve visible focus. |
| Mobile menu without group expansion | Automated 390×844 check: Menu, Tab, Get started | Passed: Get started is reachable after opening Menu only. |
| Hidden descendants | Automated visibility and Tab-order checks | Passed: closed submenu links are not visible or focusable. |
| Responsive breakpoint and focus | Automated 1366↔390 resize checks | Passed in both directions: focus stays visible or moves safely to Menu. |
| No-JavaScript and script-failure fallback | Automated JavaScript-disabled and blocked-`navigation.js` contexts | Passed: all 15 destinations remain visible links; JS-only controls are hidden. |
| 320 px reflow, closed and expanded | Playwright viewport 320×800 | Passed: document and expanded submenu overflow 0 px. |
| Light theme | Chromium default/light, axe-core 4.14.1, screenshots | Passed: 0 axe violations; no overflow. |
| Dark theme | Chromium `prefers-color-scheme: dark`, axe-core, screenshot | Passed: 0 axe violations; no overflow. |
| System theme preference | Reload under dark colour-scheme preference | Passed: resolved to dark; theme buttons remained usable when the mobile menu was open. |
| Forced colours | Chromium forced-colours emulation + visual screenshot | Usable by inspection: Canvas/CanvasText/Highlight palette, visible borders and chevrons; no overflow. Axe was not used as a forced-colours contrast oracle. |
| Existing theme controls | Clicked Dark and System while mobile menu open | Passed: theme changes and menu stays open. |
| Three-state theme controls | Checked names, `aria-pressed`, keyboard focus in existing control | Present; automated accessibility scan reported no violation. |
| Visual layout inspection | Opened representative desktop, tablet and mobile screenshots listed below | Passed: no brand/nav overlap, labels readable, submenu and mobile disclosure in bounds. |
| Current-page/current-section state | All 31 sitemap pages plus journey detail fixture | Passed: exactly one correct page state when represented; journey section uses `aria-current="true"` and active group. |
| Search visibility and search page | All tested viewports/pages | Passed: Search is visible while mobile menu is closed; `aria-current="page"` on search page. |
| Search and fallback content | Pagefind, structured search, no-JS destination checks | Passed in the broader verification run; no ranking or result URL change. |

Representative screenshots are in [`screenshots/after/`](screenshots/after/):
`desktop-closed.png`, `desktop-group-open.png`, `tablet-closed.png`,
`tablet-group-open.png`, `mobile-closed.png`, `mobile-open.png`,
`mobile-group-open.png`, `journey-current-section.png`,
`desktop-dark-group-open.png` and
`mobile-forced-colours-group-open.png`. Matched starting-main screenshots are
in [`screenshots/before/`](screenshots/before/). See the two `manifest.json`
files for URLs, viewports and state.

## Not performed

These combinations were unavailable and are **not tested**, not passed:

| Check | Status | Reason / note |
| --- | --- | --- |
| VoiceOver with Safari, desktop macOS | Not tested | No Safari/VoiceOver session was available. |
| VoiceOver on iOS | Not tested | No physical iOS device was available. |
| NVDA with Firefox or Chrome | Not tested | No Windows/NVDA environment was available. |
| Android TalkBack | Not tested | No Android device was available. |
| Physical touch interaction | Not tested | Browser-width emulation with pointer clicks only; no touch hardware. |
| 200% browser zoom | Not tested | Viewport tests do not substitute for browser-zoom behaviour. |
| 400% browser zoom and narrow reflow | Partially covered | 320 CSS px reflow was tested, but 400% zoom in a real browser was not. |
| Increased text spacing (WCAG 1.4.12) | Not tested | No text-spacing override run. |
| OS high-contrast / forced-colours setting | Partially covered | Chromium forced-colours emulation and visual inspection were performed; a real OS setting was not. |
| Representative participant task testing | Not tested | All task walkthroughs are expert desk checks, not user research. |

## Follow-up

The maintainer should arrange the outstanding assistive-technology checks before
publication. This PR is deliberately conservative about those claims: automated
axe and Playwright checks are strong evidence for the state transitions above,
not a substitute for a screen-reader or zoom review.
