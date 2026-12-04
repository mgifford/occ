#!/usr/bin/env python3
"""One-time, reproducible migration to the normalized catalogue.

Reads the legacy data/catalogue.json, merges curated GovStack/WHO/licence seed
metadata, and writes the canonical records plus the consolidated export.
Re-running is deterministic. It never fetches the network.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import catalogue_seed as seed

CHECKED = seed.CHECKED
CAT = json.loads((ROOT/'data/legacy/catalogue-0.3.0.json').read_text())
FOUNDATION = CAT.get('foundation')
EVIDENCE_NOTE = CAT.get('evidence_note')
CATALOGUE_STATUS = CAT.get('status', 'draft')

def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def github_repo(url):
    m = re.fullmatch(r'https?://github\.com/([^/]+)/([^/#?]+)/?', url or '')
    return f'https://github.com/{m.group(1)}/{m.group(2)}' if m else None

KIND = {
    'EHRbase': 'clinical-data-repository', 'CaboLabs EHRServer': 'clinical-data-repository',
    'HAPI FHIR': 'fhir-server', 'Medplum': 'application', 'openFHIR': 'adapter', 'FHIR Bridge': 'adapter',
    'Snowstorm': 'terminology-service', 'Open Concept Lab': 'terminology-service',
    'Keycloak': 'identity-provider', 'Authentik': 'identity-provider', 'Open Policy Agent': 'authorization-engine',
    'Archie': 'library', 'CQL engine': 'library', 'LHC Forms': 'library',
    'FHIR IG Publisher': 'tooling', 'openEHR CKM mirror': 'clinical-modelling-asset',
    'Flowable': 'workflow-engine', 'DHIS2': 'application', 'SORMAS': 'application', 'openIMIS': 'application',
    'OpenLMIS': 'application', 'mSupply': 'application', 'Community Health Toolkit': 'application',
    'LocalAI': 'ai-runtime', 'llama.cpp': 'ai-runtime', 'vLLM': 'ai-runtime',
    'GOFR': 'registry', 'OpenCR': 'registry', 'iHRIS': 'application', 'DataSHIELD': 'analysis-tool',
    'OHS Player': 'application', 'Medblocks UI': 'application', 'OHS FHIR foundations': 'specification-resource',
    'GovStack Payments': 'specification-resource',
}
STANDARDS = {
    'EHRbase': [('openEHR', 'https://specifications.openehr.org/')],
    'CaboLabs EHRServer': [('openEHR', 'https://specifications.openehr.org/')],
    'HAPI FHIR': [('HL7 FHIR', 'https://hl7.org/fhir/')],
    'Medplum': [('HL7 FHIR', 'https://hl7.org/fhir/')],
    'openFHIR': [('HL7 FHIR', 'https://hl7.org/fhir/')],
    'FHIR Bridge': [('HL7 FHIR', 'https://hl7.org/fhir/'), ('openEHR', 'https://specifications.openehr.org/')],
    'Snowstorm': [('SNOMED CT', 'https://www.snomed.org/')],
    'Open Concept Lab': [('SNOMED CT', 'https://www.snomed.org/'), ('LOINC', 'https://loinc.org/')],
    'CQL engine': [('HL7 CQL', 'https://cql.hl7.org/')],
    'openEHR CKM mirror': [('openEHR', 'https://specifications.openehr.org/')],
    'FHIR IG Publisher': [('HL7 FHIR', 'https://hl7.org/fhir/')],
    'Archie': [('openEHR', 'https://specifications.openehr.org/')],
}
GOVSTACK_LEGACY = {
    'govstack-identity': ['identity'], 'govstack-information-mediator': ['exchange'],
    'govstack-registries': ['registry', 'facility', 'products'], 'govstack-registration': ['registry'],
    'govstack-scheduler': ['workspace'], 'govstack-workflow': ['workflow'], 'govstack-messaging': ['exchange'],
    'govstack-payments': ['benefits'], 'govstack-esignature': ['workflow'], 'govstack-gis': ['population'],
    'govstack-wallet': ['identity'], 'govstack-emarketplace': ['products'], 'govstack-consent': ['identity'],
    'govstack-cloud-infrastructure': [],
}

# ---------- blocks ----------
legacy_blocks = {b['id']: b for b in CAT['blocks']}
blocks = []
for bid, meta in seed.LEGACY_META.items():
    b = legacy_blocks[bid]
    blocks.append({
        'id': bid, 'name': b['name'], 'category': meta['category'], 'origin': meta['origin'],
        'status': meta['status'], 'kind': 'building-block', 'group': b['group'], 'role': b['role'],
        'purpose': b['purpose'], 'capability_contract': b['contract'], 'acceptance_tests': [b['test']],
        'known_gap': b['gap'], 'healthcare_application': {'summary': meta['summary'], 'additional_requirements': meta['extra']},
        'specifications': ([{'organization': 'OCC', 'url': b['source'], 'version': None, 'maturity': 'draft',
                             'checked_at': CHECKED, 'note': 'Legacy OCC source reference; upstream version not re-verified.'}]
                           if str(b.get('source', '')).startswith('http') else []),
        'related_blocks': meta['related'], 'who_components': meta['who'],
        'sources': [{'url': b['source'], 'role': 'legacy-occ-reference'}] if b.get('source') else [],
    })

govstack_ids = set()
for bid, name, purpose, health, extra, deps in seed.GOVSTACK_BLOCKS:
    gid = f'govstack-{bid}'
    govstack_ids.add(gid)
    blocks.append({
        'id': gid, 'name': name, 'category': 'shared-public-infrastructure', 'origin': 'govstack',
        'status': 'upstream-specification', 'kind': 'building-block', 'group': 'GovStack shared capability',
        'role': f'{name} building block',
        'purpose': purpose, 'capability_contract': None, 'acceptance_tests': [], 'known_gap': None,
        'healthcare_application': {'summary': health, 'additional_requirements': extra},
        'specifications': [{'organization': 'GovStack', 'url': f'https://specs.govstack.global/{bid}',
                            'version': None, 'maturity': 'unknown', 'checked_at': CHECKED,
                            'note': 'Unversioned current page; published version and maturity were not verified at snapshot.'}],
        'related_blocks': sorted(set(GOVSTACK_LEGACY[gid] + deps)), 'who_components': [],
        'sources': [{'url': f'https://specs.govstack.global/{bid}', 'role': 'normative-reference'}],
    })

A = seed.GOVSTACK_ARCHITECTURE
blocks.append({
    'id': A['id'], 'name': A['name'], 'category': 'shared-public-infrastructure', 'origin': 'govstack',
    'status': 'upstream-specification', 'kind': 'shared-baseline', 'group': 'GovStack shared baseline',
    'role': 'Cross-cutting architecture baseline, not an independently deployable building block',
    'purpose': A['purpose'], 'capability_contract': None, 'acceptance_tests': [], 'known_gap': None,
    'healthcare_application': {'summary': 'Provides the shared architecture, specification framework and cross-functional requirements that OCC reuses.',
                               'additional_requirements': ['Health-specific profiles remain an OCC responsibility']},
    'specifications': [{**A['specification'], 'checked_at': CHECKED}], 'related_blocks': [], 'who_components': [],
    'sources': [{'url': A['specification']['url'], 'role': 'normative-reference'}],
})

# ---------- WHO components ----------
who = []
for wid, name, summary, block_ids in seed.WHO_COMPONENTS:
    who.append({'id': wid, 'name': name, 'summary': summary, 'block_ids': block_ids,
                'source': dict(seed.WHO_SOURCE), 'review': {'status': 'draft', 'reviewed_at': CHECKED,
                'limitations': ['Mapping is a candidate for investigation, not a verified equivalence claim.']}})

# ---------- software ----------
software = {}
def add_software(name, kind, url, block_id, summary):
    sid = slug(name)
    if sid in software:
        if block_id not in [i['block_id'] for i in software[sid]['implementations']]:
            software[sid]['implementations'].append({'block_id': block_id, 'role': 'candidate-implementation',
                                                     'coverage': 'unknown', 'software_version': None,
                                                     'specification_version': None, 'evidence_ids': []})
        return sid
    cls, spdx, licence_url = seed.LICENCES.get(name, ('unknown', None, None))
    limitations = []
    if cls == 'unknown':
        limitations.append('Licence not verified from an upstream licence file at snapshot.')
    if cls in ('open-core', 'source-available'):
        limitations.append('Not an unrestricted open-source offering; check edition-specific terms.')
    if name == 'FerroEHR':
        limitations.append('BSL 1.1 restricts some production use; do not describe it as unrestricted open source.')
    repo = github_repo(url)
    software[sid] = {
        'schema_version': '1.0', 'id': sid, 'name': name, 'kind': kind, 'summary': summary or '',
        'homepage': url, 'repositories': [{'url': repo, 'role': 'primary-source'}] if repo else [],
        'licensing': {'classification': cls, 'spdx_expression': spdx, 'licence_url': licence_url,
                      'applies_to': 'upstream project' if spdx else None, 'verified_at': CHECKED if spdx else None,
                      'limitations': limitations},
        'governance': {'maintaining_organizations': [], 'governance_url': None, 'contribution_url': None,
                       'security_policy_url': None},
        'standards': [{'name': n, 'url': u, 'version': None, 'support_status': 'documented'} for n, u in STANDARDS.get(name, [])],
        'implementations': [{'block_id': block_id, 'role': 'candidate-implementation', 'coverage': 'unknown',
                             'software_version': None, 'specification_version': None, 'evidence_ids': []}],
        'external_registries': [], 'deployment': {'documentation_url': None, 'container_images': [],
                                                   'deployment_methods': [], 'dependencies': []},
        'sources': [{'url': url, 'role': 'candidate-source'}],
        'review': {'status': 'pending', 'reviewed_at': CHECKED,
                   'limitations': limitations + ['OCC conformance has not been evaluated.']},
    }
    return sid

for b in CAT['blocks']:
    for c in b['candidates']:
        if c['name'] == 'GovStack Payments':
            continue
        add_software(c['name'], KIND.get(c['name'], 'application'), c['url'], b['id'], c['note'])

for sid, name, kind, block_id, summary in seed.SEED_SOFTWARE:
    add_software(name, kind, {'mosip': 'https://github.com/mosip/mosip', 'x-road': 'https://github.com/nordic-institute/X-Road',
                              'baserow': 'https://github.com/baserow/baserow', 'geoserver': 'https://github.com/geoserver/geoserver',
                              'qgis': 'https://github.com/qgis/QGIS', 'openspp': 'https://github.com/OpenSPP/openspp-modules',
                              'joget': 'https://github.com/jogetworkflow/jw-community', 'apache-kafka': 'https://github.com/apache/kafka',
                              'fineract': 'https://github.com/apache/fineract', 'sovereign-cloud-stack': 'https://github.com/SovereignCloudStack/standards',
                              'prozorro-sale': 'https://prozorro.sale/', 'igrant-io': 'https://igrant.io/',
                              'diia-engine': 'https://github.com/diia-engine'}.get(sid, f'https://github.com/{sid}'),
                 block_id, summary)

software = dict(sorted(software.items()))
blocks.sort(key=lambda b: (b['category'], b['name']))

for b in blocks:
    b['software_ids'] = sorted(s['id'] for s in software.values()
                               if any(i['block_id'] == b['id'] for i in s['implementations']))
    b['who_components'] = sorted(set(b['who_components']))

(ROOT/'data/blocks.json').write_text(json.dumps(blocks, indent=2, ensure_ascii=False) + '\n')
(ROOT/'data/software.json').write_text(json.dumps(list(software.values()), indent=2, ensure_ascii=False) + '\n')
(ROOT/'data/who-dpi-h.json').write_text(json.dumps(who, indent=2, ensure_ascii=False) + '\n')
(ROOT/'data/assessments.json').write_text(json.dumps({
    'schema_version': '1.0', 'status': 'draft', 'checked_at': CHECKED, 'items': [],
    'note': 'No OCC assessment has been executed. External GovStack assessments are not reproduced here without their reports.',
}, indent=2, ensure_ascii=False) + '\n')

export = {
    'schema_version': '1.0.0', 'status': CATALOGUE_STATUS, 'reviewed': CHECKED,
    'evidence_note': EVIDENCE_NOTE, 'foundation': FOUNDATION,
    'counts': {'blocks': len(blocks), 'govstack_blocks': len(govstack_ids), 'who_components': len(who),
               'software': len(software), 'assessments': 0},
    'blocks': blocks, 'software': list(software.values()), 'who_components': who,
}
(ROOT/'data/catalogue.json').write_text(json.dumps(export, indent=2, ensure_ascii=False) + '\n')

print(f"blocks={len(blocks)} (govstack={len(govstack_ids)} + {len(blocks)-len(govstack_ids)-1} legacy/baseline) "
      f"who={len(who)} software={len(software)}")
print('licensing:', {k: sum(1 for s in software.values() if s['licensing']['classification'] == k)
                     for k in ('open-source', 'open-core', 'source-available', 'proprietary', 'unknown')})
