#!/usr/bin/env python3
"""Validate synthetic handover fixtures. No clinical test is performed."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def validate():
    data = json.loads((ROOT / 'demo/handover/scenarios.json').read_text())
    errors = []
    if data.get('synthetic') is not True:
        errors.append('fixtures must be marked synthetic')
    ids = set()
    for s in data.get('scenarios', []):
        if s.get('id') in ids:
            errors.append(f'duplicate scenario {s.get("id")}')
        ids.add(s.get('id'))
        for key in ('title', 'from', 'to', 'expected_safe_action', 'indicator_link'):
            if not s.get(key):
                errors.append(f'{s.get("id")}: missing {key}')
        req = s.get('required_information') or []
        if len(req) < 6:
            errors.append(f'{s.get("id")}: fewer than six required items')
        for omission in s.get('simulated_omissions') or []:
            if not isinstance(omission, str) or not omission.strip():
                errors.append(f'{s.get("id")}: empty omission')
    if len(data.get('scenarios', [])) < 4:
        errors.append('expected at least four scenarios')
    if errors:
        print('Handover fixtures FAILED:')
        for e in errors: print(' -', e)
        return False
    print(f"Handover fixtures valid: {len(data['scenarios'])} synthetic scenarios (not executed).")
    return True

if __name__ == '__main__':
    sys.exit(0 if validate() else 1)
