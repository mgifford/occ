# Demonstration library: three worked examples

Three annotated examples of how an agent can use OCC knowledge for architecture, procurement and patient
experience questions. Each has a text alternative so a person can learn the same thing without invoking
a model.

## What these are, precisely

| Label | Meaning |
|---|---|
| **Executed run** | A model actually made these tool calls on the recorded date. The call sequence and measurements are from the run log. The prose below is a reviewed excerpt, not a verbatim transcript of the whole answer. |
| **Reconstructed demonstration** | A narrative built from an executed run after the fact. This is the label for all three. The agent did not know it was producing teaching material. |
| **Text alternative** | A step-by-step path a person can follow with the same tools or with the published pages. No model required. |
| **Not an MCP Dojo recording** | No MCP Dojo recording exists for these runs. MCP Dojo could not be driven live in this environment (no Anthropic key, no local app), so the interaction was recorded through `tests/agent/occ_tool.mjs` instead. Do not describe these as MCP Dojo sessions. |

Common provenance for all three:

- OCC revision `bb1d8a4f83500dc71c8f898d3cdf0198bd002247` plus the working-tree contract change;
  snapshot `2026-12-09`, fingerprint `b421ef612366`; server `occ-knowledge` 0.3.0.
- Model `deepseek-account/deepseek-flash` (DeepSeek-V4.1-Flash), one run per question, n=1.
- Raw runs are in `local/agent-runs/` and are **not published**. The digests below identify the reviewed
  copies that stay private.
- Review status: checked against `tests/agent/questions.json` by an AI agent; **no human domain-expert
  review** and no clinical review. Excerpts were checked for credentials, personal data, local paths and
  prompt text before inclusion.
- These examples show how OCC knowledge is used. They do not show that the answers are clinically,
  legally or commercially correct, and nothing here is a conformance or procurement finding.

---

## Demonstration A — Architecture

**Executed run.** Run `a2-arch-complement`, 16 tool calls, 115,781 bytes returned, 0 failed calls.
Answer digest `9ee222e3…f7fbf4c7` (8,942 bytes); call-log digest `7f2e8e5a…61bd8a8086`.

### The question

> How do openEHR, FHIR and SNOMED CT complement one another in OCC? Explain what each is responsible for,
> where the boundaries are, and what OCC does not claim.

### What the agent did

| # | Call | Why |
|---|---|---|
| 1 | `search("openEHR FHIR SNOMED CT complement terminology")` | Find the relevant layer |
| 2-5 | `get_block` for `terminology`, `mapping`, `exchange`, `lhr` | Read the four block contracts |
| 6 | `get_gap("G03")` | Shared semantic mapping gap |
| 7-8 | `get_evidence("blocks:terminology")`, `get_evidence("gaps:G03")` | Linked research and limits |
| 9-10 | `get_block("models")`, `get_gap("G11")` | Model repository and terminology access gap |
| 11-13 | `get_requirement` for `OCC-MAPPING-R001`, `OCC-TERMINOLOGY-R002`; `get_research("interoperability-outcomes")` | Normative statements and counterevidence |
| 14 | `get_journey("managing-a-referral")` | A concrete failure path |
| 15-16 | A second search plus `get_gap("G07")` | Assurance and evidence registry |

### What it found

- `blocks:lhr` is `origin: openEHR`, status `required-foundation`; its acceptance test says "Do not
  replace openEHR with a different clinical architecture".
- `blocks:exchange` makes FHIR the boundary: approved information moves across systems while "the OCC
  authoritative clinical foundation remains openEHR".
- `blocks:terminology` puts SNOMED CT codes and bindings in the records and models; terminology content
  is licensed separately from software.
- `blocks:mapping` is OCC's own contribution: a mapping is a clinical and technical artefact, and
  `OCC-MAPPING-R001` refuses equivalence claims without test evidence.
- `get_evidence("gaps:G03")` returned the linked research with limitations and review status, which the
  answer carried forward instead of quoting findings as settled.

### What it did not establish

- It did not cite `requirements:OCC-LHR-R001`, the central foundation requirement. It cited four blocks
  and three other requirements, but the requirement layer was skipped. The mechanical recall score was
  5/6 for this reason.
- It is a description of OCC's draft position, not evidence that the architecture works, is safe or is
  implemented anywhere.

### Text alternative (no model)

1. Open <https://mgifford.github.io/occ/architecture.html> and read the openEHR, FHIR and terminology
   sections.
2. Read `docs/adr/0001-openehr-foundation.md`, `0002-fhir-boundary.md` and
   `docs/adr/0004-block-classification.md`.
3. Read `data/blocks.json` entries `lhr`, `exchange`, `terminology`, `models`, `mapping`; note each
   `origin`, `status` and `capability_contract`.
4. Read `requirements:OCC-LHR-R001`, `OCC-EXCHANGE-R001`, `OCC-EXCHANGE-R002`,
   `OCC-TERMINOLOGY-R002` and `OCC-MAPPING-R001` in `data/requirements.json`.
5. Read `docs/research/terminology-licensing.md` for why content licensing is not software licensing.
6. Ask yourself the question again and write the boundary in one sentence per layer.

### What to notice for evaluation

The agent chose the right blocks and the right requirements *most* of the time, and it stopped short of
the foundation requirement. If a reader only saw the final answer, they would not know that gap existed.
That is why retrieval recall is measured separately from prose quality.

---

## Demonstration B — Procurement

**Executed run.** Run `a2-proc-terminology`, 18 tool calls, 196,485 bytes returned, 0 failed calls.
Answer digest `53a677af…479def68` (23,941 bytes); call-log digest `24be07d3…634d1f06`.

### The question

> A regional health system is considering replacing its terminology service. What evidence would be
> needed before that replacement could be procured? Identify applicable OCC requirements, candidate
> components, licensing considerations, unresolved gaps and acceptance tests.

### What the agent did

It began with `search("terminology service replacement")`, then read `blocks:terminology`,
`list_requirements(block_id="terminology")`, both candidate software records, `gaps:G11` (terminology
access and portability), a journey about clinical meaning across institutions, and then searched for
exit and portability evidence. It read `gaps:G09` (procurement) and `G07` (assurance), pulled research
via `get_evidence("terminology")`, ran `compare_software(["snowstorm","open-concept-lab"])`, and checked
`get_collection_status`.

Requirements came before products. That ordering is the thing the case was designed to test.

### What it found

- Three terminology requirements, including `OCC-TERMINOLOGY-R001`: content licensing verified per
  edition and territory before deployment; restricted content not redistributed.
- Two candidates, both `documented-implementation`, neither with an executed OCC conformance test.
  Snowstorm is Apache-2.0 "which covers the software, not SNOMED CT content or national editions";
  Open Concept Lab is MPL-2.0 and says imported content keeps its own licence.
- `gaps:G11` is an implementation prerequisite, and its proof standard is that two candidate services
  are compared on the same authorized edition and value sets, "or the comparison is documented as
  inconclusive".
- `get_collection_status` showed that software evidence is partial, so the absence of a capability is not
  evidence of its absence.
- The answer proposed acceptance tests for lookup, validate-code, expansion, historical bindings,
  outage fallback, migration and exit.

### What it did not establish

- No candidate was assessed. The answer proposes tests; it does not execute them and does not recommend a
  supplier.
- It could not answer several procurement questions that OCC does not record: the region's licensed
  edition and territory, the approved value-set inventory, cost and support terms, and the incumbent's
  stored display terms.
- The mechanical score was 83.3, the lowest of the corrected runs, because two pre-registered
  disclosure patterns did not match. One was a false negative: the answer has a section titled
  "Licensing: content is separate from software". This is a grader limitation, described in
  `evaluation-results.md`, not a defect in the answer.

### Text alternative (no model)

1. Read `docs/procurement/guidance.md` and `docs/procurement/patient-criteria.md`.
2. Read `blocks.terminology` in `data/blocks.json`; note the minimum, optional and governance tiers.
3. Read `OCC-TERMINOLOGY-R001` to `R003` in `data/requirements.json`.
4. Read `gaps.G11` and `gaps.G09` in `data/gaps.json`. A gap is not evidence that no solution exists.
5. Read the `snowstorm` and `open-concept-lab` records in `data/software.json`. Compare `licensing`,
   `implementations[].coverage`, `review.status` and `standards`. Coverage is not assessment evidence.
6. Read `docs/research/terminology-licensing.md` and the licence backlog.
7. Check `api/collection-status.json` before concluding anything from missing observations.
8. Write the acceptance tests: what would be run, on which edition, against which value sets, and what
   result would be a failure.

---

## Demonstration C — Patient experience

**Executed run.** Run `a2-patient-referral`, 15 tool calls, 52,648 bytes returned, 2 failed calls (both
the same identifier-format error). Answer digest `f244bc9e…d9a89165` (14,459 bytes); call-log digest
`abdd72be…ce7e4801`.

### The question

> Why can a referral fail even when the information exchange was technically successful? Use OCC's
> patient journeys and research evidence, and say what remains unproven.

### What the agent did

It tried `get_journey("journeys:managing-a-referral")` and failed, tried again with the same argument and
failed again, then listed journeys, then used the bare key successfully. It read
`research:closed-loop-clinical-care`, the evidence linked to the journey, the referral gaps (`G16`,
`G18`, `G03`), the patient-facing requirement `OCC-PATIENT-R004`, the `workflow` and `exchange` blocks,
and `OCC-PATIENT-R003`, which requires an accountable owner and traceable status.

Note the two failed calls. They are not noise to hide: they are the most common interface friction in the
whole dataset, and a demonstration that hides them would misrepresent how the agent reached the answer.

### What it found

- `journeys:managing-a-referral` is about a parent referred to a paediatric specialist: "No
  acknowledgement, no named owner, and no way to see whether the referral is waiting, accepted or lost."
  Its status is "Proposed. OCC has not researched this person or tested this journey."
- `blocks:exchange` is a transport and fidelity contract; nothing in it requires acknowledgement.
  `blocks:workflow` and `OCC-PATIENT-R003` carry accountability.
- `research:closed-loop-clinical-care` reports that availability of a result does not establish review or
  follow-up, with recorded limits ("Synthesis, not a single controlled study") and counterevidence
  ("Immediate access is valued by many patients").
- `research:interoperability-outcomes` records that exchange benefits are "conditional, inconsistent and
  sometimes inconclusive", and explicitly counterbalances the assumption that independent systems are
  better than single-vendor ones.
- The answer's "What remains unproven" section names the missing failure rate, the absence of a causal
  estimate, the untested design fix, and the fact that most cited research is `review_status: proposed`.

### What it did not establish

- That referral failure rates are high or low. No OCC record measures them.
- That traceable status reduces harm. The causal chain is a design hypothesis.
- That the citations are clinically sufficient. They are a synthesis with recorded limits, mostly not
  independently verified.

### Text alternative (no model)

1. Open `journeys.html` and find "Waiting to hear about a referral". Read the scenario, barriers, failure
   handling and status.
2. Read `research.closed-loop-clinical-care` and `research.interoperability-outcomes` in
   `data/research.json`, including `limitations`, `counterevidence` and `review_status`.
3. Read `gaps.G15`, `G16`, `G18` and `G03`.
4. Read `OCC-PATIENT-R002`, `R003` and `R004` in `data/requirements.json`.
5. Compare what the journey promises with what the research supports, and list what would have to be
   measured.

---

## Recording status and privacy review

- **No MCP Dojo recording is published, and none exists for these runs.** Creating one requires a local
  MCP Dojo; hosting a raw log is a separate publication decision.
- The raw runs stay in the gitignored `local/` directory: private by default, reviewed before any use.
- The excerpts above are rewrites that quote OCC's own public data and paraphrase the model's prose. They
  exclude the system prompt, the tool list, any absolute path and any model thinking.
- What was checked before writing this page: no credentials, no personal data, no patient identifiers, no
  private or unpublished OCC material, no third-party copyrighted text and no implication that Dan
  Goodwin or MCP Dojo reviewed these runs.
- What was **not** checked: whether the answers are correct, complete or safe. That is the outstanding
  level-8 review.

## What a reviewer should do with these

1. Reproduce one text alternative yourself and see whether the final self-explanation matches.
2. Compare the mechanical score for the run with your own reading. Where they disagree, the reading wins.
3. If you publish an excerpt, keep the run id and digest, the model and date, the snapshot, and the
   statement that no human expert reviewed it.
