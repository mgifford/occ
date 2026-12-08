"""Canonical repository identity parsing.

Only GitHub is implemented as a forge adapter. An unsupported forge is not the
same as "no public source": callers receive an explicit state so they can record
`unsupported` instead of a measured absence.
"""
import re
from urllib.parse import urlsplit

GITHUB_HOSTS = {'github.com', 'www.github.com'}
OWNER_RE = re.compile(r'[A-Za-z0-9-]+')
NAME_RE = re.compile(r'[A-Za-z0-9_.-]+')
# First path segments that are GitHub product routes, not repository owners.
RESERVED_OWNERS = {
    'about', 'apps', 'collections', 'contact', 'customer-stories', 'enterprise',
    'events', 'explore', 'features', 'issues', 'join', 'login', 'marketplace',
    'new', 'notifications', 'orgs', 'pricing', 'pulls', 'readme', 'search',
    'security', 'settings', 'site', 'sponsors', 'team', 'topics', 'trending',
    'users',
}
SUPPORTED_FORGES = {'github.com': 'github'}


def _clean_name(name):
    return name[:-4] if name.lower().endswith('.git') else name


def parse_github_repository(raw_url):
    """Return a canonical GitHub repository identity, or None.

    Accepts trailing slashes, `.git`, query strings, fragments and repository
    subpaths such as /tree/main or /blob/main/README.md. Rejects non-HTTPS URLs,
    credentials, ports, organisation/user routes and malformed owner/name parts.
    """
    if not isinstance(raw_url, str) or not raw_url.strip():
        return None
    try:
        url = urlsplit(raw_url.strip())
        if url.scheme != 'https' or url.hostname not in GITHUB_HOSTS:
            return None
        if url.username or url.password or url.port:
            return None
        parts = [part for part in url.path.split('/') if part]
        if len(parts) < 2:
            return None
        owner = parts[0]
        name = _clean_name(parts[1])
        if owner.lower() in RESERVED_OWNERS:
            return None
        if not OWNER_RE.fullmatch(owner) or not NAME_RE.fullmatch(name):
            return None
        if name in ('.', '..'):
            return None
        return {
            'forge': 'github',
            'id': f'github:{owner.lower()}/{name.lower()}',
            'owner': owner,
            'name': name,
            'full_name': f'{owner}/{name}',
            'canonical_url': f'https://github.com/{owner}/{name}',
            'original_url': raw_url,
        }
    except (ValueError, AttributeError):
        return None


def parse_repository_url(raw_url):
    """Parse a supported forge URL. GitHub is the only adapter at present."""
    return parse_github_repository(raw_url)


def repository_source(software):
    """Find the first supported repository for a software record.

    Returns (identity, state). state is one of:
      - `github` when a supported repository was found
      - `unsupported-forge` when public repository URLs exist but no adapter can read them
      - `invalid-url` when a repository URL is present but malformed
      - `no-source` when the record has no repository URL
    """
    repositories = software.get('repositories') or []
    if not repositories:
        return None, 'no-source'
    saw_unsupported = False
    saw_invalid = False
    for entry in repositories:
        raw = entry.get('url') if isinstance(entry, dict) else None
        if not raw:
            saw_invalid = True
            continue
        identity = parse_github_repository(raw)
        if identity:
            return identity, 'github'
        try:
            host = urlsplit(raw).hostname or ''
        except ValueError:
            host = ''
        if host and host not in GITHUB_HOSTS:
            saw_unsupported = True
        else:
            saw_invalid = True
    if saw_unsupported:
        return None, 'unsupported-forge'
    if saw_invalid:
        return None, 'invalid-url'
    return None, 'no-source'
