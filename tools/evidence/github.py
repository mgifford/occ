"""GitHub API adapter that returns explicit observations."""
import re
import threading
import time
from datetime import date, datetime, time as dt_time, timedelta

from .http import ConditionalCache, request_json
from .observations import NOT_FOUND, PARTIAL, PENDING, observation


def observation_dict(*args, **kwargs):
    return observation(*args, **kwargs).to_dict()

API = 'https://api.github.com'
LINK_LAST = re.compile(r'[?&]page=(\d+)>;\s*rel="last"')


class GitHubClient:
    def __init__(self, token=None, cache=None, opener=None, sleep=None, jitter=None):
        self.token = token
        self.cache = cache if cache is not None else ConditionalCache()
        self.opener = opener
        self.sleep = sleep
        self.jitter = jitter
        # Count issued requests for the snapshot diagnostics. A conditional 304 is still a request.
        self.request_count = 0
        self._request_lock = threading.Lock()

    def _headers(self):
        headers = {'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
        if self.token:
            headers['Authorization'] = 'Bearer ' + self.token
        return headers

    def _request_until_ready(self, url, attempts=3):
        result = None
        for attempt in range(attempts):
            result = self._request(None, url)
            if result.state != PENDING:
                return result
            if attempt + 1 < attempts:
                (self.sleep or time.sleep)(2)
        return result

    def _record_request(self):
        with self._request_lock:
            self.request_count += 1

    def _request(self, path, url=None):
        self._record_request()
        kwargs = {'headers': self._headers(), 'cache': self.cache}
        if self.opener is not None:
            kwargs['opener'] = self.opener
        if self.sleep is not None:
            kwargs['sleep'] = self.sleep
        if self.jitter is not None:
            kwargs['jitter'] = self.jitter
        return request_json(url or API + path, **kwargs)

    def repository(self, identity):
        return self._request(f"/repos/{identity['full_name']}").as_observation(
            f"GET /repos/{identity['full_name']}").to_dict()

    def contributors(self, identity):
        url = f"{API}/repos/{identity['full_name']}/contributors?per_page=1&anon=1"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            link = result.headers.get('Link') or result.headers.get('link') or ''
            match = LINK_LAST.search(link)
            value = int(match.group(1)) if match else len(result.data)
        return observation_dict(value, result.state, url, 'GET contributors?per_page=1&anon=1',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def latest_commit(self, identity):
        url = f"{API}/repos/{identity['full_name']}/commits?per_page=1"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list) and result.data:
            value = ((result.data[0].get('commit') or {}).get('committer') or {}).get('date')
        return observation_dict(value, result.state, url, 'GET commits?per_page=1',
                           observed_at=result.attempted_at if value else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def contents(self, identity, path=''):
        suffix = f'/{path.strip("/")}' if path else ''
        url = f"{API}/repos/{identity['full_name']}/contents{suffix}"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            value = sorted(item.get('name') for item in result.data if item.get('name'))
        return observation_dict(value, result.state, url, f'GET contents/{path}'.rstrip('/'),
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def releases(self, identity, count=10, as_of=None):
        url = f"{API}/repos/{identity['full_name']}/releases?per_page={count}"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            assets = [asset for release in result.data for asset in (release.get('assets') or [])]
            published = [release.get('published_at') for release in result.data if release.get('published_at')]
            try:
                cutoff = date.fromisoformat(str(as_of or date.today())[:10]) - timedelta(days=365)
            except ValueError:
                cutoff = date.today() - timedelta(days=365)
            value = {
                'downloads': sum(int(asset.get('download_count') or 0) for asset in assets),
                'assets': len(assets),
                'releases': len(result.data),
                'count_12m': sum(1 for item in published if item[:10] >= cutoff.isoformat()),
                'latest_published': max(published, default=None),
            }
        return observation_dict(value, result.state, url, f'GET releases?per_page={count}',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def commits_since(self, identity, since, cap=100):
        url = f"{API}/repos/{identity['full_name']}/commits?since={since}T00:00:00Z&per_page={cap}"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            dates = [((item.get('commit') or {}).get('committer') or {}).get('date') for item in result.data]
            dates = [item[:10] for item in dates if item]
            weeks = sorted({date.fromisoformat(item).isocalendar()[:2] for item in dates})
            value = {
                'sampled_commits': len(dates),
                'capped': len(result.data) >= cap,
                'active_weeks_sampled': len(weeks),
                'latest': max(dates, default=None),
            }
        return observation_dict(value, PARTIAL if value is not None and value['capped'] else result.state,
                           url, f'GET commits?since={since}&per_page={cap}',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code='collection-cap' if value is not None and value['capped'] else result.error_code)

    def languages(self, identity):
        url = f"{API}/repos/{identity['full_name']}/languages"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, dict):
            total = sum(int(v) for v in result.data.values() if isinstance(v, int))
            value = {'bytes': result.data, 'total': total}
        return observation_dict(value, result.state, url, 'GET languages',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)


    def community_profile(self, identity):
        url = f"{API}/repos/{identity['full_name']}/community/profile"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, dict):
            coc = (result.data.get('files') or {}).get('code_of_conduct') or {}
            value = coc.get('html_url') or coc.get('name') or False
        return observation_dict(value, result.state, url, 'GET community/profile',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)


    def file_text(self, identity, path):
        url = f"{API}/repos/{identity['full_name']}/contents/{path.strip('/')}"
        result = self._request(None, url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, dict):
            import base64
            try:
                value = base64.b64decode(result.data.get('content') or '').decode('utf-8')
            except (ValueError, UnicodeDecodeError):
                value = None
        return observation_dict(value, result.state, url, f'GET contents/{path}',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)




    def pull_sample(self, identity, since, sample=10):
        """Sample recent PRs and measure human review and merge evidence."""
        pulls_url = (f"{API}/repos/{identity['full_name']}/pulls?"
                     f"state=all&sort=updated&direction=desc&per_page={max(sample * 2, 20)}")
        result = self._request(None, pulls_url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            candidates = [pull for pull in result.data if str(pull.get('updated_at') or '')[:10] >= since]
            pulls = candidates[:sample]
            reviewed = 0
            merged = 0
            review_hours = []
            errors = 0
            bots = 0
            for pull in pulls:
                if pull.get('merged_at'):
                    merged += 1
                number = pull.get('number')
                if not number:
                    continue
                reviews_url = f"{API}/repos/{identity['full_name']}/pulls/{number}/reviews?per_page=100"
                reviews = self._request(None, reviews_url)
                if reviews.state not in ('measured', 'cached') or not isinstance(reviews.data, list):
                    errors += 1
                    continue
                author = ((pull.get('user') or {}).get('login') or '').lower()
                first = None
                for review in reviews.data:
                    user = review.get('user') or {}
                    login = (user.get('login') or '').lower()
                    if login == author:
                        continue
                    if user.get('type') == 'Bot' or login.endswith('[bot]') or login in {
                            'dependabot', 'renovate', 'github-actions', 'codecov', 'sonarcloud'}:
                        bots += 1
                        continue
                    first = review.get('submitted_at')
                    break
                if first and pull.get('created_at'):
                    try:
                        from datetime import datetime
                        start = datetime.fromisoformat(pull['created_at'].replace('Z', '+00:00'))
                        end = datetime.fromisoformat(first.replace('Z', '+00:00'))
                        review_hours.append(max(0, (end - start).total_seconds() / 3600))
                        reviewed += 1
                    except ValueError:
                        pass
            review_hours.sort()
            median = None
            if review_hours:
                middle = len(review_hours) // 2
                median = round(review_hours[middle], 2) if len(review_hours) % 2 else round(
                    (review_hours[middle - 1] + review_hours[middle]) / 2, 2)
            value = {
                'sampled': len(pulls),
                'candidate_pulls': len(candidates),
                'capped': len(candidates) >= sample,
                'reviewed': reviewed,
                'reviewed_proportion': round(reviewed / len(pulls), 3) if pulls else None,
                'median_first_review_hours': median,
                'merged': merged,
                'merged_proportion': round(merged / len(pulls), 3) if pulls else None,
                'review_errors': errors,
                'bots_excluded': bots,
                'window_start': since,
            }
        state = result.state
        error_code = result.error_code
        if value is not None and value['review_errors']:
            state = 'partial'
            error_code = 'review-collection-error'
        return observation_dict(value, state, pulls_url, 'GET pulls + reviews',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=error_code)

    def issues_sample(self, identity, since, sample=10):
        """Sample recent issues and compute human first-response/closure measures.

        The sample is updated-descending within the window. PRs are excluded, the
        issue author's own comments are excluded, and bot accounts are excluded.
        """
        issues_url = (f"{API}/repos/{identity['full_name']}/issues?"
                      f"state=all&sort=updated&direction=desc&since={since}T00:00:00Z&per_page={max(sample * 2, 20)}")
        result = self._request(None, issues_url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            issues = [issue for issue in result.data if not issue.get('pull_request')][:sample]
            capped = len([issue for issue in result.data if not issue.get('pull_request')]) >= sample
            response_hours = []
            responded = 0
            closed = 0
            unanswered = 0
            bots = 0
            comment_errors = 0
            comments_capped = False
            for issue in issues:
                if issue.get('state') == 'closed':
                    closed += 1
                number = issue.get('number')
                if not number:
                    continue
                comments_url = f"{API}/repos/{identity['full_name']}/issues/{number}/comments?per_page=100"
                comments = self._request(None, comments_url)
                if comments.state not in ('measured', 'cached') or not isinstance(comments.data, list):
                    unanswered += 1
                    comment_errors += 1
                    continue
                if len(comments.data) >= 100:
                    comments_capped = True
                author = ((issue.get('user') or {}).get('login') or '').lower()
                first = None
                for comment in comments.data:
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
                        from datetime import datetime, timezone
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
            value = {
                'sampled': len(issues),
                'candidate_issues': len([issue for issue in result.data if not issue.get('pull_request')]),
                'capped': capped,
                'responded': responded,
                'unanswered': unanswered,
                'response_proportion': round(responded / len(issues), 3) if issues else None,
                'median_first_response_hours': median,
                'closed': closed,
                'closure_proportion': round(closed / len(issues), 3) if issues else None,
                'bots_excluded': bots,
                'comment_errors': comment_errors,
                'comments_capped': comments_capped,
                'window_start': since,
            }
        state = result.state
        error_code = result.error_code
        if value is not None and comment_errors:
            state = 'partial'
            error_code = 'comment-collection-error'
        return observation_dict(value, state, issues_url, 'GET issues + comments',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=error_code)


    def contributor_stats(self, identity, as_of=None):
        url = f"{API}/repos/{identity['full_name']}/stats/contributors"
        result = self._request_until_ready(url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, list):
            try:
                cutoff = date.fromisoformat(str(as_of or date.today())[:10]).toordinal() - 365
                cutoff = date.fromordinal(cutoff)
            except ValueError:
                cutoff = date.today() - timedelta(days=365)
            cutoff_epoch = int(datetime.combine(cutoff, dt_time.min).timestamp())
            totals = []
            for contributor in result.data:
                weeks = contributor.get('weeks') or []
                commits = sum(int(week.get('c') or 0) for week in weeks
                              if isinstance(week.get('w'), (int, float)) and week['w'] >= cutoff_epoch)
                if commits:
                    totals.append(commits)
            total = sum(totals)
            value = {
                'contributors_with_commits': len(totals),
                'total_commits': total,
                'top_contributor_share': round(max(totals) / total, 3) if total else None,
                'concentration_hhi': round(sum((count / total) ** 2 for count in totals), 3) if total else None,
                'weeks': 52,
                'window_start': cutoff.isoformat(),
            }
        return observation_dict(value, result.state, url, 'GET stats/contributors',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def participation(self, identity):
        url = f"{API}/repos/{identity['full_name']}/stats/participation"
        result = self._request_until_ready(url)
        value = None
        if result.state in ('measured', 'cached') and isinstance(result.data, dict):
            weeks = result.data.get('all')
            if isinstance(weeks, list):
                value = {'commits_12m': sum(int(x) for x in weeks if isinstance(x, int)),
                         'active_weeks': sum(1 for x in weeks if isinstance(x, int) and x > 0),
                         'weeks': len(weeks)}
        return observation_dict(value, result.state, url, 'GET stats/participation',
                           observed_at=result.attempted_at if value is not None else None,
                           attempted_at=result.attempted_at, http_status=result.status,
                           error_code=result.error_code)

    def root_and_github_files(self, identity):
        """Return root and .github list observations. A missing .github is a verified absence."""
        root = self.contents(identity)
        dot = self.contents(identity, '.github')
        if dot['state'] == NOT_FOUND:
            dot = {**dot, 'value': []}
        return root, dot
