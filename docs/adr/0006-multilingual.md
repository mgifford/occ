# 0006 — Multilingual publishing strategy

Status: accepted (2026-12-04). Implementation not started.

## Context

The site is a static GitHub Pages build. Content and page copy are hardcoded in `tools/build.py`;
SVG diagrams contain live English text. Clinical terminology and consent wording cannot be
machine-translated without review. Users must be able to find and switch language without JavaScript.

## Decision

1. **Static subpath builds**: English at the root, additional locales under `/<lang>/` (for example
   `/fr/`). No query-parameter switching; no subdomains.
2. **Message catalogue**: extract UI and page strings into keyed records with an English fallback.
   Clinical content is reviewed per locale, not translated mechanically.
3. **Accessible language switcher**: a plain link list on every page, labelled in the target language,
   with `lang` attributes and `hreflang` links. No flag-only icons.
4. **Layout**: use logical CSS properties and `dir` support; test RTL before adding an RTL locale.
5. **Diagrams**: either generate per-locale SVG variants or replace embedded labels with a translated
   layer. This is a costed decision per diagram, not an automatic transform.
6. **Metadata**: locale sitemaps, canonical URLs and reciprocal `hreflang`.

## Consequences

- The build becomes content-driven; hardcoded strings in `build.py` must move first.
- Every locale needs human review of clinical and consent language, plus AT testing.
- URLs and navigation grow; the language switcher becomes a permanent navigation element.
- Terminology translations may carry licensing or national-extension constraints.

## Phases

1. ADR, glossary and message catalogue; pseudo-localization test.
2. One pilot locale (French or Spanish) with reviewed clinical terms.
3. Locale-aware diagrams and metadata; AT and RTL testing.
4. Add further locales only with translation ownership and review capacity.

## Open questions

- Which locales first, and who owns translation review?
- Are translated diagrams required at launch, or is an English diagram plus translated text
  equivalent acceptable?
- How are terminology translations licensed and versioned?
