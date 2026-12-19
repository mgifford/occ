"""Opt-in GitHub GraphQL snapshot, modelled on dpg-dpi-govstack-map PR #59.

One POST reads repository metadata, the latest commit, ten recent releases with
asset downloads, the root and .github file names, and the 10-issue response
sample. Contributor and pull-request review sampling stay on REST. If a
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
SNAPSHOT_QUERY = '''query RepositorySnapshot($owner: String!, $name: String!, $since: GitTimestamp!, $issuesSince: DateTime!) {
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
    sample: issues(first: 20, states: [OPEN, CLOSED], orderBy: {field: UPDATED_AT, direction: DESC}, filterBy: {since: $issuesSince}) {
      nodes {
        number
        createdAt
        updatedAt
        state
        author { login __typename }
        comments(first: 100) { nodes { createdAt author { login __typename } } }
      }
    }
    recentPulls: pullRequests(first: 20, orderBy: {field: UPDATED_AT, direction: DESC}) {
      nodes { updatedAt }
    }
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


def _author(author):
    """Convert a GraphQL author union into the REST user shape OCC summarises."""
    if not isinstance(author, dict):
        return None
    kind = author.get('__typename') or 'User'
    return {'login': author.get('login') or '', 'type': 'Bot' if kind == 'Bot' else kind}


def _issue_sample_value(repository, blocked, since):
    """Summarise the issue sample with the same rules as GitHubClient.issues_sample.

    REST reads a mixed updated-desc page of 20 issues and pull requests, removes
    pull requests, then takes 10 issues. GitHub's GraphQL ``issues`` connection
    already excludes pull requests, so it is merged with the 20 most recently
    updated pull requests to reproduce the REST page before sampling.
    """
    if 'sample' in blocked or 'recentPulls' in blocked:
        return None
    sample = repository.get('sample')
    if not isinstance(sample, dict):
        return None
    issue_nodes = sample.get('nodes') or []
    pull_nodes = (repository.get('recentPulls') or {}).get('nodes') or []
    page = []
    for index, node in enumerate(issue_nodes):
        page.append(('issue', node.get('updatedAt') or '', index, node))
    for index, node in enumerate(pull_nodes):
        page.append(('pull', node.get('updatedAt') or '', index, node))
    page.sort(key=lambda item: item[1], reverse=True)
    page = page[:20]
    issues = []
    candidate_issues = 0
    for kind, _, _, node in page:
        if kind == 'pull':
            continue
        candidate_issues += 1
        if len(issues) >= 10:
            continue
        comments = ((node.get('comments') or {}).get('nodes') or [])
        issues.append({
            'number': node.get('number'),
            'state': str(node.get('state') or '').lower(),
            'created_at': node.get('createdAt'),
            'user': _author(node.get('author')),
            'comments': [{'created_at': comment.get('createdAt'),
                          'user': _author(comment.get('author'))}
                         for comment in comments],
        })
    response_hours = []
    responded = closed = unanswered = bots = 0
    comments_capped = False
    for issue in issues:
        if issue['state'] == 'closed':
            closed += 1
        comments = issue.get('comments') or []
        if len(comments) >= 100:
            comments_capped = True
        author = ((issue.get('user') or {}).get('login') or '').lower()
        first = None
        for comment in comments:
            user = comment.get('user') or {}
            login = (user.get('login') or '').lower()
            if login == author:
                continue
            if user.get('type') == 'Bot' or login.endswith('[bot]') or login in {
                    'dependabot', 'renovate', 'github-actions', 'codecov', 'sonarcloud'}:
                bots += 1
                continue
            first = comment.get('created_at')
            break
        if first and issue.get('created_at'):
            try:
                start = datetime.fromisoformat(issue['created_at'].replace('Z', '+00:00'))
                end = datetime.fromisoformat(first.replace('Z', '+00:00'))
                response_hours.append(max(0, (end - start).total_seconds() / 3600))
                responded += 1
            except ValueError:
                pass
        if not first:
            unanswered += 1
    response_hours.sort()
    median = None
    if response_hours:
        middle = len(response_hours) // 2
        median = round(response_hours[middle], 2) if len(response_hours) % 2 else round(
            (response_hours[middle - 1] + response_hours[middle]) / 2, 2)
    return {
        'sampled': len(issues),
        'candidate_issues': candidate_issues,
        'capped': candidate_issues >= 10,
        'responded': responded,
        'unanswered': unanswered,
        'response_proportion': round(responded / len(issues), 3) if issues else None,
        'median_first_response_hours': median,
        'closed': closed,
        'closure_proportion': round(closed / len(issues), 3) if issues else None,
        'bots_excluded': bots,
        'comment_errors': 0,
        'comments_capped': comments_capped,
        'window_start': str(since)[:10],
    }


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
    issue_value = _issue_sample_value(repository, blocked, since)
    if issue_value is not None:
        out['issues'] = _obs(issue_value, when)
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
            'owner': identity['owner'], 'name': identity['name'], 'since': since,
            'issuesSince': since}}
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

    def issues_sample(self, identity, since, sample=10):
        if 'issues' in self._snapshot(identity) and sample == 10:
            return self._snapshot(identity)['issues']
        return super().issues_sample(identity, since, sample=sample)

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
