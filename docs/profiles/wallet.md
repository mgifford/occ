# Wallet healthcare profile

Upstream: [`govstack-wallet`](https://specs.govstack.global/wallet) at the GovStack beta preview
`2.0-draft`, source revision `180a420b` (`feat/v2.0`). This is a **draft preview**, not a released
specification. See the [source register](../../data/govstack-sources.json) record
`govstack-wallet-beta-preview-180a420b` for the full commit, content snapshot, maturity unknown and
limitations. On 2026-12-30 the published page linked above showed Wallet 1.2.0, which OCC has not
reviewed. The OCC requirement is
[`OCC-GOVSTACK-WALLET-R001`](../../data/requirements.json).

## Healthcare need

A school, border official or clinician may need only a vaccination status. A childhood
immunization credential lets the holder present that small claim without handing over the
longitudinal record. The existing
[`cross-border-childhood-immunization`](../../data/journeys.json) journey stages 2–5 define the need;
this profile links those stages and does not duplicate the journey.

## Who is who

| Role | What it means | What it does not mean |
| --- | --- | --- |
| Subject | The person the credential is about — here the fictional child. | The subject is not automatically the holder or the decision-maker for every presentation. |
| Holder | The person (or protected device) that controls the credential and presents a claim. | Holding or presenting a credential does not give access to the clinical record. A guardian may act as holder only while their authority is valid. |
| Guardian or proxy | A separate authority with an explicit purpose, scope, review date and end date. | Being a parent, carer or former guardian is not standing authority after the authority period or age transition. |
| Issuer | The organisation that issues and signs the credential or publishes its status mechanism. | Being an issuer does not prove it is trusted by this verifier, and issuer trust is not a clinical finding. |
| Verifier | The school, border service or other actor that asks for a named claim. | A verifier requesting a credential claim is not authorised to request the longitudinal record. A successful check is not record access. |
| Clinician | A care actor who may also verify a claim and separately needs clinical information for care. | Clinical access is a separate decision based on care relationship, purpose and authority. A credential check alone does not open the record. |
| Assisted service | A human or paper route that can perform the same minimum-disclosure step. | Assistance is not a reason to disclose more than the permitted claim or to ignore revocation, expiry or authority. |

The same clinical fact can therefore have distinct decisions at each boundary: identity, guardian
authority, credential issuer trust, status, minimum disclosure, and record access. A capability or
module name is an outcome label, not proof that an implementation meets the boundary.

## What upstream covers

The Wallet `2.0-draft` preview is organised into a **Credential Wallet core** and three extensions:

- **Core Credential Wallet** — secure custody of credentials and keys, credential acquisition,
  presentation by a code or file, expiry and revocation visibility, removal, portability,
  transaction logs, holder authentication and related lifecycle functions. These core functions
  cover basic credential handling, not a healthcare record system.
- **Verifiable Credentials** (draft extension) — acquiring and maintaining verifiable credentials;
  holder binding; verifier-request handling; **privacy-preserving presentation**; complaint and
  data-deletion requests. Selective disclosure is in this extension. Its draft requirements carry
  conditions and some are only `RECOMMENDED`.
- **Remote Presentation** (draft extension) — presents verifiable credentials to an online verifier
  over OpenID4VP. It **requires the Verifiable Credentials extension**.
- **Proximity Presentation** (draft extension) — presents mdoc credentials in person over NFC or
  Bluetooth Low Energy under ISO/IEC 18013-5. It **requires the Verifiable Credentials extension**.
  The introduction describes use where neither side may be online, but it does not set a limit on
  the age of a cached status check.

These distinctions are recorded as candidate rows in the
[OCC–GovStack mapping register](../../data/govstack-mappings.json). The pilot rows
`GVM-WALLET-001` to `GVM-WALLET-007` link `OCC-GOVSTACK-WALLET-R001` to the Wallet wording, a
provisional draft label or an explicit gap. Their `upstream_level`, `occ_obligation` and
`test_outcome` fields are separate. Every row is proposed, not reviewed and not tested.

## Added healthcare constraints

`OCC-GOVSTACK-WALLET-R001` states:

> Health credentials shall support selective disclosure, status checking and offline verification,
> and verification shall not be treated as access to the longitudinal record.

The proposed profile adds these testable checks. They are the four checks represented by the phase 1
mapping rows, not four new OCC requirements:

1. **Minimum disclosure.** Present only the requested vaccination-status claim. The holder sees the
   credential and the claims before consent. A request for the full record or unrelated data is
   denied and discloses nothing extra. See `GVM-WALLET-001`, `GVM-WALLET-002` and gap G26.
2. **Status checking.** Expired, revoked or suspended credentials do not produce a positive
   verification. A cached status becomes **unknown** when it is older than the declared freshness
   interval. There is no Wallet requirement bounding that age: `GVM-WALLET-005` is an explicit
   `unresolved` row and gap G29 remains open. See `GVM-WALLET-003`, `GVM-WALLET-004` and
   `GVM-WALLET-007`.
3. **Offline freshness.** The illustrative rule used by the simulation is: age ≤ 3600 seconds is
   fresh, including exactly 3600; 3601 seconds or more is stale and verification becomes unknown.
   The rule is test data, not a clinical, legal or vendor policy.
4. **Record-access denial.** A successful credential verification does not authorise a read of the
   longitudinal record. That is an OCC addition (`GVM-WALLET-006`), grounded in journey stage 3;
   no located Wallet requirement states it.
5. **Authority and age transition.** A guardian's authority is time-bound and re-evaluated. A
   former guardian does not inherit future access and a young person gets a new decision on reaching
   the relevant legal age. See gap G27 and the journey stage 4.
6. **Accessible and assisted alternatives.** A person without a smartphone, without a QR code or
   unable to use a screen presentation can use a paper or assisted route with the same
   minimum-claim privacy constraint. This is an access requirement, not a claim that any interface
   has passed accessibility testing. See gap G28.

Unknown verification is not an automatic exclusion from care or school. The fallback is an assisted
or paper route and an explicit clinical or eligibility decision by the responsible actor. The
simulation never changes eligibility.

## Simulation coverage

[`demo/govstack-wallet/`](../../demo/govstack-wallet/README.md) contains a deterministic, offline
decision simulation over the synthetic identifiers shared with the future Document Management
profile: subject `synthetic-child-001`, credential `synthetic-immunization-credential-001`,
certificate `synthetic-immunization-certificate-001`, issued document version
`synthetic-certificate-version-001`, clinical record `synthetic-immunization-record-001` and grant
`synthetic-document-grant-001`.

The runner uses the fixed synthetic clock `2026-10-15T12:00:00Z`, the illustrative freshness interval
above, and 16 cases covering the expected table: minimum disclosure, full-record denial and
unrelated-data denial; expired and revoked credentials; just-inside, exactly-at and outside the
freshness limit; unknown issuer and unavailable status; former guardian and age transition; and no
phone, no QR or inaccessible presentation. It returns a decision, reason, fields actually disclosed,
evidence reference and fallback. A deliberate extra disclosed field is rejected.

This is a **synthetic decision model only**. It does not implement a wallet, cryptography,
OpenID4VCI/OpenID4VP, ISO/IEC 18013-5, W3C VC, FHIR, a trust network or a clinical workflow. It does
not establish wallet, clinical, accessibility or trust-network validation and does not change any
product assessment. Gap G31 records exactly this scope. Manual keyboard, screen-reader,
plain-language, language-change and assisted-service scripts are in
[wallet manual checks](wallet-manual-checks.md); they have not been run.

## Security and privacy

- Do not log a full clinical history. The simulation records claim names and decision metadata, not
  claim values or record contents.
- Keep issuer trust, credential status, authority and record access as separate decisions.
- A credential, a QR code or a document identifier alone grants nothing.
- Revocation of future access does not recall copies already held by a previous provider.
- The simulation's outputs are synthetic, local and not evidence about any real deployment.

## Upstream or local

The generic wallet behaviours, modules and extension dependencies belong to GovStack. The
healthcare-specific permissions, claim minimisation, record separation, guardian/age transition,
accessibility and assisted-route constraints belong in this OCC profile and its requirements.
No upstream contact, conformance claim or specification change is implied.

## Evidence

The synthetic simulation and its machine-readable report are the only evidence here. There is no
wallet implementation test, cryptographic verification, clinical validation, trust-network test,
accessibility test or independent reproduction. Those remain open in G31 and G30.
