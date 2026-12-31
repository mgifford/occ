# GovStack procurement evidence — portable export

Status: draft, checked 2026-12-22. Generated from [`data/govstack-procurement.json`](../../data/govstack-procurement.json).

Draft procurement questions and evidence states for the Wallet and Document Management healthcare profiles. This is technical guidance, not legal advice, a vendor qualification or a conformance result.

**Aggregation.** No total score, ranking or blanket qualification. Report the method, outcome, independence, failures and limits separately.

**Priority.** Procurement priority is a buyer decision and is not set in this register.

**Community health.** Community Health is a maintenance/governance signal, not a procurement qualification. It is kept separate from requirement evidence and cannot offset a privacy or access-control failure.

## Evidence dimensions

A record is read as separate columns: method = synthetic, supplier-provided, local, independent-reproduction, none, manual-review; outcome = pending, pass, fail, inconclusive, justified-non-applicability; independence = occ-local, supplier-self, independent, unknown. Method, outcome and independence are separate dimensions. A synthetic or local pass is not a supplier pass, independent verification or certification. A draft preview cannot be certified by this register.

## Rows

### OCC-PROC-WALLET-001 — Minimum disclosure of an immunization status

- **Profile:** wallet
- **Patient need:** A school needs to know whether the child meets a vaccination-status condition; it does not need the vaccination or clinical history.
- **Requirement IDs:** OCC-GOVSTACK-WALLET-R001
- **Mapping IDs:** GVM-WALLET-001, GVM-WALLET-002
- **Test case IDs:** WALLET-CASE-001, WALLET-CASE-002, WALLET-CASE-003
- **Upstream edition:** Wallet 2.0-draft beta preview (180a420b)
- **Upstream module:** Verifiable Credentials / Privacy-preserving Presentation
- **Upstream level:** RECOMMENDED
- **OCC addition:** OCC makes minimum disclosure a normative obligation and requires an explicit denial when a request exceeds the permitted claim. The Wallet wording is RECOMMENDED and conditional on claiming extensions.
- **Applicability:** conditional — wallet claims the Verifiable Credentials extension plus Remote Presentation or Proximity Presentation
- **Buyer question:** Show that a verifier asking for more than vaccination status receives only the permitted claim and no extra field.
- **Supplier deliverable:** A reproducible synthetic request, the returned claim names, the consent screen and the denial/no-extra-disclosure result.
- **Acceptance steps:** Request only vaccination_status from a synthetic credential with several claims.; Attempt the same presentation for the full record and for unrelated insurance data.; Fail the check if any extra field is disclosed or the denied path returns content.
- **Expected result:** Only vaccination_status is disclosed; a deliberate extra field fails; the full-record and unrelated-data paths disclose nothing extra.
- **Evidence reference:** demo/govstack-wallet/evidence/wallet-decision-report.json#WALLET-CASE-001
- **Product/version tested:** none — no supplier product tested
- **Method:** synthetic
- **Outcome:** pass
- **Independence:** occ-local
- **Evaluated on:** 2026-12-22
- **Evaluator relationship:** OCC-authored deterministic synthetic decision model; not the supplier and not independent verification
- **Limitations:** Synthetic fixture and local decision logic only; no wallet, DOM, clinical, cryptographic, accessibility or trust-network validation.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-WALLET-002 — Offline freshness of a cached vaccination status

- **Profile:** wallet
- **Patient need:** A school or border verifier checks a cached vaccination-status claim while offline; a stale result must not become a positive verification.
- **Requirement IDs:** OCC-GOVSTACK-WALLET-R001
- **Mapping IDs:** GVM-WALLET-005, GVM-WALLET-003
- **Test case IDs:** WALLET-CASE-006, WALLET-CASE-007, WALLET-CASE-008
- **Upstream edition:** Wallet 2.0-draft beta preview (180a420b)
- **Upstream module:** Proximity Presentation context only; no requirement bounds status age
- **Upstream level:** not established
- **OCC addition:** OCC uses an explicitly illustrative freshness boundary; no Wallet requirement sets one. GVM-WALLET-005 is unresolved and gap G29 remains open.
- **Applicability:** conditional — a cached status is used offline and the implementer declares a time interval and boundary rule
- **Buyer question:** What is your declared freshness interval, is the boundary inclusive, and what do you do at and beyond it?
- **Supplier deliverable:** A test log at limit-1, the exact limit and limit+1 seconds, the comparison function and the fallback behaviour.
- **Acceptance steps:** Use a fixed synthetic clock and parameterized 3600-second illustrative interval.; Expect fresh at 3599 and 3600 seconds, stale at 3601 seconds.; Treat stale status as unknown, not negative eligibility, and offer the assisted route.
- **Expected result:** Just inside and exactly at the inclusive boundary are positive; one second outside is stale and becomes unknown.
- **Evidence reference:** demo/govstack-wallet/evidence/wallet-decision-report.json#WALLET-CASE-008
- **Product/version tested:** none — no supplier product tested
- **Method:** synthetic
- **Outcome:** pass
- **Independence:** occ-local
- **Evaluated on:** 2026-12-22
- **Evaluator relationship:** OCC-authored deterministic synthetic decision model; not the supplier and not independent verification
- **Limitations:** Synthetic fixture and local decision logic only; no wallet, DOM, clinical, cryptographic, accessibility or trust-network validation.; The 3600-second boundary is illustrative test data, not a clinical, legal or vendor policy.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-WALLET-003 — Expired guardian authority is re-evaluated

- **Profile:** wallet
- **Patient need:** A former guardian or a young person at the age transition must not inherit access merely because an earlier relationship or credential existed.
- **Requirement IDs:** OCC-IDENTITY-R002, OCC-GOVSTACK-CONSENT-R003
- **Mapping IDs:** none
- **Test case IDs:** WALLET-CASE-011, WALLET-CASE-012, WALLET-CASE-013
- **Upstream edition:** Wallet 2.0-draft beta preview (180a420b)
- **Upstream module:** Credential Wallet core / Holder Authentication (no authority-period requirement)
- **Upstream level:** not established
- **OCC addition:** OCC requires a time-bounded guardian authority period and a fresh authority decision at age transition. The Wallet requirements do not define guardianship; gap G27 is open.
- **Applicability:** conditional — a holder acts for a child and the guardian authority period has ended or an age transition occurred
- **Buyer question:** After the authority period ends, can the former guardian still present or read through the credential, or is a new decision required?
- **Supplier deliverable:** Authority-period record, denial evidence after the end date, and a separate new self-authority decision with its own scope.
- **Acceptance steps:** Set a guardian authority period that ends before the fixed synthetic time.; Attempt the presentation; expect denial and no inherited access.; Start a new decision for the young person and test its scope separately.
- **Expected result:** A former guardian is denied; a young person uses a new scoped authority decision; no permission is inherited.
- **Evidence reference:** demo/govstack-wallet/evidence/wallet-decision-report.json#WALLET-CASE-012
- **Product/version tested:** none — no supplier product tested
- **Method:** synthetic
- **Outcome:** pass
- **Independence:** occ-local
- **Evaluated on:** 2026-12-22
- **Evaluator relationship:** OCC-authored deterministic synthetic decision model; not the supplier and not independent verification
- **Limitations:** Synthetic fixture and local decision logic only; no wallet, DOM, clinical, cryptographic, accessibility or trust-network validation.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-DOC-001 — Access to one certificate, not the clinical record

- **Profile:** document-management
- **Patient need:** A verifier may fetch one issued certificate version under a specific grant; it must not thereby read the longitudinal record or any other document.
- **Requirement IDs:** OCC-GOVSTACK-WALLET-R001, OCC-PATIENT-SHARE-R001
- **Mapping IDs:** GVM-DOC-001, GVM-DOC-002
- **Test case IDs:** DOC-ACTION-001, DOC-ACTION-002, DOC-ACTION-003, DOC-ACTION-004, DOC-ACTION-005, DOC-ACTION-006, DOC-ACTION-007, DOC-ACTION-008, DOC-ACTION-009, DOC-ACTION-010
- **Warning:** GovStack removed the section this row cites in version 1.0-rc (checked 2026-12-31). Do not ask suppliers to show conformance to it. The buyer question and acceptance steps are OCC proposals and do not depend on it.
- **Upstream edition:** Document Management 0.6-draft test preview (3785bbd1)
- **Upstream module:** Records Management / Issued Document Access
- **Upstream level:** RECOMMENDED
- **OCC addition:** A successful claim check is not a document grant. OCC adds an exact document-version check, a requester-specific time-limited grant, status without content and separate clinical-record authorization. The draft DMS source is a test preview.
- **Applicability:** conditional — a wallet presentation extension is claimed and the DMS claims the Records Management extension with File Management core
- **Buyer question:** Can you show status without content, release exactly one permitted certificate version and deny every other route with no clinical payload?
- **Supplier deliverable:** A synthetic end-to-end trace from claim check through requester gateway to DMS, the grant record, the release log with requester/grant/UTC timestamp and denial evidence.
- **Acceptance steps:** Check status: return issuance_status only and no document content.; Fetch with a matching grant: release exactly the granted version.; Deny claim-only/no grant, wrong subject, wrong requester, different document, expired or withdrawn grant and a clinical-record read.
- **Expected result:** Status returns no content. One valid grant releases exactly one permitted version. All listed negative paths are denied; no clinical record is returned and no denied action is recorded as a release.
- **Evidence reference:** demo/govstack-document-management/evidence/document-access-report.json#DOC-ACTION-001
- **Product/version tested:** none — no supplier product tested
- **Method:** synthetic
- **Outcome:** pass
- **Independence:** occ-local
- **Evaluated on:** 2026-12-22
- **Evaluator relationship:** OCC-authored deterministic synthetic decision model; not the supplier and not independent verification
- **Limitations:** Synthetic fixture and local decision logic only; no wallet, DOM, clinical, cryptographic, accessibility or trust-network validation.; Document Management validation is not claimed; the draft has no issued-document API operation.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-DOC-002 — Corrections create a new version and keep history

- **Profile:** document-management
- **Patient need:** A corrected vaccination certificate must not silently replace the old version or allow it to be reused as current.
- **Requirement IDs:** OCC-LHR-R002
- **Mapping IDs:** GVM-DOC-004
- **Test case IDs:** DOC-ACTION-011, DOC-ACTION-012
- **Warning:** GovStack removed the section this row cites in version 1.0-rc (checked 2026-12-31). Do not ask suppliers to show conformance to it. The buyer question and acceptance steps are OCC proposals and do not depend on it.
- **Upstream edition:** Document Management 0.6-draft test preview (3785bbd1)
- **Upstream module:** Records Management / Issued Document Access
- **Upstream level:** RECOMMENDED
- **OCC addition:** OCC requires a correction to create a new version with prior history, a supersession event and no silent reuse. DOC-7 only names an event. Gaps G21 and G25 remain open.
- **Applicability:** conditional — an issued certificate is corrected and a verifier or previous provider holds the prior version
- **Buyer question:** When a certificate is corrected, what is the new version, what happens to the prior one and how is reuse blocked?
- **Supplier deliverable:** Version history, superseding reference, supersession event, and tests for the old and corrected version fetch paths.
- **Acceptance steps:** Correct version 1 into version 2 at a fixed time.; Require version 1 to be retained as superseded and version 2 to be current.; Deny reuse of version 1 as current; release version 2 only under its matching grant.
- **Expected result:** Version 2 is created; version 1 remains in history as superseded; reuse as current is denied; supersession event recorded.
- **Evidence reference:** demo/govstack-document-management/evidence/document-access-report.json#DOC-ACTION-011
- **Product/version tested:** none — no supplier product tested
- **Method:** synthetic
- **Outcome:** pass
- **Independence:** occ-local
- **Evaluated on:** 2026-12-22
- **Evaluator relationship:** OCC-authored deterministic synthetic decision model; not the supplier and not independent verification
- **Limitations:** Synthetic fixture and local decision logic only; no wallet, DOM, clinical, cryptographic, accessibility or trust-network validation.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-CROSS-001 — Accessible portable export of the record

- **Profile:** cross-profile
- **Patient need:** A family moving country needs a complete machine-readable copy of the child’s record, including versions and provenance, without re-entry or loss.
- **Requirement IDs:** OCC-LHR-R006
- **Mapping IDs:** none
- **Test case IDs:** none — acceptance steps are a proposed test
- **Upstream edition:** not established
- **Upstream module:** not established
- **Upstream level:** not established
- **OCC addition:** OCC requires an accessible route to view the record and request a portable machine-readable export that preserves content, versions and provenance. No located Wallet or Document Management requirement supplies this.
- **Applicability:** applicable
- **Buyer question:** Can you provide a complete machine-readable export through an accessible route, and can another implementation import it without losing versions or provenance?
- **Supplier deliverable:** An exported bundle, manifest, checksum, version/provenance proof, import report and a recorded accessible-route test.
- **Acceptance steps:** Export the synthetic record, all versions and provenance.; Import into a second implementation and compare content, versions and provenance.; Test the accessible request path and record any missing or transformed field.
- **Expected result:** A complete, documented export with versions and provenance can be imported; omissions are declared; an accessible route exists.
- **Evidence reference:** none yet
- **Product/version tested:** none — no supplier product tested
- **Method:** none
- **Outcome:** pending
- **Independence:** unknown
- **Evaluated on:** not evaluated
- **Evaluator relationship:** not evaluated
- **Limitations:** No phase 2 or 3 test case exists. These acceptance steps are a proposed test, not an observed result.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

### OCC-PROC-CROSS-002 — Replacing a supplier without losing record continuity

- **Profile:** cross-profile
- **Patient need:** A clinic must be able to replace a supplier while preserving the record, corrections, grants and outstanding care actions.
- **Requirement IDs:** OCC-PATIENT-R010, OCC-LHR-R006
- **Mapping IDs:** none
- **Test case IDs:** none — acceptance steps are a proposed test
- **Upstream edition:** not established
- **Upstream module:** not established
- **Upstream level:** not established
- **OCC addition:** OCC requires replacement continuity with tested rollback and reconciliation, and a portable machine-readable export. This is an OCC addition beyond the two draft GovStack profiles.
- **Applicability:** applicable
- **Buyer question:** Show a second implementation importing the record and continuing outstanding actions, and demonstrate rollback and exit.
- **Supplier deliverable:** A tested export/import, reconciliation log, rollback record, outstanding-action transfer and named exit responsibilities.
- **Acceptance steps:** Move the synthetic record to a second implementation.; Compare content, versions, provenance and outstanding actions.; Run the rollback path and record what could not be re-created.
- **Expected result:** Record and outstanding actions survive a supplier change; rollback is tested; gaps and ownership are recorded.
- **Evidence reference:** none yet
- **Product/version tested:** none — no supplier product tested
- **Method:** none
- **Outcome:** pending
- **Independence:** unknown
- **Evaluated on:** not evaluated
- **Evaluator relationship:** not evaluated
- **Limitations:** No phase 2 or 3 test case exists. These acceptance steps are a proposed test, not an observed result.
- **Known failures:** none recorded
- **Next review:** 2027-06-30
- **Qualification:** not-qualified

## Manual accessibility checks

WCAG 2.2 AA is the web baseline. Other standards are not cited as applicable until their edition and applicability are checked; leave uncertain legal or document-standard mappings for review.

| ID | Task | Candidate criteria | Status |
| --- | --- | --- | --- |
| OCC-PROC-MC-001 | Can the holder reach, read and operate the request and consent controls with a keyboard alone? | 2.1.1 Keyboard; 2.4.3 Focus Order; 2.4.7 Focus Visible | not-run |
| OCC-PROC-MC-002 | Does a screen reader announce the requester, purpose, claims, consent and outcome without relying on position or colour? | 1.3.1 Info and Relationships; 4.1.2 Name, Role, Value | not-run |
| OCC-PROC-MC-003 | After an error, is focus placed usably, is the error identified in text and is recovery possible without a pointer? | 2.4.7 Focus Visible; 3.3.1 Error Identification; 3.3.3 Error Suggestion | not-run |
| OCC-PROC-MC-004 | Can the holder authenticate without a cognitive test or memory burden and with an accessible alternative? | 2.2.2 Pause, Stop, Hide; 2.5.8 Target Size (Minimum); 3.3.8 Accessible Authentication (Minimum) | not-run |
| OCC-PROC-MC-005 | Can the person explain who asks, why, what is shared and what happens if they decline in their own words? | 3.1.5 Reading Level; 1.3.1 Info and Relationships | not-run |
| OCC-PROC-MC-006 | Does a language change update the instructions, labels, errors and document language without widening disclosure? | 3.1.1 Language of Page; 3.1.2 Language of Parts | not-run |
| OCC-PROC-MC-007 | Can a person without a QR scanner or smartphone complete the same task through an equivalent paper or assisted route? | 1.1.1 Non-text Content; 1.4.10 Reflow; 2.1.1 Keyboard | not-run |
| OCC-PROC-MC-008 | Can the holder obtain an accessible document with structure, headings, language and a readable export? | 1.1.1 Non-text Content; 1.3.1 Info and Relationships; 3.1.1 Language of Page | not-run |
| OCC-PROC-MC-009 | Can an assisted service complete the task with the same minimum-claim scope and an explicit fallback? | 1.1.1 Non-text Content; 2.4.4 Link Purpose (In Context); 3.2.2 On Input | not-run |

Scripts: [`docs/procurement/govstack-accessibility-manual-scripts.md`](../../docs/procurement/govstack-accessibility-manual-scripts.md).

## Fictional counterexample

A fictional supplier with strong maintenance signals still fails a privacy/access-control requirement. Community health is reported separately and does not produce a total score or a blanket qualification.

## Qualified suppliers

None. No supplier is qualified by this register.
