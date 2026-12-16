# Connecting MCP Dojo to OCC

Status: verified locally on 2026-12-09 against MCP Dojo revision
`595d0c88f77e027da1ca1b53734164c775d72189` and OCC revision `bb1d8a4` plus the working-tree contract
change. Two profiles are documented. One was exercised end to end; the other was validated and
described, not driven through MCP Dojo's HTTP proxy.

## 1. The profiles

[`mcp-dojo-profiles.json`](mcp-dojo-profiles.json):

```json
{
  "profiles": [
    {
      "id": "occ-public",
      "name": "Open Care Commons - Public",
      "transport": { "kind": "streamable-http", "url": "https://occ-mcp.mike-gifford.workers.dev/mcp" },
      "auth": { "type": "none" }
    },
    {
      "id": "occ-local",
      "name": "Open Care Commons - Local",
      "transport": {
        "kind": "stdio",
        "command": "python3",
        "args": ["tools/occ_mcp.py"],
        "cwd": "${OCC_ROOT}"
      },
      "auth": { "type": "none" }
    }
  ]
}
```

Why each choice:

- **`occ-public`** uses the endpoint from OCC's own deployment configuration
  (`workers/occ-mcp/wrangler.jsonc` and `.well-known/mcp.json`), not a URL invented for this document.
  MCP Dojo's `streamable-http` transport accepts it directly; OCC serves `POST /mcp` and rejects `GET`
  with `405`.
- **`occ-local`** runs the documented entry point `python3 tools/occ_mcp.py` with the repository root as
  `cwd`. The path is relative because the script must be found from `cwd`; the script itself resolves
  its data from its own location, so only locating the script depends on `cwd`.
- `cwd: "${OCC_ROOT}"` rather than a literal path keeps a machine-specific absolute path out of a file
  that may be shared. MCP Dojo rejects `${VAR:-default}` in stdio fields, so `OCC_ROOT` must be set in
  the environment that starts the MCP Dojo server (`.env.local` or the shell). The exact error is
  `profile "occ-local" transport.cwd: missing env var OCC_ROOT`.
- `auth` is required and must be `"none"` for stdio. There is no OCC credential to add: the server is
  public and read-only.
- No `allowSelfSigned`, no `secretEnv`, no `env`. If a future OCC deployment adds auth, that is a
  different profile and a separate review; this document does not anticipate the mechanism.

## 2. How to add them without overwriting anything

MCP Dojo loads a single committed `profiles.config.json`. Do not replace it.

1. Copy MCP Dojo to a local working directory and follow its `README.md` setup. Live mode needs a
   locally run MCP Dojo; the hosted `mcpdojo.dev` build is replay-only and has no API routes, so it
   cannot connect to either profile.
2. Merge the two objects from `mcp-dojo-profiles.json` into the `profiles` array of
   `profiles.config.json`. Keep the existing profiles, including `dkan-demo`.
3. Set `OCC_ROOT` to the absolute path of the OCC checkout in the environment that starts the MCP Dojo
   server.
4. Start MCP Dojo (`npm run dev -- --port 3111`), choose **Open Care Commons - Local**, and connect. For
   the public profile there is nothing to install.
5. Record what you did. MCP Dojo writes an append-only log; save it with **↓ Save .json** if you want to
   review the session, and follow [`demonstrations.md`](demonstrations.md) before publishing any part of
   it.

An alternative that needs no MCP Dojo: `npx -y @modelcontextprotocol/inspector python3 tools/occ_mcp.py`.
It exercises the same stdio path but does not produce MCP Dojo's event log.

## 3. What was verified, and how

### 3.1 Both profiles against MCP Dojo's own parser

The profile file was loaded by MCP Dojo's `parseProfilesConfig` and `publicProfiles` (imported from
`src/lib/profile-config.ts`, read-only) with `OCC_ROOT` set:

- both profiles resolved: `protocolVersion` defaulted to `2025-06-18`; `allowSelfSigned` false;
- the browser-facing shape exposes only id, name, transport, auth type and the implicit `default`
  persona — the stdio `cwd` and args are not exposed (`mcpUrl: "stdio: python3"`);
- with `OCC_ROOT` unset, parsing failed with `profile "occ-local" transport.cwd: missing env var OCC_ROOT`
  rather than an empty working directory.

### 3.2 The local profile through MCP Dojo's stdio manager

Using MCP Dojo's `stdioInitialize`/`stdioCall` (imported read-only), which spawn the child with its
allowlisted environment (`PATH`, `HOME`, `USER`, `SHELL`, `TMPDIR`, `LANG`, `LC_ALL`) and a 30-second
request timeout:

| Check | Result |
|---|---|
| `initialize` | `occ-knowledge` 0.3.0, protocol `2025-06-18`, capabilities `tools` and `resources` |
| `tools/list` | 20 tools |
| `resources/list` | 16 resources |
| `tools/call search` "policy-based authorization" | top hit `software:open-policy-agent` |
| `tools/call get_journey` with `journeys:managing-a-referral` | in-band error `unknown journey id` — the id-convention finding reproduced through a second client |
| `tools/call get_journey` with `managing-a-referral` | returns `journeys:managing-a-referral` |
| `resources/read occ://summary` | 1,485 bytes of JSON |
| `resources/read occ://does-not-exist` | JSON-RPC `-32602 unknown resource` |
| session close | 0 sessions left; no orphan child process |

This is the first case where OCC's server was exercised through MCP Dojo's own transport code rather
than a hand-written probe. It confirms that the stdio profile works under MCP Dojo's environment
restrictions, that the new Node dependency is satisfied by the allowlisted `PATH`, and that OCC's error
channels behave as the review describes (tool errors in-band, resource errors as JSON-RPC errors).

### 3.3 The public profile

Validated by the parser and by OCC's live check (`python3 tools/check_live.py`): the endpoint answers
`initialize`, `tools/list`, `resources/list` and tool calls, with a data fingerprint matching the
static API. MCP Dojo's HTTP proxy path (auth dispatch, JSON-RPC forward, SSE parsing) was **not**
exercised because that needs a running MCP Dojo app; OCC's Worker was tested directly instead.

## 4. Known limits of this connection

- **Hosted replay cannot do this.** `mcpdojo.dev` is a static export; live inspection requires a local
  MCP Dojo. A recording made locally can be opened on the hosted site for replay.
- **Agent mode needs an Anthropic API key.** Manual connection, capability listing and resource reading
  do not. Agent mode today is Anthropic-backed; OCC did not test it and did not add a model route.
- **The local server needs a supported Node.js release (currently Node.js 22.19 or newer; Node 20 is
  end-of-life).** `python3 tools/occ_mcp.py` execs the Node host. The child
  environment MCP Dojo allows includes `PATH`, so an ordinary installation works; a Python or Node
  version manager that depends on `PYENV_ROOT`, `NVM_DIR` or `VIRTUAL_ENV` would not, and MCP Dojo
  strips those. Declare them in `transport.env` if needed.
- **A stdio MCP Dojo session is a child of the Next server** and ends with it. There is no remote stdio.
- **Profile id constraints:** lowercase letters, digits and dashes only. `occ-public` and `occ-local`
  comply; a future id with an underscore or capital would be rejected.
- **Nothing here is an endorsement.** MCP Dojo is an independent instrument that can inspect OCC. It
  does not certify OCC, and OCC does not require it for any function.
