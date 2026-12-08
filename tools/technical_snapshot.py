#!/usr/bin/env python3
"""Build the optional Technical Profile dataset for OCC software records.

This is deliberately bounded: GitHub language bytes, a small set of manifests,
documented standards from the OCC record and manifest-derived build/deployment
signals. It never executes upstream software, installs dependencies or scans a
whole repository.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from evidence.github import GitHubClient
from evidence.observations import MEASURED, CACHED
from evidence.repositories import parse_github_repository

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
SCHEMA = '1.0'
TOKEN = __import__('os').environ.get('GITHUB_TOKEN')
CLIENT = GitHubClient(token=TOKEN)

MANIFESTS = [
    ('package.json', 'npm'),
    ('composer.json', 'composer'),
    ('pyproject.toml', 'pypi'),
    ('requirements.txt', 'pypi'),
    ('pom.xml', 'maven'),
    ('build.gradle', 'gradle'),
    ('build.gradle.kts', 'gradle'),
    ('gradle.properties', 'gradle'),
    ('go.mod', 'go'),
    ('Cargo.toml', 'cargo'),
    ('Gemfile', 'bundler'),
    ('pubspec.yaml', 'pub'),
    ('Dockerfile', 'docker'),
    ('docker-compose.yml', 'compose'),
    ('compose.yaml', 'compose'),
    ('Chart.yaml', 'helm'),
]
MANIFEST_TOOL = {
    'npm': ('npm', 'npm', 'package-manager'),
    'composer': ('composer', 'Composer', 'package-manager'),
    'pypi': ('pypi', 'Python package', 'package-manager'),
    'maven': ('maven', 'Maven', 'build-tool'),
    'gradle': ('gradle', 'Gradle', 'build-tool'),
    'go': ('go-modules', 'Go modules', 'build-tool'),
    'cargo': ('cargo', 'Cargo', 'build-tool'),
    'bundler': ('bundler', 'Bundler', 'package-manager'),
    'pub': ('pub', 'Dart pub', 'package-manager'),
    'docker': ('docker', 'Docker', 'deployment'),
    'compose': ('docker-compose', 'Docker Compose', 'deployment'),
    'helm': ('helm', 'Helm', 'deployment'),
}
DEPENDENCY_RULES = {
    'npm': {
        'react': ('react', 'React', 'framework', 'runtime'),
        'vue': ('vue', 'Vue', 'framework', 'runtime'),
        '@angular/core': ('angular', 'Angular', 'framework', 'runtime'),
        'next': ('nextjs', 'Next.js', 'framework', 'runtime'),
        'express': ('express', 'Express', 'framework', 'runtime'),
        'axe-core': ('axe-core', 'axe-core', 'accessibility-testing', 'test'),
        'playwright': ('playwright', 'Playwright', 'testing', 'test'),
        'jest': ('jest', 'Jest', 'testing', 'test'),
        'typescript': ('typescript', 'TypeScript', 'language-tooling', 'development'),
    },
    'composer': {
        'drupal/core': ('drupal', 'Drupal', 'cms', 'runtime'),
        'symfony/framework-bundle': ('symfony', 'Symfony', 'framework', 'runtime'),
        'laravel/framework': ('laravel', 'Laravel', 'framework', 'runtime'),
    },
    'pypi': {
        'django': ('django', 'Django', 'framework', 'runtime'),
        'wagtail': ('wagtail', 'Wagtail', 'cms', 'runtime'),
        'fastapi': ('fastapi', 'FastAPI', 'framework', 'runtime'),
        'flask': ('flask', 'Flask', 'framework', 'runtime'),
        'pytest': ('pytest', 'pytest', 'testing', 'test'),
    },
    'maven': {
        'spring-boot': ('spring-boot', 'Spring Boot', 'framework', 'runtime'),
        'hapi-fhir': ('hapi-fhir', 'HAPI FHIR', 'health-interoperability', 'runtime'),
        'postgresql': ('postgresql-client', 'PostgreSQL client', 'database-client', 'runtime'),
        'kafka-clients': ('kafka-client', 'Kafka client', 'event-streaming', 'runtime'),
    },
    'gradle': {
        'spring-boot': ('spring-boot', 'Spring Boot', 'framework', 'runtime'),
        'hapi-fhir': ('hapi-fhir', 'HAPI FHIR', 'health-interoperability', 'runtime'),
        'postgresql': ('postgresql-client', 'PostgreSQL client', 'database-client', 'runtime'),
        'kafka-clients': ('kafka-client', 'Kafka client', 'event-streaming', 'runtime'),
        'kafka-streams': ('kafka-streams', 'Kafka Streams', 'event-streaming', 'runtime'),
    },
}
LANGUAGE_LABELS = {'java': 'Java', 'scala': 'Scala', 'python': 'Python', 'javascript': 'JavaScript',
                   'typescript': 'TypeScript', 'go': 'Go', 'rust': 'Rust', 'php': 'PHP',
                   'ruby': 'Ruby', 'kotlin': 'Kotlin', 'csharp': 'C#', 'c#': 'C#'}
TECH_CATEGORIES = {
    'language': 'language', 'framework': 'framework', 'cms': 'framework',
    'database-client': 'database', 'event-streaming': 'integration',
    'health-interoperability': 'integration', 'testing': 'testing',
    'accessibility-testing': 'accessibility-testing', 'build-tool': 'build',
    'package-manager': 'package-ecosystem', 'deployment': 'deployment',
    'language-tooling': 'language', 'standard': 'standard',
}


def now_date():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d')


def slug(value):
    return re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-') or 'unknown'


def observation_value(obs):
    return obs.get('value') if obs.get('state') in (MEASURED, CACHED) else None


def tech(tech_id, label, category, role, scope, source, method, observed_at,
         version=None, evidence_status='observed'):
    return {
        'id': tech_id,
        'label': label,
        'category': TECH_CATEGORIES.get(category, category),
        'technical_role': role,
        'version': version,
        'scope': scope,
        'evidence': {
            'source': source,
            'method': method,
            'state': 'measured',
            'observed_at': observed_at,
        },
        'evidence_status': evidence_status,
    }


def parse_json_dependencies(text, ecosystem):
    try:
        data = json.loads(text)
    except ValueError:
        return []
    found = []
    for section, section_role in (('dependencies', 'runtime'), ('devDependencies', 'development'),
                                  ('require-dev', 'development'), ('require', 'runtime')):
        for name in (data.get(section) or {}):
            rule = DEPENDENCY_RULES.get(ecosystem, {}).get(name)
            if rule:
                tech_id, label, category, default_role = rule
                role = 'development' if section_role == 'development' and default_role != 'test' else default_role
                found.append((tech_id, label, category, role, name))
    return found


def parse_text_dependencies(text, ecosystem):
    found = []
    for name, (tech_id, label, category, role) in DEPENDENCY_RULES.get(ecosystem, {}).items():
        if re.search(r'(?<![A-Za-z0-9_])' + re.escape(name) + r'(?![A-Za-z0-9_])', text):
            found.append((tech_id, label, category, role, name))
    return found


def parse_pyproject(text):
    found = []
    try:
        import tomllib
        data = tomllib.loads(text)
        deps = ((data.get('project') or {}).get('dependencies') or [])
        for dep in deps:
            name = str(dep).split()[0].split('[')[0]
            rule = DEPENDENCY_RULES['pypi'].get(name)
            if rule:
                tech_id, label, category, role = rule
                found.append((tech_id, label, category, role, name))
    except Exception:
        return parse_text_dependencies(text, 'pypi')
    return found


def collect_repository(identity, role, primary, software_id, checked):
    langs = CLIENT.languages(identity)
    languages = observation_value(langs) or {}
    technologies = []
    manifests = []
    repository_id = identity['id']
    scope = {'software_id': software_id, 'repository_id': repository_id}
    if languages:
        total = languages.get('total') or 1
        for name, count in sorted(languages.get('bytes', {}).items()):
            tech_id = slug(name)
            percent = round(count * 100 / total, 1)
            if percent < 0.5:
                continue
            item = tech(tech_id, LANGUAGE_LABELS.get(tech_id, name), 'language', 'runtime',
                        scope, langs['source_url'], 'GET /languages', checked)
            item['bytes'] = count
            item['percent'] = percent
            technologies.append(item)

    dependency_hits = []
    for path, ecosystem in MANIFESTS:
        result = CLIENT.file_text(identity, path)
        state = result.get('state')
        manifests.append({'path': path, 'state': state})
        text = observation_value(result)
        if text is None:
            continue
        if ecosystem in ('npm', 'composer'):
            dependency_hits.extend(parse_json_dependencies(text, ecosystem))
        elif ecosystem == 'pypi':
            if path == 'pyproject.toml':
                dependency_hits.extend(parse_pyproject(text))
            else:
                dependency_hits.extend(parse_text_dependencies(text, 'pypi'))
        elif ecosystem in ('maven', 'gradle'):
            dependency_hits.extend(parse_text_dependencies(text, ecosystem))
        if ecosystem in MANIFEST_TOOL:
            tech_id, label, category = MANIFEST_TOOL[ecosystem]
            role = {'build-tool': 'build', 'package-manager': 'package-management',
                    'deployment': 'deployment'}.get(category, 'runtime')
            technologies.append(tech(tech_id, label, category, role,
                                    scope, result['source_url'], f'manifest:{path}', checked,
                                    evidence_status='observed-manifest'))
    seen = set()
    for tech_id, label, category, role, dependency in dependency_hits:
        key = (tech_id, role)
        if key in seen:
            continue
        seen.add(key)
        technologies.append(tech(tech_id, label, category, role, scope,
                                f"https://github.com/{identity['full_name']}", f'manifest dependency: {dependency}',
                                checked, evidence_status='observed-manifest'))

    workflows = CLIENT.contents(identity, '.github/workflows')
    if observation_value(workflows):
        technologies.append(tech('github-actions', 'GitHub Actions', 'deployment', 'deployment',
                                scope, workflows['source_url'], 'contents:.github/workflows', checked,
                                evidence_status='observed-manifest'))

    deployment = sorted({t['id'] for t in technologies if t['category'] == 'deployment'})
    deduped = {}
    for item in technologies:
        deduped[(item['id'], item['technical_role'])] = item
    technologies = sorted(deduped.values(), key=lambda item: (item['category'], item['id'], item['technical_role']))
    state = 'partial' if languages or any(m['state'] == MEASURED for m in manifests) else 'not-measured'
    return {
        'repository_id': repository_id,
        'role': role,
        'primary': primary,
        'revision': None,
        'languages': {'state': langs.get('state'), 'bytes': languages.get('bytes'),
                      'total': languages.get('total'), 'source': langs.get('source_url'),
                      'observed_at': langs.get('observed_at')},
        'technologies': technologies,
        'manifests': manifests,
        'deployment': deployment,
        'coverage': {'state': state},
    }


def seed_item(software, inventory, existing=None):
    repos = []
    seen = set()
    for repo in inventory.get('repositories', []):
        seen.add(repo['repository_id'])
        repos.append({
            'repository_id': repo['repository_id'],
            'role': repo.get('role'),
            'primary': repo.get('primary'),
            'revision': None,
            'languages': {'state': 'not-measured', 'bytes': None, 'total': None},
            'technologies': [],
            'manifests': [],
            'deployment': [],
            'coverage': {'state': 'not-measured'},
        })
    for component in inventory.get('components', []):
        for repo_id in component.get('repositories', []):
            if repo_id in seen:
                continue
            seen.add(repo_id)
            repos.append({
                'repository_id': repo_id, 'role': 'component', 'primary': False,
                'revision': None,
                'languages': {'state': 'not-measured', 'bytes': None, 'total': None},
                'technologies': [], 'manifests': [], 'deployment': [],
                'coverage': {'state': 'not-measured'},
            })
    return {
        'software_id': software['id'],
        'schema_version': SCHEMA,
        'checked_at': existing.get('checked_at') if existing else None,
        'repositories': repos,
        'technologies': existing.get('technologies', []) if existing else [],
        'deployment': existing.get('deployment', {}) if existing else {'state': 'not-measured'},
        'health_standards': [
            {'id': slug(std.get('name', '')), 'label': std.get('name'), 'url': std.get('url')}
            for std in software.get('standards', []) if std.get('name')
        ],
        'external_services': [],
        'coverage': existing.get('coverage', {'state': 'not-measured'}) if existing else {'state': 'not-measured'},
        'limitations': [
            'Language percentages are GitHub byte estimates, not build or runtime dependency evidence.',
            'Manifests are a bounded set; absence is not proof that a technology is unused.',
            'Dependencies are detected from manifests, not executed or resolved.',
            'This is not a security, conformance or clinical assessment.',
        ],
    }


def main():
    ap = argparse.ArgumentParser(description='Build OCC Technical Profiles.')
    ap.add_argument('--software', action='append', default=[], metavar='ID')
    ap.add_argument('--seed-only', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    software = json.loads((DATA / 'software.json').read_text())
    inventory = json.loads((DATA / 'software-repositories.json').read_text())
    inventory_by_id = {x['software_id']: x for x in inventory['software']}
    path = DATA / 'software-technical.json'
    existing = json.loads(path.read_text()) if path.exists() else {'items': []}
    by_id = {x['software_id']: x for x in existing.get('items', [])}
    selected = {v for arg in args.software for v in arg.split(',') if v}
    known = {s['id'] for s in software}
    unknown = sorted(selected - known)
    if unknown:
        print(f'Unknown software id(s): {", ".join(unknown)}', file=sys.stderr)
        return 2
    targets = [s for s in software if not selected or s['id'] in selected]
    if args.limit:
        targets = targets[:args.limit]
    checked = now_date()
    for record in software:
        if record['id'] not in by_id:
            by_id[record['id']] = seed_item(record, inventory_by_id.get(record['id'], {}))
    if not args.seed_only:
        for record in targets:
            identity = next((parse_github_repository(repo['url']) for repo in record.get('repositories', [])
                             if parse_github_repository(repo['url'])), None)
            if not identity:
                continue
            inv = inventory_by_id.get(record['id'], {})
            roles = {r['repository_id']: r for r in inv.get('repositories', [])}
            repos = []
            for repo in record.get('repositories', []):
                repo_identity = parse_github_repository(repo['url'])
                if not repo_identity:
                    continue
                role = roles.get(repo_identity['id'], {})
                repos.append(collect_repository(repo_identity, role.get('role', 'unknown'),
                                                role.get('primary', False), record['id'], checked))
            # Add OHS component repositories that are not in the software record.
            for component in inv.get('components', []):
                for repo_id in component.get('repositories', []):
                    if any(r['repository_id'] == repo_id for r in repos):
                        continue
                    match = next((r for r in inventory['repositories'] if r['id'] == repo_id), None)
                    if match:
                        identity = parse_github_repository(match['url'])
                        if identity:
                            repos.append(collect_repository(identity, 'component', False, record['id'], checked))
            technologies = {}
            for repo in repos:
                for item in repo['technologies']:
                    technologies[(item['id'], item['technical_role'], item['scope']['repository_id'])] = item
            deployment = sorted({t['id'] for t in technologies.values() if t['category'] == 'deployment'})
            by_id[record['id']] = {
                'software_id': record['id'],
                'schema_version': SCHEMA,
                'checked_at': checked,
                'repositories': repos,
                'technologies': sorted(technologies.values(), key=lambda x: (x['category'], x['id'], x['technical_role'])),
                'deployment': {'state': 'measured' if deployment else 'not-measured', 'methods': deployment},
                'health_standards': [
                    {'id': slug(std.get('name', '')), 'label': std.get('name'), 'url': std.get('url')}
                    for std in record.get('standards', []) if std.get('name')
                ],
                'external_services': [],
                'coverage': {
                    'state': 'not-measured' if not technologies and not any(
                        r['languages'].get('total') for r in repos) else 'partial',
                    'languages': 'measured' if any(
                        r['languages'].get('total') for r in repos) else 'not-measured',
                    'manifests': 'partial' if any(
                        any((m or {}).get('state') in ('measured', 'partial') for m in (r.get('manifests') or []))
                        for r in repos) else 'not-measured',
                    'technologies': len(technologies),
                },
                'limitations': [
                    'Language percentages are GitHub byte estimates, not build or runtime dependency evidence.',
                    'Manifests are a bounded set; absence is not proof that a technology is unused.',
                    'Dependencies are detected from manifests, not executed or resolved.',
                    'This is not a security, conformance or clinical assessment.',
                ],
            }
    items = [by_id[record['id']] for record in software]
    snapshot = max([x['checked_at'] for x in items if x.get('checked_at')] or
                   [json.loads((DATA / 'software-health.json').read_text()).get('generated_at')])
    out = {
        'schema_version': SCHEMA,
        'snapshot': snapshot,
        'generated_from': ['data/software.json', 'data/software-repositories.json', 'GitHub API'],
        'note': 'Bounded technical signals only. Not a runtime, security, conformance or clinical assessment.',
        'items': items,
    }
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)
    measured = sum(1 for x in items if x['coverage']['state'] != 'not-measured')
    print(f'Technical profiles: {len(items)} records, {measured} measured or partial.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
