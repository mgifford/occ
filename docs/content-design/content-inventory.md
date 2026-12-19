# Content inventory

The machine-readable inventory is [content-inventory.json](content-inventory.json).
It is a **derived snapshot**, not a second canonical content database. Regenerate it
after a content or generator change:

```zsh
python3 tools/content_inventory.py
```

It is generated from the current generated HTML, `api/knowledge.json` and the named
canonical data files. The complete per-page fields include the URL, title, H1, major
headings, word counts, canonical sources, navigation location, intended audience,
purpose and type, related pages, stable anchors, evidence qualifications and review
status. Every structured record has an ID, type, status, canonical source,
published location and extracted source references.

The 32 HTML files are 17 top-level indexable pages, 14 journey detail pages and the
404 utility page. The sitemap contains the 31 indexable pages. The inventory's
`review_status` is `pending` throughout: the editorial metadata has not been
validated by a human content reviewer.

## Public page map

Summary of the top-level indexable pages:

| Page | Title | H1 | Type | Main-content words | H2 count |
| --- | --- | --- | --- | ---: | ---: |
| [adoption.html](../../adoption.html) | Government adoption | Start small. Keep your options open. | implementation-guide | 11,219 | 21 |
| [architecture.html](../../architecture.html) | The architecture | Clinical information before software | reference | 8,995 | 18 |
| [assurance.html](../../assurance.html) | Assurance and evidence | Interoperability is a claim. Evidence makes it credible. | reference | 12,664 | 10 |
| [building-blocks.html](../../building-blocks.html) | Building blocks | Choose capabilities, not products | directory | 5,957 | 4 |
| [community.html](../../community.html) | Community and references | Help shape Open Care Commons | policy | 839 | 6 |
| [compare.html](../../compare.html) | Two views of one concept | Two views of one concept | reference | 633 | 6 |
| [gaps.html](../../gaps.html) | Gaps and roadmap | Where investment could make a difference | directory | 6,082 | 6 |
| [glossary.html](../../glossary.html) | Glossary and acronyms | Glossary and acronyms | reference | 2,738 | 21 |
| [index.html](../../index.html) | Care first. Choice always. | Care first. Choice always. | overview | 1,890 | 12 |
| [journeys.html](../../journeys.html) | Patient journeys | Start with the patient | overview | 6,411 | 27 |
| [organizations.html](../../organizations.html) | Organizations | Who develops, maintains and governs the software? | directory | 2,031 | 3 |
| [requirements.html](../../requirements.html) | Requirements register | Requirements with stable identifiers | directory | 5,362 | 2 |
| [research.html](../../research.html) | Research programme | Research programme | reference | 7,528 | 8 |
| [sandbox.html](../../sandbox.html) | Sandbox and use cases | What would a real swap look like? | experiment | 5,082 | 9 |
| [search.html](../../search.html) | Search OCC knowledge | Search the Open Care Commons (OCC) knowledge base | directory | 110 | 1 |
| [software.html](../../software.html) | Software catalogue | Software is separate from the capability | directory | 47,624 | 5 |
| [who-dpi-h.html](../../who-dpi-h.html) | From reference architecture to implementation | From reference architecture to implementation | reference | 12,411 | 15 |

The 14 illustrated journey detail pages are a common template. Each has seven H2
sections (`The person, not the portal`, `Illustrated comparison`, `What is happening`,
`What would be better`, `When things go wrong`, `Access, people and evidence` and
`Illustration status`).

| Journey detail page | H1 | Main-content words |
| --- | --- | ---: |
| [journeys/access-history-correction.html](../../journeys/access-history-correction.html) | Access history and a correction request | 574 |
| [journeys/clinic-connectivity.html](../../journeys/clinic-connectivity.html) | Care with limited connectivity | 546 |
| [journeys/clinical-meaning.html](../../journeys/clinical-meaning.html) | The same clinical meaning across institutions | 659 |
| [journeys/community-clinic.html](../../journeys/community-clinic.html) | A community health clinic visit | 596 |
| [journeys/connection-drops.html](../../journeys/connection-drops.html) | Care where the connection drops | 620 |
| [journeys/existing-system-exchange.html](../../journeys/existing-system-exchange.html) | An existing system exchanges information | 559 |
| [journeys/history-at-checkin.html](../../journeys/history-at-checkin.html) | A patient shares their history at check-in | 624 |
| [journeys/laboratory-result.html](../../journeys/laboratory-result.html) | A laboratory result becomes available | 590 |
| [journeys/multiple-conditions.html](../../journeys/multiple-conditions.html) | Living with several long-term conditions | 685 |
| [journeys/personal-record-access.html](../../journeys/personal-record-access.html) | A patient accesses their own information | 578 |
| [journeys/public-health-reporting.html](../../journeys/public-health-reporting.html) | A public health indicator is reported | 591 |
| [journeys/receiving-test-result.html](../../journeys/receiving-test-result.html) | Receiving a test result | 643 |
| [journeys/referral-transfer.html](../../journeys/referral-transfer.html) | A referral to another provider | 573 |
| [journeys/waiting-for-referral.html](../../journeys/waiting-for-referral.html) | Waiting to hear about a referral | 610 |

[404.html](../../404.html) is a 52-word utility page outside the sitemap. Its
canonical URL, title and anchors are still recorded in JSON so a future navigation
change cannot accidentally break the error path.

## Structured collections

The knowledge index contains 432 documents in 16 collections. The inventory records
each document's stable global ID, public key, type, status, canonical source files,
published URL and source references. `api/knowledge.json` and
`api/search-index.json` currently have the same 432 document IDs. The canonical
files, not the JSON inventory, remain authoritative.

| Collection | Count | Canonical source(s) | Published on |
| --- | ---: | --- | --- |
| Building blocks | 30 | `data/blocks.json` | `building-blocks.html` |
| Gaps | 33 | `data/gaps.json` | `gaps.html` |
| Patient-centred governance records | 62 | `data/governance.json` | `architecture.html` and related pages |
| Governance research questions | 13 | `data/governance.json` | `gaps.html` |
| Patient journeys | 16 | `data/journeys.json`, `data/journey-illustrations.json` | `journeys.html` or a journey detail page |
| Migration research questions | 12 | `data/transitions.json` | `gaps.html` |
| Organizations | 6 | `data/organizations.json` | `organizations.html` |
| Requirements | 67 | `data/requirements.json` | `requirements.html` |
| Research records | 14 | `data/research.json` | `assurance.html` |
| Research agenda and synthesis records | 22 | `data/research-programme.json` | `research.html` |
| Research methods | 3 | `data/research-programme.json` | `research.html` |
| Working papers and publications | 6 | `data/research-programme.json` | `research.html` |
| Research references | 53 | `data/research-programme.json` | `research.html` |
| Software | 81 | `data/software.json` | `software.html` |
| Transition patterns | 13 | `data/transitions.json` | `adoption.html#pattern-*` |
| WHO DPI-H alignment | 1 | the five `data/who-dpi-h*.json` files | `who-dpi-h.html` |

The inventory preserves the actual status values, not a new taxonomy. For example,
all 67 requirements are `proposed`, 78 of 81 software records are `pending` review
and three are `reviewed`, and all 33 gaps have no single review status field. Journey
records use descriptive evidence statuses such as “Designed only; no field or
usability test has been run.” Their complete strings are in the JSON.

The 30 building blocks include 14 GovStack-derived blocks. The 81 software entries
retain their license classification (`open-source`: 57, `unknown`: 16,
`source-available`: 5, `open-core`: 3), kind, candidate implementations, limitations
and review state. Inventory records do not add a claim that a software record is
clinically suitable.

## Assessments and experiments

`data/assessments.json` contains **five formal assessment plans**, all
`assessment_type: proposed-test` and `result: not-tested`:

| Assessment ID | Software | Block |
| --- | --- | --- |
| `starter-ehrbase-lhr` | EHRbase | Lifelong health record |
| `starter-snowstorm-terminology` | Snowstorm | Terminology services |
| `starter-hapi-fhir-exchange` | HAPI FHIR | Health information exchange |
| `starter-opencr-registry` | OpenCR | Patient identity and client registry |
| `starter-x-road-mediator` | X-Road | Information Mediator |

No formal OCC assessment has been executed. The following **synthetic or bounded
experiments** are different evidence activities. Their statuses, dates, results,
limits and canonical evidence paths are in the inventory JSON:

| Experiment ID | Date | Status | Evidence |
| --- | --- | --- | --- |
| `ehrbase-dhis2-demonstrator` | 2026-12-04 | Partially executed: EHRbase half only | `demo/ehrbase-dhis2/README.md`, `demo/ehrbase-dhis2/evidence/run.json` |
| `synthetic-legacy-migration` | 2026-12-15 | `executed-synthetic` | `demo/migration/evidence/reconciliation-report.json` |
| `its-sql-upstream-execution` | 2026-12-15 | `executed-bounded` on DuckDB | `demo/its-sql-experiment/README.md` |
| `authorization-continuity` | 2026-12-16 | `executed-synthetic-experiment` | `sandbox.html#authorization-experiment`, `demo/authorization/evidence/authorization-report.json` |
| `anc-blood-pressure-synthetic-check` | 2026-12-19 | `synthetic-check-only` | `demo/anc-pilot/evidence/report.json` |
| `anc-ehrbase-preflight` | 2026-12-19 | `executed-preflight-passed` | `demo/anc-pilot/evidence/ehrbase-run.json` |
| `terminology-fixtures` | 2026-12-04 | Fixtures defined; not executed | `demo/terminology/fixtures/cases.json` |
| `handover-scenarios` | 2026-12-05 | Fixtures defined; not executed | `demo/handover/scenarios.json` |

The migration record covers 17 synthetic source records with explicit accepted,
transformed, rejected, quarantined and unsupported outcomes. The authorization
experiment covers 20 sequence requests and 15 passing negative cases. The ANC
preflight passed as a plumbing check on a derived vital-signs template. None is a
formal assessment, clinical validation, production deployment or conformance result.

## Counting method

`main_content_words` counts Unicode alphanumeric words in text nodes inside `<main>`.
The count includes headings, paragraphs, lists, table captions and cells, figure
captions, labels, visually hidden text for assistive technology, and content inside
closed `<details>` elements. It counts hyphenated or apostrophe-joined terms as one
word and counts numbers.

It excludes header/footer/navigation text outside `<main>`; `script`, `style`,
`noscript`, `template`, SVG and MathML subtrees; elements with `hidden` or
`aria-hidden="true"`; image alt attributes; SVG `<title>`/`<desc>` duplicates; and
text inserted later by browser JavaScript. The per-page `details_content_words` is a
subset of `main_content_words`, not an addition. The exact definition is stored with
the inventory so a future change can be compared rather than guessed.

These counts are an approximate size signal. They are not reading level, reading
time, quality, evidence strength, coverage or user comprehension measures.

## Related records

- [Baseline](baseline.md)
- [Content preservation](content-preservation.md)
- [Editorial issues](editorial-issues.md)
