#!/usr/bin/env python3
"""Internal dry-run calculator for a v2 Community Health score.

No output is published by the site or API. The legacy score remains authoritative.
Adoption context (stars, forks, downloads) is displayed but never scored.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
WEIGHTS = {'activity': 0.25, 'contributors': 0.30, 'responsiveness': 0.30, 'governance': 0.15}
GATE = 0.60


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def log_cap(value, cap):
    return clamp(math.log1p(max(0, value)) / math.log1p(cap))


def hours_score(value):
    return clamp(1 - (max(0, value) - 24) / (168 - 24))


def signal(identifier, dimension, value, normalize, state='measured', source=None):
    measured = value is not None
    return {
        'id': identifier,
        'dimension': dimension,
        'value': value,
        'normalized': round(normalize(value), 3) if measured else None,
        'measured': measured,
        'state': state,
        'source': source,
    }


def observation(item, key):
    return (item.get('observations') or {}).get(key) or {}


def score_item(item):
    metrics = item.get('metrics') or {}
    commits = observation(item, 'commits_12m')
    contributors = observation(item, 'contributor_stats')
    issues = observation(item, 'issues')
    pulls = observation(item, 'pull_requests')
    commits_value = commits.get('value') if isinstance(commits.get('value'), dict) else {}
    issue_value = issues.get('value') if isinstance(issues.get('value'), dict) else {}
    pull_value = pulls.get('value') if isinstance(pulls.get('value'), dict) else {}

    signals = [
        signal('commits_12m', 'activity', metrics.get('commits_12m'),
               lambda v: log_cap(v, 1000), commits.get('state', 'not-measured'), commits.get('source_url')),
        signal('active_weeks_12m', 'activity', commits_value.get('active_weeks'),
               lambda v: clamp(v / 52), commits.get('state', 'not-measured'), commits.get('source_url')),
        signal('active_contributors_12m', 'contributors', metrics.get('active_contributors_12m'),
               lambda v: log_cap(v, 50), contributors.get('state', 'not-measured'), contributors.get('source_url')),
        signal('top_contributor_share', 'contributors', metrics.get('top_contributor_share'),
               lambda v: clamp(1 - v), contributors.get('state', 'not-measured'), contributors.get('source_url')),
        signal('concentration_hhi', 'contributors', metrics.get('contributor_concentration_hhi'),
               lambda v: clamp(1 - v), contributors.get('state', 'not-measured'), contributors.get('source_url')),
        signal('issue_closure', 'responsiveness', metrics.get('issue_closure_rate'),
               lambda v: clamp(v), issues.get('state', 'not-measured'), issues.get('source_url')),
        signal('issue_response_proportion', 'responsiveness', metrics.get('issue_response_proportion'),
               lambda v: clamp(v), issues.get('state', 'not-measured'), issues.get('source_url')),
        signal('median_issue_response_hours', 'responsiveness', metrics.get('median_response_hours'),
               hours_score, issues.get('state', 'not-measured'), issues.get('source_url')),
        signal('pr_review_proportion', 'responsiveness', metrics.get('pr_review_proportion'),
               lambda v: clamp(v), pulls.get('state', 'not-measured'), pulls.get('source_url')),
        signal('median_pr_review_hours', 'responsiveness', metrics.get('median_review_hours'),
               hours_score, pulls.get('state', 'not-measured'), pulls.get('source_url')),
        signal('security_policy', 'governance', metrics.get('has_security'),
               lambda v: 1.0 if v else 0.0, 'repository', 'repository metadata'),
        signal('code_of_conduct', 'governance', metrics.get('code_of_conduct'),
               lambda v: 1.0 if v else 0.0, 'repository', 'repository metadata'),
        signal('documentation', 'governance', metrics.get('has_docs'),
               lambda v: 1.0 if v else 0.0, 'repository', 'repository metadata'),
    ]

    dimensions = {}
    weighted_coverage = 0.0
    for name, weight in WEIGHTS.items():
        selected = [s for s in signals if s['dimension'] == name]
        measured = [s for s in selected if s['measured']]
        coverage = len(measured) / len(selected) if selected else 0.0
        score = sum(s['normalized'] for s in measured) / len(measured) if measured else None
        dimensions[name] = {
            'weight': weight,
            'measured_signals': len(measured),
            'signals': len(selected),
            'coverage': round(coverage, 3),
            'score': round(score * 100, 1) if score is not None else None,
        }
        weighted_coverage += weight * coverage

    available = [(d['weight'], d['score']) for d in dimensions.values() if d['score'] is not None]
    total_weight = sum(weight for weight, _ in available)
    value = round(sum(weight * score for weight, score in available) / total_weight, 1) if total_weight else None
    if weighted_coverage < GATE:
        status = 'insufficient-evidence'
        band = None
    else:
        status = 'provisional'
        band = ('strong' if value >= 80 else 'adequate' if value >= 60
                else 'watch' if value >= 40 else 'limited')
    return {
        'software_id': item['software_id'],
        'methodology_version': '2.0-dry-run',
        'status': status,
        'score': value if status == 'provisional' else None,
        'band': band,
        'evidence_coverage': round(weighted_coverage, 3),
        'gate': GATE,
        'dimensions': dimensions,
        'signals': signals,
        'note': 'Internal dry run only. Adoption is context, not health. Not a clinical, security or conformance assessment.',
    }


def main():
    parser = argparse.ArgumentParser(description='Dry-run a v2 Community Health score.')
    parser.add_argument('--software', action='append', default=[], help='software id; repeatable')
    parser.add_argument('--json', action='store_true', help='emit JSON instead of a table')
    args = parser.parse_args()
    items = json.loads((DATA / 'software-health.json').read_text())['items']
    selected = [x for x in items if not args.software or x['software_id'] in args.software]
    results = [score_item(x) for x in selected]
    if args.json:
        print(json.dumps(results, indent=2))
        return 0
    for result in results:
        print(f"{result['software_id']}: {result['status']} "
              f"score={result['score']} band={result['band']} coverage={result['evidence_coverage']:.0%}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
