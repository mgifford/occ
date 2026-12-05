# Weekly link check

Status: automated, 2026-12-05.

## What runs

Every Monday at 06:00 UTC, and on manual dispatch, `.github/workflows/link-check.yml`:

1. rebuilds the site and runs `tools/check.py` for internal links, duplicate IDs and local targets;
2. runs `tools/link_check.py` over every `http(s)` link in the generated HTML;
3. uploads `link-report.md` and `link-report.json` as an artifact;
4. opens or updates the GitHub issue **“Weekly link check: broken external links”** when links fail;
5. closes that issue when a later run is clean.

## Result categories

- **OK** — 2xx/3xx after up to five redirects.
- **Blocked or rate-limited** — 401, 403, 405, 406, 429, 451 or 501. These are warnings, not failures; bot
  protection and WAFs often produce them. Verify manually before changing a URL.
- **Broken/server/network** — 404/410, repeated 5xx, DNS/connection/TLS failure. These fail the job.

The checker uses `curl` with a small concurrency limit and retries. It does not log in, submit forms or
follow authenticated paths. It is a link check, not a claim that the destination still supports the
quoted statement.

## Run locally

```sh
cd /Users/mgifford/occ
python3 tools/build.py
python3 tools/check.py
python3 tools/link_check.py --workers 8
```

A quick smoke test:

```sh
python3 tools/link_check.py --limit 10 --report /tmp/link.md --json /tmp/link.json
```

Reports are ignored by git. A non-zero exit means at least one URL was broken, a server repeatedly
failed, or the network/DNS failed.

## Interpreting failures

- A 404 on a registry or standards page usually means the destination moved or was retired. Check the
  current site before editing `data/*.json` or page prose.
- A 403/405 from a publisher or WAF is not proof that the link is dead.
- A DNS failure is a real broken link unless the host is temporarily unavailable.
- Fix the source record or page, rebuild, and re-run; do not edit generated HTML by hand.

## Limits

- External sites can rate-limit CI; repeated failures should be checked from a browser.
- The checker does not validate anchors on external pages, PDF contents or claims within a destination.
- Internal fragment targets are covered by `tools/check.py`, not this script.
