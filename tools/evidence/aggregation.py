"""Merge rules for health items and observation groups."""
from .observations import freshness_for, merge_observations

FAILURE_REASONS = {
    'rate-limited': 'rate-limited',
    'timeout': 'timeout',
    'permission-denied': 'permission-denied',
    'collection-error': 'collection-error',
    'pending': 'metadata-pending',
    'not-found': 'repository-not-found',
    'unsupported': 'unsupported-forge',
    'invalid-url': 'invalid-url',
}


def merge_health_item(previous, incoming, as_of=None):
    """Preserve a previous successful item when a refresh fails.

    The legacy score and metrics stay untouched. `last_attempt` records the new
    failure and `freshness` records whether the retained observation is old.
    """
    if incoming.get('score') is not None or not previous:
        return incoming
    if not previous.get('metrics'):
        return incoming
    merged = dict(previous)
    merged['freshness'] = freshness_for(previous.get('checked_at'), as_of)
    merged['last_attempt'] = {
        'checked_at': incoming.get('checked_at'),
        'reason': incoming.get('reason') or incoming.get('error') or 'metadata-unavailable',
        'error': incoming.get('error'),
    }
    return merged


def merge_observation_sets(previous, incoming, as_of=None):
    return merge_observations(previous, incoming, as_of=as_of)


def collection_reason(state):
    return FAILURE_REASONS.get(state, state)
