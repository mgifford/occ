# Sustainability

Open Care Commons (OCC) tries to use no more computing, network traffic and storage than it needs.
This file records what is known about its resource use, and the habits that keep it low. It is not a
sustainability score.

## Ownership and review

- **Owner:** Mike Gifford, the maintainer.
- **Review:** at least once a year, and every quarter when possible.
- **Last reviewed:** 2026-12-30. The next review is due by 2027-12-30; aim for the end of March 2027.

## Scope

The code, documentation, workflows, dependencies and hosting of this repository, including the MCP
Worker. It does not cover the software in the catalogue or the demonstration environments in `demo/`.

## What keeps use low

- Pages are static files. Visitors download no web fonts, trackers, analytics or third-party files.
- Search runs in the browser, from an index that is loaded only on the search page.
- The Python build uses only the standard library.
- The MCP Worker keeps data for five minutes before it fetches it again, and limits the number and size
  of requests.
- The MCP smoke test runs once for each change to a pull request, not twice (since 2026-12-30).
- The Worker is deployed only when its own code changes (since 2026-12-30).

## Measurements

Keep these separate. Do not add or average them. An empty or unknown value is not zero.

### Pages, 2026-12-30

HTML is shown as stored, and compressed with gzip on a local copy. Scripts, styles and images are
extra, and are the total size of the files each page refers to, uncompressed.

| Page | HTML | HTML, compressed | Scripts, styles and images |
| --- | ---: | ---: | ---: |
| Home | 56 KB | 12 KB | 77 KB |
| Laboratory result journey | 19 KB | 5 KB | 98 KB |
| Software | 1,329 KB | 118 KB | 89 KB |

### GitHub Actions, 1 to 30 December 2026

Average time covers the latest 100 runs at most. It is elapsed time, not energy use.

| Workflow | Runs | Average time |
| --- | ---: | ---: |
| Accessibility tests | 538 | 196 s |
| MCP smoke test | 676 | 92 s |
| Deploy to GitHub Pages | 209 | 54 s |
| Deploy Worker | 215 | 36 s |
| Weekly link check | 10 | 59 s |

## Not measured

- Energy use or carbon emissions, for anything.
- Visits to the site. It has no analytics.
- Requests to the MCP Worker. Cloudflare records these, but nobody has reviewed them yet.
- The resources used by AI tools during development.

## Known costs to reduce

- The accessibility suite uses the most workflow time, and runs on every pull request, even for changes
  that cannot affect a page.
- Three workflows rebuild the site on every update to `main`.
- The Software page is far larger than any other page.

## Before making a change

- Is it needed? What is the simplest way to do it?
- Does it add a dependency, an external script, a font or a service? Why?
- Does it increase page size, the number of requests or workflow time?
- Does it add AI when the site or Worker runs? If so, disclose it and have it reviewed.

## AI disclosure

- **When the site or Worker runs:** no AI model is used. AI clients that people run themselves can call
  the Worker, which returns published data.
- **During development:** AI coding tools, including Claude Code, help to write code and documentation.
  Newer commits name the tool in the commit message. This list may be incomplete. A person approves
  each merge.
