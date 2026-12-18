# 0009 — OCC's MCP is read-only with one shared implementation

Status: accepted (2026-12-16).

## Context

OCC serves public knowledge through a local stdio server and a remote Cloudflare Worker. Earlier versions drifted: one transport exposed 13 tools while the published card described 19, and a health field was always null. Two separately maintained "same" servers made the contract and the evaluation unreliable. OCC has no authenticated write workflow or need for agents to modify records.

## Decision

OCC's MCP is a read-only public interface. Both the local transport and the remote Worker use the one shared implementation in `workers/occ-mcp/src/service.js`. There are no write tools. New capabilities extend the existing tools, search kinds or resources where they can; they do not add a separate server or require MCP-to-MCP calls.

The discovery card, contract documentation, parity/smoke tests and `check_live.py` are one release unit. A new contract is deployed to the Worker before the regenerated card is advertised, and the live check is the final verification.

## Consequences

- A parity test compares both transports; adding a tool or resource requires contract, card and test updates.
- The MCP is not programmatic identity, authorization or clinical validation: it serves public reference material and says so.
- Deployment order, data publication and live fingerprints must be recorded in the deployment history.
- Agent-evaluation harnesses are separate from the contract; they cannot establish clinical correctness.

## Related records

- [MCP contract](../mcp/contract.md)
- [MCP lessons](../lessons/mcp-contract.md)
- [Deployment history](../mcp/deployment-history.md)
- `workers/occ-mcp/src/service.js`
