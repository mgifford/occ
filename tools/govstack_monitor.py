#!/usr/bin/env python3
"""Detect candidate GovStack revision changes without changing the reviewed baseline.

Offline comparison is pure. ``--refresh`` makes bounded requests only to the public URLs
configured in data/govstack-monitor.json. A timeout, rate limit or malformed document is a
fetch/validation failure, never a removal. The baseline is advanced by a reviewed PR only.

    python3 tools/govstack_monitor.py --check-baseline
    python3 tools/govstack_monitor.py --dry-run --fixture tests/evidence/fixtures/govstack-monitor/one-requirement-change.json
    python3 tools/govstack_monitor.py --refresh --dry-run
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'data/govstack-monitor.json'
BASELINE = ROOT / 'data/govstack-monitor-baseline.json'
SOURCES = ROOT / 'data/govstack-sources.json'
MAPPINGS = ROOT / 'data/govstack-mappings.json'
PROCUREMENT = ROOT / 'data/govstack-procurement.json'
JOURNEYS = ROOT / 'data/journeys.json'

MANAGED_START = '<!-- occ-govstack-monitor:start -->'
MANAGED_END = '<!-- occ-govstack-monitor:end -->'
DIGEST_RE = re.compile(r'<!-- occ-govstack-monitor-digest:([0-9a-f]{12}) -->')


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _norm(value):
    return ' '.join(str(value or '').split())


def _hash(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def validate_snapshot(snapshot):
    """Validate the small candidate/baseline snapshot shape before comparison."""
    errors = []
    if not isinstance(snapshot, dict):
        return ['snapshot must be an object']
    for field in ('source_key', 'repository', 'specification', 'channel', 'revision', 'declared_version'):
        if not isinstance(snapshot.get(field), str) or not snapshot[field].strip():
            errors.append(f'snapshot missing {field}')
    if not isinstance(snapshot.get('modules'), list):
        errors.append('snapshot modules must be a list')
    else:
        ids = set()
        for module in snapshot['modules']:
            if not isinstance(module, dict) or not module.get('id'):
                errors.append('snapshot module missing id')
                continue
            if module['id'] in ids:
                errors.append(f'duplicate module id {module["id"]}')
            ids.add(module['id'])
            if not isinstance(module.get('requires', []), list) or not isinstance(module.get('functionalities', []), list):
                errors.append(f'module {module["id"]} dependencies and functionalities must be lists')
    if not isinstance(snapshot.get('requirements'), list):
        errors.append('snapshot requirements must be a list')
    else:
        keys = set()
        for item in snapshot['requirements']:
            if not isinstance(item, dict) or not item.get('key'):
                errors.append('snapshot requirement missing key')
                continue
            if item['key'] in keys:
                errors.append(f'duplicate requirement key {item["key"]}')
            keys.add(item['key'])
            for field in ('level', 'status', 'statement_sha256', 'locator'):
                if field not in item:
                    errors.append(f'requirement {item["key"]} missing {field}')
    return errors


def _change(kind, change, key, summary, before, after, next_step, locator=None):
    return {
        'kind': kind, 'change': change, 'key': key, 'summary': summary,
        'before': before, 'after': after, 'locator': locator,
        'next_step': next_step, 'needs_review': True,
    }


def compare_snapshots(baseline, candidate):
    """Compare one reviewed snapshot with a candidate; return (changes, errors).

    The caller supplies one source at a time, so a reused requirement id in a second
    repository is isolated by source_key/repository rather than colliding globally.
    """
    errors = validate_snapshot(baseline) + validate_snapshot(candidate)
    if errors:
        return [], errors
    source = baseline['source_key']
    revision_info = {'baseline': baseline.get('revision'), 'candidate': candidate.get('revision')}
    changes = []
    if baseline['revision'] != candidate['revision']:
        changes.append(_change(
            'source', 'changed', source,
            f"candidate revision changed from {baseline['revision'][:8]} to {candidate['revision'][:8]}",
            baseline['revision'], candidate['revision'],
            'Review the candidate diff, then update the pin in a reviewed PR if accepted.'))
    for field in ('declared_version', 'maturity'):
        if baseline.get(field) != candidate.get(field):
            changes.append(_change(
                'metadata', 'changed', field,
                f'{field} changed from {baseline.get(field)!r} to {candidate.get(field)!r}',
                baseline.get(field), candidate.get(field),
                f'Review the upstream metadata for {field}; update the source register only in a reviewed PR.'))
    b_caps, c_caps = set(baseline.get('capabilities') or []), set(candidate.get('capabilities') or [])
    for item in sorted(c_caps - b_caps):
        changes.append(_change('metadata', 'added', 'capability:' + item, f'capability {item} added', None, item,
                               'Review whether mappings and profiles need the new capability.'))
    for item in sorted(b_caps - c_caps):
        changes.append(_change('metadata', 'removed', 'capability:' + item, f'capability {item} removed', item, None,
                               'Do not infer withdrawal; review the candidate metadata before changing the baseline.'))

    b_modules = {m['id']: m for m in baseline['modules']}
    c_modules = {m['id']: m for m in candidate['modules']}
    for mid in sorted(set(b_modules) | set(c_modules)):
        bm, cm = b_modules.get(mid), c_modules.get(mid)
        if bm is None:
            changes.append(_change('module', 'added', mid, f'module {mid} added', None, cm,
                                   'Review the new module and its requirements.'))
        elif cm is None:
            changes.append(_change('module', 'removed', mid, f'module {mid} removed', bm, None,
                                   'Verify whether the module was removed; never infer from timeout or missing file.'))
        else:
            for field in ('type', 'requires', 'functionalities'):
                if bm.get(field) != cm.get(field):
                    changes.append(_change('module', 'changed', mid + ':' + field,
                                           f'module {mid} {field} changed',
                                           bm.get(field), cm.get(field),
                                           f'Review module {mid} {field} and affected mappings.'))

    b_req = {r['key']: r for r in baseline['requirements']}
    c_req = {r['key']: r for r in candidate['requirements']}
    for key in sorted(set(b_req) | set(c_req)):
        old, new = b_req.get(key), c_req.get(key)
        if old is None:
            changes.append(_change('requirement', 'added', key, f'requirement {key} added', None, new,
                                   'Review the new requirement for mapping and profile impact.'))
        elif new is None:
            # Same content in a new key is a move, not a removal. Different content is unresolved.
            same = [r for r in candidate['requirements']
                    if r.get('statement_sha256') == old.get('statement_sha256') and r['key'] not in b_req]
            if len(same) == 1:
                changes.append(_change('requirement', 'moved', key, f'requirement {key} moved to {same[0]["key"]}',
                                       old, same[0], 'Review the locator move; preserve the old provisional label.'))
            else:
                changes.append(_change('requirement', 'removed', key, f'requirement {key} removed (or relabelled)',
                                       old, None,
                                       'Verify loss against the source; if uncertain mark unresolved, not withdrawn.'))
        else:
            diffs = [field for field in ('level', 'status', 'module', 'functionality', 'locator')
                     if old.get(field) != new.get(field)]
            if old.get('statement_sha256') != new.get('statement_sha256'):
                diffs.append('statement_sha256')
            # A change only in whitespace was already normalised out; locator-only is a move.
            if diffs == ['locator']:
                changes.append(_change('requirement', 'moved', key, f'requirement {key} moved',
                                       old.get('locator'), new.get('locator'),
                                       'Review the locator change; keep the old label and mapping provenance.'))
            elif diffs:
                changes.append(_change('requirement', 'changed', key, f'requirement {key} changed: ' + ', '.join(diffs),
                                       {k: old.get(k) for k in diffs}, {k: new.get(k) for k in diffs},
                                       'Review the changed wording, level or status; update only the mappings named here.',
                                       new.get('locator')))
    for change in changes:
        change['source_key'] = baseline['source_key']
        change['repository'] = baseline['repository']
        change['specification'] = baseline['specification']
        change['channel'] = baseline['channel']
        change['baseline_revision'] = baseline['revision']
        change['candidate_revision'] = candidate['revision']
    return changes, []


def _context(source_key, mappings, procurement, journeys):
    """Return the reviewed OCC records affected by a source change."""
    rows = [m for m in mappings['items'] if m['source_key'] == source_key]
    occ_ids = sorted({m['occ_requirement_id'] for m in rows})
    maps = sorted({m['id'] for m in rows})
    jids = sorted({(ref['journey_id'], ref['stage']) for m in rows for ref in m['journey_stages']})
    journey_titles = {j['id']: j.get('title', '') for j in journeys['items']}
    p_items = [p for p in procurement['items']
               if set(p.get('mapping_ids', [])) & set(maps)
               or set(p.get('requirement_ids', [])) & set(occ_ids)]
    return {
        'source_key': source_key,
        'mapping_ids': maps,
        'occ_requirement_ids': occ_ids,
        'journeys': [{'journey_id': jid, 'stage': stage, 'title': journey_titles.get(jid, '')}
                     for jid, stage in jids],
        'profiles': sorted({p.get('profile') for p in p_items if p.get('profile')}),
        'procurement_rows': sorted(p['id'] for p in p_items),
        'evidence_requiring_review': sorted(
            {p['evidence'].get('evidence_reference') for p in p_items
             if p['evidence'].get('evidence_reference')}),
    }


def _report_digest(report):
    canonical = json.dumps(
        {k: report.get(k) for k in ('result', 'changes', 'fetch_failures', 'sources')},
        sort_keys=True, ensure_ascii=False)
    return _hash(canonical)[:12]


def build_report(baseline, candidates, failures=None, mappings=None, procurement=None,
                 journeys=None, checked_at=None):
    """Build a dry-run report from already-built candidate snapshots or fetch failures."""
    mappings = mappings or load_json(MAPPINGS)
    procurement = procurement or load_json(PROCUREMENT)
    journeys = journeys or load_json(JOURNEYS)
    failures = failures or []
    source_results = []
    all_changes = []
    by_key = {s['source_key']: s for s in baseline['snapshots']}
    for source_key, candidate in sorted((candidates or {}).items()):
        old = by_key.get(source_key)
        if old is None:
            source_results.append({'source_key': source_key, 'result': 'unresolved',
                                   'changes': [], 'errors': ['no reviewed baseline snapshot']})
            continue
        changes, errors = compare_snapshots(old, candidate)
        source_results.append({
            'source_key': source_key, 'repository': old.get('repository'),
            'specification': old.get('specification'), 'channel': old.get('channel'),
            'baseline_revision': old.get('revision'), 'candidate_revision': candidate.get('revision'),
            'result': 'changed' if changes else ('invalid' if errors else 'no-change'),
            'changes': changes, 'errors': errors,
        })
        all_changes += changes
    for failure in failures:
        source_results.append({'source_key': failure.get('source_key'), 'result': 'failed',
                               'changes': [], 'errors': [failure.get('message', 'fetch failure')],
                               'last_successful_check': failure.get('last_successful_check')})
    status = ('changed' if all_changes else
              'failed' if failures else
              'invalid' if any(r.get('result') == 'invalid' for r in source_results) else 'no-change')
    report = {
        'schema_version': '1.0',
        'kind': 'govstack-monitor-dry-run',
        'generated_at': checked_at or datetime.date.today().isoformat(),
        'baseline_checked_at': baseline.get('checked_at'),
        'result': status,
        'sources': source_results,
        'changes': all_changes,
        'fetch_failures': failures,
        'impact': {key: _context(key, mappings, procurement, journeys) for key in sorted(by_key)},
    }
    report['digest'] = _report_digest(report)
    report['next_action'] = ('Review the changed requirement in a pull request; do not adopt the candidate automatically.'
                             if all_changes else
                             'Fix the fetch or validation failure and re-run; the reviewed baseline is unchanged.'
                             if failures else 'No material change. A reviewed PR may close the managed issue.')
    return report


def render_markdown(report):
    lines = ['# GovStack revision monitor — dry run', '',
             f"Result: **{report['result']}**. Generated: {report['generated_at']}. "
             f"Reviewed baseline: {report.get('baseline_checked_at')}. Digest: `{report['digest']}`.", '',
             'A dry run compares candidate observations with the reviewed baseline. It never changes the baseline, '
             'never contacts an upstream project, and never treats a timeout or malformed document as a removal.', '',
             '## Sources', '',
             '| Source key | Specification | Baseline revision | Candidate revision | Result |',
             '| --- | --- | --- | --- | --- |']
    for source in report['sources']:
        lines.append('| {source_key} | {specification} | {baseline_revision} | {candidate_revision} | {result} |'.format(
            source_key=source.get('source_key'), specification=source.get('specification') or '—',
            baseline_revision=(source.get('baseline_revision') or '—')[:12],
            candidate_revision=(source.get('candidate_revision') or '—')[:12],
            result=source.get('result')))
    lines += ['', '## Changes', '']
    if not report['changes']:
        lines.append('No material change.')
    for change in report['changes']:
        lines.append(f"- **{change['kind']} {change['change']}** — {change['summary']}. "
                     f"Next: {change['next_step']}")
    lines += ['', '## Fetch and validation failures (separate)', '']
    if not report['fetch_failures'] and not any(r.get('errors') for r in report['sources']):
        lines.append('None. The reviewed baseline is preserved.')
    for source in report['sources']:
        for error in source.get('errors') or []:
            lines.append(f"- **{source['source_key']}** — {error}. The reviewed baseline is preserved.")
    lines += ['', '## Affected reviewed records', '']
    for key, context in report['impact'].items():
        lines.append(f"- **{key}** — mappings: {', '.join(context['mapping_ids']) or '—'}; "
                     f"OCC IDs: {', '.join(context['occ_requirement_ids']) or '—'}; "
                     f"profiles: {', '.join(context['profiles']) or '—'}; "
                     f"procurement rows: {', '.join(context['procurement_rows']) or '—'}.")
    lines += ['', f"**Next action:** {report['next_action']}", '']
    return '\n'.join(lines)


# ---------- bounded network refresh (explicit only) ----------

class FetchFailure(Exception):
    pass


def fetch_url(url, *, allowed_hosts, timeout=20, max_bytes=1000000, retries=2,
              state=None, opener=urllib.request.urlopen):
    """Fetch one configured public URL with bounds; return a dict, never raises on HTTP."""
    from urllib.parse import urlsplit
    host = urlsplit(url).hostname
    if host not in allowed_hosts:
        return {'ok': False, 'url': url, 'kind': 'url-not-configured', 'message': 'host is not allowed'}
    headers = {'User-Agent': 'OCC-GovStack-monitor/1.0 (public source comparison)'}
    cache = (state or {}).get(url, {})
    if cache.get('etag'):
        headers['If-None-Match'] = cache['etag']
    if cache.get('last_modified'):
        headers['If-Modified-Since'] = cache['last_modified']
    last = None
    for attempt in range(retries + 1):
        try:
            request = urllib.request.Request(url, headers=headers)
            response = opener(request, timeout=timeout)
            status = getattr(response, 'status', response.getcode() if hasattr(response, 'getcode') else 200)
            raw = response.read(max_bytes + 1)
            if len(raw) > max_bytes:
                return {'ok': False, 'url': url, 'kind': 'too-large', 'message': f'response over {max_bytes} bytes'}
            if status == 304:
                return {'ok': True, 'url': url, 'status': 304, 'text': cache.get('text'),
                        'etag': cache.get('etag'), 'unchanged': True}
            text = raw.decode('utf-8')
            result = {'ok': True, 'url': url, 'status': status, 'text': text,
                      'etag': getattr(response, 'headers', {}).get('ETag') if getattr(response, 'headers', None) else None,
                      'last_modified': getattr(response, 'headers', {}).get('Last-Modified') if getattr(response, 'headers', None) else None}
            if state is not None:
                state[url] = {k: result.get(k) for k in ('etag', 'last_modified', 'text') if result.get(k)}
            return result
        except urllib.error.HTTPError as error:
            if error.code == 304:
                return {'ok': True, 'url': url, 'status': 304, 'text': None, 'unchanged': True}
            if error.code == 429:
                return {'ok': False, 'url': url, 'kind': 'rate-limited', 'status': 429,
                        'message': 'HTTP 429 rate limit'}
            if error.code >= 500:
                last = ('http-5xx', f'HTTP {error.code}')
                continue
            return {'ok': False, 'url': url, 'kind': 'http', 'status': error.code,
                    'message': f'HTTP {error.code}'}
        except (TimeoutError, OSError) as error:
            last = ('timeout-or-network', str(error))
            continue
    return {'ok': False, 'url': url, 'kind': last[0] if last else 'unknown',
            'message': last[1] if last else 'fetch failed after retries'}


def _yaml_load(text):
    try:
        import yaml  # type: ignore
    except ImportError as error:  # pragma: no cover - explicit refresh needs the parser
        raise FetchFailure('PyYAML is required for --refresh parsing') from error
    try:
        return yaml.safe_load(text)
    except Exception as error:  # noqa: BLE001 - malformed upstream text is data, not a crash
        raise FetchFailure(f'malformed YAML: {error}') from error


def snapshot_from_texts(source_key, source_meta, metadata_text, requirement_texts, baseline_snapshot):
    """Build a candidate snapshot from raw metadata/requirement text (refresh mode)."""
    meta = _yaml_load(metadata_text)
    if not isinstance(meta, dict) or not meta.get('name'):
        raise FetchFailure('malformed metadata: missing name')
    versions = meta.get('versions') or []
    if not isinstance(versions, list) or not versions:
        raise FetchFailure('malformed metadata: missing versions')
    current = next((v for v in versions if isinstance(v, dict) and v.get('latest')), versions[0])
    declared = str(current.get('version') or source_meta['declared_version'])
    maturity = str(meta.get('maturity')) if meta.get('maturity') is not None else None
    caps = [c['id'] for c in (meta.get('capabilities') or []) if isinstance(c, dict) and c.get('id')]
    reqs = []
    module_funcs = {}
    module_map = {}
    for module in meta.get('conformance_modules') or []:
        for fn in module.get('functionalities') or []:
            module_map[Path(str(fn)).stem] = module['id']
    for path, text in sorted(requirement_texts.items()):
        parts = str(text).split('---', 2)
        if len(parts) < 3:
            raise FetchFailure(f'malformed requirement document: {path}')
        doc = _yaml_load(parts[1])
        if not isinstance(doc, dict) or not isinstance(doc.get('requirements'), list):
            raise FetchFailure(f'malformed requirement inventory: {path}')
        comments = re.findall(r'#\s*(DOC-\d+) \(working label', str(text))
        func = Path(path).stem
        if path.startswith('modules/core/'):
            module = 'core'
        elif 'modules/extensions/' in path:
            module = path.split('modules/extensions/')[1].split('/')[0]
        else:
            module = module_map.get(func, 'unknown')
        module_funcs.setdefault(module, set()).add(func)
        for index, req in enumerate(doc['requirements']):
            rid = str(req.get('id') or '').strip()
            label = comments[index] if index < len(comments) else None
            key = ('id:' + rid) if rid else (('label:' + label) if label else f'locator:{path}#requirements[{index}]')
            reqs.append({
                'key': key, 'id': rid or None, 'working_label': label,
                'level': str(req.get('level') or ''), 'status': str(req.get('status') or ''),
                'statement_sha256': _hash(_norm(req.get('statement'))),
                'module': module, 'functionality': func,
                'locator': f'{path}#requirements[{index}]',
            })
    modules = []
    if meta.get('conformance_modules'):
        for module in meta['conformance_modules']:
            modules.append({'id': module['id'], 'type': module.get('type', ''),
                            'requires': [] if module.get('type') == 'CORE' else ['file-management'],
                            'functionalities': [Path(x).stem for x in module.get('functionalities', [])]})
    else:
        base_mods = {m['id']: m for m in baseline_snapshot.get('modules', [])}
        for mid in sorted(module_funcs):
            base = base_mods.get(mid, {'type': 'EXTENSION', 'requires': []})
            modules.append({'id': mid, 'type': base.get('type'), 'requires': base.get('requires', []),
                            'functionalities': sorted(module_funcs[mid])})
    return {
        'source_key': source_key, 'repository': source_meta['repository'],
        'specification': source_meta['specification'], 'channel': source_meta['channel'],
        'revision': source_meta['revision'], 'displayed_revision': source_meta.get('displayed_revision'),
        'declared_version': declared, 'maturity': maturity, 'modules': modules,
        'capabilities': caps, 'requirements': reqs,
    }


def refresh_candidates(config, baseline, fetch=None, state=None):
    """Fetch configured sources and return candidate snapshots + separate fetch failures.

    Never uses a URL outside the config's allowed_hosts. The caller (CLI) is the only path
    that performs network access; tests inject ``fetch``.
    """
    fetch = fetch or (lambda url: fetch_url(url, allowed_hosts=config['fetch']['allowed_hosts'],
                                               timeout=config['fetch']['timeout_seconds'],
                                               max_bytes=config['fetch']['max_bytes'],
                                               retries=config['fetch']['retries'], state=state))
    snapshots = {s['source_key']: s for s in baseline['snapshots']}
    candidates, failures = {}, []
    for watch in config['watch']:
        key = watch['source_key']
        old = snapshots[key]
        urls = [watch['metadata_url']] + list(watch.get('requirement_urls', [])) + [watch['revision_url']]
        fetched, failed = {}, None
        for url in urls:
            result = fetch(url)
            if not result.get('ok'):
                failed = {'source_key': key, 'url': url, 'kind': result.get('kind'),
                          'message': result.get('message', 'fetch failure'),
                          'last_successful_check': old.get('checked_at', baseline.get('checked_at'))}
                break
            fetched[url] = result
        if failed:
            failures.append(failed)
            continue
        rev = fetched[watch['revision_url']].get('text') or ''
        try:
            rev_doc = json.loads(rev)
            revision = rev_doc.get('sha')
        except Exception:  # noqa: BLE001
            revision = None
        if not revision:
            failures.append({'source_key': key, 'url': watch['revision_url'], 'kind': 'malformed',
                             'message': 'revision endpoint returned no sha',
                             'last_successful_check': old.get('checked_at')})
            continue
        # Configured requirement URLs share the metadata URL's file directory. Keep the
        # relative file name exactly as the baseline locator's file part, including files
        # like signing-with-the-wallet.md that currently have an empty requirements list.
        base = watch['metadata_url'].rsplit('/', 1)[0]
        requirement_texts = {}
        bad_url = False
        for url in watch.get('requirement_urls', []):
            if not url.startswith(base + '/'):
                failures.append({'source_key': key, 'url': url, 'kind': 'malformed',
                                 'message': 'requirement URL is not under the configured metadata base',
                                 'last_successful_check': old.get('checked_at')})
                bad_url = True
                break
            requirement_texts[url[len(base) + 1:]] = fetched[url].get('text') or ''
        if bad_url:
            continue
        source_meta = {'repository': old['repository'], 'specification': old['specification'],
                       'channel': old['channel'], 'revision': revision,
                       'displayed_revision': revision[:8],
                       'declared_version': old.get('declared_version')}
        try:
            candidate = snapshot_from_texts(key, source_meta, fetched[watch['metadata_url']].get('text') or '',
                                            requirement_texts, old)
        except FetchFailure as error:
            failures.append({'source_key': key, 'url': watch['metadata_url'], 'kind': 'malformed',
                             'message': str(error), 'last_successful_check': old.get('checked_at')})
            continue
        candidate['checked_at'] = date_or_none(baseline.get('checked_at'))
        candidates[key] = candidate
    return candidates, failures


def date_or_none(value):
    return value if isinstance(value, str) else None


def managed_section(report):
    return (MANAGED_START + '\n' + render_markdown(report).rstrip() + '\n'
            + f'<!-- occ-govstack-monitor-digest:{report["digest"]} -->\n' + MANAGED_END)


def update_managed_section(existing, report):
    """Replace only the managed section, preserving human notes outside it."""
    existing = existing or ''
    block = managed_section(report)
    if MANAGED_START in existing and MANAGED_END in existing:
        before, rest = existing.split(MANAGED_START, 1)
        after = rest.split(MANAGED_END, 1)[1]
        return before + block + after
    return (existing.rstrip() + ('\n\n' if existing.strip() else '') + block + '\n')


def issue_action(report, issue=None):
    """Decide what a mocked or real issue writer may do; never auto-close a human issue.

    ``issue`` has body, labels (list), state and digest (or None). The caller owns the
    actual write. A bot-owned issue has the managed marker and the configured label.
    """
    if issue is None:
        return {'action': 'create' if report['result'] != 'no-change' else 'none',
                'reason': 'no managed issue exists'}
    body = issue.get('body', '')
    if MANAGED_START not in body or MANAGED_END not in body:
        return {'action': 'skip-human-issue', 'reason': 'issue has no managed section; do not overwrite human content'}
    if issue.get('digest') == report['digest']:
        return {'action': 'none', 'reason': 'same diff digest; suppress a repeat notification'}
    if report['result'] == 'no-change':
        if issue.get('state') == 'open' and 'govstack-monitor' in issue.get('labels', []):
            return {'action': 'close', 'reason': 'successful unchanged comparison confirms the reported diff is resolved'}
        return {'action': 'none', 'reason': 'no material change and no open bot-owned issue'}
    return {'action': 'update', 'reason': 'reviewed baseline differs from candidate or a fetch failed'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-baseline', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--fixture')
    parser.add_argument('--state', help='Optional JSON cache for conditional requests (ETag/Last-Modified).')
    parser.add_argument('--candidate-out', help='Write fetched candidate snapshots for review; never changes the baseline.')
    parser.add_argument('--apply-issue', action='store_true', help='Use the explicitly enabled GitHub issue workflow.')
    args = parser.parse_args(argv)
    if args.check_baseline:
        baseline = load_json(BASELINE)
        errors = []
        for snapshot in baseline.get('snapshots', []):
            errors += validate_snapshot(snapshot)
        if errors:
            print('Monitor baseline FAILED:', *errors, sep='\n - ')
            return 1
        print(f'Monitor baseline valid: {len(baseline["snapshots"])} reviewed snapshots.')
        return 0
    baseline = load_json(BASELINE)
    if args.fixture:
        fixture = load_json(args.fixture)
        baseline = fixture.get('baseline') or baseline
        candidates = fixture.get('candidates') or {}
        report = build_report(baseline, candidates, fixture.get('failures') or [],
                              checked_at=fixture.get('checked_at'))
    elif args.refresh:
        config = load_json(CONFIG)
        state = {}
        if args.state and Path(args.state).exists():
            state = json.loads(Path(args.state).read_text())
        candidates, failures = refresh_candidates(config, baseline, state=state)
        if args.candidate_out:
            Path(args.candidate_out).write_text(json.dumps({'schema_version': '1.0', 'status': 'candidate-not-reviewed', 'snapshots': list(candidates.values())}, indent=2, ensure_ascii=False) + '\n')
        if args.state:
            Path(args.state).parent.mkdir(parents=True, exist_ok=True)
            Path(args.state).write_text(json.dumps(state, ensure_ascii=False))
        report = build_report(baseline, candidates, failures)
    else:
        print('Use --check-baseline, --fixture PATH --dry-run, or --refresh --dry-run.')
        return 1
    if args.dry_run or args.fixture or args.refresh:
        print(render_markdown(report))
    if args.apply_issue:
        import os
        repo, token = os.environ.get('GITHUB_REPOSITORY'), os.environ.get('GITHUB_TOKEN')
        if not repo or not token:
            print('--apply-issue needs GITHUB_REPOSITORY and GITHUB_TOKEN', file=sys.stderr)
            return 2
        result = manage_issue(report, GitHubIssues(repo, token), load_json(CONFIG))
        print('Issue action: ' + json.dumps(result, ensure_ascii=False))
        if result.get('action') == 'ambiguous-issues':
            return 3
    return 0


class GitHubIssues:
    """Small GitHub REST issue client used only by the explicitly enabled workflow."""

    def __init__(self, repo, token, api='https://api.github.com'):
        self.repo = repo
        self.token = token
        self.api = api.rstrip('/')

    def _request(self, method, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode('utf-8')
        request = urllib.request.Request(self.api + path, data=data, method=method, headers={
            'Accept': 'application/vnd.github+json',
            'Authorization': 'Bearer ' + self.token,
            'Content-Type': 'application/json',
            'User-Agent': 'OCC-GovStack-monitor/1.0',
        })
        with urllib.request.urlopen(request, timeout=20) as response:
            body = response.read(2_000_000)
            return json.loads(body) if body else None

    def list_issues(self, label):
        value = self._request('GET', f'/repos/{self.repo}/issues?labels={label}&state=all&per_page=100')
        return [x for x in (value or []) if 'pull_request' not in x]

    def create_issue(self, title, body, labels):
        return self._request('POST', f'/repos/{self.repo}/issues',
                             {'title': title, 'body': body, 'labels': labels})

    def update_issue(self, number, body):
        return self._request('PATCH', f'/repos/{self.repo}/issues/{number}', {'body': body})

    def close_issue(self, number):
        return self._request('PATCH', f'/repos/{self.repo}/issues/{number}', {'state': 'closed'})


def _issue_digest(body):
    match = DIGEST_RE.search(body or '')
    return match.group(1) if match else None


def manage_issue(report, client, config):
    """Use one identified managed issue. The client is injectable and mocked in tests.

    Human issues are never closed or overwritten: only an issue with the configured title,
    label and managed markers is eligible. The current candidate never advances a pin.
    """
    spec = config['managed_issue']
    issues = client.list_issues(spec['label'])
    candidates = [issue for issue in issues
                  if issue.get('title') == spec['title'] and spec['marker'] in (issue.get('body') or '')]
    if len(candidates) > 1:
        return {'action': 'ambiguous-issues', 'reason': 'more than one managed GovStack issue exists',
                'issues': [issue.get('html_url') for issue in candidates]}
    if not candidates:
        if report['result'] == 'no-change':
            return {'action': 'none', 'reason': 'no material change and no managed issue'}
        created = client.create_issue(spec['title'], managed_section(report), [spec['label']])
        return {'action': 'create', 'number': created.get('number'), 'url': created.get('html_url')}
    issue = candidates[0]
    action = issue_action(report, {
        'body': issue.get('body') or '', 'digest': _issue_digest(issue.get('body') or ''),
        'state': issue.get('state'), 'labels': [x.get('name') for x in (issue.get('labels') or [])],
    })
    if action['action'] == 'update':
        body = update_managed_section(issue.get('body') or '', report)
        client.update_issue(issue['number'], body)
        return {'action': 'update', 'number': issue['number'], 'url': issue.get('html_url')}
    if action['action'] == 'close':
        client.close_issue(issue['number'])
        return {'action': 'close', 'number': issue['number'], 'url': issue.get('html_url')}
    return action


if __name__ == '__main__':
    raise SystemExit(main())
