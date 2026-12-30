# Handover: Worker limits and honest health reporting

Date: 2026-12-30. Status: merged in
[#215](https://github.com/mgifford/occ/pull/215). Fixes [#207](https://github.com/mgifford/occ/issues/207).

## What changed

- **Health.** `/health` returns HTTP 503 with `"status": "degraded"` when the Worker cannot read the
  published manifest. It used to say "ok" whatever happened.
- **Outages.** The four `/api/*` routes return a JSON error with CORS headers. They used to throw.
  Errors are no longer cached.
- **Limits.** 120 requests a minute from one address, a 64 KB request body, 10 messages in a batch and an
  8 second wait for each data file. See the [Worker README](../../workers/occ-mcp/README.md#limits).
- **Live check.** `tools/check_live.py` names a degraded Worker, and requires `knowledge` to be present.

## Choices to review

- **Counting by IP address.** Cloudflare advises against it, because people can share an address. The
  Worker has no accounts, so there is no better key. The limit is generous to allow for this.
- **No stale data.** The issue suggested serving old data during an outage. This change returns an error
  instead, which is simpler and cannot mislead.
- **120 requests a minute** is a starting value, not based on real use. Adjust it after reading the
  Cloudflare figures.

## Correction to the issue

The weekly live check did not pass during a data outage. Its health line passed, but its comparison of data
fingerprints would have failed.

## Verification

- `workers/occ-mcp/limits_test.mjs` covers each limit and each kind of outage. The old code fails it.
- The existing Worker and parity tests pass, so tool results are unchanged.
- The Worker was run in Cloudflare's local runtime with Wrangler 4.174.0. It loaded the live data, refused
  oversized bodies, allowed exactly 120 requests and answered the rest with HTTP 429.
- The pull request's preview Worker was tested on Cloudflare's network. Over one connection, 121 of 260
  requests were allowed and 139 got HTTP 429. The live check passed against the preview.
- **Known limit:** 560 requests spread over at least nine addresses were all allowed. The limiter stops one busy
  client, not a distributed one.
- After the merge, the live check passed against the deployed Worker. Over one connection, 169 of 260 requests
  were allowed and 91 got HTTP 429, so the limit is looser than 120 in practice.

## Outstanding

- Review the Worker's request figures in Cloudflare.

## Lessons learned

- A health check must be able to fail — [full entry](../lessons/2026-12.md#a-health-check-must-be-able-to-fail-2026-12-30)
