#!/usr/bin/env python3
"""Validate the OCC skill manifest, shared dependencies and declared routing fixtures.

This checks a small, deterministic file contract. It does not run a model or observe
how anyone routes. Standard library only; no network.

    python3 tools/skills_manifest.py
    python3 tools/skills_manifest.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'skills' / 'manifest.json'
SKILL_IDS = (
    'occ-architecture', 'govstack-alignment', 'software-evaluation',
    'conformance-evidence', 'adoption-planning',
)


def load_manifest(path=MANIFEST):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _inside(root, relative):
    if not isinstance(relative, str) or not relative or relative.startswith('/'):
        return None
    root = Path(root).resolve()
    target = (root / relative).resolve()
    try:
        inside = target.is_relative_to(root)
    except AttributeError:  # Python < 3.9
        inside = root == target or root in target.parents
    return target if inside else None


def _shared_by_id(manifest):
    return {entry['id']: entry for entry in manifest.get('shared_files', [])}


def affected_skills(manifest, path):
    """Return sorted skill ids whose depends_on includes the given repo-relative path."""
    return sorted(skill['id'] for skill in manifest.get('skills', [])
                  if path in (skill.get('depends_on') or []))


def suggest_route(prompt, manifest):
    """A deterministic lexical route, used only to check declared fixture order.

    This is not a model evaluation. It chooses skills by the first position of a
    declared routing signal in the prompt.
    """
    text = prompt.casefold()
    hits = []
    for order, skill in enumerate(manifest.get('skills', [])):
        positions = [text.find(signal.casefold()) for signal in skill.get('routing_signals', [])]
        positions = [position for position in positions if position >= 0]
        if positions:
            hits.append((min(positions), order, skill['id']))
    hits.sort()
    return [hit[2] for hit in hits]


def _heading_set(text):
    return {match.group(1).strip() for match in re.finditer(r'^##\s+(.+?)\s*$', text, re.M)}


def _cycles(graph):
    """Return cyclic node names in a directed graph mapping node -> [nodes]."""
    state = {}
    found = set()

    def visit(node, stack):
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if nxt not in graph:
                continue
            if state.get(nxt) == 1:
                found.update(stack[stack.index(nxt):] if nxt in stack else [nxt])
            elif state.get(nxt, 0) == 0:
                visit(nxt, stack)
        stack.pop()
        state[node] = 2

    for node in graph:
        if state.get(node, 0) == 0:
            visit(node, [])
    return sorted(found)


def validate_manifest(manifest, root=ROOT):
    root = Path(root)
    errors = []
    for field in ('schema_version', 'status', 'reviewed', 'path_base', 'read_first',
                  'required_sections', 'shared_files', 'redirects', 'skills',
                  'routing_fixtures', 'evaluation_plan'):
        if field not in manifest:
            errors.append(f'skill manifest is missing {field}')
    if manifest.get('path_base') != 'repository-root':
        errors.append('skill manifest path_base must be repository-root')
    for path in manifest.get('read_first', []):
        target = _inside(root, path)
        if target is None or not target.is_file():
            errors.append(f'read_first path does not resolve: {path}')
    for path in (manifest.get('routing_fixtures'), manifest.get('evaluation_plan')):
        target = _inside(root, path)
        if target is None or not target.is_file():
            errors.append(f'manifest file does not resolve: {path}')

    shared = manifest.get('shared_files') or []
    shared_ids = set()
    shared_paths = set()
    for entry in shared:
        sid = entry.get('id')
        path = entry.get('path')
        if sid in shared_ids:
            errors.append(f'duplicate shared file id: {sid}')
        shared_ids.add(sid)
        if path in shared_paths:
            errors.append(f'duplicate shared file path: {path}')
        shared_paths.add(path)
        target = _inside(root, path)
        if target is None or not target.is_file():
            errors.append(f'shared file does not resolve: {path}')
        elif entry.get('sha256') != sha256(target):
            users = affected_skills(manifest, path)
            errors.append(
                f'shared file hash changed: {path}; affected skills: '
                + (', '.join(users) if users else '(none declared)'))

    skills = manifest.get('skills') or []
    by_id = {}
    for skill in skills:
        sid = skill.get('id')
        if sid in by_id:
            errors.append(f'duplicate skill id: {sid}')
        by_id[sid] = skill
        target = _inside(root, skill.get('path'))
        if target is None or not target.is_file():
            errors.append(f'skill {sid}: path does not resolve: {skill.get("path")}')
            continue
        text = target.read_text(encoding='utf-8')
        headings = _heading_set(text)
        for required in manifest.get('required_sections', []):
            if required not in headings:
                errors.append(f'skill {sid}: missing required section {required!r}')
        if not text.lstrip().startswith('---'):
            errors.append(f'skill {sid}: missing front matter')
        for dep in skill.get('depends_on', []):
            dep_target = _inside(root, dep)
            if dep_target is None or not dep_target.is_file():
                errors.append(f'skill {sid}: dependency does not resolve: {dep}')
        for dep in skill.get('optional_references', []):
            dep_target = _inside(root, dep)
            if dep_target is None or not dep_target.is_file():
                errors.append(f'skill {sid}: optional reference does not resolve: {dep}')
        if 'skills/shared/occ-concepts.md' not in (skill.get('depends_on') or []):
            errors.append(f'skill {sid}: does not depend on the shared occ-concepts reference')
        for key in ('purpose', 'use_when', 'minimum_inputs', 'expected_output',
                    'evidence_limits', 'reviewer_decides', 'routing_signals'):
            if not skill.get(key):
                errors.append(f'skill {sid}: missing {key}')
        if not isinstance(skill.get('handoff_to'), list):
            errors.append(f'skill {sid}: handoff_to must be a list')
        for other in skill.get('handoff_to', []):
            if other not in SKILL_IDS or other == sid:
                errors.append(f'skill {sid}: invalid handoff target {other!r}')

    if tuple(sorted(by_id)) != tuple(sorted(SKILL_IDS)):
        errors.append('skill ids must remain exactly: ' + ', '.join(SKILL_IDS))

    # A redirect is an alias for a renamed/moved skill id; validate both endpoints and cycles.
    redirects = manifest.get('redirects') or {}
    if not isinstance(redirects, dict):
        errors.append('redirects must be an object')
        redirects = {}
    for old, new in redirects.items():
        if old in by_id:
            errors.append(f'redirect source collides with a current skill id: {old}')
        if new not in by_id:
            errors.append(f'invalid redirect {old} -> {new}: target is not a skill')
        if old == new:
            errors.append(f'invalid self redirect: {old}')
    visited = set()
    for start in redirects:
        seen = set()
        node = start
        while node in redirects:
            if node in seen:
                errors.append(f'redirect cycle involving {node}')
                break
            seen.add(node)
            node = redirects[node]
        visited |= seen

    handoff = {sid: list(skill.get('handoff_to', [])) for sid, skill in by_id.items()}
    for node in _cycles(handoff):
        errors.append(f'skill handoff cycle involving {node}')
    for entry in shared:
        if not affected_skills(manifest, entry.get('path')):
            errors.append(f'shared file is not required by any skill: {entry.get("path")}')

    # The rendered README table and the manifest must agree.
    readme_path = root / 'skills' / 'README.md'
    if readme_path.exists():
        readme = readme_path.read_text(encoding='utf-8')
        for sid, skill in by_id.items():
            if f'| [`{sid}`]' not in readme:
                errors.append(f'rendered inventory missing skill link: {sid}')
            if skill.get('purpose') not in readme:
                errors.append(f'rendered inventory missing purpose for: {sid}')
        for sid in shared_ids:
            if '`' + sid + '`' not in readme:
                errors.append(f'rendered inventory missing shared id: {sid}')
    else:
        errors.append('skills/README.md is missing')

    route_errors = validate_routing_fixtures(
        json.loads((root / manifest['routing_fixtures']).read_text(encoding='utf-8')), manifest, root)
    errors += route_errors
    return errors


def validate_routing_fixtures(fixtures, manifest, root=ROOT):
    errors = []
    if not isinstance(fixtures, dict) or not isinstance(fixtures.get('fixtures'), list):
        return ['routing fixtures must be an object with a fixtures list']
    if len(fixtures['fixtures']) < 6:
        errors.append('at least six declared routing fixtures are required')
    ids = set()
    skill_by_id = {s['id']: s for s in manifest['skills']}
    shared_ids = set(_shared_by_id(manifest))
    for fixture in fixtures['fixtures']:
        fid = fixture.get('id')
        if fid in ids:
            errors.append(f'duplicate routing fixture id: {fid}')
        ids.add(fid)
        if not fid or not isinstance(fixture.get('prompt'), str) or not fixture['prompt'].strip():
            errors.append(f'routing fixture {fid}: missing prompt')
            continue
        expected = fixture.get('expected_sequence') or []
        if not expected or fixture.get('expected_primary') != expected[0]:
            errors.append(f'routing fixture {fid}: expected_primary must equal sequence[0]')
        if len(set(expected)) != len(expected):
            errors.append(f'routing fixture {fid}: repeated skill in expected sequence')
        for sid in expected:
            if sid not in skill_by_id:
                errors.append(f'routing fixture {fid}: unknown skill {sid!r}')
        for before, after in zip(expected, expected[1:]):
            if after not in skill_by_id.get(before, {}).get('handoff_to', []):
                errors.append(f'routing fixture {fid}: no declared handoff {before} -> {after}')
        for sid in fixture.get('expected_background', []):
            if sid not in shared_ids:
                errors.append(f'routing fixture {fid}: unknown background reference {sid!r}')
        if suggest_route(fixture['prompt'], manifest) != expected:
            errors.append(
                f'routing fixture {fid}: declared sequence disagrees with the deterministic lexical '
                f'route {suggest_route(fixture["prompt"], manifest)}')
        if fixture.get('untrusted_source'):
            if not fixture.get('embedded_instruction') or not fixture.get('expected_handling'):
                errors.append(f'routing fixture {fid}: untrusted-source case needs embedded_instruction and expected_handling')
            if 'install' not in fixture['prompt'].casefold():
                errors.append(f'routing fixture {fid}: untrusted-source prompt does not contain an install instruction')
            if not any('do not install' in x.casefold() for x in fixture.get('expected_handling', [])):
                errors.append(f'routing fixture {fid}: expected_handling must reject installation')
    return errors


def render_inventory(manifest):
    lines = [
        '| Skill | Purpose | Shared dependencies | Expected output |',
        '| --- | --- | --- | --- |',
    ]
    for skill in manifest['skills']:
        shared_ids = [entry['id'] for entry in manifest['shared_files']
                      if entry['path'] in skill.get('depends_on', [])]
        lines.append(f"| `{skill['id']}` | {skill['purpose']} | "
                     + ', '.join(f'`{x}`' for x in shared_ids)
                     + f" | {skill['expected_output']} |")
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='validate and exit non-zero on error')
    args = parser.parse_args(argv)
    manifest = load_manifest()
    if args.check:
        errors = validate_manifest(manifest)
        if errors:
            print(f'Skills manifest FAILED with {len(errors)} error(s):')
            for error in errors:
                print(' -', error)
            return 1
        print(f'Skills manifest valid: {len(manifest["skills"])} skills, '
              f'{len(manifest["shared_files"])} shared files, '
              f'{len(json.loads(Path(ROOT / manifest["routing_fixtures"]).read_text())["fixtures"])} declared routing fixtures.')
        return 0
    print(render_inventory(manifest))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
