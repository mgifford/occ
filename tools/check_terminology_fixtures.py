#!/usr/bin/env python3
"""Validate the synthetic terminology fixtures. Offline; no server is called."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / 'demo/terminology/fixtures'

def main():
    data = json.loads((FIX / 'synthetic-terminology.json').read_text())
    cases = json.loads((FIX / 'cases.json').read_text())
    errors = []
    systems = {s['url']: s for s in data['code_systems']}
    codes = {(s['url'], c['code']): c for s in data['code_systems'] for c in s['concepts']}
    for s in data['code_systems']:
        if not s['concepts']:
            errors.append(f"{s['id']}: no concepts")
    for vs in data['value_sets']:
        for code in vs['includes']:
            if (vs['system'], code) not in codes:
                errors.append(f"{vs['id']}: unknown code {code}")
    for cm in data['concept_maps']:
        for e in cm['elements']:
            if (cm['target'], e['target_code']) not in codes:
                errors.append(f"{cm['id']}: target missing {e['target_code']}")
            if (cm['source'], e['source_code']) not in codes:
                errors.append(f"{cm['id']}: source missing {e['source_code']}")
    required = {'valid', 'invalid', 'wrong-system', 'wrong-version', 'inactive', 'ambiguous', 'translation', 'missing-translation', 'unavailable', 'stale'}
    seen = {c['category'] for c in cases['cases']}
    missing = required - seen
    if missing:
        errors.append(f"missing case categories: {sorted(missing)}")
    ids = [c['id'] for c in cases['cases']]
    if len(ids) != len(set(ids)):
        errors.append('duplicate case ids')
    if errors:
        print('Terminology fixtures FAILED:')
        for e in errors: print(' -', e)
        return False
    print(f"Terminology fixtures valid: {len(codes)} synthetic codes, {len(data['value_sets'])} value sets, {len(data['concept_maps'])} maps, {len(cases['cases'])} cases (not executed).")
    return True

if __name__ == '__main__':
    sys.exit(0 if main() else 1)
