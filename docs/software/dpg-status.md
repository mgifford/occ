# Digital Public Goods registry status

Status: 2026-12-04. A point-in-time match, not a certification.

## What was checked

The DPG Alliance publishes a registry at <https://www.digitalpublicgoods.net/registry> and documents a
public API at `https://api.digitalpublicgoods.net/dpgs/`. From this environment the API host timed out.
The registry’s source of truth is public: `DPGAlliance/dpg-api` publishes the same generated JSON,
which is what `tools/dpg_snapshot.py` reads:

`https://raw.githubusercontent.com/DPGAlliance/dpg-api/main/docs/dpgs/index.json`

No official MCP server for the whole DPG registry was identified. Third-party MCP servers exist but
were not used; a registry listing is also not evidence of clinical suitability.

## Matching

The script matches each software record by, in order:

1. Exact repository URL (normalised, case-insensitive, trailing `.git` removed).
2. Website host, when exactly one DPG uses it.
3. Exact normalised DPG name or alias.

A “not found” result does not prove the project is unregistered: names, websites and repositories may
differ, and the registry changes. Verify manually before publishing a negative claim.

## Nutrition label

The software page shows DPG status as a badge, a table column and a card line. It is deliberately not
part of the health score: a DPG listing is third-party vetting, while the score is a heuristic over
repository metadata. Keep the checked date visible.

## Result

**11 of 47** software records matched **165** registered DPGs on 2026-12-04:

Apache Fineract, Community Health Toolkit, DHIS2, GoFR, iHRIS, MOSIP, openIMIS, OpenLMIS, OpenSPP,
SORMAS and X-Road.

All other records are shown as “Not found” or “Unknown”. The site shows the checked date.

## Limits

- A DPG listing is an assessment against the DPG Standard, not a clinical, security or procurement
  endorsement.
- Matching is heuristic; aliases and regional sites are common sources of false negatives.
- The registry JSON is regenerated upstream; the committed snapshot can age.
- Licence information in the registry is not a substitute for the project’s own licence review.

## Refresh

```zsh
python3 tools/dpg_snapshot.py
python3 tools/build.py
python3 tools/validate_catalogue.py
python3 tools/check.py
```
