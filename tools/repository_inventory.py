#!/usr/bin/env python3
"""Build a deterministic inventory of software repositories and OHS components.

The inventory records identity, roles, duplicates and component membership. It
does not assign repository-level performance scores; those remain separate from
Community Health and from OCC implementation assurance.
"""
import json
from pathlib import Path

from evidence.repositories import parse_github_repository

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

ROLE_MAP = {
    'primary-source': 'core',
    'reference-client-app': 'frontend',
    'reference-web-portal': 'frontend',
    'reference-backend': 'backend',
    'term-browser': 'frontend',
    'term-browser-unreleased': 'frontend',
    'ai-mapping-tool': 'auxiliary',
    'fhir-service': 'integration',
    'mcp-server': 'auxiliary',
    'backend-source': 'backend',
    'frontend-source': 'frontend',
    'release-assembly': 'core',
    'core-library': 'core',
    'desktop-gui': 'frontend',
    'rest-api-work-in-progress': 'backend',
    'web-ui-work-in-progress': 'frontend',
    'documentation': 'documentation',
}
KIND_MAP = {
    'Core Library': 'library',
    'SDK': 'sdk',
    'Gateway': 'integration',
    'Analytics': 'tooling',
    'Runtime': 'runtime',
    'Web': 'frontend',
    'Mobile': 'frontend',
    'Backend': 'backend',
    'Documentation': 'documentation',
    'Specification': 'specification',
}


def _url(raw):
    raw = str(raw or '').strip()
    if not raw:
        return raw
    if raw.startswith(('http://', 'https://')):
        return raw
    return 'https://github.com/' + raw.lstrip('/')


def build():
    software = json.loads((DATA / 'software.json').read_text())
    ohs = json.loads((DATA / 'ohs-status.json').read_text())
    repositories = {}
    software_entries = []
    components_by_software = {}

    def add_repo(software_id, raw_url, role, raw_role=None, component=None):
        url = _url(raw_url)
        identity = parse_github_repository(url)
        if identity:
            repo_id = identity['id']
            canonical = identity['canonical_url']
            state = 'github'
        else:
            repo_id = 'unresolved:' + url
            canonical = url
            state = 'invalid-url' if url else 'invalid-url'
        record = repositories.setdefault(repo_id, {
            'id': repo_id, 'url': canonical, 'state': state,
            'software_ids': set(), 'roles': set(), 'components': set(),
        })
        record['software_ids'].add(software_id)
        if role:
            record['roles'].add(role)
        if component:
            record['components'].add(component)
        return repo_id

    for record in software:
        sid = record['id']
        repos = []
        for index, repo in enumerate(record.get('repositories') or []):
            role = ROLE_MAP.get(repo.get('role'), 'unknown')
            repo_id = add_repo(sid, repo.get('url'), role, repo.get('role'))
            repos.append({
                'repository_id': repo_id,
                'role': role,
                'raw_role': repo.get('role'),
                'primary': index == 0,
            })
        software_entries.append({'software_id': sid, 'repositories': repos, 'components': []})

    for tool in ohs.get('foundation_tools', []):
        role = KIND_MAP.get(tool.get('kind'), 'unknown')
        repo_ids = [add_repo(sid, repo, role, tool.get('kind'), tool.get('name'))
                    for sid in tool.get('in_catalogue', []) for repo in tool.get('repositories', [])]
        for sid in tool.get('in_catalogue', []):
            components_by_software.setdefault(sid, []).append({
                'name': tool.get('name'),
                'kind': tool.get('kind'),
                'pillar': tool.get('pillar'),
                'status': tool.get('status'),
                'repositories': repo_ids,
                'assessment_state': 'not-measured',
            })

    for entry in software_entries:
        entry['components'] = components_by_software.get(entry['software_id'], [])

    repo_list = []
    for repo_id in sorted(repositories):
        record = repositories[repo_id]
        repo_list.append({
            **record,
            'software_ids': sorted(record['software_ids']),
            'roles': sorted(record['roles']),
            'components': sorted(record['components']),
            'assessment_state': 'not-measured',
            'community_health': 'separate',
        })

    snapshot = max(filter(None, [
        ohs.get('checked_at'),
        json.loads((DATA / 'software-health.json').read_text()).get('generated_at')
        if (DATA / 'software-health.json').exists() else None,
    ]), default=None)
    out = {
        'schema_version': '1.0',
        'snapshot': snapshot,
        'generated_from': ['data/software.json', 'data/ohs-status.json', 'data/software-health.json'],
        'note': 'Repository identity, roles and component membership only. Not a repository score or conformance claim.',
        'counts': {
            'software': len(software_entries),
            'repositories': len(repo_list),
            'components': sum(len(e['components']) for e in software_entries),
            'unresolved': sum(1 for r in repo_list if r['state'] != 'github'),
        },
        'repositories': repo_list,
        'software': software_entries,
    }
    path = DATA / 'software-repositories.json'
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)
    return out


if __name__ == '__main__':
    result = build()
    print(f"Inventory: {result['counts']['software']} software, "
          f"{result['counts']['repositories']} repositories, "
          f"{result['counts']['components']} OHS components.")
