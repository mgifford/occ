#!/usr/bin/env python3
"""Build an offline open-source health snapshot from GitHub metadata.

Run manually (network required) and commit the generated JSON. The site build
never calls GitHub. Metrics are a transparent heuristic, not a quality,
security or sustainability rating.
"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from evidence.aggregation import collection_reason, merge_health_item
from evidence.github import GitHubClient
from evidence.observations import file_presence, merge_observations, observation
from evidence.github_graphql import GitHubGraphQLClient
from evidence.repositories import repository_source

ROOT = Path(__file__).resolve().parents[1]
TOKEN = os.environ.get('GITHUB_TOKEN')
RATE_LIMITED = False
CLIENT = GitHubClient(token=TOKEN)

def repo_from(software):
    """Return (full_name_or_None, source_state, identity).

    The state distinguishes an unsupported forge or invalid URL from a record
    that genuinely has no public source repository.
    """
    identity, state = repository_source(software)
    return (identity['full_name'] if identity else None), state, identity


RELEASES_READ = 10
STALE_AFTER_DAYS = 45


RETRYABLE_REASONS = {
    'metadata-unavailable', 'rate-limited', 'timeout', 'collection-error',
    'metadata-pending', 'repository-not-found',
}


PERMANENT_REASONS = {
    'archived', 'no-public-repository', 'specification-resource',
    'no-consolidated-repository', 'unsupported-forge', 'invalid-url',
}


def needs_retry(item):
    last = item.get('last_attempt') or {}
    if last.get('reason') in PERMANENT_REASONS:
        return False
    if last:
        return True
    if item.get('score') is not None:
        return False
    return item.get('reason') in RETRYABLE_REASONS


def is_stale(item):
    checked = item.get('checked_at')
    try:
        age = (date.today() - date.fromisoformat(str(checked)[:10])).days
    except (TypeError, ValueError):
        return True
    return item.get('freshness') == 'stale' or age > STALE_AFTER_DAYS

# The score covers community signals only: the ones the Community Health panel shows. Licence and
# homepage are shown in the record itself and are not scored; an archived repository is not scored.
# Points are the earlier weights scaled to 100 and rounded to the nearest 5.
SIGNALS = [
    {'key': 'contributors', 'label': 'Contributors', 'points': 20,
     'rule': '10 or more = 20, 3–9 = 12, 1–2 = 5'},
    {'key': 'recency', 'label': 'Last commit', 'points': 20,
     'rule': 'Within 90 days = 20, within a year = 12, older = 4'},
    {'key': 'accessibility', 'label': 'ACCESSIBILITY.md', 'points': 15,
     'rule': 'At the repository root or in .github/'},
    {'key': 'security', 'label': 'SECURITY.md', 'points': 15,
     'rule': 'At the repository root or in .github/'},
    {'key': 'docs', 'label': 'Documentation', 'points': 10,
     'rule': 'A docs/ or documentation/ folder at the repository root, or a documentation link in the OCC record'},
    {'key': 'code_of_conduct', 'label': 'Code of conduct', 'points': 5,
     'rule': 'Reported by GitHub’s community profile'},
    {'key': 'stars', 'label': 'Stars', 'points': 5, 'rule': '500 or more = 5, 50–499 = 3, 5–49 = 1'},
    {'key': 'forks', 'label': 'Forks', 'points': 5, 'rule': '100 or more = 5, 10–99 = 3, 1–9 = 1'},
    {'key': 'downloads', 'label': 'GitHub release downloads', 'points': 5,
     'rule': f'Files attached to the {RELEASES_READ} latest GitHub releases: 1,000 or more = 5, 100–999 = 3, 1–99 = 1'},
]
assert sum(signal['points'] for signal in SIGNALS) == 100

def score_parts(m, as_of=None):
    """Points per signal. Commit age is counted from `as_of`, the day the facts were read."""
    as_of = as_of or datetime.now(timezone.utc)
    parts = {}
    c = m.get('contributors')
    parts['contributors'] = (20 if c >= 10 else 12 if c >= 3 else 5 if c >= 1 else 0) if c is not None else 0
    parts['recency'] = 0
    d = m.get('last_commit')
    if d:
        try:
            days = (as_of - datetime.fromisoformat(d.replace('Z', '+00:00'))).days
            parts['recency'] = 20 if days <= 90 else 12 if days <= 365 else 4
        except ValueError:
            pass
    parts['accessibility'] = 15 if m.get('has_accessibility') else 0
    parts['security'] = 15 if m.get('has_security') else 0
    parts['docs'] = 10 if m.get('has_docs') else 0
    parts['code_of_conduct'] = 5 if m.get('code_of_conduct') else 0
    stars = m.get('stars') or 0
    parts['stars'] = 5 if stars >= 500 else 3 if stars >= 50 else 1 if stars >= 5 else 0
    forks = m.get('forks') or 0
    parts['forks'] = 5 if forks >= 100 else 3 if forks >= 10 else 1 if forks >= 1 else 0
    downloads = m.get('release_downloads') or 0
    parts['downloads'] = 5 if downloads >= 1000 else 3 if downloads >= 100 else 1 if downloads >= 1 else 0
    return parts

def checked_day(checked):
    return datetime.strptime(checked, '%Y-%m-%d').replace(tzinfo=timezone.utc)

def apply_score(entry):
    """Score an entry from its metrics. An archived repository is read-only, so it is not scored."""
    m = entry.get('metrics') or {}
    if not m:
        return entry
    if m.get('archived'):
        entry['score'] = None
        entry['band'] = 'unknown'
        entry.pop('score_parts', None)
        entry['reason'] = 'archived'
        return entry
    parts = score_parts(m, checked_day(entry['checked_at']))
    entry['score'] = sum(parts.values())
    entry['score_parts'] = parts
    entry['band'] = band(entry['score'])
    entry.pop('reason', None)
    return entry

HEALTH_SIGNAL_TOTAL = 13
# Every counted signal, in panel order. The first nine are read from GitHub; the last four
# are named explicitly because no public source is read for them yet.
COVERAGE_SIGNALS = [
    ('contributors', 'contributors'),
    ('last_commit', 'last commit'),
    ('stars', 'stars'),
    ('forks', 'forks'),
    ('code_of_conduct', 'code of conduct'),
    ('has_security', 'security file'),
    ('has_accessibility', 'accessibility file'),
    ('has_docs', 'documentation'),
    ('release_downloads', 'release downloads'),
    ('releases_12m', 'release cadence'),
    ('issue_closure_rate', 'issue closure'),
    ('median_response_hours', 'issue response time'),
    ('accessibility_assessment', 'accessibility assessment'),
]

def quality(entry):
    """Add coverage, provenance and assessment state without changing the score."""
    unmeasured = [key for key, _ in COVERAGE_SIGNALS if unmeasured_signal(entry, key)]
    measured = HEALTH_SIGNAL_TOTAL - len(unmeasured)
    if entry.get('repo') is None:
        state = 'not-applicable'
    elif measured == 0:
        state = 'not-assessed'
    elif measured < HEALTH_SIGNAL_TOTAL:
        state = 'partial'
    else:
        state = 'measured'
    existing = ((entry.get('quality') or {}).get('accessibility') or {})
    return {
        'coverage': {
            'measured': measured,
            'total': HEALTH_SIGNAL_TOTAL,
            'state': state,
            'unmeasured': unmeasured,
        },
        'provenance': {
            'source': 'GitHub REST API' if entry.get('repo') else 'No public repository',
            'retrieved_at': entry.get('checked_at'),
            'method': 'Repository metadata, not an audit or a measure of clinical suitability.',
            'confidence': 'medium' if measured >= 6 else 'low',
        },
        'accessibility': {
            'assessment_status': existing.get('assessment_status') or 'not-assessed',
            'wcag_target': existing.get('wcag_target'),
            'evidence_url': existing.get('evidence_url'),
            'assessed_at': existing.get('assessed_at'),
            'note': 'A repository ACCESSIBILITY.md file is not evidence of WCAG conformance.',
        },
    }

def unmeasured_signal(entry, key):
    """True when a signal was not measured. Zero and False are valid measured values."""
    if key == 'accessibility_assessment':
        status = ((entry.get('quality') or {}).get('accessibility') or {}).get('assessment_status')
        return status in (None, 'not-assessed', 'unknown')
    return (entry.get('metrics') or {}).get(key) is None

def band(s):
    if s is None: return 'unknown'
    if s >= 75: return 'strong'
    if s >= 50: return 'moderate'
    if s >= 25: return 'limited'
    return 'weak'

def observation_value(observations, key):
    obs = (observations or {}).get(key) or {}
    return obs.get('value') if obs.get('state') in ('measured', 'cached') else None


def collect(s, checked, previous=None):
    global RATE_LIMITED
    repo, source_state, identity = repo_from(s)
    entry = {'software_id': s['id'], 'repo': repo, 'checked_at': checked,
             'metrics': {}, 'score': None, 'band': 'unknown',
             'repository_id': identity['id'] if identity else None}
    if identity:
        actual = {
            'repository': CLIENT.repository(identity),
            'contributors': CLIENT.contributors(identity),
            'last_commit': CLIENT.latest_commit(identity),
            'community_profile': CLIENT.community_profile(identity),
            'releases': CLIENT.releases(identity, as_of=checked),
            'commits_12m': CLIENT.commits_since(identity, (date.fromisoformat(checked) - timedelta(days=365)).isoformat()),
            'participation': CLIENT.participation(identity),
            'contributor_stats': CLIENT.contributor_stats(identity, as_of=checked),
        }
        participation = actual['participation']
        if observation_value(actual, 'participation') is not None:
            p = actual['participation']
            actual['commits_12m'] = observation(
                p['value'], 'measured', p['source_url'], 'GET stats/participation',
                observed_at=p['observed_at'], attempted_at=p['attempted_at'],
                http_status=p.get('http_status'), repository_id=identity['id']).to_dict()
        root, dot = CLIENT.root_and_github_files(identity)
        actual['root_contents'] = root
        actual['github_contents'] = dot
        tracker = s.get('issue_tracker') or {}
        if tracker.get('url'):
            actual['issue_tracker'] = observation(
                {'name': tracker.get('name'), 'type': tracker.get('type', 'external')},
                'not-measured', tracker['url'], 'authoritative external tracker',
                attempted_at=checked, error_code='external-tracker',
                repository_id=identity['id']).to_dict()
        else:
            since = (date.fromisoformat(checked) - timedelta(days=365)).isoformat()
            actual['issues'] = CLIENT.issues_sample(identity, since, sample=10)
        since = (date.fromisoformat(checked) - timedelta(days=365)).isoformat()
        actual['pull_requests'] = CLIENT.pull_sample(identity, since, sample=10)
        for observation_value_item in actual.values():
            observation_value_item['repository_id'] = identity['id']
        channel = s.get('release_channel') or {}
        if channel.get('url'):
            actual['release_channel'] = observation(
                {'name': channel.get('name'), 'type': channel.get('type', 'external')},
                'not-measured', channel['url'], 'external release channel',
                attempted_at=checked, error_code='external-release-channel',
                repository_id=identity['id']).to_dict()
        observations = merge_observations((previous or {}).get('observations') or {}, actual, as_of=checked)
        entry['observations'] = observations
        if any((obs or {}).get('state') == 'rate-limited' for obs in observations.values()):
            RATE_LIMITED = True
        meta = observation_value(observations, 'repository')
        if isinstance(meta, dict):
            root_obs = observations.get('root_contents') or {}
            dot_obs = observations.get('github_contents') or {}
            docs_url = (s.get('deployment') or {}).get('documentation_url')
            if docs_url:
                has_docs = True
            elif root_obs.get('state') in ('measured', 'cached'):
                has_docs = any(str(name).lower() in ('docs', 'documentation') for name in (root_obs.get('value') or []))
            else:
                has_docs = None
            release = observation_value(observations, 'releases') or {}
            m = {
                'contributors': observation_value(observations, 'contributors'),
                'last_commit': observation_value(observations, 'last_commit'),
                'license': ((meta.get('license') or {}).get('spdx_id') or None),
                'code_of_conduct': observation_value(observations, 'community_profile'),
                'has_accessibility': file_presence([root_obs, dot_obs], ['accessibility.md']),
                'has_security': file_presence([root_obs, dot_obs], ['security.md']),
                'stars': meta.get('stargazers_count'),
                'forks': meta.get('forks_count'),
                'release_downloads': release.get('downloads'),
                'release_assets': release.get('assets'),
                'releases_12m': None if channel.get('url') else release.get('count_12m'),
                'issue_closure_rate': (observation_value(observations, 'issues') or {}).get('closure_proportion'),
                'median_response_hours': (observation_value(observations, 'issues') or {}).get('median_first_response_hours'),
                'issue_response_proportion': (observation_value(observations, 'issues') or {}).get('response_proportion'),
                'active_contributors_12m': (observation_value(observations, 'contributor_stats') or {}).get('contributors_with_commits'),
                'top_contributor_share': (observation_value(observations, 'contributor_stats') or {}).get('top_contributor_share'),
                'contributor_concentration_hhi': (observation_value(observations, 'contributor_stats') or {}).get('concentration_hhi'),
                'pr_review_proportion': (observation_value(observations, 'pull_requests') or {}).get('reviewed_proportion'),
                'median_review_hours': (observation_value(observations, 'pull_requests') or {}).get('median_first_review_hours'),
                'pr_merge_proportion': (observation_value(observations, 'pull_requests') or {}).get('merged_proportion'),
                'has_docs': has_docs,
                'docs_url': docs_url,
                'homepage': s.get('homepage') or meta.get('homepage'),
                'archived': meta.get('archived'),
                'default_branch': meta.get('default_branch'),
            }
            if not m['license'] or m['license'] == 'NOASSERTION':
                fallback = s['licensing'].get('spdx_expression')
                m['license'] = fallback if fallback and fallback != 'NOASSERTION' else None
            entry['metrics'] = m
            entry['quality'] = quality(entry)
            apply_score(entry)
        else:
            entry['error'] = 'repository metadata unavailable'
            entry['reason'] = collection_reason((observations.get('repository') or {}).get('state', 'collection-error'))
    else:
        entry['reason'] = {
            'unsupported-forge': 'unsupported-forge',
            'invalid-url': 'invalid-url',
            'specification-resource': 'specification-resource',
        }.get(source_state, 'no-public-repository')
    if 'quality' not in entry:
        entry['quality'] = quality(entry)
    # A temporary collection failure must not erase a previous successful item.
    previous_id = (previous or {}).get('repository_id')
    if not previous_id and (previous or {}).get('repo'):
        previous_id = 'github:' + previous['repo'].lower()
    if previous and identity and previous_id == identity['id']:
        if not previous.get('observations') and any(
                (obs or {}).get('state') not in ('measured', 'cached') for obs in entry['observations'].values()):
            entry = merge_health_item(previous, entry, as_of=checked)
            entry['retained_legacy_metrics'] = True
        else:
            entry = merge_health_item(previous, entry, as_of=checked)
    return entry


METHOD = ('Community signals read from GitHub: contributors, last commit, ACCESSIBILITY.md, SECURITY.md, '
          'code of conduct, docs, stars, forks and downloads of files attached to the latest GitHub releases. '
          'Score 0-100 from those signals only; licence and homepage are recorded but not scored, and archived '
          'repositories are not scored. A heuristic from easily read facts: not a measure of how lively, '
          'welcoming or well run a community is, and not quality or security certification. '
          'Coverage, source and accessibility assessment state are recorded separately. The four signals not read '
          'are not scored; an unknown repository fact is shown as unknown and scores zero.')

def write_json_atomic(path, data):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    os.replace(tmp, path)

def rescore():
    path = ROOT / 'data/software-health.json'
    data = json.loads(path.read_text())
    for entry in data.get('items', []):
        entry['quality'] = quality(entry)
        apply_score(entry)
    data['method'] = METHOD
    data['signals'] = SIGNALS
    order = ['schema_version', 'generated_at', 'complete', 'method', 'signals', 'items']
    data = {**{k: data[k] for k in order if k in data}, **data}
    write_json_atomic(path, data)
    scored = sum(1 for i in data['items'] if i.get('score') is not None)
    print(f'Rescored {scored} of {len(data["items"])} records from stored metrics.')

def main():
    ap = argparse.ArgumentParser(description='GitHub health snapshot, resumable and parallel.')
    ap.add_argument('--limit', type=int, default=0, help='process at most N unchecked records this run')
    ap.add_argument('--resume', action='store_true', help='keep previously checked records')
    ap.add_argument('--workers', type=int, default=2, help='parallel repository requests (default 2)')
    ap.add_argument('--rescore', action='store_true',
                    help='recompute scores from the stored metrics, without calling GitHub')
    ap.add_argument('--allow-partial', action='store_true',
                    help='write a snapshot even when repositories could not be read or scores would fall')
    ap.add_argument('--software', action='append', default=[], metavar='ID',
                    help='refresh only these software ids (repeatable or comma-separated); keeps all other records')
    ap.add_argument('--retry-failed', action='store_true',
                    help='refresh records with no score or a last failed attempt')
    ap.add_argument('--refresh-stale', action='store_true',
                    help=f'refresh records older than {STALE_AFTER_DAYS} days or marked stale')
    ap.add_argument('--graphql', action='store_true',
                    help='pilot: read metadata, latest commit, releases, file listings and the issue sample with one GraphQL query; requires GITHUB_TOKEN and falls back to REST')
    args = ap.parse_args()
    global CLIENT
    if args.rescore:
        rescore()
        return 0
    software = json.loads((ROOT / 'data/software.json').read_text())
    checked = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    if args.graphql:
        if TOKEN:
            CLIENT = GitHubGraphQLClient(token=TOKEN, as_of=checked)
        else:
            print('--graphql requires GITHUB_TOKEN; falling back to REST.', file=sys.stderr)
    request_start = getattr(CLIENT, 'request_count', 0)
    previous_all = {}
    previous_scored = 0
    if (ROOT / 'data/software-health.json').exists():
        for h in json.loads((ROOT / 'data/software-health.json').read_text()).get('items', []):
            previous_all[h['software_id']] = h
            if h.get('score') is not None:
                previous_scored += 1
    selection_requested = bool(args.software or args.retry_failed or args.refresh_stale)
    selected = {value for arg in args.software for value in arg.split(',') if value}
    filters = []
    if args.retry_failed:
        filters.append({key for key, value in previous_all.items() if needs_retry(value)})
    if args.refresh_stale:
        filters.append({key for key, value in previous_all.items() if is_stale(value)})
    if filters:
        extra = set.intersection(*filters) if len(filters) > 1 else filters[0]
        selected = selected & extra if selected else extra
    if args.limit and not (args.resume or selection_requested):
        print('--limit requires --resume, --software, --retry-failed or --refresh-stale.',
              file=sys.stderr)
        return 2
    known_ids = {s['id'] for s in software}
    unknown = sorted(selected - known_ids)
    if unknown:
        print(f'Unknown software id(s): {", ".join(unknown)}', file=sys.stderr)
        return 2
    if selection_requested:
        if not selected:
            print('No records matched the requested selection.', file=sys.stderr)
            return 0
        missing_previous = sorted(selected - set(previous_all))
        if missing_previous:
            print(f'Targeted refresh requires an existing full snapshot; missing: {", ".join(missing_previous)}',
                  file=sys.stderr)
            return 2
        pending = [s for s in software if s['id'] in selected]
        items = [previous_all[s['id']] for s in software if s['id'] not in selected]
    else:
        previous = {key: value for key, value in previous_all.items() if args.resume}
        pending = [s for s in software if s['id'] not in previous]
        items = [previous[s['id']] for s in software if s['id'] in previous]
    if args.limit:
        pending = pending[:args.limit]
    attempted = [s['id'] for s in pending]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(collect, s, checked, previous_all.get(s['id'])): s for s in pending}
        for future in as_completed(futures):
            s = futures[future]
            try:
                entry = future.result()
            except Exception as exc:
                repo, _, identity = repo_from(s)
                entry = {'software_id': s['id'], 'repo': repo,
                         'repository_id': identity['id'] if identity else None,
                         'checked_at': checked,
                         'metrics': {}, 'score': None, 'band': 'unknown',
                         'reason': 'metadata-unavailable', 'error': type(exc).__name__}
            items.append(entry)
            print(f"checked {s['id']}: {entry.get('score')}", file=sys.stderr)
    order = {s['id']: i for i, s in enumerate(software)}
    items.sort(key=lambda i: order[i['software_id']])
    checked_n = sum(1 for i in items if i.get('score') is not None)
    unreadable = [i['software_id'] for i in items
                  if i.get('repo') and i.get('score') is None and i.get('reason') != 'archived']
    if unreadable and not args.allow_partial:
        print(f'Retrying {len(unreadable)} unreadable repositories serially: '
              f'{", ".join(unreadable[:5])}{"…" if len(unreadable) > 5 else ""}', file=sys.stderr)
        by_id = {s['id']: s for s in software}
        retried = {}
        for sid in unreadable:
            record = by_id.get(sid)
            if not record:
                continue
            try:
                retried[sid] = collect(record, checked, previous_all.get(sid))
            except Exception as exc:
                repo, _, identity = repo_from(record)
                retried[sid] = {'software_id': sid, 'repo': repo,
                                'repository_id': identity['id'] if identity else None,
                                'checked_at': checked, 'metrics': {}, 'score': None,
                                'band': 'unknown', 'reason': 'metadata-unavailable',
                                'error': type(exc).__name__}
            print(f"retried {sid}: {retried[sid].get('score')}", file=sys.stderr)
        items = [retried.get(i['software_id'], i) for i in items]
        checked_n = sum(1 for i in items if i.get('score') is not None)
        unreadable = [i['software_id'] for i in items
                      if i.get('repo') and i.get('score') is None and i.get('reason') != 'archived']
    if not args.allow_partial and unreadable:
        print(f'Refusing to write: {len(unreadable)} repositories could not be read '
              f'({", ".join(unreadable[:5])}{"…" if len(unreadable) > 5 else ""}). '
              'Fix access or rerun with --resume; use --allow-partial only for a deliberate partial snapshot.',
              file=sys.stderr)
        return 2
    if not args.allow_partial and checked_n < previous_scored:
        print(f'Refusing to write: scores would fall from {previous_scored} to {checked_n}. '
              'Use --allow-partial if that drop is intended and reviewed.', file=sys.stderr)
        return 2
    complete = len(items) == len(software)
    out = {
        'schema_version': '1.0',
        'generated_at': checked,
        'complete': complete,
        'method': METHOD,
        'signals': SIGNALS,
        'items': items,
    }
    write_json_atomic(ROOT / 'data/software-health.json', out)
    by_id = {item['software_id']: item for item in items}
    attempted_entries = [by_id[sid] for sid in attempted if sid in by_id]
    retained = [item['software_id'] for item in attempted_entries
                if item.get('score') is not None and item.get('last_attempt')]
    failed = [item['software_id'] for item in attempted_entries if item.get('score') is None]
    succeeded = [item['software_id'] for item in attempted_entries
                 if item.get('score') is not None and not item.get('last_attempt')]
    diagnostics = {
        'generated_at': checked,
        'software_filter': sorted(selected) if selection_requested else None,
        'retry_failed': args.retry_failed,
        'refresh_stale': args.refresh_stale,
        'planned': len(software),
        'attempted': attempted,
        'succeeded': succeeded,
        'retained_after_failure': retained,
        'failed': failed,
        'rate_limited': RATE_LIMITED,
        'workers': args.workers,
        'complete': len(items) == len(software),
        'github_requests': (getattr(CLIENT, 'request_count', 0) - request_start) if hasattr(CLIENT, 'request_count') else None,
    }
    write_json_atomic(ROOT / 'data/software-health-diagnostics.json', diagnostics)
    print(f'Wrote {len(items)} of {len(software)} records; {checked_n} checked; complete={complete}.')
    if RATE_LIMITED:
        print('GitHub rate limit reached. Results are partial; rerun with --resume later, or set GITHUB_TOKEN.',
              file=sys.stderr)
    return 0

if __name__ == '__main__':
    sys.exit(main())
