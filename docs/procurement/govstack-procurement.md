# GovStack procurement evidence: Wallet and Document Management

Status: draft, 2026-12-22. Technical guidance for the two healthcare profiles, not legal advice,
not a product qualification and not a conformance result.

The structured source is [`data/govstack-procurement.json`](../../data/govstack-procurement.json).
It generates the readable table on [`adoption.html#govstack-procurement-evidence`](../../adoption.html#govstack-procurement-evidence)
and the portable [Markdown export](../../demo/govstack-procurement/procurement-evidence.md). Both
come from the same rows, so IDs and outcomes must agree.

## How to read a row

Each row contains a requirement and patient need, the upstream edition/module/level and the OCC
addition, the applicability and buyer question, a supplier deliverable, acceptance steps and the
expected result. The evidence state has **separate** fields:

- **method** — `synthetic`, `supplier-provided`, `local`, `independent-reproduction`, `manual-review`
  or `none`;
- **outcome** — `pending`, `pass`, `fail`, `inconclusive` or `justified-non-applicability`;
- **independence** — `occ-local`, `supplier-self`, `independent` or `unknown`.

Only a matching pair makes sense: a synthetic local model is `occ-local`, a supplier assertion is
`supplier-self`, an independent reproduction is `independent`, and no evidence is `unknown`.
A synthetic model pass is evidence about the model, not evidence that a supplier's product works.
A supplier-provided assertion is not a pass until the buyer has verified it. Missing evidence stays
pending; a known failure cannot be hidden under a pass.

The `evidence_reference` is the URL or repository path to the actual observation. It is not a
substitute for the acceptance steps. `product_version_tested` is null when no supplier product was
tested; all rows here have null because no supplier product was tested. The date, evaluator
relationship, limitations and next review are explicit. Draft Wallet and Document Management
previews cannot be certified by this register.

## Priority and aggregation

**There is no total score, ranking or blanket qualification.** Procurement priority is a buyer
decision and is not assigned here. A high score or a popular catalogue listing does not offset a
failed privacy, safety or accessibility gate.

Community Health is a maintenance/governance signal from the software catalogue. It is kept
separate from requirement evidence and cannot offset a privacy or access-control failure. The
fictional counterexample in the register says exactly that: strong community health and a failed
privacy/access-control check still means **not qualified**.

## Examples and open evidence

The seven rows cover:

1. minimum disclosure (Wallet);
2. offline freshness (Wallet);
3. expired guardian authority and age transition (Wallet);
4. access to one certificate, not the clinical record (Document Management);
5. corrections with version history and supersession (Document Management);
6. accessible portable export of the record (both profiles);
7. replacing a supplier without losing record continuity (both profiles).

Rows 1–5 trace to phase 2/3 test case IDs and the candidate mapping rows. Rows 6–7 have no
phase 2/3 executed test case yet; their acceptance steps are a proposed test and their outcome is
`pending`. The only pass outcomes are from the local synthetic decision models and explicitly say
so in the limitations. No row is an independent reproduction, a supplier assessment or a
conformance result. No supplier is qualified.

The verification commands are:

```zsh
python3 tools/govstack_procurement.py --check
python3 -m unittest tests.evidence.test_govstack_procurement -v
python3 tools/govstack_wallet_experiment.py --check
python3 tools/govstack_document_experiment.py --check
```

## Accessibility manual checks

Nine manual scripts live in
[`docs/procurement/govstack-accessibility-manual-scripts.md`](govstack-accessibility-manual-scripts.md).
They cover keyboard and screen-reader disclosure, focus and error recovery, accessible
authentication, plain language, translated instructions, alternatives to QR/smartphones,
accessible downloadable documents and an assisted route with equivalent privacy. All are
**not run**. WCAG 2.2 Level AA is the web baseline; the criteria listed are candidate checks,
not verified results. Other standards need their edition and applicability checked before being
cited; uncertain legal or document-standard mappings are left for review. The unrelated
navigation manual checks in issue #173 are not complete and are not marked complete here.

## Limitations

The register extends existing OCC procurement and evidence guidance; it does not replace it.
It is not legal advice, a purchasing decision, a security or clinical assessment, or evidence that
any draft extension or supplier is conformant. It uses no real medical document, invents no
retention period and does not claim accessibility validation.
