"""Shared evidence collection primitives for OCC snapshots."""

from .observations import (
    Observation,
    freshness_for,
    merge_observation,
    observation,
)
from .repositories import (
    parse_github_repository,
    parse_repository_url,
    repository_source,
)

__all__ = [
    'Observation',
    'freshness_for',
    'merge_observation',
    'observation',
    'parse_github_repository',
    'parse_repository_url',
    'repository_source',
]
