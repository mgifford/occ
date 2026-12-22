# GovStack profile accessibility manual scripts

Status: **not run**. Draft scripts only; none of the criteria below is verified. They connect
Wallet and Document Management tasks to candidate WCAG 2.2 Level AA checks. Use synthetic data
only. Record the participant or evaluator, date, browser, OS and assistive-technology versions,
the task outcome, any barrier and the evidence file. Do not mark a script passed from an automated
scan or a synthetic model result.

WCAG 2.2 Level AA is the web baseline: [Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/).
The criteria are candidate checks to verify, not a statement that they have passed. Other
standards (for example a PDF/UA edition or a jurisdiction's accessibility regulation) need their
edition and applicability checked before citation; leave uncertain mappings for review. Do not
mark the unrelated navigation checks in issue #173 complete.

<a id="occ-proc-mc-001"></a>

## OCC-PROC-MC-001 — Keyboard-only disclosure

**Task.** A holder receives a school's request for only `vaccination_status`, reviews it and
consents or declines without a pointer.

1. From the start screen, use Tab and Shift+Tab through the requester, purpose, claims, consent,
   decline and assisted-route controls. Do not use a pointer.
2. Activate consent and a cancel/decline path with Enter or Space. Reach the status/error
   message and return to the control.
3. Check that focus is visible and follows a logical order, with no keyboard trap and no hidden
   claim disclosed on the decline path.

**Candidate criteria.** 2.1.1 Keyboard; 2.4.3 Focus Order; 2.4.7 Focus Visible. **Record:** tab
sequence, focus after each transition, screenshot/screen recording and any failed step.

<a id="occ-proc-mc-002"></a>

## OCC-PROC-MC-002 — Screen-reader disclosure

**Task.** A screen-reader user decides whether to share the minimum vaccination-status claim.

1. With VoiceOver with Safari on macOS, NVDA with Firefox on Windows, or another recorded
   assistive technology, navigate by heading, landmark, form and button.
2. Have the reader announce the requester, purpose, exact requested claims, what is not shared
   and the consent/decline controls.
3. Trigger an expired, revoked or unknown result. Confirm the announcement says "unknown" where
   appropriate and offers the assisted route without saying the person is excluded from care or
   school.
4. Confirm errors are announced, identify the field and give a way to recover; do not use colour,
   sound or position alone.

**Candidate criteria.** 1.3.1 Info and Relationships; 1.4.1 Use of Colour; 4.1.2 Name, Role,
Value; 4.1.3 Status Messages. **Record:** reader and browser versions, exact announcement or a
faithful note, and barriers.

<a id="occ-proc-mc-003"></a>

## OCC-PROC-MC-003 — Focus and error recovery

**Task.** A holder makes a mistake in the consent or document request and recovers without losing
their place.

1. Trigger a validation error (for example a missing claim or unavailable status) by keyboard.
2. Check that focus moves to the error or a linked field, that the error is described in text, and
   that the previous answer is retained where safe.
3. Confirm the flow can continue by the assisted route without re-entering the whole request.

**Candidate criteria.** 2.4.3 Focus Order; 2.4.7 Focus Visible; 3.3.1 Error Identification;
3.3.3 Error Suggestion. **Record:** focus position before and after the error, the message text
and the recovery steps.

<a id="occ-proc-mc-004"></a>

## OCC-PROC-MC-004 — Accessible authentication

**Task.** A holder authenticates to view or share a vaccination credential.

1. Test with keyboard, screen reader and at least one motor or cognitive-access need.
2. Check that authentication does not require a puzzle, transcription or remembering a long code
   without an accessible alternative or paste/password-manager path.
3. Confirm a timeout warns before it expires and that the holder can resume without losing the
   request.
4. Check target size and that there is no drag-only or gesture-only requirement.

**Candidate criteria.** 1.4.4 Resize Text; 2.2.2 Pause, Stop, Hide; 2.5.8 Target Size (Minimum);
3.3.8 Accessible Authentication (Minimum). **Record:** method, timeout behaviour, alternative and
the task result. A successful login is not proof of accessibility.

<a id="occ-proc-mc-005"></a>

## OCC-PROC-MC-005 — Understandable disclosure

**Task.** A holder explains in their own words who asks, why, what is shared and what happens if
they decline.

1. Ask the person to read the synthetic request without help from the evaluator.
2. Check plain language, no unexplained jargon, a visible purpose, the exact claim and a clear
   consequence of declining.
3. Check that "unknown" and "not available" are explained and do not imply exclusion from care
   or school.

**Candidate criteria.** 1.3.1 Info and Relationships; 2.4.6 Headings and Labels; 3.1.5 Reading
Level. **Record:** the person's paraphrase, points of confusion and language barrier. If no person
is available, leave the check pending; do not substitute staff opinion.

<a id="occ-proc-mc-006"></a>

## OCC-PROC-MC-006 — Translated instructions

**Task.** A holder uses a language they read comfortably to complete the same minimum-disclosure
task.

1. Switch language before starting and again during the request where the interface allows.
2. Check that requester, purpose, claims, consent, errors, unknown-result text and assisted route
   are translated. Check dates, numbers and status labels.
3. Check the page language attribute and that a screen reader changes voice/language.
4. Confirm a translated label cannot change the requested claim or widen disclosure.

**Candidate criteria.** 3.1.1 Language of Page; 3.1.2 Language of Parts; 1.4.4 Resize Text.
**Record:** locale, translation reviewer, untranslated strings and any meaning change.

<a id="occ-proc-mc-007"></a>

## OCC-PROC-MC-007 — Alternatives to QR and smartphones

**Task.** A person with no smartphone or QR scanner completes the same verification task.

1. Remove or disable the phone/QR route. Use the paper or assisted route with synthetic data.
2. Ask the person to explain what will be shared and to confirm or decline.
3. Confirm the same minimum-claim scope, authority check and fallback are available without
   continuous internet, an app account or a QR code.
4. Check that the paper/assisted route does not display or record the full clinical history.

**Candidate criteria.** 1.1.1 Non-text Content; 1.4.10 Reflow; 2.1.1 Keyboard for any digital
step. **Record:** route used, what the person could do, what was written down and any extra
disclosure. A channel choice in a simulation does not pass this script.

<a id="occ-proc-mc-008"></a>

## OCC-PROC-MC-008 — Accessible downloadable documents

**Task.** A holder or authorised requester obtains a certificate or record export as a document.

1. Obtain the export through an accessible route using synthetic data.
2. Check heading structure, reading order, table headers, language, alt text, contrast and
   reflow when opened on a narrow viewport and at 200% zoom.
3. Check the document is not an image-only scan and has a readable HTML or structured export where
   one is offered.
4. Confirm a checksum and version are available without requiring colour or visual inspection
   alone.

**Candidate criteria.** 1.1.1 Non-text Content; 1.3.1 Info and Relationships; 1.4.4 Resize Text;
3.1.1 Language of Page. **Record:** file type, test tools/versions and every failed check. PDF/UA
or another document-standard mapping is not cited until its edition and applicability are confirmed.

<a id="occ-proc-mc-009"></a>

## OCC-PROC-MC-009 — Assisted route with equivalent privacy

**Task.** A person who cannot use the screen route gets the same outcome from an assisted service.

1. Ask the assistant to explain who wants what and why. Confirm only `vaccination_status` is
   requested and no longitudinal record is read.
2. Confirm consent, authority period (guardian or young person), claim, timestamp and correction
   contact are recorded without clinical payload.
3. Ask for the assisted route after an unknown result. Check the person is not automatically
   excluded from care or school and is offered a human decision.
4. Ask the assistant to complete the same task for a person without identity documents or a
   phone. The same minimum-claim constraint still applies.

**Candidate criteria.** 1.1.1 Non-text Content; 2.4.4 Link Purpose (In Context); 3.2.2 On Input.
**Record:** route, assistant relationship, what the person was asked to do, what was written,
whether they could decline and any additional disclosure.

## Reporting

Use the existing procurement evidence row for the task. Record for each script: date, evaluator
relationship, participant/role (never a real patient identifier), assistive technology or service
details, task completion, barrier, severity, evidence file, limitation and next action. An
unrun check stays `not run`; a failure is not cured by a high score elsewhere. The automated page
checks and synthetic decision reports in this repository do not satisfy any script here.
