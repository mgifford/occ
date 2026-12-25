#!/usr/bin/env python3
"""Validate canonical records against the published JSON Schemas.

This is a development and CI check. It needs the `jsonschema` package; the site
generator itself remains standard-library only.

  python3 -m pip install jsonschema
  python3 tools/validate_schemas.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
try:
    import jsonschema
except ImportError:
    print('jsonschema is not installed; skipping schema validation.')
    print('Install it with: python3 -m pip install jsonschema')
    sys.exit(0)

# (schema, data, mode). mode=items validates each item; mode=document validates the whole file.
TARGETS = [
    ('schemas/block.schema.json', 'data/blocks.json', 'items'),
    ('schemas/who-component.schema.json', 'data/who-dpi-h.json', 'items'),
    ('schemas/who-goals.schema.json', 'data/who-dpi-h-goals.json', 'document'),
    ('schemas/who-review.schema.json', 'data/who-dpi-h-review.json', 'document'),
    ('schemas/who-sources.schema.json', 'data/who-dpi-h-sources.json', 'document'),
    ('schemas/who-adjudication.schema.json', 'data/who-dpi-h-adjudication.json', 'document'),
    ('schemas/govstack-sources.schema.json', 'data/govstack-sources.json', 'document'),
    ('schemas/govstack-mappings.schema.json', 'data/govstack-mappings.json', 'document'),
    ('schemas/govstack-procurement.schema.json', 'data/govstack-procurement.json', 'document'),
    ('schemas/software.schema.json', 'data/software.json', 'items'),
    ('schemas/organization.schema.json', 'data/organizations.json', 'document'),
    ('schemas/assessment.schema.json', 'data/assessments.json', 'items'),
    ('schemas/assessment-triage.schema.json', 'data/assessment-triage.json', 'document'),
    ('schemas/requirement.schema.json', 'data/requirements.json', 'items'),
    ('schemas/research.schema.json', 'data/research.json', 'items'),
    ('schemas/dpg-status.schema.json', 'data/dpg-status.json', 'document'),
    ('schemas/ohs-status.schema.json', 'data/ohs-status.json', 'document'),
    ('schemas/software-health.schema.json', 'data/software-health.json', 'document'),
    ('schemas/software-repositories.schema.json', 'data/software-repositories.json', 'document'),
    ('schemas/software-technical.schema.json', 'data/software-technical.json', 'document'),
    ('schemas/transition.schema.json', 'data/transitions.json', 'document'),
    ('schemas/transition-plan.schema.json', 'demo/scenarios/example-transition-plan.json', 'document'),
    ('schemas/migration-evidence.schema.json', 'demo/migration/evidence/reconciliation-report.json', 'document'),
    ('schemas/governance.schema.json', 'data/governance.json', 'document'),
    ('schemas/research-programme.schema.json', 'data/research-programme.json', 'document'),
    ('schemas/authorization-evidence.schema.json', 'demo/authorization/evidence/authorization-report.json', 'document'),
]


def load(path):
    return json.loads((ROOT / path).read_text())


def main():
    errors = []
    checked = 0
    for schema_path, data_path, mode in TARGETS:
        schema = load(schema_path)
        data = load(data_path)
        validator = jsonschema.Draft202012Validator(schema)
        if mode == 'document':
            subjects = [data]
        elif isinstance(data, list):
            subjects = data
        else:
            subjects = data.get('items', [])
        for index, item in enumerate(subjects):
            checked += 1
            label = data_path if mode == 'document' else f'{data_path}[{index}]'
            for error in sorted(validator.iter_errors(item), key=lambda e: list(e.path)):
                location = '/'.join(str(part) for part in error.path) or '(root)'
                errors.append(f'{label} {location}: {error.message}')
    if errors:
        print(f'Schema validation FAILED with {len(errors)} error(s):')
        for error in errors:
            print(' -', error)
        return 1
    print(f'Schema validation passed: {checked} records across {len(TARGETS)} schemas.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
