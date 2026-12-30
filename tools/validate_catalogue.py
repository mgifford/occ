#!/usr/bin/env python3
"""Validate the normalized catalogue. Standard library only; runs offline."""
import json, re, sys
from pathlib import Path
from who_dpi_h import validate_alignment, validate_adjudication
from govstack_sources import validate_govstack_sources
from govstack_mappings import validate_govstack_mappings
from govstack_procurement import validate_govstack_procurement

ROOT = Path(__file__).resolve().parents[1]
BLOCK_CATEGORIES = {'shared-public-infrastructure', 'healthcare-specific-infrastructure', 'proposed-occ-capability'}
BLOCK_STATUS = {'required-foundation', 'occ-proposed', 'upstream-specification'}
BLOCK_CLASSIFICATION = {'direct-reuse', 'healthcare-profile', 'extension', 'healthcare-native', 'cross-cutting', 'research'}
REQ_TYPES = {'normative', 'informative'}
REQ_STATUS = {'proposed', 'accepted', 'superseded', 'withdrawn'}
EVIDENCE_TYPES = {'documented-capability', 'maintainer-claim', 'community-report', 'automated-test', 'manual-assessment', 'independent-verification', 'production-deployment', 'unknown', 'failed'}
ASSESSMENT_RESULTS = {'pass', 'fail', 'partial', 'not-tested', 'not-applicable', 'inconclusive'}
ASSESSMENT_TRACKS = {'requirement-test', 'component-test', 'document-review', 'requirements-gap'}
ASSESSMENT_QUEUES = {'first-wave', 'queued', 'waiting-on-requirements'}
REQ_ID = re.compile(r'^OCC-[A-Z0-9-]+-R[0-9]{3}$')
BLOCK_ORIGINS = {'govstack', 'who', 'openEHR', 'HL7', 'SNOMED CT', 'occ'}
LICENCE_CLASSES = {'open-source', 'open-core', 'source-available', 'proprietary', 'unknown'}
REVIEW_STATUS = {'pending', 'reviewed', 'rejected'}
RESEARCH_REVIEW = {'proposed', 'reviewed'}
RETRIEVAL = {'read', 'abstract-only', 'blocked', 'not-attempted'}
MATURITY_STAGES = {'not-assessed', 'individual-experimentation', 'organizational-experimentation',
                   'developing-shared-software', 'established-production-software',
                   'sustainable-shared-infrastructure'}
MATURITY_STATUS = {'not-assessed', 'insufficient-evidence', 'provisional', 'reviewed', 'stale'}
MATURITY_DIMENSION_STATUS = {'not-assessed', 'insufficient-evidence', 'verified-absent', 'provisional',
                             'reviewed', 'stale'}
LIFECYCLE_STATES = {'active', 'maintenance-mode', 'dormant', 'discontinued', 'archived', 'superseded', 'unknown'}
ORG_ROLES = {'originator', 'maintainer', 'governor', 'sponsor', 'funder', 'copyright-holder', 'participant',
             'distributor'}
ORG_KINDS = {'company', 'research-centre', 'foundation', 'community', 'government', 'other', 'unknown'}
SOFTWARE_RELATIONSHIPS = {'candidate-alternative-to', 'integrates-with', 'tested-with', 'depends-on',
                           'shares-capability-with', 'transforms-to', 'derived-from', 'supersedes', 'complements',
                           'shares-standard'}
KINDS = {'clinical-data-repository', 'fhir-server', 'terminology-service', 'identity-provider',
         'authorization-engine', 'application', 'server', 'library', 'adapter', 'tooling',
         'workflow-engine', 'ai-runtime', 'registry', 'analysis-tool', 'infrastructure',
         'clinical-modelling-asset', 'specification-resource', 'educational-reference'}
ID = re.compile(r'^[a-z0-9][a-z0-9-]*$')
GLOSSARY_SOURCE_FIELDS = {'url', 'label', 'checked_at', 'check_result'}


def glossary_kind_errors(entry):
    """An acronym needs an expansion. A name, such as openEHR, has none and is never expanded."""
    name = f'glossary {entry.get("id")}'
    if 'kind' not in entry:
        return [] if entry.get('expansion') else [f'{name}: missing expansion; use kind "name" if it is not an acronym']
    if entry['kind'] != 'name':
        return [f'{name}: kind must be "name" or absent']
    errors = []
    if entry.get('expansion'):
        errors.append(f'{name}: a name must not have an expansion')
    if entry.get('auto') is not False:
        errors.append(f'{name}: a name must set auto to false')
    return errors


def glossary_source_errors(entry):
    """Check the optional official_source of one glossary entry."""
    if 'official_source' not in entry:
        return []
    source, name = entry['official_source'], f'glossary {entry.get("id")}: official_source'
    if not isinstance(source, dict):
        return [f'{name} must be an object']
    errors = []
    if set(source) - GLOSSARY_SOURCE_FIELDS:
        errors.append(f'{name} has unknown fields {sorted(set(source) - GLOSSARY_SOURCE_FIELDS)}')
    if not re.fullmatch(r'https://[^\s/"<>]+/[^\s"<>]*', str(source.get('url', ''))):
        errors.append(f'{name} needs an https url with a path')
    if 'label' in source and not str(source['label']).strip():
        errors.append(f'{name} label is empty')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(source.get('checked_at', ''))):
        errors.append(f'{name} needs a checked_at date')
    if source.get('check_result') not in ('reachable', 'blocked'):
        errors.append(f'{name} check_result must be reachable or blocked')
    return errors

URL = re.compile(r'^https?://')
DOI = re.compile(r'^10\.[0-9]{4,9}/\S+$')
DATE_OR_YEAR = re.compile(r'^(?:[0-9]{4}|[0-9]{4}-[0-9]{2}|[0-9]{4}-[0-9]{2}-[0-9]{2})$')
DATE_ONLY = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
PERCENT_CLAIM = re.compile(r'\b[0-9]+(?:\.[0-9]+)?\s*(?:%|percent\b|percentage points?\b)', re.I)
MULTI_SOURCE_METHODOLOGY = re.compile(r'\b(international standard|multiple sources|several (?:studies|papers|sources)|combined (?:records|studies)|policy framework[^.]*\breview\b)\b', re.I)
CAUSAL_LANGUAGE = re.compile(r'\b(proves?|proven|guarantees?|always|never|eliminates?|causes?|caused by|leads? to|cures?)\b', re.I)

def load(name):
    return json.loads((ROOT/'data'/name).read_text())


def validate_research_records(research, block_ids, req_ids, gap_ids):
    """Validate research provenance and source references.

    Returns (errors, warnings). Warnings are advisory heuristics, not proof of a
    research error. Schema validation remains separate in validate_schemas.py.
    """
    errors, warnings = [], []
    research_ids = set()
    seen = {'url': {}, 'doi': {}, 'pmid': {}, 'pmcid': {}}
    for r in research:
        rid = r.get('id')
        if not ID.match(str(rid or '')):
            errors.append(f'research id invalid: {rid!r}')
        if rid in research_ids:
            errors.append(f'duplicate research id: {rid}')
        research_ids.add(rid)
        for key in ('title','authors','organization','methodology','geography','published','url','review_status'):
            if not r.get(key): errors.append(f'research {rid}: missing {key}')
        if not r.get('findings'): errors.append(f'research {rid}: missing findings')
        if not r.get('limitations'): errors.append(f'research {rid}: missing limitations')
        if not r.get('counterevidence'): errors.append(f'research {rid}: missing counterevidence or qualification')
        if not r.get('occ_relevance'): errors.append(f'research {rid}: missing occ_relevance')
        if not r.get('review_note'): errors.append(f'research {rid}: missing review_note')
        if r.get('review_status') not in RESEARCH_REVIEW:
            errors.append(f'research {rid}: bad review_status')
        retrieval = r.get('retrieval')
        if retrieval not in RETRIEVAL:
            errors.append(f'research {rid}: bad or missing retrieval {retrieval!r}')
        if retrieval == 'blocked' and r.get('verified_at'):
            errors.append(f'research {rid}: a blocked source cannot have verified_at')
        if retrieval in ('read','abstract-only') and not r.get('verified_at'):
            errors.append(f'research {rid}: a {retrieval} source needs verified_at')
        if retrieval == 'not-attempted' and r.get('verified_at'):
            errors.append(f'research {rid}: not-attempted source cannot have verified_at')
        if r.get('verified_at') and not DATE_ONLY.match(str(r.get('verified_at'))):
            errors.append(f'research {rid}: verified_at is not an ISO date')
        if r.get('published') and r.get('published') != 'unknown' and not DATE_OR_YEAR.match(str(r.get('published'))):
            errors.append(f'research {rid}: published is not a year/date or unknown: {r.get("published")!r}')
        if r.get('updated'):
            if not DATE_ONLY.match(str(r.get('updated'))):
                errors.append(f'research {rid}: updated is not an ISO date')
            elif DATE_ONLY.match(str(r.get('published', ''))) and str(r.get('updated')) < str(r.get('published')):
                errors.append(f'research {rid}: updated date precedes published date')
        if r.get('doi') and not DOI.match(str(r.get('doi'))):
            errors.append(f'research {rid}: bad doi {r.get("doi")!r}')
        if r.get('pmid') and not re.match(r'^[0-9]+$', str(r['pmid'])):
            errors.append(f'research {rid}: bad pmid')
        if r.get('pmcid') and not re.match(r'^PMC[0-9]+$', str(r['pmcid'])):
            errors.append(f'research {rid}: bad pmcid')
        if not URL.match(str(r.get('url',''))):
            errors.append(f'research {rid}: url invalid')
        for source_key in ('url','doi','pmid','pmcid'):
            value = r.get(source_key)
            if not value:
                continue
            normal = str(value).lower() if source_key == 'doi' else str(value)
            if normal in seen[source_key]:
                errors.append(f'research {rid}: duplicate {source_key} also used by {seen[source_key][normal]}')
            else:
                seen[source_key][normal] = rid
        if r.get('review_status') == 'reviewed':
            if not r.get('reviewed_by'):
                errors.append(f'research {rid}: reviewed without reviewed_by')
            if not r.get('review_note'):
                errors.append(f'research {rid}: reviewed without review_note')
            if not any(r.get(k) for k in ('doi','pmid','pmcid')):
                errors.append(f'research {rid}: reviewed without an identifier')
            if retrieval in ('blocked','not-attempted'):
                errors.append(f'research {rid}: reviewed record cannot have an unread source ({retrieval})')
        if r.get('review_status') == 'proposed' and r.get('reviewed_by'):
            warnings.append(f'research {rid}: reviewed_by is populated on a proposed record; check status')
        for entry in r.get('assisted_by') or []:
            for field in ('tool','model','role','at'):
                if not entry.get(field): errors.append(f'research {rid}: assisted_by missing {field}')
            if entry.get('at') and not DATE_ONLY.match(str(entry.get('at'))):
                errors.append(f'research {rid}: assisted_by date is not an ISO date')
        if r.get('review_status') != 'reviewed' and PERCENT_CLAIM.search(str(r.get('review_note',''))):
            errors.append(f'research {rid}: review_note contains a percentage claim while the record is not reviewed; remove figures from notes before publication')
        if retrieval in ('blocked','not-attempted'):
            if r.get('findings'):
                warnings.append(f'research {rid}: findings are recorded for an unread source ({retrieval})')
            if r.get('counterevidence'):
                warnings.append(f'research {rid}: counterevidence is recorded for an unread source ({retrieval})')
            if r.get('quantitative'):
                warnings.append(f'research {rid}: quantitative claims are recorded for an unread source ({retrieval})')
        if r.get('published') == 'unknown' and retrieval in ('read','abstract-only'):
            warnings.append(f'research {rid}: publication date is unknown although the source was accessed')
        if MULTI_SOURCE_METHODOLOGY.search(str(r.get('methodology',''))):
            warnings.append(f'research {rid}: methodology may describe more than the single cited source; verify against the source')
        for field_name in ('findings','counterevidence','occ_relevance'):
            for text in r.get(field_name) or []:
                if CAUSAL_LANGUAGE.search(str(text)):
                    warnings.append(f'research {rid}: {field_name} has potentially overconfident causal language: {text!r}')
        for b in r.get('blocks', []):
            if b not in block_ids: errors.append(f'research {rid}: block missing {b}')
        for req in r.get('requirements', []):
            if req not in req_ids: errors.append(f'research {rid}: requirement missing {req}')
        for gid in r.get('gaps', []):
            if gid not in gap_ids: errors.append(f'research {rid}: gap missing {gid}')
    return errors, warnings

def maturity_errors(s):
    """Pure checks for the maturity, lifecycle and aliases fields of one software record."""
    errors = []
    lic = s.get('licensing', {})
    maturity = s.get('maturity')
    if maturity:
        stage = maturity.get('stage')
        status = maturity.get('assessment_status')
        if stage not in MATURITY_STAGES:
            errors.append(f'{s["id"]}: bad maturity stage {stage!r}')
        if status not in MATURITY_STATUS:
            errors.append(f'{s["id"]}: bad maturity assessment_status {status!r}')
        if not maturity.get('methodology_version'):
            errors.append(f'{s["id"]}: maturity without methodology_version')
        if not maturity.get('rationale'):
            errors.append(f'{s["id"]}: maturity without rationale')
        if not isinstance(maturity.get('limitations'), list) or not maturity.get('limitations'):
            errors.append(f'{s["id"]}: maturity without limitations')
        if not isinstance(maturity.get('advancement_opportunities'), list) or not maturity.get('advancement_opportunities'):
            errors.append(f'{s["id"]}: maturity without advancement_opportunities')
        if not isinstance(maturity.get('evidence_ids'), list):
            errors.append(f'{s["id"]}: maturity evidence_ids must be a list')
        if status in ('provisional', 'reviewed', 'stale'):
            if stage == 'not-assessed':
                errors.append(f'{s["id"]}: a {status} maturity assessment cannot be not-assessed')
            if not maturity.get('assessed_at'):
                errors.append(f'{s["id"]}: maturity assessment needs assessed_at')
            if not maturity.get('evidence_ids'):
                errors.append(f'{s["id"]}: maturity assessment needs evidence_ids')
        if maturity.get('assessed_at') and not DATE_ONLY.match(str(maturity.get('assessed_at'))):
            errors.append(f'{s["id"]}: maturity assessed_at is not an ISO date')
        if status == 'reviewed' and (s.get('review') or {}).get('status') != 'reviewed':
            errors.append(f'{s["id"]}: reviewed maturity requires a reviewed record')
        if stage == 'sustainable-shared-infrastructure' and lic.get('classification') != 'open-source':
            errors.append(f'{s["id"]}: sustainable-shared-infrastructure requires open-source licensing')
        for key, dim in (maturity.get('dimensions') or {}).items():
            if dim.get('status') not in MATURITY_DIMENSION_STATUS:
                errors.append(f'{s["id"]}: maturity dimension {key} bad status {dim.get("status")!r}')
    lifecycle = s.get('lifecycle')
    if lifecycle:
        if lifecycle.get('status') not in LIFECYCLE_STATES:
            errors.append(f'{s["id"]}: bad lifecycle status {lifecycle.get("status")!r}')
        if lifecycle.get('assessed_at') and not DATE_ONLY.match(str(lifecycle.get('assessed_at'))):
            errors.append(f'{s["id"]}: lifecycle assessed_at is not an ISO date')
    aliases = s.get('aliases')
    if aliases is not None:
        if not isinstance(aliases, list) or not all(isinstance(a, str) and a.strip() for a in aliases):
            errors.append(f'{s["id"]}: aliases must be non-empty strings')
    return errors


def validate():
    errors = []
    blocks = load('blocks.json'); software = load('software.json')
    who = load('who-dpi-h.json'); assessments = load('assessments.json'); gaps = load('gaps.json')
    govstack_sources = load('govstack-sources.json')
    govstack_mappings = load('govstack-mappings.json')
    govstack_procurement = load('govstack-procurement.json')
    glossary = load('glossary.json')
    requirements = load('requirements.json')['items']

    def check_id(kind, item):
        if not ID.match(item.get('id', '')):
            errors.append(f'{kind} id invalid: {item.get("id")!r}')
        for key in ('purpose', 'sources'):
            if key in item and not item[key]:
                errors.append(f'{kind} {item.get("id")}: empty {key}')

    seen = set()
    for b in blocks:
        check_id('block', b)
        if b['id'] in seen: errors.append(f'duplicate block id {b["id"]}')
        seen.add(b['id'])
        if b.get('category') not in BLOCK_CATEGORIES: errors.append(f'{b["id"]}: bad category')
        if b.get('status') not in BLOCK_STATUS: errors.append(f'{b["id"]}: bad status')
        if b.get('classification') not in BLOCK_CLASSIFICATION: errors.append(f'{b["id"]}: bad classification')
        if b.get('profile_document') and not (ROOT/b['profile_document']).exists():
            errors.append(f'{b["id"]}: profile document missing')
        if b.get('origin') not in BLOCK_ORIGINS: errors.append(f'{b["id"]}: bad origin {b.get("origin")!r}')
        if not b.get('healthcare_application', {}).get('summary'):
            errors.append(f'{b["id"]}: missing healthcare application')
        for spec in b.get('specifications', []):
            if not URL.match(spec.get('url', '')): errors.append(f'{b["id"]}: bad specification url')
            if spec.get('checked_at') is None: errors.append(f'{b["id"]}: unverified spec lacks checked_at')

    block_ids = {b['id'] for b in blocks}
    who_ids = {w['id'] for w in who}
    for b in blocks:
        for r in b.get('related_blocks', []):
            if r not in block_ids: errors.append(f'{b["id"]}: related block missing {r}')
            if r == b['id']: errors.append(f'{b["id"]}: self reference')
        for w in b.get('who_components', []):
            if w not in who_ids: errors.append(f'{b["id"]}: who component missing {w}')

    organizations = load('organizations.json')
    org_ids = set()
    for o in organizations.get('items', []):
        oid = o.get('id')
        if not ID.match(oid or '') or oid in org_ids:
            errors.append(f'organization id invalid or duplicate: {oid!r}')
        org_ids.add(oid)
        for key in ('name', 'kind', 'description'):
            if not o.get(key): errors.append(f'organization {oid}: missing {key}')
        if o.get('kind') not in ORG_KINDS:
            errors.append(f'organization {oid}: bad kind {o.get("kind")!r}')
        for key in ('homepage', 'github_org'):
            if o.get(key) and not URL.match(o[key]):
                errors.append(f'organization {oid}: bad {key}')
        evidence = o.get('evidence') or []
        if not evidence:
            errors.append(f'organization {oid}: no evidence')
        for ev in evidence:
            if not URL.match(ev.get('url', '')) or not ev.get('observed_at'):
                errors.append(f'organization {oid}: incomplete evidence')
            elif not DATE_ONLY.match(str(ev.get('observed_at'))):
                errors.append(f'organization {oid}: evidence date is not an ISO date')
        review = o.get('review') or {}
        if review.get('status') not in {'pending', 'reviewed'}:
            errors.append(f'organization {oid}: bad review status')
        if review.get('status') == 'reviewed' and not review.get('reviewed_by'):
            errors.append(f'organization {oid}: reviewed without reviewed_by')

    sw_ids = set()
    for s in software:
        check_id('software', s)
        if s['id'] in sw_ids: errors.append(f'duplicate software id {s["id"]}')
        sw_ids.add(s['id'])
        if s.get('kind') not in KINDS: errors.append(f'{s["id"]}: bad kind {s.get("kind")!r}')
        lic = s.get('licensing', {})
        if lic.get('classification') not in LICENCE_CLASSES: errors.append(f'{s["id"]}: bad licence class')
        if lic.get('classification') == 'open-source' and not lic.get('spdx_expression'):
            errors.append(f'{s["id"]}: open-source without SPDX expression')
        if lic.get('classification') == 'open-source' and not lic.get('verified_at'):
            errors.append(f'{s["id"]}: open-source without verification date')
        open_source_notes = [str(x).lower() for x in (lic.get('limitations') or [])]
        open_source_notes += [str(x).lower() for x in (s.get('review', {}).get('limitations') or [])]
        if lic.get('classification') == 'open-source' and any(
                'licence not verified' in note or 'license not verified' in note
                for note in open_source_notes):
            errors.append(f'{s["id"]}: open-source licence has an unverified-licence limitation')
        if not URL.match(s.get('homepage', '')): errors.append(f'{s["id"]}: bad homepage')
        if s.get('review', {}).get('status') not in REVIEW_STATUS: errors.append(f'{s["id"]}: bad review status')
        if not s.get('implementations'): errors.append(f'{s["id"]}: no block mapping')
        capability_ids = set()
        for cap in s.get('capabilities', []):
            cid = cap.get('id')
            if not cid or cid in capability_ids: errors.append(f'{s["id"]}: duplicate or missing capability id')
            capability_ids.add(cid)
            if not cap.get('label') or not cap.get('description'):
                errors.append(f'{s["id"]}: capability {cid} missing label or description')
            if cap.get('evidence_status') not in {'upstream-documented','occ-observed','occ-tested','unverified'}:
                errors.append(f'{s["id"]}: capability {cid} bad evidence status')
            if not cap.get('sources') or not all(URL.match(u) for u in cap['sources']):
                errors.append(f'{s["id"]}: capability {cid} bad sources')
        for x in s.get('external_registries', []):
            if x.get('status') not in {'candidate', 'assessed', 'listed', 'unknown'}:
                errors.append(f'{s["id"]}: bad external registry status {x.get("status")!r}')
            if not x.get('registry') or not URL.match(x.get('url', '')):
                errors.append(f'{s["id"]}: incomplete external registry entry')
            for bid in x.get('blocks', []):
                if bid not in block_ids: errors.append(f'{s["id"]}: external registry block missing {bid}')
        for i in s.get('implementations', []):
            if i['block_id'] not in block_ids: errors.append(f'{s["id"]}: implementation block missing {i["block_id"]}')
            if i.get('coverage') is None: errors.append(f'{s["id"]}: coverage missing')
        migration = s.get('migration')
        if migration:
            if migration.get('maturity') not in {'established-infrastructure','mature-specialist','developing','experimental','educational','archived','unknown'}:
                errors.append(f'{s["id"]}: bad migration maturity {migration.get("maturity")!r}')
            if not migration.get('role'): errors.append(f'{s["id"]}: migration without role')
            if not migration.get('maturity_basis'): errors.append(f'{s["id"]}: migration without maturity_basis')
            if not migration.get('evidence_date'): errors.append(f'{s["id"]}: migration without evidence_date')
        if lic.get('classification') in ('open-core', 'source-available') and not lic.get('limitations'):
            errors.append(f'{s["id"]}: restricted licence needs a limitation note')
        errors.extend(maturity_errors(s))
        seen_orgs = set()
        for ref in s.get('organizations') or []:
            oid = ref.get('organization_id')
            if oid not in org_ids:
                errors.append(f'{s["id"]}: organization missing {oid}')
            if oid in seen_orgs:
                errors.append(f'{s["id"]}: duplicate organization {oid}')
            seen_orgs.add(oid)
            roles = ref.get('roles') or []
            if not roles or any(r not in ORG_ROLES for r in roles):
                errors.append(f'{s["id"]}: bad organization roles {roles!r}')

    for s in software:
        for rel in s.get('related_software') or []:
            target = rel.get('software_id')
            if target == s['id']:
                errors.append(f'{s["id"]}: related software self reference')
            elif target not in sw_ids:
                errors.append(f'{s["id"]}: related software missing {target}')
            if rel.get('relationship') not in SOFTWARE_RELATIONSHIPS:
                errors.append(f'{s["id"]}: bad related_software relationship {rel.get("relationship")!r}')
            if rel.get('basis') not in {'explicit', 'inferred'}:
                errors.append(f'{s["id"]}: bad related_software basis {rel.get("basis")!r}')
    referenced_orgs = {ref.get('organization_id') for s in software for ref in (s.get('organizations') or [])}
    for oid in sorted(org_ids - referenced_orgs):
        errors.append(f'organization {oid} is not referenced by any software record')

    for b in blocks:
        expected = {s['id'] for s in software if any(i['block_id'] == b['id'] for i in s['implementations'])}
        if set(b.get('software_ids', [])) != expected:
            errors.append(f'{b["id"]}: software_ids does not match software mappings')
        for sid in b.get('software_ids', []):
            if sid not in sw_ids: errors.append(f'{b["id"]}: software id missing {sid}')

    if len(who) != 12: errors.append(f'expected 12 WHO components, found {len(who)}')
    for w in who:
        for b in w.get('block_ids', []):
            if b not in block_ids: errors.append(f'who {w["id"]}: block missing {b}')

    govstack = [b for b in blocks if b['id'].startswith('govstack-')
                and b['kind'] == 'building-block' and b['classification'] != 'research']
    if len(govstack) != 14: errors.append(f'expected 14 GovStack building blocks, found {len(govstack)}')

    req_ids = set()
    for r in requirements:
        if not REQ_ID.match(r.get('id', '')):
            errors.append(f'requirement id invalid: {r.get("id")!r}')
        if r['id'] in req_ids:
            errors.append(f'duplicate requirement id {r["id"]}')
        req_ids.add(r['id'])
        if r.get('block_id') not in block_ids:
            errors.append(f'requirement {r["id"]}: block missing {r.get("block_id")}')
        if r.get('type') not in REQ_TYPES:
            errors.append(f'requirement {r["id"]}: bad type')
        if r.get('status') not in REQ_STATUS:
            errors.append(f'requirement {r["id"]}: bad status')
        if r.get('source', {}).get('kind') not in ('upstream', 'occ'):
            errors.append(f'requirement {r["id"]}: bad source')
        if not r.get('verification'):
            errors.append(f'requirement {r["id"]}: missing verification')
        if (r.get('type') == 'normative' and r.get('source', {}).get('kind') == 'occ'
                and not r.get('why_occ_specific')):
            errors.append(f'requirement {r["id"]}: OCC normative requirement needs why_occ_specific')

    assessment_ids = set()
    for a in assessments.get('items', []):
        if not ID.match(a.get('id', '')) or a.get('id') in assessment_ids:
            errors.append(f'assessment id invalid or duplicate: {a.get("id")!r}')
        assessment_ids.add(a.get('id'))
        if a.get('software_id') not in sw_ids: errors.append(f'assessment {a.get("id")}: software missing')
        if a.get('block_id') not in block_ids: errors.append(f'assessment {a.get("id")}: block missing')
        if a.get('evidence_type') not in EVIDENCE_TYPES:
            errors.append(f'assessment {a.get("id")}: bad evidence_type')
        for rid in a.get('requirement_ids', []):
            if rid not in req_ids: errors.append(f'assessment {a.get("id")}: requirement missing {rid}')
        if a.get('evidence_type') == 'independent-verification':
            for field in ('assessor', 'assessment_date', 'test_method'):
                if not a.get(field): errors.append(f'assessment {a.get("id")}: independent evidence needs {field}')
        if a.get('result') not in ASSESSMENT_RESULTS:
            errors.append(f'assessment {a.get("id")}: bad result')
        if a.get('result') not in ('not-tested', 'not-applicable'):
            for field in ('assessor', 'assessment_date', 'test_method'):
                if not a.get(field):
                    errors.append(f'assessment {a.get("id")}: recorded result needs {field}')
            if not a.get('artifacts'):
                errors.append(f'assessment {a.get("id")}: recorded result needs artifacts')
            if a.get('evidence_type') == 'unknown':
                errors.append(f'assessment {a.get("id")}: recorded result cannot use evidence_type unknown')
            if not a.get('limitations'):
                errors.append(f'assessment {a.get("id")}: recorded result needs limitations')
        if a.get('assessment_date') and not DATE_ONLY.match(str(a.get('assessment_date'))):
            errors.append(f'assessment {a.get("id")}: assessment_date is not an ISO date')
        if a.get('assessment_type') == 'proposed-test' and a.get('result') != 'not-tested':
            errors.append(f'assessment {a.get("id")}: proposed test must be not-tested')
        if a.get('assessment_type') == 'proposed-test' and not a.get('acceptance_criteria'):
            errors.append(f'assessment {a.get("id")}: proposed test needs acceptance criteria')
        if not URL.match((a.get('specification') or {}).get('url', '')):
            errors.append(f'assessment {a.get("id")}: bad specification url')
        if a.get('result') == 'failed' and not a.get('limitations'):
            errors.append(f'assessment {a.get("id")}: failed result needs limitations')

    triage = load('assessment-triage.json')
    triage_track_ids = set()
    for track in triage.get('tracks', []):
        tid = track.get('id')
        if tid not in ASSESSMENT_TRACKS:
            errors.append(f'assessment triage: unknown track {tid!r}')
        if tid in triage_track_ids:
            errors.append(f'assessment triage: duplicate track {tid!r}')
        triage_track_ids.add(tid)
    if triage_track_ids != ASSESSMENT_TRACKS:
        errors.append('assessment triage: must define every assessment track')
    if not DATE_ONLY.match(str(triage.get('checked_at', ''))):
        errors.append('assessment triage: checked_at is not an ISO date')
    blocks_with_requirements = {r.get('block_id') for r in requirements}
    triage_ids = set()
    for item in triage.get('items', []):
        sid = item.get('software_id')
        if sid not in sw_ids:
            errors.append(f'assessment triage: software missing {sid}')
        if sid in triage_ids:
            errors.append(f'assessment triage: duplicate software {sid}')
        triage_ids.add(sid)
        if item.get('track') not in triage_track_ids:
            errors.append(f'assessment triage {sid}: unknown track {item.get("track")!r}')
        if item.get('queue') not in ASSESSMENT_QUEUES:
            errors.append(f'assessment triage {sid}: unknown queue {item.get("queue")!r}')
        if not str(item.get('note', '')).strip():
            errors.append(f'assessment triage {sid}: missing reason note')
        item_blocks = {i.get('block_id') for i in next((s for s in software if s['id'] == sid), {}).get('implementations', [])}
        if item.get('track') == 'requirement-test' and not (item_blocks & blocks_with_requirements):
            errors.append(f'assessment triage {sid}: requirement-test route has no block with an OCC requirement')
        if item.get('track') == 'requirements-gap' and (item_blocks & blocks_with_requirements):
            errors.append(f'assessment triage {sid}: requirements-gap route has a block with an OCC requirement')
        if item.get('queue') == 'first-wave' and item.get('track') != 'requirement-test':
            errors.append(f'assessment triage {sid}: first-wave record must have a requirement-test route')
    missing_triage = sw_ids - triage_ids
    extra_triage = triage_ids - sw_ids
    if missing_triage:
        errors.append(f'assessment triage: software without a route: {sorted(missing_triage)}')
    if extra_triage:
        errors.append(f'assessment triage: routes for unknown software: {sorted(extra_triage)}')
    assessment_software = {a.get('software_id') for a in assessments.get('items', [])}
    first_wave_software = {i.get('software_id') for i in triage.get('items', []) if i.get('queue') == 'first-wave'}
    if first_wave_software != assessment_software:
        errors.append('assessment triage: first-wave software must match the software with assessment records')
    for s in software:
        if 'OCC conformance has not been evaluated.' in (s.get('review', {}).get('limitations') or []):
            errors.append(f'{s["id"]}: use the neutral requirement-assessment status, not the old blanket conformance wording')

    seen_terms = set(); glossary_ids = set()
    for entry in glossary.get('entries', []):
        if not ID.match(entry.get('id', '')) or entry['id'] in glossary_ids:
            errors.append(f'glossary id invalid or duplicate: {entry.get("id")!r}')
        glossary_ids.add(entry.get('id'))
        if not entry.get('term') or entry['term'] in seen_terms:
            errors.append(f'glossary term invalid or duplicate: {entry.get("term")!r}')
        seen_terms.add(entry.get('term'))
        if not entry.get('definition'):
            errors.append(f'glossary {entry.get("id")}: missing definition')
        errors += glossary_kind_errors(entry)
        if not entry.get('senses'):
            errors.append(f'glossary {entry.get("id")}: missing senses')
        errors += glossary_source_errors(entry)

    for g in gaps.get('items', []):
        for b in g.get('blocks', []):
            if b not in block_ids: errors.append(f'gap {g["id"]}: block missing {b}')
        for sid in g.get('software_ids', []):
            if sid not in sw_ids: errors.append(f'gap {g["id"]}: software missing {sid}')
        mig = g.get('migration') or {}
        for rid in mig.get('research_question_ids', []):
            if rid not in {'RQ%02d' % n for n in range(1, 13)}:
                errors.append(f'gap {g["id"]}: research question missing {rid}')
        if mig and not mig.get('extension'):
            errors.append(f'gap {g["id"]}: migration extension without description')
        if mig and not mig.get('evidence_requirements'):
            errors.append(f'gap {g["id"]}: migration extension without evidence_requirements')
        for list_field in ('residual_work', 'progress'):
            if list_field in g:
                values = g[list_field]
                if (not isinstance(values, list) or not values
                        or not all(isinstance(x, str) and x.strip() for x in values)):
                    errors.append(f'gap {g["id"]}: {list_field} must be a non-empty list of strings')

    # G14 is the register's single view of every software record whose license is
    # still unknown. Derive the expected membership from the canonical software
    # records so a new unknown cannot silently leave the gap stale.
    unknown_licence_ids = sorted(
        s['id'] for s in software
        if s.get('licensing', {}).get('classification') == 'unknown'
    )
    g14 = next((g for g in gaps.get('items', []) if g.get('id') == 'G14'), None)
    if g14 is None:
        errors.append('gap G14: unresolved licensing register missing')
    else:
        if sorted(g14.get('software_ids', [])) != unknown_licence_ids:
            errors.append(
                'gap G14: software_ids must match all software records with unknown licensing '
                f'({len(unknown_licence_ids)} records)'
            )
        expected_name = f'Unresolved licensing evidence parked for {len(unknown_licence_ids)} records'
        if g14.get('name') != expected_name:
            errors.append(f'gap G14: name must state the current count: {expected_name!r}')

    health = load('software-health.json').get('items', [])
    health_ids = set()
    for h in health:
        sid = h.get('software_id')
        if sid not in sw_ids: errors.append(f'health: software missing {sid}')
        if sid in health_ids: errors.append(f'health: duplicate {sid}')
        health_ids.add(sid)
        if h.get('band') not in {'strong','moderate','limited','weak','unknown'}:
            errors.append(f'health {sid}: band invalid')
        score = h.get('score')
        if score is not None and not (0 <= score <= 100):
            errors.append(f'health {sid}: score out of range')
        q = h.get('quality')
        if q:
            coverage = q.get('coverage') or {}
            measured, total = coverage.get('measured'), coverage.get('total')
            if not isinstance(measured, int) or not isinstance(total, int) or not (0 <= measured <= total):
                errors.append(f'health {sid}: bad coverage')
            elif measured + len(coverage.get('unmeasured') or []) != total:
                errors.append(f'health {sid}: measured plus unmeasured does not equal total')
            if not q.get('provenance', {}).get('source'):
                errors.append(f'health {sid}: coverage without provenance')
            status = (q.get('accessibility') or {}).get('assessment_status')
            if status not in {'not-assessed','self-declared','third-party-audited','tested'}:
                errors.append(f'health {sid}: bad accessibility assessment status')
        if score is not None and h.get('score_parts') and sum(h['score_parts'].values()) != score:
            errors.append(f'health {sid}: score is not the sum of its parts')
        if (h.get('metrics') or {}).get('archived') and score is not None:
            errors.append(f'health {sid}: an archived repository must not be scored')
    signals = load('software-health.json').get('signals') or []
    if signals and sum(x.get('points', 0) for x in signals) != 100:
        errors.append('health: signal points must add up to 100')

    dpg = load('dpg-status.json')
    dpg_ids = set()
    for d in dpg.get('items', []):
        sid = d.get('software_id')
        if sid not in sw_ids: errors.append(f'dpg: software missing {sid}')
        if sid in dpg_ids: errors.append(f'dpg: duplicate {sid}')
        dpg_ids.add(sid)
        if d.get('status') not in {'registered','not-found','unknown'}:
            errors.append(f'dpg {sid}: status invalid')
        if d.get('status') == 'registered' and not d.get('dpg_url'):
            errors.append(f'dpg {sid}: registered without url')

    # Open Health Stack Foundation flags (tools/ohs_snapshot.py): OHS, and AIC for its AI Commons pillar.
    ohs = load('ohs-status.json')
    ohs_pillars = {p.get('id') for p in ohs.get('pillars', [])}
    ohs_ids = set()
    for o in ohs.get('items', []):
        sid = o.get('software_id')
        if sid not in sw_ids: errors.append(f'ohs: software missing {sid}')
        if sid in ohs_ids: errors.append(f'ohs: duplicate {sid}')
        ohs_ids.add(sid)
        flags = o.get('flags', [])
        if o.get('status') not in {'ohs', 'not-found'}:
            errors.append(f'ohs {sid}: status invalid')
        if any(f not in {'OHS', 'AIC'} for f in flags):
            errors.append(f'ohs {sid}: unknown flag in {flags}')
        if o.get('status') == 'ohs':
            if 'OHS' not in flags: errors.append(f'ohs {sid}: status ohs without the OHS flag')
            if not URL.match(o.get('ohs_url') or ''): errors.append(f'ohs {sid}: ohs without url')
        elif flags:
            errors.append(f'ohs {sid}: flags on a record that is not OHS')
        if 'AIC' in flags and 'ai-commons' not in o.get('pillars', []):
            errors.append(f'ohs {sid}: AIC without the ai-commons pillar')
        for pillar in o.get('pillars', []):
            if pillar not in ohs_pillars: errors.append(f'ohs {sid}: unknown pillar {pillar}')

    research = load('research.json').get('items', [])
    gap_ids = {g['id'] for g in gaps.get('items', [])}
    research_errors, research_warnings = validate_research_records(research, block_ids, req_ids, gap_ids)
    errors.extend(research_errors)

    transitions = load('transitions.json')
    tx_patterns = transitions.get('patterns', [])
    tx_ids = [p.get('id') for p in tx_patterns]
    if len(tx_ids) != len(set(tx_ids)):
        errors.append('transitions: duplicate pattern id')
    tx_id_set = set(tx_ids)
    for p in tx_patterns:
        for rid in p.get('research_question_ids', []):
            if rid not in {r.get('id') for r in transitions.get('research_questions', [])}:
                errors.append(f'transition {p.get("id")}: research question missing {rid}')
        for bid in p.get('building_blocks', []):
            if bid not in block_ids: errors.append(f'transition {p.get("id")}: block missing {bid}')
        for cs in p.get('candidate_software', []):
            if cs.get('software_id') not in sw_ids:
                errors.append(f'transition {p.get("id")}: software missing {cs.get("software_id")}')
        for pkg in p.get('procurement_packages', []):
            if pkg not in {x.get('id') for x in transitions.get('procurement_packages', [])}:
                errors.append(f'transition {p.get("id")}: procurement package missing {pkg}')
        if not p.get('references') or not all(URL.match(x.get('url', '')) for x in p['references']):
            errors.append(f'transition {p.get("id")}: bad references')
    for condition in transitions.get('starting_conditions', []):
        for pid in condition.get('candidate_patterns', []):
            if pid not in tx_id_set:
                errors.append(f'starting condition {condition.get("id")}: pattern missing {pid}')
    for rule in transitions.get('planner_rules', []):
        for pid in rule.get('suggest', []):
            if pid not in tx_id_set:
                errors.append(f'planner rule {rule.get("id")}: pattern missing {pid}')
    tx_gap_ids = {g['id'] for g in gaps.get('items', [])}
    for rq in transitions.get('research_questions', []):
        for gid in rq.get('gap_ids', []):
            if gid not in tx_gap_ids: errors.append(f'research question {rq.get("id")}: gap missing {gid}')
        for sid in rq.get('upstream_projects', []):
            if sid not in sw_ids: errors.append(f'research question {rq.get("id")}: software missing {sid}')
    for g in gaps.get('items', []):
        for rid in (g.get('migration') or {}).get('research_question_ids', []):
            if rid not in {r.get('id') for r in transitions.get('research_questions', [])}:
                errors.append(f'gap {g["id"]}: research question not in transitions {rid}')

    governance = load('governance.json')
    journey_ids = {j['id'] for j in load('journeys.json').get('items', [])}
    gov_rq_ids = {r['id'] for r in governance.get('research_questions', [])}
    gov_principle_ids = {p['id'] for p in governance.get('principles', [])}
    gov_oln_ids = {o['id'] for o in governance.get('related_oln', [])}
    gov_standard_ids = {st['id'] for st in governance.get('standards', [])}
    gov_event_ids = {ev['id'] for ev in governance.get('lifecycle_events', [])}
    gov_category_ids = {c['id'] for c in governance.get('information_categories', [])}
    for label, ids in (('principle', gov_principle_ids), ('research question', gov_rq_ids),
                       ('OLN reference', gov_oln_ids), ('standard', gov_standard_ids),
                       ('lifecycle event', gov_event_ids), ('information category', gov_category_ids)):
        values = [x for x in ids]
        if len(values) != len(set(values)):
            errors.append(f'governance: duplicate {label} id')
    for p in governance.get('principles', []):
        for bid in p.get('related_blocks', []):
            if bid not in block_ids: errors.append(f'governance principle {p.get("id")}: block missing {bid}')
        for rid in p.get('related_requirements', []):
            if rid not in req_ids: errors.append(f'governance principle {p.get("id")}: requirement missing {rid}')
        for jid in p.get('related_journeys', []):
            if jid not in journey_ids: errors.append(f'governance principle {p.get("id")}: journey missing {jid}')
        for oid in p.get('related_oln', []):
            if oid not in gov_oln_ids: errors.append(f'governance principle {p.get("id")}: OLN id missing {oid}')
        for qid in p.get('unresolved_question_ids', []):
            if qid not in gov_rq_ids: errors.append(f'governance principle {p.get("id")}: research question missing {qid}')
        if not p.get('evidence'): errors.append(f'governance principle {p.get("id")}: no evidence')
        for ev in p.get('evidence', []):
            if not URL.match(ev.get('url', '')): errors.append(f'governance principle {p.get("id")}: bad evidence url')
    for rq in governance.get('research_questions', []):
        for gid in rq.get('gap_ids', []):
            if gid not in gap_ids: errors.append(f'governance question {rq.get("id")}: gap missing {gid}')
        for sid in rq.get('upstream_projects', []):
            if sid not in sw_ids: errors.append(f'governance question {rq.get("id")}: software missing {sid}')
    for acc in governance.get('procurement_acceptance', []):
        if acc.get('requirement_id') not in req_ids:
            errors.append(f'governance procurement acceptance: requirement missing {acc.get("requirement_id")}')
    for st in governance.get('standards', []):
        if not st.get('sources') or not all(URL.match(x.get('url', '')) for x in st['sources']):
            errors.append(f'governance standard {st.get("id")}: bad sources')
        if not st.get('checked_at'):
            errors.append(f'governance standard {st.get("id")}: missing checked_at')
    for g in gaps.get('items', []):
        for rid in g.get('research_question_ids', []):
            if rid not in gov_rq_ids:
                errors.append(f'gap {g["id"]}: governance research question missing {rid}')
        for prid in g.get('related_governance', []):
            if prid not in gov_principle_ids:
                errors.append(f'gap {g["id"]}: governance principle missing {prid}')

    programme = load('research-programme.json')
    research_ids = {r['id'] for r in research}
    tx_research_ids = {r.get('id') for r in transitions.get('research_questions', [])}
    programme_question_ids = {q['id'] for q in programme.get('questions', [])}
    programme_publication_ids = {p['id'] for p in programme.get('publications', [])}
    programme_reference_ids = {r['id'] for r in programme.get('references', [])}
    programme_method_ids = {m['id'] for m in programme.get('methods', [])}
    for label, values in (
            ('question', [q['id'] for q in programme.get('questions', [])]),
            ('publication', [p['id'] for p in programme.get('publications', [])]),
            ('reference', [r['id'] for r in programme.get('references', [])]),
            ('method', [m['id'] for m in programme.get('methods', [])])):
        if len(values) != len(set(values)):
            errors.append(f'research programme: duplicate {label} id')
    for q in programme.get('questions', []):
        for bid in q.get('blocks', []):
            if bid not in block_ids: errors.append(f'research question {q.get("id")}: block missing {bid}')
        for gid in q.get('gaps', []):
            if gid not in gap_ids: errors.append(f'research question {q.get("id")}: gap missing {gid}')
        for rid in q.get('requirements', []):
            if rid not in req_ids: errors.append(f'research question {q.get("id")}: requirement missing {rid}')
        for rid in q.get('migration_questions', []):
            if rid not in tx_research_ids: errors.append(f'research question {q.get("id")}: migration question missing {rid}')
        for rid in q.get('governance_questions', []):
            if rid not in gov_rq_ids: errors.append(f'research question {q.get("id")}: governance question missing {rid}')
        for jid in q.get('journeys', []):
            if jid not in journey_ids: errors.append(f'research question {q.get("id")}: journey missing {jid}')
        for sid in q.get('software', []):
            if sid not in sw_ids: errors.append(f'research question {q.get("id")}: software missing {sid}')
        for pid in q.get('working_paper_ids', []):
            if pid not in programme_publication_ids: errors.append(f'research question {q.get("id")}: publication missing {pid}')
        for pid in q.get('protocol_ids', []):
            if pid != governance.get('experiment', {}).get('protocol_id'):
                errors.append(f'research question {q.get("id")}: protocol missing {pid}')
        for eid in q.get('experiment_ids', []):
            if eid != governance.get('experiment', {}).get('id'):
                errors.append(f'research question {q.get("id")}: experiment missing {eid}')
        for rid in q.get('reference_ids', []):
            if rid not in programme_reference_ids: errors.append(f'research question {q.get("id")}: reference missing {rid}')
        for rid in q.get('standard_reference_ids', []):
            if rid not in programme_reference_ids: errors.append(f'research question {q.get("id")}: standard reference missing {rid}')
    for pub in programme.get('publications', []):
        for qid in pub.get('question_ids', []):
            if qid not in programme_question_ids: errors.append(f'publication {pub.get("id")}: question missing {qid}')
        for rid in pub.get('reference_ids', []):
            if rid not in programme_reference_ids: errors.append(f'publication {pub.get("id")}: reference missing {rid}')
        if pub.get('path') and not (ROOT / pub['path']).exists():
            errors.append(f'publication {pub.get("id")}: path missing {pub.get("path")}')
        if pub.get('publication_status') == 'published' and not pub.get('path'):
            errors.append(f'publication {pub.get("id")}: published without path')
    for ref in programme.get('references', []):
        if not URL.match(ref.get('url', '')):
            errors.append(f'reference {ref.get("id")}: bad url')
        if ref.get('existing_research_id') and ref['existing_research_id'] not in research_ids:
            errors.append(f'reference {ref.get("id")}: research record missing {ref.get("existing_research_id")}')
    for method in programme.get('methods', []):
        if not (ROOT / method['path']).exists():
            errors.append(f'research method {method.get("id")}: path missing {method.get("path")}')

    exported = load('catalogue.json')
    if [b['id'] for b in exported.get('blocks', [])] != [b['id'] for b in blocks]:
        errors.append('data/catalogue.json is stale; run tools/build.py')
    if [s['id'] for s in exported.get('software', [])] != [s['id'] for s in software]:
        errors.append('data/catalogue.json software is stale; run tools/build.py')
    if [w['id'] for w in exported.get('who_components', [])] != [w['id'] for w in who]:
        errors.append('data/catalogue.json WHO mapping is stale; run tools/build.py')
    if [r['id'] for r in exported.get('requirements', [])] != [r['id'] for r in requirements]:
        errors.append('data/catalogue.json requirements are stale; run tools/build.py')
    if [a['id'] for a in exported.get('assessments', [])] != [a['id'] for a in assessments.get('items', [])]:
        errors.append('data/catalogue.json assessments are stale; run tools/build.py')
    if exported.get('assessment_triage') != triage:
        errors.append('data/catalogue.json assessment triage is stale; run tools/build.py')
    if [r['id'] for r in exported.get('research', [])] != [r['id'] for r in research]:
        errors.append('data/catalogue.json research is stale; run tools/build.py')

    who_goals = load('who-dpi-h-goals.json')
    who_review = load('who-dpi-h-review.json')
    who_sources = load('who-dpi-h-sources.json')
    who_adjudication = load('who-dpi-h-adjudication.json')
    programme_question_ids = {q['id'] for q in programme.get('questions', [])}
    errors += validate_alignment(
        who, who_goals, who_review, who_sources, blocks, requirements, journey_ids,
        programme_question_ids, {g.get('id') for g in gaps.get('items', [])}, exported)
    errors += validate_adjudication(who_adjudication, who_review, requirements, who, exported)
    errors += validate_govstack_sources(govstack_sources, blocks, exported)
    errors += validate_govstack_mappings(
        govstack_mappings, govstack_sources, requirements,
        load('journeys.json').get('items', []), blocks, ROOT, exported)
    errors += validate_govstack_procurement(
        govstack_procurement, requirements, govstack_mappings, ROOT, exported)

    if errors:
        print(f'Catalogue validation FAILED with {len(errors)} error(s):')
        for e in errors: print(' -', e)
        return False
    print(f'Catalogue valid: {len(blocks)} blocks (14 GovStack), {len(who)} WHO components, {len(software)} software records, {len(assessments.get("items", []))} assessments.')
    if research_warnings:
        print(f'Research advisories ({len(research_warnings)}; non-failing):')
        for warning in research_warnings:
            print(' -', warning)
    return True

if __name__ == '__main__':
    sys.exit(0 if validate() else 1)
