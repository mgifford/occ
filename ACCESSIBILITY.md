# Accessibility

Open Care Commons (OCC) aims to be usable by everyone, including people who use assistive technology.
This statement says what has been tested, what has not, and how to report a barrier.

Status: draft for the maintainer's review, 2026-12-29.

## Target and status

| | |
| --- | --- |
| Target | Web Content Accessibility Guidelines (WCAG) 2.2, Level AA |
| Conformance | **Unknown.** Nobody has done a full WCAG evaluation. |
| Automated checks | Pass on every page in the sitemap |
| Screen readers | **Not tested** |

Passing automated checks does not mean the site conforms to WCAG. They find only some barriers.

## Scope

This statement covers the [OCC website](https://mgifford.github.io/occ/) and its illustrations.

It does not cover:

- external sites that OCC links to;
- the software listed in the catalogue. An `ACCESSIBILITY.md` file in a project's repository is not
  evidence that the software is accessible;
- the demonstration environments in `demo/`, which run third-party software;
- the Markdown documents in this repository, which are read in GitHub's interface.

## What is tested automatically

Three browser test suites run in Chromium on every pull request and every change to `main`
([workflow](.github/workflows/a11y.yml)). A failure is shown on the pull request.

| Check | Coverage |
| --- | --- |
| axe-core rules for WCAG 2.0, 2.1 and 2.2, Levels A and AA, and best practices | Every sitemap page: light, dark, and with all disclosures open |
| No sideways page scrolling at 320 CSS pixels wide | Every sitemap page |
| Skip link works, and focus is visible on the first stops | Every sitemap page |
| Menu order, opening, closing and focus return, by keyboard | Site navigation, at desktop and mobile widths |
| Increased text spacing and 200% text size | Site navigation, and the Adoption page contents list |
| Navigation without JavaScript | Site navigation, and the Adoption page contents list |
| Search, filtering, sorting and comparison | Search and Software pages |

A separate check (`tools/check.py`) covers headings, alternative text, internal links, and titles and
descriptions in illustrations.

The results on 2026-12-29 were:

- axe-core 4.14.1: 31 pages, no violations;
- site navigation: 689 checks, no failures;
- Adoption page contents list: 105 checks, no failures.

axe-core could not decide the contrast of some items and marked them for a person to review. Almost all
contain an arrow symbol, such as the menu arrows on every page. Nobody has reviewed them yet.

The commands to run these checks are in the [README](README.md#local-development).

## What has not been tested

These checks need a person or a device that has not been available. They are **not tested**, not passed.
[Issue #173](https://github.com/mgifford/occ/issues/173) tracks most of them.

- **Screen readers:** VoiceOver on macOS and iOS, NVDA on Windows, and TalkBack on Android.
- **Real browser zoom** at 200% and 400%. Only narrow windows and enlarged text have been tested.
- **Real high-contrast settings.** Forced colors have only been emulated in Chromium.
- **Touch** on physical devices, including target size.
- **Voice control and switch devices.**
- **Browsers other than Chromium.**
- **Print,** apart from a visual check of one page.
- **The error page** (`404.html`), which is not in the sitemap and so is not in the axe-core run.
- **People with disabilities** using the site for real tasks.

The [manual review plan](docs/assurance/manual-review-plan.md) describes how to do this testing and
record the results.

## Known limitations

- **The Software page is very long.** It has a table of all the projects and a full record for each one,
  with many links. Filters and a compact view help, but nobody has tested it with a screen reader.
- **Wide tables scroll sideways** inside their own area on small screens.
- **External links end with an icon** read as "external site". Nobody has checked how this sounds in a
  screen reader where a page has many links.
- **The content is in English only,** and some of it is technical. A [glossary](https://mgifford.github.io/occ/glossary.html)
  explains the terms.

This list is incomplete because the manual testing above has not been done.

## Report a barrier

[Open an issue on GitHub](https://github.com/mgifford/occ/issues/new). It helps to include:

- the page address;
- what you were trying to do, and what happened;
- your browser, device and any assistive technology.

Issues are public. Please leave out health information and other personal details.

Reporting needs a GitHub account. There is no other reporting channel yet, and no promised response
time.

## Keep this statement current

Update it in the same pull request when a check is added or removed, a manual test is done, or a barrier
is found or fixed. Record who tested, the date, the browser, the assistive technology and the versions.
Do not mark a manual check as done on the strength of an automated result.
