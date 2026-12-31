# Handover: GovStack Document Management 1.0-rc

Date: 2026-12-31. Status: in review.

## What was found

GovStack's Document Management 1.0-rc no longer has the Issued Document Access section. All four OCC
Document Management mappings describe that section.

| | 0.6 draft | 1.0-rc |
| --- | --- | --- |
| Requirements | 150 | 134 |
| Removed | | 16, including DOC-1 to DOC-9 |
| Added | | 0 |
| Level changed | | 0 |
| Statement reworded | | 3 (MET-17, WRK-2 and WRK-11, now req-9, req-63 and req-72) |

The changelog gives draft 0.7 as the version that removed the section. It says DOC-1 to DOC-8 are proposed again
in a separate pull request, and DOC-9 was dropped as a niche use.

## What changed in OCC

- The mapping register has an `upstream_changes` list: what was removed, the closest 1.0-rc requirements and
  what they do not cover. The pinned mappings are unchanged.
- Building blocks explains the change. Each affected mapping says "Removed upstream".
- The two procurement rows that cite the section have a warning, on the Adoption page and in the export.
- `get_govstack_mapping` returns `upstream_change`, so AI tools see the warning too. Merging redeploys the
  Worker.

## Verification

- All 150 statements and levels at commit `3785bbd1` were compared by script with the 134 published ones,
  using the changelog's label table.
- **Not reviewed:** the choice of closest requirements. It needs a person who knows the domain.
- **Not checked:** the separate GovStack pull request for DOC-1 to DOC-8.

## Approval

Mike Gifford approved the content-preservation comparison on 2026-12-31. It was promoted as
`occ-preservation-2026-12-31-document-management-1-0-rc`
([approval](../content-design/baseline-approvals/2026-12-31-document-management-1-0-rc.json)).

## Outstanding

- Mike Gifford plans to raise the removed section with GovStack. Comments are open from 5 to 20 January 2027.
- Decide whether to map to 1.0 once it is published. Requirement numbers are not final until then.

## Lessons learned

- Compare the whole version before describing a change — [full entry](../lessons/2026-12.md#compare-the-whole-version-before-describing-a-change-2026-12-31)
