# Handover: official sources in the glossary

Date: 2026-12-29. Status: in review. Branch: `claude/happy-maxwell-h6fxq0`. PR:
[#209](https://github.com/mgifford/occ/pull/209).

## What changed

- 31 of the 62 entries in [`data/glossary.json`](../../data/glossary.json) now have an
  `official_source`: the official site or specification, the date it was checked and the result.
- `tools/validate_catalogue.py` checks the new field. [docs/glossary.md](../glossary.md) describes it.
- No page changes yet. The next pull request uses this data to add source links and to mark
  external links.
- The API files and the content-preservation observation were regenerated. The API changes are the
  snapshot date and the data fingerprint only.
- The 52 knowledge evaluation cases were re-pinned to snapshot 2026-12-29. The snapshot date was their
  only failure.

## Deliberate omissions

- **Ordinary concepts**, such as API, EHR and AI.
- **DPG, SPDX, JSON, SVG and XML**, left out on review. The text mostly uses them as a status, a
  licence label or a file format.
- **ITS-SQL**: no official openEHR specification page was found. **IHTSDO**: a former name of SNOMED
  International, which the SNOMED CT entry already covers. **DPI-H**: no single official page was
  identified.
- **MCP, IPS and OHS are included** although the glossary lists other meanings, because OCC uses only
  one. Mike Gifford decided this on 2026-12-29.
- **Licence data** is not in this change. Its requirements still need to be supplied.

## Verification

- Each address was requested with the `tools/link_check.py` checker. 30 answered; `www.oecd.org`
  refused the automated request (403) and is recorded as `blocked`.
- Page titles were compared with the glossary entry. No title could be read for LOINC, OECD, HL7,
  IPS and SDC, so a person should open those five.
- `python3 tools/check.py` passed.
- The evidence tests pass. Mike Gifford approved the content-preservation comparison on 2026-12-29,
  and it was promoted as `occ-preservation-2026-12-29-glossary-official-sources`
  ([approval](../content-design/baseline-approvals/2026-12-29-glossary-official-sources.json)).

## Outstanding

- Open the five addresses listed above.
- Supply the licence data requirements.

## Lessons learned

- An address that answers is not proof that it is the right source — [full entry](../lessons/2026-12.md#an-address-that-answers-is-not-proof-of-an-official-source-2026-12-29)

## Related records

- [Glossary and first-use definitions](../glossary.md)
- [Content preservation](../content-design/content-preservation.md)
