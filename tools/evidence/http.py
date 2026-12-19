"""Bounded HTTP collection with explicit states, retries and conditional cache."""
from __future__ import annotations
import json
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from .observations import (
    CACHED, COLLECTION_ERROR, MEASURED, NOT_FOUND, PARTIAL, PENDING,
    PERMISSION_DENIED, RATE_LIMITED, TIMEOUT,
)

USER_AGENT = 'occ-evidence/1.0'
DEFAULT_TIMEOUT = 25
DEFAULT_RETRIES = 2


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


@dataclass
class HttpResult:
    url: str
    state: str
    status: int | None
    headers: dict
    data: object
    error_code: str | None = None
    attempted_at: str = field(default_factory=now_iso)

    def as_observation(self, method):
        from .observations import observation
        return observation(
            self.data, self.state, self.url, method,
            observed_at=self.attempted_at if self.state in (MEASURED, CACHED) else None,
            attempted_at=self.attempted_at,
            http_status=self.status,
            error_code=self.error_code,
        )


class ConditionalCache:
    """Small in-memory ETag/Last-Modified cache used by one collection run."""

    def __init__(self):
        self.entries = {}

    def headers(self, url):
        entry = self.entries.get(url) or {}
        headers = {}
        if entry.get('etag'):
            headers['If-None-Match'] = entry['etag']
        if entry.get('last_modified'):
            headers['If-Modified-Since'] = entry['last_modified']
        return headers

    def store(self, url, result, data):
        self.entries[url] = {
            'etag': result.headers.get('ETag'),
            'last_modified': result.headers.get('Last-Modified'),
            'data': data,
            'observed_at': result.attempted_at,
        }

    def data(self, url):
        return (self.entries.get(url) or {}).get('data')


def _headers_dict(headers):
    return {key: value for key, value in (headers or {}).items()}


def _retry_after(headers):
    value = _headers_dict(headers).get('Retry-After')
    if not value:
        return None
    try:
        return max(0, min(float(value), 30.0))
    except (TypeError, ValueError):
        try:
            target = parsedate_to_datetime(value)
            return max(0, min((target - datetime.now(timezone.utc)).total_seconds(), 30.0))
        except (TypeError, ValueError):
            return None


def classify_status(status, headers=None, body=None):
    """Map an HTTP status to an observation state and error code."""
    headers = _headers_dict(headers)
    if status == 202:
        return PENDING, 'accepted'
    if status == 304:
        return CACHED, 'not-modified'
    if 200 <= status < 300:
        return MEASURED, None
    if status == 404:
        return NOT_FOUND, 'not-found'
    if status == 401:
        return PERMISSION_DENIED, 'unauthorized'
    if status == 403:
        remaining = headers.get('X-RateLimit-Remaining')
        if remaining == '0' or headers.get('Retry-After'):
            return RATE_LIMITED, 'rate-limited'
        return PERMISSION_DENIED, 'forbidden'
    if status == 429:
        return RATE_LIMITED, 'rate-limited'
    if status in (408, 504):
        return TIMEOUT, 'timeout'
    if status == 422:
        return COLLECTION_ERROR, 'unprocessable'
    if 500 <= status < 600:
        return COLLECTION_ERROR, 'server-error'
    return COLLECTION_ERROR, f'http-{status}'


def _default_opener(request, timeout):
    return urllib.request.urlopen(request, timeout=timeout)


def request_json(url, headers=None, timeout=DEFAULT_TIMEOUT, retries=DEFAULT_RETRIES,
                 cache=None, opener=None, sleep=time.sleep, jitter=None,
                 method='GET', data=None):
    """Fetch JSON with explicit state, conditional headers and bounded retries."""
    opener = opener or _default_opener
    jitter = jitter or (lambda: random.uniform(0, 0.35))
    request_headers = {'Accept': 'application/json', 'User-Agent': USER_AGENT}
    request_headers.update(headers or {})
    if data is not None and 'Content-Type' not in request_headers:
        request_headers['Content-Type'] = 'application/json'
    if cache is not None:
        request_headers.update(cache.headers(url))
    last = None
    for attempt in range(retries + 1):
        request = urllib.request.Request(url, headers=request_headers, method=method,
                                         data=json.dumps(data).encode('utf-8') if data is not None else None)
        try:
            with opener(request, timeout) as response:
                status = getattr(response, 'status', None) or response.getcode()
                response_headers = _headers_dict(getattr(response, 'headers', {}))
                if status == 304:
                    data = cache.data(url) if cache is not None else None
                    return HttpResult(url, CACHED, status, response_headers, data, 'not-modified')
                body = response.read()
                try:
                    data = json.loads(body) if body else None
                except json.JSONDecodeError:
                    return HttpResult(url, COLLECTION_ERROR, status, response_headers, None, 'invalid-json')
                state, error_code = classify_status(status, response_headers)
                if state == PENDING:
                    data = None
                result = HttpResult(url, state, status, response_headers, data, error_code)
                if state == MEASURED and cache is not None:
                    cache.store(url, result, data)
                if state not in (RATE_LIMITED, TIMEOUT, COLLECTION_ERROR) or attempt == retries:
                    return result
                last = result
        except urllib.error.HTTPError as exc:
            response_headers = _headers_dict(exc.headers)
            state, error_code = classify_status(exc.code, response_headers)
            last = HttpResult(url, state, exc.code, response_headers, None, error_code)
            if state not in (RATE_LIMITED, TIMEOUT, COLLECTION_ERROR) or attempt == retries:
                return last
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = HttpResult(url, TIMEOUT, None, {}, None, type(exc).__name__)
            if attempt == retries:
                return last
        if attempt < retries:
            wait = _retry_after(last.headers) if last else None
            if wait is None:
                wait = min(2 ** attempt + jitter(), 8.0)
            sleep(wait)
    return last or HttpResult(url, COLLECTION_ERROR, None, {}, None, 'unknown')


def request_partial_json(url, headers=None, **kwargs):
    """Fetch a collection where partial pagination is acceptable."""
    result = request_json(url, headers=headers, **kwargs)
    if result.state == MEASURED and result.data is not None:
        result.state = PARTIAL
        result.error_code = 'collection-cap'
    return result
