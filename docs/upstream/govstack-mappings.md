# OCC–GovStack candidate mapping register

Checked 2026-12-22. Status: draft; every row is `not-tested` and `not-reviewed`.

[`data/govstack-mappings.json`](../../data/govstack-mappings.json) is a separate, versioned
crosswalk between proposed OCC requirements and GovStack requirements observed in a pinned
preview. It is not part of a requirement's `derived_from` list: that list is the candidate trace to
WHO/ITU DPI-H Appendix C rows and is unchanged. A GovStack id belongs in this register only. The
[candidate mapping schema](../../schemas/govstack-mappings.schema.json),
[`tools/govstack_mappings.py`](../../tools/govstack_mappings.py) validation and offline tests keep
that boundary.

The register contains seven candidate rows for the Wallet requirement
`OCC-GOVSTACK-WALLET-R001` and four independently testable checks:

| Check | What it asks |
| --- | --- |
| Minimum disclosure | Can a verifier receive only the requested minimum claim? |
| Status checking | Is credential status checked and represented honestly? |
| Offline freshness | What happens to a cached status when it is stale or unavailable? |
| Record-access denial | Does a successful credential check leave the longitudinal record closed? |

It now also contains four first-priority Document Management rows for the existing requirements
`OCC-GOVSTACK-WALLET-R001`, `OCC-PATIENT-SHARE-R001`, `OCC-PATIENT-R007` and `OCC-LHR-R002`.
The Document Management rows are all partial candidate coverage.

The parent requirement is not edited or replaced. These checks are mapping rows, not new OCC
requirement ids and not independently verified products.

## Reading a row

Each mapping has a stable local `id`, its OCC requirement, journey stages, a `source_key` from
[`data/govstack-sources.json`](../../data/govstack-sources.json), the pinned source's concept locations
(`capability`, `functionality`, `module`, `module_dependencies`), the upstream wording and its
locator, the relationship and rationale, reviewer state, a verification method and evidence
references.

- `relationship` is exactly one of `candidate-match`, `partial-coverage`, `occ-addition` or
  `unresolved`. These definitions are in the register. A `candidate-match` is a lead for review,
  not proof of implementation. `partial-coverage` has a stated limit (level, condition or missing
  part). `occ-addition` is an OCC outcome with no located upstream requirement. `unresolved` is a
  genuine gap with a reason; it is reported separately from partial coverage.
- `upstream_level` uses the source wording (`REQUIRED`, `RECOMMENDED`, `OPTION`) and
  `upstream_status` uses its publication state (`DRAFT`, `PUBLISHED`, `DEPRECATED`).
  `occ_obligation` is copied from the OCC requirement's `type`. `test_outcome` is separate and
  starts `not-tested`. A higher upstream level, a capability name or a module is never sufficient
  proof that an implementation passes.
- `capability`, `functionality`, `module` and `module_dependencies` and `conditions` are locators
  and limits. The validator rejects a functionality in the wrong module, a wrong module
  dependency and a capability that the functionality does not realise. The one-to-many and
  many-to-many shape is deliberate: one OCC requirement can have several rows and one upstream
  requirement may later link to several OCC requirements.

## Missing-value rules

- `upstream_requirement_id` is the exact non-blank upstream id, or `null`. If the upstream wording
  has a blank id, keep the file, line and **local** `upstream_working_label`, set
  `provisional: true`, and never invent an official-looking upstream identifier. A working label
  is not an upstream id.
- For a blank-id draft requirement, keep its declared `upstream_level` and `upstream_status` and
  its `conditions`; do not promote it. `upstream_locator` has a `file`, positive `line` and detail
  in every case where a passage exists. For an `unresolved` row the locator may point to context
  only and says so; a row with no located wording has a `null` locator. Missing level or status is
  `null`, not a guessed `REQUIRED` or `PUBLISHED`.
- A provisional row without a working label or locator is rejected. A row with an upstream id has
  `provisional: false`. `occ-addition` and `unresolved` rows cannot name an upstream requirement id.
- `status` is the mapping decision: `proposed` until a named review accepts or rejects it. No row
  may be accepted or reviewed on a draft preview or a `DRAFT` upstream requirement. An accepted
  mapping needs a reviewed decision.
- `reviewer_status: reviewed` needs a named `reviewer` and `reviewed_on` date. `evidence_refs`
  are repo-relative paths that must exist; a recorded `test_outcome` needs evidence. Empty
  evidence and `not-tested` are the honest default.

### Document Management provisional working labels

The Document Management `requirements/issued-documents.md` at source revision `3785bbd1` has nine
blank `id` fields and working labels `DOC-1` through `DOC-9` in YAML comments. `DOC-1` to `DOC-9`
are all recorded in top-level `provisional_working_labels`, with their level, draft status, file,
line and source key. They are not issued upstream ids. The four live mapping rows use the
`upstream_working_label` value `DOC-4`, `DOC-5`, `DOC-6` or `DOC-7` with `provisional: true`; the
validator checks the label is registered and lists the mapping. The other five labels are recorded
as not yet mapped.

## When upstream wording is removed

Record it in the top-level `upstream_changes` list. Do not edit, renumber or delete the mapping. Each
entry names the published version, the changelog and its digest, the date checked, what was removed,
the closest published requirements and what they do not cover. The closest requirements are
`not-reviewed` candidates. The generated pages, the procurement export and `get_govstack_mapping`
(as `upstream_change`) show the entry next to the affected mapping.

The first entry covers GVM-DOC-001 to GVM-DOC-004, whose source section is not in Document
Management 1.0-rc.

## Adding and superseding a row

1. Confirm the source key exists in the source register and that the upstream wording is read at
   that pinned commit. Choose an existing OCC requirement; do not change its `derived_from` for a
   GovStack mapping.
2. Add one mapping row with the next unused stable `id`. Fill the check fields, source key,
   concept locators, upstream id or tentative working label, locator, level, status, conditions,
   relationship and rationale. Start with `status: proposed`, `reviewer_status: not-reviewed`,
   `test_outcome: not-tested` and no evidence.
3. Run `python3 tools/validate_catalogue.py`, `python3 tools/validate_schemas.py` and
   `python3 -m unittest tests.evidence.test_govstack_mappings -v`, rebuild, and record the change
   in the PR handover.

Do not rename or delete a mapping id. To move to a successor id, a named review records the
decision, a new row is added, the old row is marked `status: superseded` with
`superseded_by: <new id>`, and the new row carries `supersedes: [<old id>]`. The validator requires
that link in both directions. The same rule applies when an upstream requirement is renumbered or
when a provisional working label receives an issued id: preserve the old row and its provenance.

Both lookup directions come from the same register: `mapping_ids_for_requirement` and
`mapping_ids_for_upstream` in [`tools/govstack_mappings.py`](../../tools/govstack_mappings.py)
return sorted mapping ids independent of input order. Counts of `unresolved` and partial rows are
reported separately on the generated crosswalk; they are not counts of tested products.
