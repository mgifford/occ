"""First-use acronym expansion and glossary rendering. Standard library only."""
import re
from html import escape

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
SKIP_TAGS = {'a','code','pre','script','style','svg','abbr','button','kbd','samp','textarea','select','option'}
SKIP_CLASSES = {'tag','statusline','crumb','heading-permalink','sr-only'}
TAG_RE = re.compile(r'(<[^>]+>)')
TAG_NAME_RE = re.compile(r'</?\s*([a-zA-Z0-9]+)')


def _is_skipped(tag, attrs):
    name = tag.lower()
    if name in SKIP_TAGS:
        return True
    for value in SKIP_CLASSES:
        if re.search(r'class=["\'][^"\']*\b' + re.escape(value) + r'\b', attrs):
            return True
    return False


def _link(acronym, entry_id, base):
    return f'<a class="glossary-term" href="{base}glossary.html#{entry_id}">{acronym}</a>'


def _replace_in_segment(text, entry, base):
    term = re.escape(entry['term'])
    expansion = entry.get('expansion')
    plural = entry.get('plural_expansion') or (expansion + 's' if expansion else '')
    # Link an acronym that is already explained as "Expansion (ACR)".
    if expansion:
        for exp, suffix in ((expansion, ''), (plural, 's')):
            if not exp:
                continue
            pre = re.compile(r'(?i)' + re.escape(exp) + r'\s*\(\s*' + term + suffix + r'\s*\)')
            m = pre.search(text)
            if m:
                acr = entry['term'] + suffix
                start = m.start(0) + m.group(0).lower().rfind(acr.lower())
                return text[:start] + _link(acr, entry['id'], base) + text[start+len(acr):]
    # Otherwise expand and link the first bare occurrence.
    pattern = re.compile(r'(?<![A-Za-z0-9])(' + term + r')(s?)(?![A-Za-z0-9-])')
    protected_next = entry.get('do_not_expand_before') or []
    m = None
    for candidate in pattern.finditer(text):
        following = text[candidate.end():]
        if any(re.match(r'\s+' + re.escape(word) + r'\b', following, re.I)
               for word in protected_next):
            continue
        m = candidate
        break
    if not m:
        return None
    acr = m.group(1) + m.group(2)
    visible = (plural if m.group(2) else expansion) or acr
    return text[:m.start()] + f'{visible} ({_link(acr, entry["id"], base)})' + text[m.end():]


def define_first_use(body, base, entries, skip=False):
    """Expand and link the first visible mention of each acronym in body."""
    if skip:
        return body
    seen = set()
    for entry in sorted(entries, key=lambda x: (-len(x['term']), x['term'])):
        if entry.get('auto', True) is False or entry['term'] in seen:
            continue
        parts = TAG_RE.split(body)
        stack = []
        changed = False
        for i, part in enumerate(parts):
            if not part:
                continue
            if part.startswith('<'):
                closing = part.startswith('</')
                m = TAG_NAME_RE.match(part)
                if m:
                    name = m.group(1).lower()
                    if closing:
                        if stack and stack[-1][0] == name:
                            stack.pop()
                    elif name not in VOID and not part.endswith('/>'):
                        stack.append((name, _is_skipped(name, part)))
                continue
            if any(skip for _, skip in stack if skip):
                continue
            replaced = _replace_in_segment(part, entry, base)
            if replaced is None:
                continue
            parts[i] = replaced
            body = ''.join(parts)
            seen.add(entry['term'])
            changed = True
            break
        if not changed:
            continue
    return body


def render_glossary(data):
    from links import source_link  # links imports this module's constants
    entries = sorted(data['entries'], key=lambda x: x['term'].lower())
    groups = {}
    for entry in entries:
        letter = entry['term'][0].upper()
        groups.setdefault(letter, []).append(entry)
    nav = ' '.join(f'<a href="#letter-{letter}">{letter}</a>' for letter in sorted(groups))
    out = [f'<nav class="glossary-nav" aria-label="Glossary letters">{nav}</nav>']
    for letter in sorted(groups):
        out.append(f'<section class="glossary-letter" aria-labelledby="letter-{letter}"><h2 id="letter-{letter}">{letter}</h2><div class="glossary-entries">')
        for entry in groups[letter]:
            senses = ''.join(
                '<li><strong>' + escape(sense.get('name', '')) + '</strong>' +
                (f' ({escape(sense.get("context", ""))})' if sense.get('context') else '') +
                ': ' + escape(sense.get('definition', '')) + '</li>'
                for sense in entry.get('senses', []))
            out.append(
                f'<article class="glossary-entry" id="{entry["id"]}">'
                f'<h3>{escape(entry["term"])}</h3>'
                + (f'<p class="glossary-expansion">{escape(entry["expansion"])}</p>' if entry.get('expansion') else '') +
                f'<p>{escape(entry.get("definition", ""))}</p>'
                f'<dl class="glossary-senses"><dt>Senses</dt><dd><ul>{senses}</ul></dd></dl>'
                + (f'<p class="glossary-source">Official source: {source_link(entry["official_source"])}</p>' if entry.get('official_source') else '') +
                f'<p class="small">Category: {escape(entry.get("category", "uncategorized"))}</p>'
                '</article>')
        out.append('</div></section>')
    return ''.join(out)
