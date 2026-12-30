# OCC MCP server (Cloudflare Worker)

A read-only Model Context Protocol server for OCC, served as Streamable HTTP from a Cloudflare Worker.
It exposes the published OCC JSON as tools and resources. No writes, accounts, patient data or secrets.

## What it serves

- `POST /mcp` — Streamable HTTP JSON-RPC (JSON or SSE response).
- `GET /health` — `{ "status": "ok", ... }`.
- Tools: `search`, `get_block`, `get_software`, `get_journey`, `list_journeys`, `get_gap`,
  `get_requirement`, `get_related`, `get_evidence`, `list_requirements`, `list_gaps`, `get_research`,
  `get_health`, `list_dpg`, `get_technical_profile`, `list_technologies`,
  `find_software_by_technology`, `compare_software`, `get_collection_status`.
- Resources: `occ://catalogue`, `occ://software`, `occ://requirements`, `occ://gaps`, `occ://research`,
  `occ://journeys`, `occ://relationships`, `occ://manifest`, `occ://software-health`,
  `occ://dpg-status`, `occ://ohs-status`, `occ://software-technical`, `occ://technologies`,
  `occ://collection-status`, `occ://summary`.
- API: `/api/search`, `/api/related`, `/api/summary`, `/api/knowledge` on the Worker; static
  `/api/*.json` on GitHub Pages.
- Data is fetched from `https://mgifford.github.io/occ/data/` and cached for five minutes.

## Test locally

```sh
cd workers/occ-mcp
node test.mjs          # no install needed; tests initialize, tools, search, resources, SSE, health
npx wrangler dev       # http://localhost:8787/mcp
```

## Deploy

Requires a Cloudflare account and Workers enabled.

There are two supported ways to deploy. They are independent:

1. **Local OAuth (no API token).** `wrangler login` opens a browser, stores the credential locally,
   and `wrangler deploy` uses it. This is the simplest option for a one-off deploy.
2. **GitHub Actions (recommended, needs repository secrets).** `.github/workflows/deploy.yml` deploys
   pushes to `main` that change the Worker's code, uploads preview versions for pull requests that do,
   and can be run manually. The
   workflow cannot read a local OAuth credential, so it needs a Cloudflare API token and account ID as
   repository secrets; see [Deploy the MCP Worker](../../README.md#deploy-the-mcp-worker).

Local:

```sh
cd workers/occ-mcp
npx wrangler login
npx wrangler deploy
```

After deploying, run `python3 tools/check_live.py` from the repository root. It compares the deployed
`/health` `data_fingerprint` with the live `api/summary.json`, checks `resources/list` against the
discovery card (including `occ://organizations`, `occ://ohs-status`, `occ://software-technical`,
`occ://technologies`, `occ://collection-status`, `occ://governance` and `occ://research-programme`), verifies 22 tools and 20 resources, and confirms
the `ohs` field on `get_software`. A tool-count reply alone does not prove the Worker is current.

### Deploy from GitHub Actions

`.github/workflows/deploy.yml` runs on pushes to `main` and pull requests targeting `main` that change
the Worker's code, and on manual dispatch. Page and data changes need no deployment, because the Worker
reads its data from the live site. Push and manual runs deploy with `wrangler deploy`; pull requests only upload a preview
version with `wrangler versions upload` (never a production deploy). It needs two repository secrets
under **Settings → Secrets and variables → Actions**:

- `CLOUDFLARE_API_TOKEN` — a Cloudflare **API token** with **Workers Scripts: Edit** for this account
  (the "Edit Cloudflare Workers" template is sufficient). Do not paste the short-lived OAuth token
  from `wrangler login`: it expires and is rejected with `Invalid access token [code: 9109]`.
- `CLOUDFLARE_ACCOUNT_ID` — the Cloudflare account ID.

Full token setup and manual-dispatch instructions are in
[Deploy the MCP Worker](../../README.md#deploy-the-mcp-worker). The workflow pins Wrangler 4.174.0 and
uses Node.js 24 in CI; Wrangler requires Node.js 22.19 or newer, and Node 20 is end-of-life. The pin
matters because `wrangler-action@v3` otherwise installs Wrangler 3.90.0, which does not read
`workers/occ-mcp/wrangler.jsonc` and fails with `Missing entry-point` (even though the config declares
`main`). `workers/occ-mcp/package.json` also pins `wrangler: 4.174.0` and declares the Node engine
requirement. The weekly **Live deployment check** workflow runs `tools/check_live.py` and fails if the
Worker drifts from the static API.

Wrangler prints the URL, normally:

- `https://occ-mcp.<your-subdomain>.workers.dev/mcp`
- `https://occ-mcp.<your-subdomain>.workers.dev/health`

Set a custom domain/route in `wrangler.jsonc` if required.

## Test with MCP Inspector

```sh
npx @modelcontextprotocol/inspector
```

Choose **Streamable HTTP**, enter the deployed `/mcp` URL (or `http://localhost:8787/mcp` for
`wrangler dev`), connect, list tools and call `search` with `{"query":"openEHR"}`.

Inspector may open a GET stream; this server returns `405` for GET because it does not hold a session
stream. POST requests are the supported transport.

## Test with an online playground

Use the deployed `https://…/mcp` URL. Playgrounds that only support stdio cannot connect to a Worker.
The Worker sends CORS headers so browser-based clients can call it.

## Limits

- Public data only; not a clinical service and not an endorsement.
- A successful MCP call is not conformance, clinical validation or proof that the data is current.
- The server fetches the public site; if that site is down, tools return an error.
- Cloudflare rate limits and abuse protection apply; no separate auth is implemented.
