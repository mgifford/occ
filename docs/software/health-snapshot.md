# Open-source health snapshot

Status: 2026-12-04. A scannable heuristic, not a certification or ranking.

## What it is

A “nutrition label” for each software record with a public GitHub repository: contributors, last
commit, licence, code of conduct, documentation, homepage and archived status. It answers “what should
I look at next?” before reading the full record.

The design follows the spirit of CHAOSS community health metrics — activity, community and governance
signals — without claiming CHAOSS conformance. It is deliberately small and reproducible from GitHub
metadata.

## DPG status

A registered Digital Public Good is shown as a separate badge and table column. It is **not folded into
the score**: DPG status is a third-party assessment against the DPG Standard, while the score is a
heuristic over repository metadata. Governments can use the badge as a vetting signal without the score
implying clinical or security approval. See `docs/software/dpg-status.md`.

## Score

| Signal | Points | Rule |
| --- | --- | --- |
| Licence | 20 | A detected SPDX licence, or the catalogue’s verified fallback |
| Code of conduct | 10 | GitHub community profile reports one |
| Contributors | 20 | 10+ = 20, 3–9 = 12, 1–2 = 6 |
| Last commit | 20 | ≤90 days = 20, ≤365 = 12, older = 4 |
| Documentation | 15 | `docs/` or `documentation/` directory, a recorded catalogue docs URL, or a docs/documentation link found in the repository README |
| Homepage | 10 | Repository or catalogue homepage present |
| Not archived | 5 | Repository is active |

Bands: 75–100 **strong**, 50–74 **moderate**, 25–49 **limited**, below 25 **weak**, missing metadata
**unknown**.

## What it does not measure

- Code quality, security, clinical suitability, conformance or community inclusiveness.
- Bus factor, maintainer concentration, responsiveness or funding.
- Whether documentation is accurate or accessible.
- Projects without a GitHub repository; 18 of 47 records are unchecked and shown as “Not checked”.
- Data completeness: a missing code of conduct or docs link lowers the score even when the project may
  have them elsewhere.

A high score is not an endorsement. A low score is not proof of abandonment; it may be missing metadata.

## Method

`tools/health_snapshot.py` reads `data/software.json`, selects the first GitHub repository for each
record, and queries the GitHub API for repository metadata, contributors (including anonymous), the
latest commit, the community profile and root contents. It writes `data/software-health.json`.
The site build reads that file only; **no network call happens during the build**.

The README fallback was added after EHRbase's `docs.ehrbase.org` was missed by directory-only detection.

Refresh manually and commit the result. A token is optional: without one GitHub allows 60 requests/hour,
which covers roughly 12 records. Use `--limit` and `--resume` to pace across sessions; the script stops
cleanly when the limit is reached and keeps previous results.

```zsh
python3 tools/health_snapshot.py --limit 12 --resume   # repeat until complete
GITHUB_TOKEN=... python3 tools/health_snapshot.py      # or one authenticated run
python3 tools/build.py
python3 tools/validate_catalogue.py
python3 tools/check.py
```

Record the snapshot date on the software page. Do not present an old snapshot as current.

## CHAOSS alignment

CHAOSS defines metrics across activity, community, diversity, evolution, risk and value. This snapshot
uses a small subset — contributors and commit recency — and adds licence, code of conduct and
documentation because they affect adoption and governance. It does not implement CHAOSS metrics
formally; a future version should adopt the relevant metric definitions and document deviations.
