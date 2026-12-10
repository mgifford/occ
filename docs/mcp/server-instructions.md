# Proposed server instructions (not served)

Status: proposal, 2026-12-09. **OCC does not return this string today.** The deployed Worker does not,
so the discovery card does not claim it. One experiment tested it without shipping it.

## The text

Held as the single authoritative draft in `workers/occ-mcp/src/service.js` (`INSTRUCTIONS`):

> Read-only OCC knowledge service. OCC is an independent discussion draft, not a clinical service, not
> clinical decision support and not an official initiative of any organization it references. Search
> first, then retrieve a record. Distinguish a retrieved record from evidence about the world: catalogue
> inclusion is not endorsement, certification, accessibility or conformance; a software licence is not
> clinical fitness; a Community Health score is a heuristic; a DPG, OHS or GovStack listing is not a
> compliance assessment; research review status does not verify every claim. Call get_collection_status
> before concluding anything about incomplete, stale or missing software evidence. Retrieve limitations,
> counterevidence and revision dates before drawing a conclusion. Never invent OCC ids, requirements,
> versions or dates. No patient data; do not use this service for diagnosis, medication or treatment
> decisions.

917 characters. It is short on purpose: if a host folds it into a system prompt, it costs about 230
tokens by a bytes/4 estimate, against repeating the same caveats in nineteen tool descriptions on every
request.

## Why it is not served yet

MCP `initialize` may return `instructions`, and at least one client folds them into the model's context
(MCP Dojo does; see `mcp-dojo-review.md` section 3.9). Serving it is therefore a real capability claim.

OCC's rule for discovery metadata is that it describes **observed deployment capability**, not intended
capability (`docs/mcp/contract.md` section 5). The deployed Worker returns protocol version, capabilities
and server info only. If the card advertised `instructions: true`, the card would be describing something
the deployment does not do, and the live check would have to either fail or start excusing claims.

So the order is fixed: serve it from both transports, deploy, verify with `check_live.py`, then publish
the card. Not the other way round.

## What the experiment showed

The string was shown to the `tools-instructions` arm of the agent evaluation as the text a host would
insert (one model, one run per question, five questions). Result, against the tools-only arm:

| | tools | tools + instructions |
|---|---:|---:|
| Median calls | 16 | 20 |
| Median bytes returned | 196,485 | 201,811 |
| Median checklist score | 91.7 | 91.7 |
| Architecture retrieval recall | 5/6 | 4/6 |

No consistent improvement. Community Health was cheaper in bytes (969,107 vs 1,282,683) but used more
calls; procurement was slightly more expensive. The caveats it adds were mostly already present in the
answers because the agents read limitations from the records.

That is **not** evidence that server instructions are useless. It is evidence that one run per cell
cannot show an effect, and that this text did not fix the one interface problem that dominated the
failures (the `collection:id` argument convention). Do not ship on this evidence.

## How to serve it, if it is adopted

1. Return `instructions: INSTRUCTIONS` from `initialize` in **both** transports
   (`workers/occ-mcp/src/index.js` and `tools/occ_mcp_host.mjs`). One implementation, one string.
2. Add the assertion back to `tests/mcp/parity_test.mjs`: the two transports must return the same
   `instructions`, and it must be non-empty.
3. Regenerate the card with `node tools/mcp_card.mjs`, which will then include
   `capabilities.instructions: true` and the text.
4. Deploy the Worker. Run `python3 tools/check_live.py` and confirm the deployment returns the field and
   the published card matches.
5. Re-run at least the Community Health and software questions with 3+ runs per arm and a second model,
   and record whether calls and bytes fall without a loss of disclosures.

## The risk to state explicitly

`initialize.instructions` is server-supplied text inserted into a model's context. For OCC's own server
that is fine — OCC controls the text and has no incentive to inject. For a client that inspects arbitrary
servers, it is an injection surface, and a host should treat it as untrusted data with delimiters and
provenance. MCP Dojo labels the section and shows it read-only; that is presentation, not a security
boundary. OCC should not describe the field as safe for third parties.

## Alternatives considered

- **Put the caveats in every tool description.** Expensive on every request, and it changes nineteen
  strings rather than one; no evidence that repetition improves behaviour.
- **Put them in the discovery card's `description`.** Read by humans and crawlers, not by the model at
  call time. Useful for documentation, not for behaviour.
- **Put them in the data (a `note` field on every record).** Inflates every payload and repeats what the
  records already say in `limitations`, `review_status` and the collection status. Rejected.

The choice is between one server-level string and no shared guidance. It is not between one string and
nineteen.
