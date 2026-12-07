# Software capabilities

Status: additive data model and first research batch, 2026-12-05.

## What a capability is

A capability states a concrete function the project documents, such as “loan management” or
“policy evaluation”. It is not the same as:

- a **building-block mapping**, which says where the project might fit in OCC;
- a **Community Health** signal, which describes repository activity and maintenance;
- an **assurance result**, which would require an OCC test.

A project can support a block without conforming to its specification. A project can have a strong
Community Health score without being clinically suitable, secure, accessible or interoperable.

## Data shape

`data/software.json` may contain an optional `capabilities` array:

```json
{
  "id": "core-banking",
  "label": "Core banking",
  "description": "Manages banking accounts, transactions and financial operations.",
  "sources": ["https://fineract.apache.org/"],
  "evidence_status": "upstream-documented"
}
```

Allowed evidence states:

- `upstream-documented`: stated in official project documentation or a repository README;
- `occ-observed`: observed by OCC in a specified exercise;
- `occ-tested`: executed in an OCC test with recorded evidence;
- `unverified`: retained but not yet supported.

The schema makes the property optional so existing records remain valid. A missing capability list
means “not documented by OCC”, not “the software cannot do it”.

## Research rule

Use official documentation, repository READMEs, API documentation, architecture documentation and
release notes. Avoid generic claims such as “scalable” or “modern”. Include three to six concrete
capabilities where evidence allows. Omit or mark unverified where it does not. Every source URL is
listed and link-checked.

## Current coverage

The first batch covers Apache Fineract, Keycloak, EHRbase, HAPI FHIR, Open Concept Lab, DHIS2, Open
Policy Agent and Apache Kafka. The second covers Snowstorm, Medplum, X-Road, MOSIP, OpenCR, openIMIS,
OpenLMIS and iHRIS, extending coverage across terminology, FHIR applications, exchange, identity,
client registry, health financing, supply chain and workforce. The third covers Archie, CaboLabs
EHRServer, FerroEHR, openFHIR, OHS Player, OHS FHIR foundations, iGrant.io and the Community Health
Toolkit, extending coverage across openEHR tooling, openEHR/FHIR transformation, OHS reference
components, consent credentials and community health workflows. The fourth covers QGIS, GeoServer,
LocalAI and vLLM, adding GIS, geospatial publishing and local model-serving capabilities.

Twenty-eight of 47 records now have capabilities, with 117 claims in total. The remaining 19 show
“Capabilities have not yet been documented by OCC” and can be added incrementally without changing
the schema or card structure.

## Display and discovery

- The card renders capability labels in the static HTML.
- “Capability evidence and sources” exposes status, description and source links.
- Capabilities are indexed for website search, the static API and MCP search.
- `api/software.json` exposes the complete records, including capabilities.
- Capability data does not affect the Community Health score or DPG status.
