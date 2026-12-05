# Illustrated patient journeys: planned integration

Status: all 14 pages built, 2026-12-05; review pending. Assets are imported. Source package: user-supplied
`occ-patient-journeys-svg.zip` (14 journeys, 42 SVGs, manifest, generator, integration prompt).

## Objective

Make `journeys.html` a concise illustrated index and generate one static page per journey, so a
visitor can recognise a situation, understand what is lost, see a proposed improvement and follow the
architecture and evidence. Keep the current technical/research fields and evidence status.

## Assets

- `assets/journeys/`: 14 system-theme SVGs.
- `assets/theme/`: 14 light + 14 dark SVGs.
- `journey-illustrations.json`: canonical metadata (title, id, group, alt, description, caption,
  theme paths, evidence snapshot).
- Generator and authoring data in a clearly named directory such as `tools/journey-art/`.
- Keep existing architecture illustrations and IDs; do not overwrite them.
- Do not ship preview PNGs or the standalone gallery as a public page.

## Pilot status

- Imported: 14 system SVGs, 28 light/dark SVGs, `data/journey-illustrations.json`, and the generator/data under `tools/journey-art/`.
- **Provenance/licence:** artwork supplied by the maintainer; confirm the intended content licence before final publication. Do not assume it is covered by the repository’s CC BY-SA content licence without that confirmation.
- Built: all 14 pages under `journeys/`, with linked previous/next navigation.
- Linked from the full journey and included in the sitemap.
- Remaining: clinical/patient/accessibility review of the generated set; adjust individual pages where the short visual summaries lose important technical content.

## Pages

- Keep `journeys.html` as the entry point and navigation label.
- Add stable detail pages, e.g. `journeys/multiple-conditions.html`, with breadcrumbs, canonical URL,
  sitemap entry, one `h1` and the same theme control.
- Index: six situation groups from the manifest; story cards with a human problem, “what is lost”,
  descriptive link and evidence status. No clickable divs; usable without JavaScript.
- Detail: What matters; Today / What is lost / Proposed improvement (SVG + equivalent HTML); What
  makes it possible; When things go wrong; Accessibility and local context; How we would know this
  works; Related journeys.
- One pilot page first (multiple conditions), review, then generate the remaining 13.

## Constraints

- openEHR remains the clinical foundation; FHIR and SNOMED CT are complementary. No new standard,
  mandatory app or central database.
- Preserve research links, technical fields, clinical safeguards and evidence status. The art manifest’s
  DHIS2/evidence snapshot is not a new assessment.
- Fictional scenarios, not patient testimony or tested deployments.
- Use `data-theme-default` / `-light` / `-dark`; explicit light/dark must override the OS. No CSS
  `filter: invert()`, raster-in-SVG or external resources.
- Meaningful HTML text, alt and detailed descriptions; SVG labels alone are insufficient. Mark
  decorative thumbnails `alt=""`.
- Lazy-load below-fold images with intrinsic dimensions; one hero per detail page.
- 320px single-column comparison; link to the full-size SVG; no pinch/scroll requirement.
- No new framework, analytics, font CDN or clinical data collection.

## Verification

- All 42 SVGs: valid XML, internal `title`/`desc`, no scripts/external references/raster embedding,
  correct dimensions and paths.
- Cross-check all 14 mappings and content against current canonical journeys; preserve substantive
  fields.
- Build and validator generate nested pages, canonical metadata, sitemap, fragments and related links;
  regeneration is deterministic.
- Playwright discovers the nested page inventory; test navigation, focus, disclosures, 320px, 200/400%
  zoom, forced colors, reduced motion, JS-disabled reading, system and explicit themes.
- Manual screen-reader and high-contrast review on representative stories; record limits.
- Low-bandwidth/mobile check; no layout shift.
- Report what was moved, shortened, deferred or not tested.

## Not claimed

No patient experience research, clinical validation, tested deployment or multilingual artwork. SVG
text is English; translation is a later task.
