# GovStack procurement evidence lessons

Date: 2026-12-22. Evidence:
[GovStack phase 5 procurement handover](../handover/2026-12-22-govstack-phase-5-procurement.md),
[issue #184](https://github.com/mgifford/occ/issues/184) and
[`data/govstack-procurement.json`](../../data/govstack-procurement.json).

1. **Keep method, outcome and independence separate.** A synthetic model pass is an
   `occ-local` synthetic result, not a `supplier-provided` assertion or an independent
   reproduction. A pass needs a reference and date; missing evidence stays pending; a known
   failure cannot hide under a pass. A draft preview cannot appear certified.
2. **Do not invent a total score.** Procurement priority is a buyer decision, not an evidence
   field. Community Health is a separate maintenance/governance signal and cannot offset a
   privacy or access-control failure. The counterexample states that explicitly.
3. **Generate both views from one structured set.** The adoption HTML table and portable
   Markdown export must agree on IDs and outcomes. Validate the structured register so missing
   evidence, wrong independence, unsupported applicability and hidden failures fail offline.
4. **Manual accessibility checks are not synthetic passes.** WCAG 2.2 AA is the web baseline;
   list candidate criteria but leave every manual script `not-run`, connect each to a task, and
   do not mark unrelated issue #173 checks complete. Other standards need their edition and
   applicability checked before citation.
5. **Keep pending examples honest.** Rows for portable export and supplier replacement have no
   phase 2/3 test case yet; their acceptance steps are a proposed test, outcome `pending`.
   Do not borrow a synthetic pass from another task. Use existing requirement, mapping and test
   IDs where they exist and label OCC additions.
6. **No supplier is qualified by a register.** A procurement question is not a product
   assessment, legal advice or conformance result.
