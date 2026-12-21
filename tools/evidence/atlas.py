"""Import and merge repository-level observations from the DPI Ecosystem Atlas.

Observations are scoped by canonical repository identity as well as metric. Use
``merge_import`` for one repository's flat metric map, or
``merge_import_batch`` for a repository-scoped collection. The importer is
deliberately conservative: it never overwrites a newer local measurement, never
accepts a failed import as a value, and refuses observations whose canonical
repository identity cannot be verified.
"""
import re
from datetime import date

from .observations import CACHED, MEASURED, PARTIAL, STATES

METRIC_RE = re.compile(r'^[a-z0-9][a-z0-9_.-]*$')
REPOSITORY_RE = re.compile(r'^(?:github|gitlab):[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+$')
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


def _valid_repository_id(value):
    return isinstance(value, str) and bool(REPOSITORY_RE.fullmatch(value))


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
    if not isinstance(payload.get('source'), str) or not payload.get('source').strip():
        errors.append('source must be a non-empty string')
    observations = payload.get('observations')
    if not isinstance(observations, list):
        errors.append('observations must be an array')
        return errors
    if not observations:
        errors.append('observations must not be empty')
    for index, obs in enumerate(observations):
        label = f'observations[{index}]'
        if not isinstance(obs, dict):
            errors.append(f'{label} must be an object')
            continue
        missing = REQUIRED - set(obs)
        if missing:
            errors.append(f'{label} missing {", ".join(sorted(missing))}')
            continue
        if not _valid_repository_id(obs['repository_id']):
            errors.append(f'{label} repository_id is not a canonical forge id')
        if not isinstance(obs['metric'], str) or not METRIC_RE.fullmatch(obs['metric']):
            errors.append(f'{label} metric is invalid')
        if not isinstance(obs['state'], str) or obs['state'] not in STATES:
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


def _diagnostics(payload, imported_at):
    return {
        'source': payload.get('source'),
        'methodology': payload.get('methodology'),
        'imported_at': imported_at or date.today().isoformat(),
        'accepted': [],
        'rejected': [],
    }


def _accepted(diagnostics, obs):
    diagnostics['accepted'].append({
        'repository_id': obs['repository_id'],
        'metric': obs['metric'],
    })


def _rejected(diagnostics, obs, reason):
    diagnostics['rejected'].append({
        'repository_id': obs.get('repository_id'),
        'metric': obs.get('metric'),
        'state': obs.get('state'),
        'observed_at': obs.get('observed_at'),
        'reason': reason,
    })


def merge_import(local_observations, payload, imported_at=None):
    """Merge a single repository's observations into its flat metric map.

    The payload must contain observations for exactly one repository. A
    multi-repository payload belongs in :func:`merge_import_batch`, which keeps
    one metric map per repository and calls this function separately for each.
    """
    errors = validate_payload(payload)
    if errors:
        raise ValueError('invalid Atlas import: ' + '; '.join(errors))
    repositories = {obs['repository_id'] for obs in payload['observations']}
    if len(repositories) != 1:
        raise ValueError(
            'merge_import requires one repository; '
            'use merge_import_batch for a multi-repository payload'
        )
    repository_id = next(iter(repositories))
    merged = dict(local_observations or {})
    diagnostics = _diagnostics(payload, imported_at)
    diagnostics['repository_id'] = repository_id
    for obs in payload['observations']:
        metric = obs['metric']
        incoming = dict(obs)
        incoming['imported_from'] = {
            'source': payload.get('source'),
            'methodology': payload.get('methodology'),
            'imported_at': diagnostics['imported_at'],
        }
        previous = merged.get(metric)
        if previous is not None:
            previous_id = previous.get('repository_id')
            if previous_id and previous_id != repository_id:
                _rejected(diagnostics, obs, 'repository identity changed')
                continue
        if incoming['state'] not in ACCEPTABLE_STATES:
            _rejected(diagnostics, obs, f"import state {incoming['state']}")
            continue
        if previous is not None and previous.get('state') in ACCEPTABLE_STATES:
            if _date(previous.get('observed_at')) >= _date(incoming.get('observed_at')):
                _rejected(diagnostics, obs, 'local observation is newer or equal')
                continue
        merged[metric] = incoming
        _accepted(diagnostics, obs)
    return merged, diagnostics


def _local_scope_errors(local_by_repository):
    errors = []
    if local_by_repository is None:
        return errors
    if not isinstance(local_by_repository, dict):
        return ['local observations must be an object of repository maps']
    for repository_id, observations in local_by_repository.items():
        if not _valid_repository_id(repository_id):
            errors.append(f'{repository_id!r} is not a canonical forge id')
            continue
        if not isinstance(observations, dict):
            errors.append(f'{repository_id} observations must be an object')
            continue
        for metric, previous in observations.items():
            if not isinstance(previous, dict):
                errors.append(f'{repository_id} {metric} must be an object')
            elif previous.get('repository_id') and previous['repository_id'] != repository_id:
                errors.append(
                    f'{repository_id} {metric} observation is scoped to '
                    f'{previous["repository_id"]}'
                )
    return errors


def merge_import_batch(local_by_repository, payload, imported_at=None):
    """Merge a payload into a repository-scoped collection of observations.

    ``local_by_repository`` maps a canonical repository ID to that repository's
    metric-keyed observation map. The returned mapping has the same shape. Each
    repository is merged by a separate :func:`merge_import` call, so equal metric
    names in different repositories cannot collide and a failure in one does not
    affect another.
    """
    errors = validate_payload(payload)
    if errors:
        raise ValueError('invalid Atlas import: ' + '; '.join(errors))
    local = {} if local_by_repository is None else local_by_repository
    scope_errors = _local_scope_errors(local)
    if scope_errors:
        raise ValueError('invalid repository-scoped observations: ' + '; '.join(scope_errors))
    merged = {
        repository_id: dict(observations)
        for repository_id, observations in local.items()
    }
    diagnostics = _diagnostics(payload, imported_at)
    diagnostics['repositories'] = {}
    grouped = {}
    for obs in payload['observations']:
        grouped.setdefault(obs['repository_id'], []).append(obs)
    for repository_id, observations in grouped.items():
        group_payload = dict(payload)
        group_payload['observations'] = observations
        merged_repo, repo_diagnostics = merge_import(
            merged.get(repository_id, {}),
            group_payload,
            imported_at=diagnostics['imported_at'],
        )
        diagnostics['repositories'][repository_id] = repo_diagnostics
        diagnostics['accepted'].extend(repo_diagnostics['accepted'])
        diagnostics['rejected'].extend(repo_diagnostics['rejected'])
        if merged_repo or repository_id in merged:
            merged[repository_id] = merged_repo
    return merged, diagnostics
