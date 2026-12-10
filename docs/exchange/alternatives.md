# Exchange models: X-Road and alternatives

Assessment for P4-2, 2026-12-04. This is a requirements comparison, not a benchmark or a selection.
No option has been deployed or tested by OCC.

## Requirements used

| ID | Requirement |
| --- | --- |
| `OCC-EXCHANGE-R001` | Cross-organisation exchange uses versioned FHIR profiles and declares mapping loss. |
| `OCC-EXCHANGE-R002` | FHIR-only systems can participate at the boundary. |
| `OCC-IDENTITY-R001` | Patient matching does not rely on national identity; unmatched patients still receive care. |
| `OCC-GOVSTACK-CONSENT-R001` | Clinical sharing records purpose, guardian, withdrawal and provenance. |

These are OCC requirements. GovStack's information mediator covers governed transport, not clinical
semantics; see [`docs/profiles/information-mediation.md`](../profiles/information-mediation.md)
(when merged) and the upstream page.

## Options

1. **Direct FHIR exchange with bilateral trust agreements** — no mediation product.
2. **X-Road** — federated trust layer with a central server and per-participant security servers.
3. **OpenHIE interoperability layer, implemented by OpenHIM** — health-sector mediation with routing
   and mediators.
4. **Generic API gateway with mutual TLS and OAuth** — organisation-level control.
5. **Message broker (for example Kafka)** — asynchronous transport, not a trust or onboarding model.

## Comparison

| Criterion | Direct FHIR | X-Road | OpenHIE / OpenHIM | API gateway | Broker |
| --- | --- | --- | --- | --- | --- |
| Federated trust and participant onboarding | Bilateral only | Strong: central membership and global configuration | Community model, variable | Organisation-scoped | None |
| Audit and non-repudiation | Per-system | Security-server message handling and central configuration | Central logging and mediators | Gateway logs | Broker logs |
| Clinical semantics | FHIR profiles | None by itself | Health-oriented routing, not semantic validation | None | None |
| Payload validation | Must be built | Must be built | Mediators can validate | Must be built | Must be built |
| Operational weight | Low | High: central server, security servers, members, keys | Medium | Low–medium | Medium |
| Offline / low bandwidth | Application-dependent | Security servers require connectivity | Application-dependent | Application-dependent | Consumer-dependent |
| Vendor neutrality | High | High (open source; MIT per licence file) | High (OpenHIM MPL-2.0) | Varies | High |
| Healthcare precedent | Common | National cross-sector, not health-specific | Health-specific | Generic | Generic |

Licences checked 2026-12-04: X-Road's `LICENSE` carries an MIT SPDX identifier even though the GitHub
API reports `NOASSERTION`; OpenHIM's core repository (`jembi/openhim-core-js`) reports MPL-2.0. Verify
the applicable edition before procurement.

## Analysis

- **Direct FHIR** meets the minimum for a small number of organisations that can sign bilateral
  agreements. It adds the least infrastructure but leaves onboarding, revocation and cross-organisation
  audit to each participant.
- **X-Road** addresses federated membership, security servers and global configuration
  ([central server architecture](https://docs.x-road.global/7.6.5/Architecture/arc-cs_x-road_central_server_architecture.html),
  [security server architecture](https://docs.x-road.global/7.3.2/Architecture/arc-ss_x-road_security_server_architecture.html)).
  It does not provide clinical semantics, FHIR profile validation or consent logic. Its operational
  burden is the main risk for a small health programme.
- **OpenHIE/OpenHIM** is health-oriented: an interoperability layer with routing and mediators
  ([design overview](https://openhim.org/docs/dev-guide/design-overview/),
  [OpenHIE interoperability layer](https://wiki.ohie.org/spaces/CP/pages/9437201/Interoperability+Layer+Community)). It can validate
  and transform, but semantic validation is still an implementation responsibility.
- **API gateways and brokers** solve transport and access control inside an organisation. Neither
  establishes trust between independent organisations, and a broker is not an information mediator.

## Decision guidance

1. Start from the requirements above and the deployment scale; do not start from a product.
2. Few organisations, bilateral agreements, limited operations: direct FHIR plus explicit trust terms.
3. Many independent organisations, cross-jurisdiction audit and non-repudiation: evaluate X-Road,
   including its operational cost and skills requirement.
4. Existing OpenHIE ecosystem or health registries: evaluate OpenHIM as the interoperability layer.
5. X-Road is **not** an OCC requirement. OCC must not make it mandatory.

## Unknowns

- Operational cost, performance and skills for X-Road in a low-resource health setting.
- Whether X-Road or OpenHIM adds meaningful clinical validation without OCC-supplied FHIR profiles.
- National policy constraints and procurement rules.
- No interoperability, security or accessibility test has been run for any option.

## Questions for the communities

- Which health implementations use X-Road, and what operational model did they adopt?
- Can OpenHIM mediators reuse FHIR profile validation directly?
- How should a mediator carry consent and purpose decisions without duplicating the consent service?

## Sources

- [X-Road central server architecture](https://docs.x-road.global/7.6.5/Architecture/arc-cs_x-road_central_server_architecture.html)
- [X-Road security server architecture](https://docs.x-road.global/7.3.2/Architecture/arc-ss_x-road_security_server_architecture.html)
- [OpenHIM design overview](https://openhim.org/docs/dev-guide/design-overview/)
- [OpenHIE interoperability layer](https://wiki.ohie.org/spaces/CP/pages/9437201/Interoperability+Layer+Community)
- [X-Road documentation](https://docs.x-road.global)
