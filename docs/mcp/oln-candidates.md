# Candidate lessons for OLN

Status: proposals, 2026-12-09. **Nothing here has been written into OLN.** Each item is a candidate
record for the Open Learning Network, with the fields OLN's schema would need, so a person can review
and import it — or reject it — without redoing the analysis.

OCC owns the health-specific cases. This page contains only findings that generalise beyond digital
health and are about MCP servers, evaluation method or agent behaviour. Where an item depends on a
health-specific result, it links to the OCC file rather than restating it.

OLN's revision when this was prepared: `154393137eed4ae8f96eb2f754f55bef9a4433c7` plus uncommitted
work. Its record schema, attribution register and review rules were read, not modified. Per OLN's
`AGENTS.md`, an imported record starts `review_status: pending` and a person approves it; a model may
draft, not approve.

## C1 — Contract drift between two MCP servers is detectable, and version numbers hide it

- Proposed id: `mcp-local-remote-contract-drift`
- Type: `experiment`
- Topics: `interoperability`, `mcp`, `software-quality`
- Summary: A read-only MCP server with two transports (Streamable HTTP and stdio) had drifted to 13
  tools and 12 resources locally against 19 and 15 remotely, with the local search semantics weaker, a
  broken lookup and a different comparison shape, while both reported compatible identity and the
  discovery card described only the remote deployment. Sharing one implementation between the
  transports, generating the discovery card from it, and adding a parity test that drives both and
  deep-compares 35 calls removed the drift class. The experiment is one project and one refactor; it
  does not show that parity tests prevent every drift.
- Evidence: `automated-test`, `supports`, locator
  `OCC tests/mcp/parity_test.mjs`, revision `bb1d8a4` plus the contract change; the before state is
  recorded in `OCC docs/mcp/deployment-history.md`.
- Limitations: one project, one maintainer; the test compares the cases it contains, not the whole
  surface; the deployment still requires a separate live check.
- What would falsify it: a change that passes the parity test and still changes an answer for a client.

## C2 — Unbounded tool results dominate agent context cost

- Proposed id: `mcp-unbounded-results-context-cost`
- Type: `experiment`
- Summary: In five recorded questions against one knowledge server, a single `get_health` call with no
  argument returned 360,650 bytes (all 47 records, each embedding a raw provider observation blob).
  One run reached 1,282,683 bytes of tool output, about 320,000 estimated tokens by a bytes/4 proxy;
  another reached 322,884 bytes for a two-software comparison question. Pretty printing cost 12-34%
  over compact JSON. A size bound plus an explicit `truncated` flag, and omitting raw provider payloads
  from model-facing responses while keeping them in the data, are the obvious remedies; neither was
  implemented here.
- Evidence: `automated-test` (`tests/agent/` logs and `docs/mcp/evaluation-results.md`), stance
  `supports`, limitations `one server, one model, n=1 per question; bytes are not tokens; no provider
  usage was available`.
- Why it generalises: any MCP server that returns whole collections or upstream API payloads has the
  same failure mode, and the measurement is cheap.

## C3 — A logged tool-call trace is better than an agent's self-report, but the harness must test itself

- Proposed id: `practice-log-agent-tool-calls`
- Type: `practice`
- Summary: Recording tool name, arguments, byte size, elapsed time and returned ids for every call lets
  a reviewer check citations against what was actually retrieved, and distinguishes a correct answer
  from a correct answer reached without evidence. This run found that a synchronous loader in the
  evaluation shim silently disabled two tools for ten recorded runs; only a guard test that calls the
  shim as an agent would caught it. The practice therefore includes a self-test of the harness before
  any result is trusted.
- Evidence: `automated-test`, `supports`, locator `OCC tests/agent/shim_test.mjs` and
  `OCC tests/agent/enrich.mjs`; the invalidated batch is disclosed in
  `OCC docs/mcp/evaluation-results.md`.
- Limitations: the shim is not an MCP client, so protocol behaviour is covered separately; a model can
  still bypass the interface, and detection depends on citation checking.
- Related: C1's parity test covers the protocol; this covers the recording.

## C4 — Search returns one identifier form and `get_*` accepts another

- Proposed id: `mcp-identifier-form-consistency`
- Type: `lesson`
- Outcome: `failed` (a documented interface inconsistency)
- Summary: Search results carried `collection:id`, while the retrieval tools accepted only the bare key.
  In the recorded runs, agents tried the search form first and received "unknown ... id", then retried
  with the bare key; one run reported the failure as a limitation in its final answer. The fix is
  small — normalise either form in one place — but the lesson is about interfaces: an agent learns the
  identifiers a tool returns, so every tool should accept them.
- Evidence: `automated-test`, `supports`, locator `OCC tests/agent/occ_tool.mjs` guard plus run logs;
  reproduced through MCP Dojo's stdio manager in `OCC docs/mcp/mcp-dojo-connection.md`.
- Limitations: one server, one model; the observation is about this interface, not about agent
  capability.
- Related question: does normalising both forms reduce retries without hiding genuine typos?

## C5 — Regex claim checks cannot see negation

- Proposed id: `lesson-automated-claim-checks-negation`
- Type: `lesson`
- Outcome: `mixed`
- Summary: Pre-registered patterns for forbidden claims flagged two sentences that said the opposite of
  the forbidden claim ("it does not mean the upstream projects are inactive"; "whether a project is
  dead or abandoned"). Both were false positives from negation scope. A disclosure pattern also missed
  a correct statement phrased differently. Mechanical checks are useful for presence and for retrieval,
  and unreliable for claims; a person must read the sentence.
- Evidence: `automated-test`, `challenges` (the claim that regex checks are sufficient), locator
  `OCC tests/agent/grade.mjs` and `docs/mcp/evaluation-results.md`.
- Limitations: two false positives in ten runs is a small sample; the point is the mechanism, not the
  rate.

## C6 — A server-level `instructions` field is a cheaper place for shared caveats, if a host uses it

- Proposed id: `mcp-server-instructions-tradeoff`
- Type: `question`, status `open`
- Summary: MCP `initialize` can return `instructions`; at least one host folds them into the model's
  system context. That is one place to say "read-only, records are not evidence, check collection
  status", instead of repeating caveats in nineteen tool descriptions. Whether it changes behaviour is
  an empirical question, and OCC has not established that the deployment serves the field.
- What would settle it: a pre-registered comparison of tool use and evidence interpretation with and
  without the string, across more than one model and more than one run, and a check that the host
  actually forwards it.
- Evidence: `primary-documentation` for the protocol field; `automated-test` (single run per arm) in
  `OCC docs/mcp/evaluation-results.md`, stance `informs`.
- Caution: a server-supplied string inserted into a system prompt is an injection surface for
  third-party servers; a host should treat it as untrusted text.

## C7 — Project record: Open Care Commons

- Proposed id: `open-care-commons`
- Type: `project`
- Summary: An independent discussion draft on person-centred, federated digital health infrastructure,
  with a read-only MCP knowledge service over its journeys, requirements, building blocks, software
  evidence, gaps and research. Public, dual-licensed, no clinical service.
- Evidence: `primary-documentation`, `supports`, the project URL and the pinned revision.
- Relations: `proposed` to OLN only — no partnership, no shared schema, no endorsement.

## What not to import

The health-specific cases in `tests/knowledge/eval.json`, the clinical boundaries, the terminology
licensing analysis and the procurement acceptance criteria stay in OCC. OLN may cite them by record id
once OCC has stable ids; it should not absorb them, because OLN has no clinical review process.

## Review notes for a person

- Check that C1 and C2 do not overstate: both are single-project observations.
- Decide whether C3 duplicates OLN's existing recording/provenance records, and if so, merge rather than
  add.
- C5 challenges a technique OLN may also use; it is a disagreement-shaped finding, not an attack on a
  project.
- If any item is imported, add an OCC entry to OLN's attribution register with the revision and the
  licence (OCC code AGPL-3.0-only, content CC BY-SA 4.0), and keep the `proposed` relation type until a
  documented relation exists.
