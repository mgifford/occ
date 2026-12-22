# Wallet manual checks — not executed

Status: **not run**. These are draft manual scripts for a future wallet or assisted-service
evaluation. Automated checks, a synthetic simulation or a passing test cannot mark these complete.
Record the participant or role, date, browser and assistive-technology versions, observed outcome,
failures and limitations. A failed or inconclusive check stays failed or inconclusive.

Use synthetic data only. Do not use real patient credentials or full clinical histories. Follow the
task and record the barrier in terms of what the person could not do. Relate checks to
`OCC-GOVSTACK-WALLET-R001` and the candidate checks in
[`docs/upstream/govstack-mappings.md`](../upstream/govstack-mappings.md).

## 1. Keyboard-only disclosure

**Setup:** a synthetic vaccination-status credential with several claims and a verifier request for
`vaccination_status` only.

1. Without a pointer, start the presentation flow. Traverse every control with Tab and Shift+Tab.
2. Confirm that the credential, requester, purpose, requested claim(s) and what will be disclosed are
   visible before consent. Activate consent and cancel using the keyboard.
3. If a QR code is shown, confirm that the same information and a non-QR alternative are reachable
   by keyboard.
4. Return to the start and confirm the focus order is logical, focus is visible and focus is not
   trapped. Compare focus after an error.

**Pass when:** the holder can find the claim list, give or decline consent, and choose an equivalent
route by keyboard alone; no extra claim is disclosed after the deny path.

**Record:** every step completed, focus position after each transition, visible focus evidence,
browser and OS, and any keyboard trap or inaccessible state.

## 2. Screen-reader disclosure

**Setup:** VoiceOver with Safari on macOS and NVDA with Firefox on Windows, or another recorded
assistive technology. Use the same synthetic request as script 1.

1. Apply a screen reader and navigate by headings, landmarks, forms and buttons.
2. Have the reader announce the requester, purpose, credential, exact requested claims and the
   disclose/deny controls. Check that a status message such as “unknown” is announced.
3. Trigger an unknown or unavailable status result. Confirm that the message says the result is
   unknown, offers the assisted route and does not say the person is excluded from care or school.
4. Check that an error identifies the field and says how to recover. Check that any live region is
   announced once and is not a repeating alert.

**Pass when:** the information and consequence of consent are available non-visually, and the
unknown/denied states are understandable without relying on colour or position.

**Record:** screen reader and version, browser, exact announcement (or a faithful note that the item
could not be announced), and any inaccessible control or silent status change.

## 3. Understandable disclosure

**Setup:** a holder reads the synthetic request before consent.

1. Ask the person to say in their own words: who is asking, for which purpose, which claim is
   requested, what will be shared, what will not be shared, and what happens if they decline.
2. Check the words for unnecessary acronyms and jargon. Confirm that a “vaccination status” or
   “minimum disclosure” label is explained in plain language.
3. Check that the unknown-result message explains the assisted route without implying the person is
   barred from care or school.
4. Ask the person to find the way to decline and the assisted route.

**Pass when:** the person can make an informed decision without a researcher explaining the screen
and can find a safe way to stop. Record comprehension in the person's own words rather than only a
yes/no.

**Record:** the task, paraphrase, points of confusion, missing context and any language barrier. If a
participant is not available, leave this check pending; do not substitute staff opinion for it.

## 4. Language change

**Setup:** the synthetic request with at least a translated interface or translated instructions.
Use a language the participant reads comfortably.

1. Switch language before starting and again during the request if the interface allows it.
2. Check that headings, claim names, purpose, consent, errors, unknown-result explanation and the
   assisted-route text are translated. Check dates, numbers and currency-like status formatting.
3. Have a screen reader announce the changed language. Check that the page `lang` value and the
   translated labels match.
4. Confirm that a translated label does not silently change the requested claim or widen the
   disclosure.

**Pass when:** the holder can understand and give or refuse consent in the selected language, and
the same minimum claim is disclosed. A partly translated page is not a pass.

**Record:** locale, translator or review relation, strings left untranslated, reading level concerns
and screen reader language evidence. Do not claim a translation is reviewed because it is present.

## 5. Assisted and paper service

**Setup:** a person who has no smartphone or QR scanner, or cannot use the screen route. Provide a
scripted human-assisted or paper route using synthetic data.

1. Ask the assistant to explain what the verifier wants and what will be shared. Confirm that the
   assistant asks only for `vaccination_status` and does not read the longitudinal record.
2. Check that the assistant can record consent, the authority period (guardian or young person),
   the claim disclosed, the timestamp and a contact for correction. Check that no extra clinical
   information is written into a paper form or log.
3. Ask for the assisted route after an unknown status or unavailable service. Confirm that the
   person is not automatically excluded from care or school and is given a route to a human
   decision.
4. Check what is different for a person without identity documents or a phone. The same privacy
   constraint still applies: only the minimum claim is shared.

**Pass when:** the paper or assisted route can complete the task with the same minimum disclosure,
authority check and explicit unknown outcome as the digital path. Completion by the assistant is
not evidence that the person's access needs were met; the person's task success and comprehension
must be recorded.

**Record:** route used, who assisted, what the person was asked to do, what was written down, whether
the person could decline, how the record is corrected, and any additional disclosure.

## Reporting

For each script record: date, evaluator relationship, participant/role (never a real patient
identifier), assistive technology or service details, task completion, barrier, severity, evidence
file, limitation and next action. Do not mark a script passed from an automated result or from a
simulated decision. Until these are run, the wallet profile makes no accessibility claim and gap
G28 remains open.
