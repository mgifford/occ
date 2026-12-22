# GovStack candidate mapping register lessons

Date: 2026-12-22. Evidence:
[GovStack phase 1 mapping handover](../handover/2026-12-22-govstack-phase-1-mappings.md),
[issue #180](https://github.com/mgifford/occ/issues/180) and
[`data/govstack-mappings.json`](../../data/govstack-mappings.json).

1. **Do not overload `derived_from`.** It remains the candidate trace to WHO/ITU Appendix C rows.
   GovStack mappings are a separate edge register, so existing WHO rows and tests stay unchanged.
   `source.kind` and `why_occ_specific` on an OCC requirement are not rewritten by a crosswalk row.
2. **Keep upstream level, OCC obligation and test outcome separate.** A Wallet `RECOMMENDED`
   requirement does not become an OCC normative obligation or a pass. A capability, module or
   functionality locator is an outcome label, never sufficient proof of implementation.
3. **A blank upstream id stays blank.** Preserve the file, line and source revision, give the row a
   clearly local `upstream_working_label` and mark it `provisional`. Do not compose an
   official-looking identifier. A row with a genuinely absent requirement is `unresolved` and
   must state why; an OCC addition must not be attributed to upstream.
4. **Validate the concept vocabulary and dependencies from the pinned revision.** The mapping
   validator rejects a functionality in the wrong module, a wrong module dependency and a
   capability the functionality does not realise. The source revision is part of the check.
5. **Supersession is an append-only, two-way decision.** A successor id is a new row with
   `supersedes`; the old row stays present with `status: superseded` and `superseded_by`. Never
   rename or delete an id. Lookup functions sort their result, so input order cannot change an
   answer. An accepted or reviewed row cannot rest on a draft preview.
