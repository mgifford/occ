"""Import and merge repository-level observations from the DPI Ecosystem Atlas.

The importer is deliberately conservative: it never overwrites a newer local
measurement, never accepts a failed import as a value, and refuses observations
whose canonical repository identity cannot be verified.
"""
import re
from datetime import date

from .observations import CACHED, MEASURED, PARTIAL, STATES

METRIC_RE = re.compile(r'^[a-z0-9][a-z0-9_.-]*$')
REQUIRED = {
    'repository_id', 'metric', 'value', 'state', 'observed_at', 'source_url', 'method',
}
ACCEPTABLE_STATES = {MEASURED, CACHED, PARTIAL}


def _valid_date(value):
    try:
        date.fromisoformat(str(value)[:10])
        return True
    except (TypeError, ValueError):
        return False


def validate_payload(payload):
    """Return a list of validation errors for an Atlas import payload."""
    errors = []
    if not isinstance(payload, dict):
        return ['payload must be an object']
    for key in ('schema_version', 'source', 'observations'):
        if key not in payload:
            errors.append(f'missing {key}')
    if payload.get('schema_version') not in ('1.0',):
        errors.append('unsupported schema_version')
    observations = payload.get('observations')
    if not isinstance(observations, list):
        errors.append('observations must be an array')
        return errors
    for index, obs in enumerate(observations):
        label = f'observations[{index}]'
        if not isinstance(obs, dict):
            errors.append(f'{label} must be an object')
            continue
        missing = REQUIRED - set(obs)
        if missing:
            errors.append(f'{label} missing {", ".join(sorted(missing))}')
            continue
        if not str(obs['repository_id']).startswith(('github:', 'gitlab:')):
            errors.append(f'{label} repository_id is not a canonical forge id')
        if not METRIC_RE.match(str(obs['metric'])):
            errors.append(f'{label} metric is invalid')
        if obs['state'] not in STATES:
            errors.append(f'{label} state is invalid')
        if not _valid_date(obs['observed_at']):
            errors.append(f'{label} observed_at is not an ISO date')
        if not isinstance(obs['source_url'], str) or not obs['source_url'].startswith(('https://', 'http://')):
            errors.append(f'{label} source_url is invalid')
        if not isinstance(obs['method'], str) or not obs['method'].strip():
            errors.append(f'{label} method is missing')
    return errors


def _date(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return date.min


def merge_import(local_observations, payload, imported_at=None):
    """Merge an import into local observations.

    Returns (merged_observations, diagnostics). Imported observations carry an
    `imported_from` provenance block; rejected observations never alter local
    evidence.
    """
    errors = validate_payload(payload)
    if errors:
        raise ValueError('invalid Atlas import: ' + '; '.join(errors))
    merged = dict(local_observations or {})
    diagnostics = {
        'source': payload.get('source'),
        'methodology': payload.get('methodology'),
        'imported_at': imported_at or date.today().isoformat(),
        'accepted': [],
        'rejected': [],
    }
    for obs in payload['observations']:
        metric = obs['metric']
        incoming = dict(obs)
        incoming['imported_from'] = {
            'source': payload.get('source'),
            'methodology': payload.get('methodology'),
            'imported_at': diagnostics['imported_at'],
        }
        previous = merged.get(metric)
        if not previous:
            merged[metric] = incoming
            diagnostics['accepted'].append(metric)
            continue
        previous_id = previous.get('repository_id')
        if previous_id and previous_id != obs['repository_id']:
            diagnostics['rejected'].append({'metric': metric, 'reason': 'repository identity changed'})
            continue
        if incoming['state'] not in ACCEPTABLE_STATES:
            diagnostics['rejected'].append({'metric': metric, 'reason': f"import state {incoming['state']}"})
            continue
        previous_state = previous.get('state')
        if previous_state in ACCEPTABLE_STATES:
            if _date(previous.get('observed_at')) >= _date(incoming.get('observed_at')):
                diagnostics['rejected'].append({'metric': metric, 'reason': 'local observation is newer or equal'})
                continue
        merged[metric] = incoming
        diagnostics['accepted'].append(metric)
    return merged, diagnostics
