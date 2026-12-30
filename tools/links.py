"""External-link identification and first-mention source links. Standard library only.

One place decides what an external link is, what the icon is and where a generated
source link may go. Both passes run at build time on generated HTML.
"""
import re
from html import escape, unescape
from urllib.parse import urlsplit

from glossary import SKIP_CLASSES, SKIP_TAGS, TAG_NAME_RE, TAG_RE, VOID

SITE_HOST, SITE_PATH = 'mgifford.github.io', '/occ'
# Elements that never receive a generated source link; the next body-text mention is used instead.
SOURCE_SKIP_TAGS = SKIP_TAGS | {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'nav', 'th', 'thead', 'caption',
                                'figcaption', 'summary', 'label', 'legend', 'dt'}
SOURCE_SKIP_CLASSES = SKIP_CLASSES | {'eyebrow', 'software-card', 'diagram-block'}
BLOCK_TAGS = {'p', 'li', 'dd', 'td', 'div', 'section', 'article', 'blockquote', 'figure', 'details', 'main'}
HREF_RE = re.compile(r'\bhref=(["\'])(.*?)\1')
CLASS_RE = re.compile(r'\bclass=(["\'])(.*?)\1')
ANCHOR_RE = re.compile(r'(<a\b[^>]*>)(.*?)(</a>)', re.S)

SPRITE = ('<svg class="ext-sprite" width="0" height="0" aria-hidden="true"><symbol id="ext-icon" viewBox="0 0 12 12">'
          '<path d="M5 2H2v8h8V7M7 1.5h3.5V5M10.5 1.5 5.5 6.5"/></symbol></svg>')
ICON = '<svg class="ext-icon" width="12" height="12" role="img" aria-label="external site"><use href="#ext-icon"/></svg>'
TAIL = 6  # Characters kept on one line with the icon. Short, so long addresses and enlarged text still wrap.


def is_external(url):
    parts = urlsplit(unescape(url))
    if parts.scheme not in ('http', 'https'):
        return False
    own = (parts.hostname or '') == SITE_HOST and (parts.path == SITE_PATH or parts.path.startswith(SITE_PATH + '/'))
    return not own


def normal_url(url):
    parts = urlsplit(unescape(url))
    host = (parts.hostname or '').removeprefix('www.')
    return host, parts.path.rstrip('/'), parts.query, parts.fragment


def with_icon(content):
    """Append the icon, unbreakable from the last word. The space keeps the accessible name readable."""
    m = re.search(r'((?:&[#\w]+;|[^\s<>&]){1,%d})$' % TAIL, content)
    if not m:
        return f'{content} {ICON}'
    return f'{content[:m.start()]}<span class="ext-tail">{m.group(1)} {ICON}</span>'


def mark_external(html):
    def mark(m):
        href = HREF_RE.search(m.group(1))
        if not href or not is_external(href.group(2)) or 'ext-icon' in m.group(2):
            return m.group(0)
        return m.group(1) + with_icon(m.group(2)) + m.group(3)
    return ANCHOR_RE.sub(mark, html)


def host_name(url):
    return normal_url(url)[0]


def source_label(source):
    if source.get('label'):
        return source['label']
    host, path, _, _ = normal_url(source['url'])
    return host + path


def source_link(source):
    return f'<a class="source-link" href="{escape(source["url"], quote=True)}">{escape(source_label(source))}</a>'


def _skipped(name, tag):
    if name in SOURCE_SKIP_TAGS:
        return True
    m = CLASS_RE.search(tag)
    return bool(m and SOURCE_SKIP_CLASSES & set(m.group(2).split()))


def _scan(parts):
    """Return text tokens as (index, block, eligible) and external links as (index, block, url)."""
    stack, texts, links = [], [], []
    for i, part in enumerate(parts):
        if not part:
            continue
        block = next((s[2] for s in reversed(stack) if s[0] in BLOCK_TAGS), -1)
        if not part.startswith('<'):
            texts.append((i, block, not any(s[1] for s in stack)))
            continue
        m = TAG_NAME_RE.match(part)
        if not m:
            continue
        name = m.group(1).lower()
        if part.startswith('</'):
            if stack and stack[-1][0] == name:
                stack.pop()
        elif name not in VOID and not part.endswith('/>'):
            href = HREF_RE.search(part) if name == 'a' else None
            if href:
                links.append((i, block, normal_url(href.group(2))))
            stack.append((name, _skipped(name, part), i))
    return texts, links


# "HL7 FHIR", "HL7 v2", "WCAG 2.2", "WHO/ITU": the term is part of a longer name, so a link after it would split it.
LONGER_NAME_RE = re.compile(r'(?:\s+|/)(?:[A-Z0-9]|v\d)')

# "GovStack's specifications": the link follows the possessive instead of splitting it.
POSSESSIVE_RE = re.compile(r"(?:['\u2019]|&(?:rsquo|apos|#39|#x27);)s(?![A-Za-z0-9])")


def _mention(parts, texts, entry):
    """First eligible mention: (token index, offset to insert at, block)."""
    own = f'glossary.html#{entry["id"]}"'
    bare = re.compile(r'(?<![A-Za-z0-9/.-])' + re.escape(entry['term']) + r's?(?![A-Za-z0-9-])')
    blocked = entry.get('do_not_expand_before') or []
    for i, block, eligible in texts:
        if not eligible:
            continue
        # "Expansion (<a>TERM</a>)": insert after the closing parenthesis.
        if i >= 3 and parts[i].startswith(')') and parts[i-1] == '</a>' and own in parts[i-3]:
            if not LONGER_NAME_RE.match(parts[i], 1):
                return i, 1, block
        for m in bare.finditer(parts[i]):
            if any(re.match(r'\s+' + re.escape(w) + r'\b', parts[i][m.end():], re.I) for w in blocked):
                continue
            end = m.end()
            if parts[i][end:end+1] == ')':
                end += 1
            possessive = POSSESSIVE_RE.match(parts[i], end)
            if possessive:
                end = possessive.end()
            if LONGER_NAME_RE.match(parts[i], end):
                continue
            return i, end, block
    return None


def add_source_links(body, entries):
    """Add at most one official-source link per resource, after its first eligible mention."""
    parts = TAG_RE.split(body)
    texts, links = _scan(parts)
    inserts = []
    for entry in sorted(entries, key=lambda x: (-len(x['term']), x['term'])):
        source = entry.get('official_source')
        if not source:
            continue
        found = _mention(parts, texts, entry)
        if not found:
            continue
        i, offset, block = found
        url = normal_url(source['url'])
        if any(u == url and (at < i or b == block) for at, b, u in links):
            continue
        inserts.append((i, offset, f' [{source_link(source)}]'))
    for i, offset, text in sorted(inserts, reverse=True):
        parts[i] = parts[i][:offset] + text + parts[i][offset:]
    return ''.join(parts)
