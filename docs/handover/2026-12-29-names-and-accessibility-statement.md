# Handover: source links for names, and an accessibility statement

Date: 2026-12-29. Status: merged in
[#212](https://github.com/mgifford/occ/pull/212). Follows [#210](https://github.com/mgifford/occ/pull/210) and
[#211](https://github.com/mgifford/occ/pull/211).

## What changed

- **Names that are not acronyms.** openEHR, GovStack, OpenHIE and OAuth 2.0 now have glossary entries
  and get a source link at their first suitable mention. They use `kind: name`, which has no
  expansion. Pages do not link these names to the glossary, to limit the number of links.
- **Fix: broken links in diagrams.** Since #210, source links in the box diagrams on the home, Compare
  and Sandbox pages split across lines. The style is fixed, and diagram labels no longer get source
  links; the next mention in the text is used instead.
- **Possessives stay whole:** "GovStack's [govstack.global]", not "GovStack [govstack.global]'s".
- **`ACCESSIBILITY.md`** contained an unused prompt. It is now a statement of what has and has not been
  tested. Conformance is recorded as unknown.

## Decisions (Mike Gifford, 2026-12-29)

- Give names such as openEHR and GovStack source links, although they are not acronyms.
- Draft a real accessibility statement.
- The LOINC, OECD, HL7, IPS and SDC source addresses are confirmed. The OECD entry keeps
  `check_result: blocked`, which records the automated check.

EHRbase and Snowstorm were left out because they are software and have their own catalogue records.

## Verification

- The three CI browser suites pass, including a new check that external links do not split. That check
  was confirmed to fail with the old style.
- The four new source addresses answered on 2026-12-29 with the expected page titles.
- Mike Gifford approved the content-preservation comparison on 2026-12-30, after the merge. See the
  [baseline and test trigger handover](2026-12-30-baseline-and-test-trigger.md).
- **Not tested: any screen reader.**

## Outstanding

- Review `ACCESSIBILITY.md`, and decide on a way to report barriers without a GitHub account.
- Complete the manual checks in [issue #173](https://github.com/mgifford/occ/issues/173).
- `SUSTAINABILITY.md` still has unfilled `TODO` markers and leftover prompt text.

## Lessons learned

- Look at generated links in every kind of container — [full entry](../lessons/2026-12.md#look-at-generated-links-in-every-kind-of-container-2026-12-29)
