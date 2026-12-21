# Phase 1C navigation manual review

Date: 2026-12-21. This record separates automated browser evidence, partially
completed checks and unavailable checks. It does not claim WCAG 2.2
conformance, screen-reader support or representative-user research.

The approval recorded on 2026-12-21 did not add any new manual
accessibility testing. No additional screen-reader, physical-touch, real-zoom
or real high-contrast result was obtained in this pass. The outstanding checks
are tracked in [issue #173](https://github.com/mgifford/occ/issues/173); they
are not recorded as passed.

## Environment recorded

- macOS 27.3, Node.js 22.23.5, Python 3.14.5.
- Playwright Chromium 159.0.8154.6, desktop viewport and mobile-width emulation.
- No physical phone, screen reader, switch device or real high-contrast OS
  setting was available in this session.

## Completed automated browser checks

These are automated checks that use browser rendering or real keyboard events;
they are not manual assistive-technology testing.

| Check | How performed | Outcome |
| --- | --- | --- |
| Real keyboard order | Playwright `keyboard.press`: Tab, Shift+Tab, Enter, Space and Escape at 1366 and 390 px | Passed: **689 navigation checks, 0 failures**. Actual Tab starts from the page, follows the DOM and visual order, and reverses correctly. No arrow-key trap. |
| Every disclosure group | Actual Tab to each button, then Enter to open and Space/Enter to close; Tab into its first child and Shift+Tab back | Passed for all four groups at desktop and mobile. The correct children appear and focus stays visible. |
| Closed descendants | Automated visibility and Tab-order checks | Passed: closed submenu links are not visible or focusable. |
| Focus restoration | Computed active-element and visibility assertions after Escape, outside focus and menu closure | Passed: focus goes to the relevant button only when its target was inside the closed content. Unrelated Search/theme focus is not moved. |
| Mobile Menu and Search | Actual Tab: Menu → Search → Understand OCC → Get started; 390×844 and all three narrow widths | Passed. Search remains in the same `nav-controls` row as Menu and above the open list. |
| Mobile every group | Every disclosure opened in flow at 390×844; measured Search above the list | Passed: Search is not displaced below Menu-opened navigation; document scroll width has no extra horizontal pixels. |
| Narrow widths | 320×800, 390×844, 768×1024, closed; Menu open; all four groups open | Passed: no horizontal overflow, no overlay or focus trap. |
| Breakpoint edges and focus | 1198, 1199, 1200 and 1201 px closed; resizing with focus on Menu, top-level toggles, submenu links, theme controls and Search | Passed. Focus remains on a visible target; the Menu opens automatically only where needed. Search retains focus in both directions. |
| Text spacing | Automated WCAG-style override injected at 320, 390 and 768: line-height 1.5, letter spacing 0.12em, word spacing 0.16em, paragraph spacing 2em; closed, Menu and all groups | Passed: 0 px document overflow, Menu/Search stay in the control row, Search stays above the list. |
| Enlarged text | Automated 200% root text size and the combined spacing + enlarged-text state at 320, 390 and 768 in the same navigation states | Passed. This is a text-enlargement proxy, not a browser-zoom session. |
| No-JavaScript fallback | JavaScript disabled at 320, 390, 768, 1199 and 1200 | Passed: all 15 destinations are visible links, JS-only controls are hidden, submenus are available, and overflow is 0 px. |
| Script-failure fallback | `navigation.js` request blocked at the same five widths | Passed: all 15 destinations remain visible, submenus available, no horizontal overflow. |
| Actual destinations | Followed all 15 links from the home page through the visible navigation, including opening the right group | Passed: each landed on its expected URL with exactly one matching `aria-current="page"` link. |
| `/occ/` deployment base | A route prefix served the same files at `/occ/`, loaded its assets, opened Menu → Software & tools → Software organizations, and loaded a nested journey | Passed: every navigation href stays under `/occ/`, the selected page loads with its heading and navigation, and there are no request failures. |
| Current-page and related-page state | All 31 sitemap pages plus journey detail, requirements and compare | Passed: 15 pages use exact `aria-current="page"`; 14 journey pages use current-section `aria-current="true"`; two related pages use an aria description and no false page-current. |
| Light theme | Chromium default/light, axe-core 4.14.1, screenshots | Passed: 0 axe violations; no overflow. |
| Dark theme | Chromium `prefers-color-scheme: dark`, axe-core, screenshot | Passed: 0 axe violations; no overflow. |
| System theme preference | Reload under dark colour-scheme preference | Passed: resolved to dark; theme buttons remain usable when the mobile menu is open. |
| Theme controls in focus management | Tab to the theme controls while a mobile group is open; Escape; breakpoint changes | Passed: Escape closes the group without moving theme focus; a later Escape closes the menu and moves to the now-visible Menu button. Breakpoint preservation keeps the theme control visible. |
| Forced colours | Chromium forced-colours emulation plus visual screenshot | Usable by inspection: Canvas/CanvasText/Highlight palette, visible borders and chevrons; no overflow. Axe was not used as a forced-colours contrast oracle. |
| Existing theme controls | Clicked Dark and System while mobile menu open | Passed: theme changes and menu stays open. |
| Visual layout inspection | Opened the representative after screenshots listed below | Passed: no brand/nav overlap, the revised labels are readable, Search is in the control row, and submenu/mobile content is in bounds. |
| Search and fallback content | Pagefind, structured search, no-JS destination checks | Passed in the broader verification run; no ranking or result URL change. |

Representative after screenshots are in [`screenshots/after/`](screenshots/after/):
`desktop-closed.png`, `desktop-group-open.png`, `tablet-closed.png`,
`tablet-group-open.png`, `mobile-closed.png`, `mobile-open.png`,
`mobile-group-open.png`, `journey-current-section.png`,
`desktop-dark-group-open.png` and
`mobile-forced-colours-group-open.png`. Matched starting-main screenshots are
in [`screenshots/before/`](screenshots/before/). See the two `manifest.json`
files for URLs, viewports and state.

## Partially completed

| Check | Status | What was done and what remains |
| --- | --- | --- |
| Forced-colours mode | Partially covered | Chromium emulation and visual inspection passed. A real OS contrast theme / Windows High Contrast setting was not tested. |
| 200% text enlargement | Partially covered | Automated 200% root text size passed at all three narrow widths. A real browser text-zoom setting was not tested. |
| Text spacing (WCAG 1.4.12) | Partially covered | Automated style injection passed in closed/Menu/group states. It was not a manual screen-reader or browser-settings walkthrough. |
| 400% zoom and narrow reflow | Partially covered | 320 CSS px reflow and breakpoint edges were tested; 400% browser zoom on a 1280 px window was not. |

## Not performed

These checks were unavailable and are **not tested**, not passed:

| Check | Status | Reason / note |
| --- | --- | --- |
| VoiceOver with Safari, desktop macOS | Not tested | No Safari/VoiceOver session was available. |
| VoiceOver on iOS | Not tested | No physical iOS device was available. |
| NVDA with Firefox or Chrome | Not tested | No Windows/NVDA environment was available. |
| Android TalkBack | Not tested | No Android device was available. |
| Physical touch interaction | Not tested | Browser-width emulation with pointer clicks only; no touch hardware. |
| Real 200% browser zoom | Not tested | The root-text test is a proxy; viewport tests do not substitute for browser zoom. |
| 400% browser zoom | Not tested | 320 CSS px reflow and breakpoint edges were tested, but actual 400% browser zoom was not. |
| Real OS high-contrast setting | Not tested | Forced-colours was only emulated in Chromium. |
| Representative participant task testing | Not tested | All task walkthroughs are expert desk checks, not user research. |

## Follow-up

The maintainer should arrange the outstanding assistive-technology and real
zoom checks before publication; [issue #173](https://github.com/mgifford/occ/issues/173)
tracks the list. This PR is deliberately conservative about those claims:
actual keyboard, axe and Playwright state checks are stronger than markup
inspection but are not a substitute for a screen-reader, magnification or
expanded-text manual review.
