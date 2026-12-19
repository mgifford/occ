"""Opt-in GitHub GraphQL snapshot, modelled on dpg-dpi-govstack-map PR #59.

One POST reads repository metadata, the latest commit, ten recent releases with
asset downloads, and the root and .github file names. Contributor data, issue
sampling and pull-request review sampling stay on REST in this pilot. If a
field is absent because of a GraphQL error, the caller falls back to REST for
that field. If the query fails as a whole, every overridden method falls back.

The pilot is enabled only by ``health_snapshot.main(..., --graphql)`` with a
token. It is a fetch optimisation, not a new source of evidence or a change to
the Community Health scoring model.
"""
from datetime import date, datetime, timedelta, timezone
from urllib.error import URLError, HTTPError

from .github import GitHubClient, observation_dict
from .http import request_json

GRAPHQL_URL = 'https://api.github.com/graphql'
GRAPHQL_METHOD = 'POST GraphQL repository snapshot'
MEASURED = 'measured'

# These are exactly the repository fields OCC consumes for metadata, latest
# commit, releases and the two file listings. They match the map query's
# validated fields, plus licenseInfo, homepageUrl and defaultBranchRef.name.
SNAPSHOT_QUERY = '''query RepositorySnapshot($owner: String!, $name: String!, $since: GitTimestamp!) {
  repository(owner: $owner, name: $name) {
    stargazerCount
    forkCount
    isArchived
    homepageUrl
    pushedAt
    licenseInfo { spdxId }
    defaultBranchRef {
      name
      target {
        ... on Commit {
          committedDate
          history(since: $since) { totalCount }
        }
      }
    }
    releases(first: 10, orderBy: {field: CREATED_AT, direction: DESC}) {
      totalCount
      nodes {
        tagName
        publishedAt
        releaseAssets(first: 100) { nodes { downloadCount } }
      }
    }
    root: object(expression: "HEAD:") { ... on Tree { entries { name } } }
    dotGithub: object(expression: "HEAD:.github") { ... on Tree { entries { name } } }
  }
}'''


def _now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _obs(value, when, state=MEASURED, http_status=200):
    return observation_dict(value, state, GRAPHQL_URL, GRAPHQL_METHOD,
                            observed_at=when if state == MEASURED and value is not None else None,
                            attempted_at=when, http_status=http_status)


def error_fields(payload):
    """Return repository field names that GraphQL could not resolve.

    GitHub returns HTTP 200 with an errors array for partial failures. A path
    starting at ``repository`` names the field that must fall back to REST.
    Field errors are not converted into measured zero/empty values.
    """
    blocked = set()
    for error in payload.get('errors') or []:
        path = error.get('path') or []
        if len(path) > 1 and path[0] == 'repository':
            blocked.add(str(path[1]))
        elif path:
            blocked.add(str(path[0]))
    return blocked


def normalize_snapshot(payload, since, as_of=None):
    """Return OCC-shaped observation values for the fields the query can read.

    Only fields that are present and not named by a GraphQL error path are
    returned. Missing dictionary keys are how the caller knows to call REST.
    """
    data = payload.get('data') or {}
    repository = data.get('repository')
    if not isinstance(repository, dict):
        return {}
    blocked = error_fields(payload)
    out = {}
    when = _now()
    cutoff = (date.fromisoformat(str(as_of or date.today())[:10]) - timedelta(days=365)).isoformat()

    if 'stargazerCount' not in blocked and repository.get('stargazerCount') is not None:
        license_info = repository.get('licenseInfo') or {}
        default_ref = repository.get('defaultBranchRef') or {}
        target = default_ref.get('target') or {}
        out['repository'] = _obs({
            'default_branch': default_ref.get('name'),
            'archived': repository.get('isArchived'),
            'stargazers_count': repository.get('stargazerCount'),
            'forks_count': repository.get('forkCount'),
            'homepage': repository.get('homepageUrl'),
            'license': {'spdx_id': license_info.get('spdxId')},
            'pushed_at': repository.get('pushedAt'),
        }, when)
    if 'defaultBranchRef' not in blocked:
        target = ((repository.get('defaultBranchRef') or {}).get('target') or {})
        committed = target.get('committedDate')
        if committed is not None:
            out['latest_commit'] = _obs(committed, when)
    if 'releases' not in blocked and isinstance(repository.get('releases'), dict):
        nodes = repository['releases'].get('nodes') or []
        assets = [asset for release in nodes for asset in
                  ((release.get('releaseAssets') or {}).get('nodes') or [])]
        published = [release.get('publishedAt') for release in nodes if release.get('publishedAt')]
        out['releases'] = _obs({
            'downloads': sum(int(asset.get('downloadCount') or 0) for asset in assets),
            'assets': len(assets),
            'releases': len(nodes),
            'count_12m': sum(1 for stamp in published if stamp[:10] >= cutoff),
            'latest_published': max(published, default=None),
        }, when)
    if 'root' not in blocked and isinstance(repository.get('root'), dict):
        out['root_contents'] = _obs(sorted(entry.get('name') for entry in
                                            (repository['root'].get('entries') or [])
                                            if entry.get('name')), when)
    if 'dotGithub' not in blocked and 'dotGithub' in repository:
        dot = repository.get('dotGithub')
        out['github_contents'] = _obs(sorted(entry.get('name') for entry in
                                              ((dot or {}).get('entries') or []) if entry.get('name')), when)
    return out


class GitHubGraphQLClient(GitHubClient):
    """GitHubClient with one cached GraphQL snapshot per repository.

    Only methods whose result the query returns are overridden. On any
    missing field or failed query the original REST method runs. request_count
    includes the one POST so the pilot can compare calls with the REST path.
    """

    def __init__(self, *args, as_of=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.as_of = as_of
        self._snapshots = {}

    def _snapshot(self, identity):
        key = identity.get('full_name') or identity.get('id')
        if key in self._snapshots:
            return self._snapshots[key]
        if not self.token:
            self._snapshots[key] = {}
            return {}
        anchor = date.fromisoformat(str(self.as_of or date.today())[:10])
        since = (anchor - timedelta(days=365)).isoformat() + 'T00:00:00Z'
        payload = {'query': SNAPSHOT_QUERY, 'variables': {
            'owner': identity['owner'], 'name': identity['name'], 'since': since}}
        self.request_count += 1
        try:
            result = request_json(GRAPHQL_URL, headers=self._headers(), timeout=45,
                                  retries=1, opener=self.opener, sleep=self.sleep,
                                  jitter=self.jitter, method='POST', data=payload)
        except (URLError, HTTPError):
            result = None
        if result is None or result.state != MEASURED or not isinstance(result.data, dict):
            self._snapshots[key] = {}
            return {}
        self._snapshots[key] = normalize_snapshot(result.data, since, as_of=self.as_of or date.today())
        return self._snapshots[key]

    def repository(self, identity):
        if 'repository' in self._snapshot(identity):
            return self._snapshot(identity)['repository']
        return super().repository(identity)

    def latest_commit(self, identity):
        if 'latest_commit' in self._snapshot(identity):
            return self._snapshot(identity)['latest_commit']
        return super().latest_commit(identity)

    def releases(self, identity, count=10, as_of=None):
        if 'releases' in self._snapshot(identity) and count == 10:
            return self._snapshot(identity)['releases']
        return super().releases(identity, count=count, as_of=as_of)

    def root_and_github_files(self, identity):
        snapshot = self._snapshot(identity)
        root = snapshot.get('root_contents') or super().contents(identity)
        if 'github_contents' in snapshot:
            dot = snapshot['github_contents']
        else:
            dot = self.contents(identity, '.github')
            if dot['state'] == 'not-found':
                dot = {**dot, 'value': []}
        return root, dot
