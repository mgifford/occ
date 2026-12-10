#!/usr/bin/env python3
"""Compare recorded citation details with NCBI E-utilities and Crossref.

Run by hand, never during the build. Standard library only. The tool reports
mismatches; it does not change data. Records without an identifier are skipped.

Usage:
    python3 tools/check_citations.py            # all records with an identifier
    python3 tools/check_citations.py --json     # machine-readable report
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.evidence.http import MEASURED, request_json  # noqa: E402

NCBI = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi'
CROSSREF = 'https://api.crossref.org/works/'
NCBI_INTERVAL = 0.35          # 3 requests a second without an API key
CROSSREF_INTERVAL = 0.20
BATCH = 100

_STOP = {'the', 'a', 'an', 'of', 'and', 'in', 'on', 'for', 'to', 'with', 'using', 'from'}
_last = {'ncbi': 0.0, 'crossref': 0.0}


def _pace(source):
    interval = NCBI_INTERVAL if source == 'ncbi' else CROSSREF_INTERVAL
    wait = interval - (time.monotonic() - _last[source])
    if wait > 0:
        time.sleep(wait)
    _last[source] = time.monotonic()


def normalise(value):
    text = unicodedata.normalize('NFKD', str(value or ''))
    text = ''.join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', ' ', text).strip()


def _tokens(value):
    return [t for t in normalise(value).split() if t not in _STOP]


def title_score(record_title, source_title):
    """Containment of the shorter title's words in the longer one."""
    a, b = set(_tokens(record_title)), set(_tokens(source_title))
    if not a or not b:
        return 0.0
    shared = len(a & b)
    return shared / min(len(a), len(b)) * 0.5 + shared / max(len(a), len(b)) * 0.5


def journal_matches(record_journal, source_journal):
    """Accept a full title and its PubMed abbreviation."""
    a, b = normalise(record_journal).split(), normalise(source_journal).split()
    if not a or not b:
        return False
    def prefixes(abbreviated, expanded):
        return all(any(word == token or word.startswith(token) for word in expanded)
                   for token in abbreviated)

    return prefixes(a, b) or prefixes(b, a)


def first_author(record_authors):
    first = re.split(r'[;,]| and ', str(record_authors or ''))[0]
    first = re.sub(r'\s+et\s+al\.?$', '', first, flags=re.I)
    return normalise(first)


def author_matches(record_authors, source_authors):
    wanted = first_author(record_authors)
    if not wanted or not source_authors:
        return False
    candidate = normalise(source_authors[0])
    return candidate == wanted or candidate.startswith(wanted + ' ')


def year_of(value):
    match = re.search(r'(1[89]|20)\d{2}', str(value or ''))
    return match.group(0) if match else None


def compare(record, meta, check_year=True):
    """Return human-readable mismatches between a record and source metadata.

    A field the source does not provide is not a mismatch. Crossref dates the
    online-first version, so when PubMed is also available its issue year is
    authoritative and the Crossref year is not compared.
    """
    problems = []
    score = title_score(record.get('title'), meta.get('title'))
    if score < 0.75:
        problems.append(f"title: recorded {record.get('title')!r} vs source {meta.get('title')!r}")
    source_authors = [a for a in (meta.get('authors') or []) if a]
    if source_authors and not author_matches(record.get('authors'), source_authors):
        problems.append(f"first author: recorded {record.get('authors')!r} vs source {source_authors[0]!r}")
    if meta.get('journal') and not journal_matches(record.get('organization'), meta['journal']):
        problems.append(f"journal: recorded {record.get('organization')!r} vs source {meta['journal']!r}")
    wanted, found = year_of(record.get('published')), year_of(meta.get('year'))
    if check_year and wanted and found and wanted != found:
        problems.append(f"year: recorded {wanted} vs source {found}")
    recorded_doi = (record.get('doi') or '').lower()
    source_doi = (meta.get('doi') or '').lower()
    if recorded_doi and source_doi and recorded_doi != source_doi:
        problems.append(f"doi: recorded {recorded_doi} vs source {source_doi}")
    return problems


def _metadata(entry, source):
    return {
        'source': source,
        'title': entry.get('title'),
        'journal': entry.get('source') or entry.get('fulljournalname'),
        'year': entry.get('pubdate'),
        'authors': [a.get('name') for a in entry.get('authors') or []],
        'doi': next((a['value'] for a in entry.get('articleids') or [] if a['idtype'] == 'doi'), None),
        'pmid': next((a['value'] for a in entry.get('articleids') or [] if a['idtype'] in ('pubmed', 'pmid')), None),
        'pmcid': next((a['value'] for a in entry.get('articleids') or [] if a['idtype'] == 'pmc'), None),
    }


def fetch_pubmed(ids, request=request_json):
    out = {}
    ids = sorted({str(i) for i in ids})
    for start in range(0, len(ids), BATCH):
        chunk = ids[start:start + BATCH]
        _pace('ncbi')
        result = request(f'{NCBI}?db=pubmed&retmode=json&id={",".join(chunk)}')
        if result.state == MEASURED and result.data:
            for key, entry in (result.data.get('result') or {}).items():
                if key != 'uids':
                    out[key] = _metadata(entry, 'pubmed')
    return out


def fetch_pmc(ids, request=request_json):
    out = {}
    ids = sorted({str(i).replace('PMC', '') for i in ids})
    for start in range(0, len(ids), BATCH):
        chunk = ids[start:start + BATCH]
        _pace('ncbi')
        result = request(f'{NCBI}?db=pmc&retmode=json&id={",".join(chunk)}')
        if result.state == MEASURED and result.data:
            for key, entry in (result.data.get('result') or {}).items():
                if key != 'uids':
                    out[key] = _metadata(entry, 'pmc')
    return out


def fetch_crossref(doi, request=request_json):
    _pace('crossref')
    result = request(CROSSREF + quote(doi, safe=''))
    if result.state != MEASURED or not result.data:
        return None
    message = result.data.get('message') or {}
    return {
        'source': 'crossref',
        'title': (message.get('title') or [None])[0],
        'journal': (message.get('container-title') or [None])[0],
        'year': (message.get('issued', {}).get('date-parts') or [[None]])[0][0],
        'authors': [f"{a.get('family', '')} {a.get('given', '')}".strip()
                    for a in message.get('author') or []],
        'doi': message.get('DOI'),
        'pmid': None,
        'pmcid': None,
    }


def check(records, pubmed=None, pmc=None, crossref=None):
    """Check every record that has an identifier; return a report list."""
    pubmed = pubmed if pubmed is not None else fetch_pubmed
    pmc = pmc if pmc is not None else fetch_pmc
    crossref = crossref if crossref is not None else fetch_crossref
    with_pmid = [r for r in records if r.get('pmid')]
    with_pmcid = [r for r in records if r.get('pmcid')]
    pubmed_meta = pubmed([r['pmid'] for r in with_pmid]) if with_pmid else {}
    pmc_meta = pmc([r['pmcid'] for r in with_pmcid]) if with_pmcid else {}

    report = []
    for record in records:
        if not any(record.get(key) for key in ('pmid', 'pmcid', 'doi')):
            continue
        problems, sources = [], []
        if record.get('pmid'):
            meta = pubmed_meta.get(str(record['pmid']))
            if meta:
                sources.append('pubmed')
                problems += compare(record, meta)
        if record.get('pmcid'):
            meta = pmc_meta.get(str(record['pmcid']).replace('PMC', ''))
            if meta:
                sources.append('pmc')
                problems += compare(record, meta)
        if record.get('doi'):
            meta = crossref(record['doi'])
            if meta:
                sources.append('crossref')
                problems += compare(record, meta, check_year=not record.get('pmid'))
        if not sources:
            report.append({'id': record['id'], 'status': 'unverified',
                           'checked': [], 'problems': ['no source returned metadata']})
        else:
            report.append({'id': record['id'], 'status': 'mismatch' if problems else 'ok',
                           'checked': sources, 'problems': problems})
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--data', default=str(ROOT / 'data' / 'research.json'))
    parser.add_argument('--json', action='store_true', help='print the report as JSON')
    args = parser.parse_args(argv)
    records = json.loads(Path(args.data).read_text())['items']
    report = check(records)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for row in report:
            mark = {'ok': 'ok', 'mismatch': 'MISMATCH', 'unverified': 'no metadata'}[row['status']]
            detail = '; '.join(row['problems'])
            print(f"{row['id']:<38} {','.join(row['checked']) or '-':<22} {mark}"
                  + (f'  {detail}' if detail else ''))
        failures = sum(1 for row in report if row['status'] == 'mismatch')
        unverified = sum(1 for row in report if row['status'] == 'unverified')
        print(f"\n{len(report)} record(s) with an identifier: {failures} mismatch, {unverified} unverified.")
    return 1 if any(row['status'] == 'mismatch' for row in report) else 0


if __name__ == '__main__':
    sys.exit(main())
