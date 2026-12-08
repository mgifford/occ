"""Versioned observation values, states and merge rules.

A previous measured value remains valid evidence when a later collection attempt
fails. Merge that failure into `last_attempt` and record freshness separately;
do not replace a verified value with `None`.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone

MEASURED = 'measured'
CACHED = 'cached'
STALE = 'stale'
PARTIAL = 'partial'
RATE_LIMITED = 'rate-limited'
TIMEOUT = 'timeout'
PENDING = 'pending'
NOT_FOUND = 'not-found'
PERMISSION_DENIED = 'permission-denied'
UNSUPPORTED = 'unsupported'
INVALID_URL = 'invalid-url'
NOT_APPLICABLE = 'not-applicable'
NOT_MEASURED = 'not-measured'
COLLECTION_ERROR = 'collection-error'

STATES = {
    MEASURED, CACHED, STALE, PARTIAL, RATE_LIMITED, TIMEOUT, PENDING, NOT_FOUND,
    PERMISSION_DENIED, UNSUPPORTED, INVALID_URL, NOT_APPLICABLE, NOT_MEASURED,
    COLLECTION_ERROR,
}
FAILURE_STATES = {
    RATE_LIMITED, TIMEOUT, PERMISSION_DENIED, COLLECTION_ERROR,
}
ABSENT_STATES = {NOT_FOUND, NOT_APPLICABLE}
UNMEASURED_STATES = {
    PENDING, RATE_LIMITED, TIMEOUT, PERMISSION_DENIED, UNSUPPORTED, INVALID_URL,
    NOT_MEASURED, COLLECTION_ERROR,
}
DEFAULT_STALE_AFTER_DAYS = 45


@dataclass
class Observation:
    value: object
    state: str
    observed_at: str | None
    attempted_at: str
    source_url: str
    method: str
    http_status: int | None = None
    error_code: str | None = None
    repository_id: str | None = None

    def __post_init__(self):
        if self.state not in STATES:
            raise ValueError(f'unknown observation state: {self.state}')

    def to_dict(self):
        return asdict(self)


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _as_date(value):
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value)[:10]
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def freshness_for(observed_at, as_of=None, stale_after_days=DEFAULT_STALE_AFTER_DAYS):
    """Return current/stale/unknown for an observation date."""
    observed = _as_date(observed_at)
    if observed is None:
        return 'unknown'
    current = _as_date(as_of) or date.today()
    return 'stale' if (current - observed).days > stale_after_days else 'current'


def observation(value, state, source_url, method, observed_at=None, attempted_at=None,
                http_status=None, error_code=None, repository_id=None):
    return Observation(
        value=value,
        state=state,
        observed_at=observed_at,
        attempted_at=attempted_at or utc_now(),
        source_url=source_url,
        method=method,
        http_status=http_status,
        error_code=error_code,
        repository_id=repository_id,
    )


def merge_observation(previous, incoming, as_of=None,
                      stale_after_days=DEFAULT_STALE_AFTER_DAYS):
    """Keep a measured value through a failed refresh.

    `previous` and `incoming` are dicts as stored in JSON. A measured incoming
    value replaces the old one. A failed incoming attempt is attached as
    `last_attempt`; the measured value and `observed_at` are retained, and
    `freshness` is computed from the observation age.
    """
    if not previous:
        return incoming
    if (previous.get('repository_id') and incoming.get('repository_id')
            and previous['repository_id'] != incoming['repository_id']):
        return incoming
    if incoming.get('state') in (MEASURED, CACHED, PARTIAL) and incoming.get('value') is not None:
        return incoming
    if previous.get('state') not in (MEASURED, CACHED, PARTIAL) or previous.get('observed_at') is None:
        return incoming
    merged = dict(previous)
    merged['freshness'] = freshness_for(previous.get('observed_at'), as_of, stale_after_days)
    merged['last_attempt'] = incoming
    if incoming.get('state') == PARTIAL:
        merged['freshness'] = 'current'
    return merged


def merge_observations(previous, incoming, as_of=None, stale_after_days=DEFAULT_STALE_AFTER_DAYS):
    """Merge two dictionaries of named observations."""
    keys = set(previous or {}) | set(incoming or {})
    return {
        key: merge_observation((previous or {}).get(key), (incoming or {}).get(key),
                               as_of=as_of, stale_after_days=stale_after_days)
        for key in sorted(keys)
    }


def is_measured(obs):
    return bool(obs) and obs.get('state') in (MEASURED, CACHED)


def file_presence(observations, names):
    """True/False/None for a file across root and .github observations.

    Returns False only when every supplied observation is either measured (and
    the file is absent) or a verified 404. Any failed or unread observation
    makes the result unknown.
    """
    wanted = {name.lower() for name in names}
    absent = False
    unknown = False
    for obs in observations:
        if not obs:
            unknown = True
            continue
        if obs.get('state') in (MEASURED, CACHED):
            values = obs.get('value') or []
            if any(str(value).lower() in wanted for value in values):
                return True
            absent = True
        elif obs.get('state') == NOT_FOUND:
            absent = True
        else:
            unknown = True
    if unknown:
        return None
    return False if absent else None


def presence(obs):
    """True/False/None for a file or directory observation.

    A verified 404 is a measured absence for a path within a repository that was
    otherwise readable. A collection failure is None, never False.
    """
    if not obs:
        return None
    if obs.get('state') in (MEASURED, CACHED):
        return bool(obs.get('value'))
    if obs.get('state') == NOT_FOUND:
        return False
    return None
