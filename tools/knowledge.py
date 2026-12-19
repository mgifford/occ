#!/usr/bin/env python3
"""Build the shared OCC knowledge index, relationships and static API.

Deterministic, standard-library only. The MCP Worker and browser search read
the generated JSON; no network call is made here.
"""
import json, re, hashlib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
API = ROOT / 'api'
SCHEMA = '1.0'
DATE_KEYS = ('checked_at', 'generated_at', 'updated', 'reviewed')
GENERATED_DATA = {'catalogue.json', 'software-health-diagnostics.json'}
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
# Titles in data/journeys.json map to the illustrated page ids in data/journey-illustrations.json.
JOURNEY_PAGES = {x['title']: x['id'] for x in json.loads((DATA / 'journey-illustrations.json').read_text())['items']}

def load(name):
    return json.loads((DATA / name).read_text())

def text(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return ' '.join(text(v) for v in value)
    if isinstance(value, dict):
        return ' '.join(text(v) for v in value.values())
    return str(value)

def public_research(record):
    """Return a record for public generated output.

    Quantitative fields remain gated until interpretation review is recorded.
    Provenance fields, including review_note, stay visible because they explain
    the limits of what was checked.
    """
    out = dict(record)
    if out.get('review_status') != 'reviewed':
        out.pop('quantitative', None)
    return out

def url_for(collection, key):
    return {
        'blocks': 'building-blocks.html#' + key,
        'software': 'software.html#' + key,
        'requirements': 'requirements.html#' + key,
        'gaps': 'gaps.html#' + key,
        'research': 'assurance.html#research-' + key,
        'journeys': 'journeys.html#' + key,
        'transitions': 'adoption.html#pattern-' + key,
        'migration-questions': 'gaps.html#rq-' + key,
        'governance': 'architecture.html',
        'governance-questions': 'gaps.html#grq-' + key,
        'research-agenda': 'research.html#rq-' + key,
        'research-publications': 'research.html#paper-' + key,
        'research-references': 'research.html#ref-' + key,
        'research-methods': 'research.html#research-methods',
        'organizations': 'organizations.html#' + key,
        'who-goals': 'who-dpi-h.html#goal-' + key,
        'who-components': 'who-dpi-h.html#who-' + key,
        'who-review': 'who-dpi-h.html#review-' + key,
        'who-alignment': 'who-dpi-h.html',
    }.get(collection, 'index.html')

def doc(collection, key, title, fields, **extra):
    out = {'id': f'{collection}:{key}', 'key': key, 'collection': collection,
           'title': title, 'url': url_for(collection, key),
           'fields': {k: text(v) for k, v in fields.items() if text(v).strip()}}
    out['fields']['id'] = key
    out['fields']['record_id'] = f'{collection}:{key}'
    out.update(extra)
    return out

def build_documents():
    blocks = load('blocks.json')
    journeys = load('journeys.json')['items']
    requirements = load('requirements.json')['items']
    gaps = load('gaps.json')['items']
    research = load('research.json')['items']
    software = load('software.json')
    governance = load('governance.json')
    gov_by_block = {}
    gov_by_journey = {}
    gov_by_requirement = {}
    for _p in governance.get('principles', []):
        _text = _p['statement'] + ' [' + _p['id'] + ']'
        for _bid in _p.get('related_blocks', []): gov_by_block.setdefault(_bid, []).append(_text)
        for _jid in _p.get('related_journeys', []): gov_by_journey.setdefault(_jid, []).append(_text)
        for _rid in _p.get('related_requirements', []): gov_by_requirement.setdefault(_rid, []).append(_text)
    docs = []
    for b in blocks:
        docs.append(doc('blocks', b['id'], b['name'], {
            'purpose': b.get('purpose'), 'role': b.get('role'), 'classification': b.get('classification'),
            'group': b.get('group'), 'contract': b.get('capability_contract'),
            'gaps': b.get('known_gap'), 'sources': b.get('sources'), 'specifications': b.get('specifications'),
            'healthcare_application': b.get('healthcare_application'),
            'governance_principles': gov_by_block.get(b['id']),
            'status': b.get('status'),
        }, status=b.get('status')))
    for j in journeys:
        d = doc('journeys', j['id'], j['title'], {
            'scenario': j.get('scenario'), 'person': j.get('person'), 'matters': j.get('matters'),
            'barriers': j.get('barriers'), 'current': j.get('current'), 'future': j.get('future'),
            'fallback': j.get('fallback'), 'safety': j.get('safety'), 'evaluation': j.get('evaluation'),
            'people': j.get('people'), 'information': j.get('information'), 'standards': j.get('standards'),
            'access': j.get('access'), 'failure': j.get('failure'), 'status': j.get('status'),
            'stages': j.get('stages'), 'governance_notes': j.get('governance_notes'),
            'governance_principles': gov_by_journey.get(j['id']),
        }, blocks=j.get('blocks', []), research=j.get('research', []), synthetic_only=j.get('synthetic_only', False))
        if j['title'] in JOURNEY_PAGES:
            d['url'] = 'journeys/' + JOURNEY_PAGES[j['title']] + '.html'
        docs.append(d)
    for r in research:
        public = public_research(r)
        docs.append(doc('research', r['id'], r['title'], {
            'findings': public.get('findings'), 'limitations': public.get('limitations'),
            'counterevidence': public.get('counterevidence'), 'methodology': public.get('methodology'),
            'population': public.get('population'), 'quantitative': public.get('quantitative'),
            'geography': public.get('geography'), 'authors': public.get('authors'),
            'organization': public.get('organization'), 'occ_relevance': public.get('occ_relevance'),
            'review_status': public.get('review_status'), 'review_note': public.get('review_note'),
            'updated': public.get('updated'),
        }, published=public.get('published'), review_status=public.get('review_status'),
           verified_at=public.get('verified_at'), retrieval=public.get('retrieval'),
           reviewed_by=public.get('reviewed_by'), assisted_by=public.get('assisted_by', []),
           doi=public.get('doi'), pmid=public.get('pmid'), pmcid=public.get('pmcid'),
           source_url=public.get('url'), journeys=public.get('journeys', []),
           blocks=public.get('blocks', []), requirements=public.get('requirements', []),
           gaps=public.get('gaps', [])))
    for r in requirements:
        docs.append(doc('requirements', r['id'], r['id'], {
            'statement': r.get('statement'), 'rationale': r.get('rationale'),
            'why_occ_specific': r.get('why_occ_specific'), 'verification': r.get('verification'),
            'block_id': r.get('block_id'), 'source': r.get('source'), 'status': r.get('status'),
            'governance_principles': gov_by_requirement.get(r['id']),
        }, status=r.get('status'), requirement_type=r.get('type')))
    for g in gaps:
        docs.append(doc('gaps', g['id'], g['name'], {
            'why': g.get('why'), 'deliverable': g.get('deliverable'), 'proof': g.get('proof'),
            'priority': g.get('priority'), 'blocks': g.get('blocks'),
        }))
    organizations = load('organizations.json').get('items', [])
    org_by_id = {o['id']: o for o in organizations}
    technical_by_id = {t['software_id']: t for t in load('software-technical.json').get('items', [])}
    transitions = load('transitions.json')
    patterns_for_software = {}
    for p in transitions.get('patterns', []):
        for cs in p.get('candidate_software', []):
            patterns_for_software.setdefault(cs.get('software_id'), []).append(p['name'])
    block_names_by_id = {b['id']: b.get('name', b['id']) for b in blocks}
    for s in software:
        tech = technical_by_id.get(s['id'], {})
        tech_items = tech.get('technologies') or []
        languages = sorted({i.get('label') or i['id'] for i in tech_items if i.get('category') == 'language'})
        frameworks = sorted({i.get('label') or i['id'] for i in tech_items if i.get('category') == 'framework'})
        org_refs = s.get('organizations') or []
        org_names = [org_by_id.get(o['organization_id'], {}).get('name', o['organization_id']) for o in org_refs]
        org_roles = [f"{org_by_id.get(o['organization_id'], {}).get('name', o['organization_id'])}: {', '.join(o.get('roles', []))}" for o in org_refs]
        standards = [x.get('name') for x in s.get('standards') or [] if x.get('name')]
        maturity = s.get('maturity') or {}
        lifecycle = s.get('lifecycle') or {}
        docs.append(doc('software', s['id'], s['name'], {
            'summary': s.get('summary'), 'limitations': s.get('review', {}).get('limitations'),
            'licensing': s.get('licensing'), 'standards': standards, 'kind': s.get('kind'),
            'repositories': s.get('repositories'), 'sources': s.get('sources'),
            'external_registries': s.get('external_registries'),
            'capabilities': [f"{c.get('label')}: {c.get('description')}" for c in s.get('capabilities') or []],
            'status': (s.get('review') or {}).get('status'),
            'aliases': s.get('aliases'), 'organizations': org_names + org_roles,
            'languages': languages, 'frameworks': frameworks,
            'maturity': (' '.join(x for x in [str(maturity.get('stage', '')).replace('-', ' '),
                                              maturity.get('assessment_status')] if x)
                         if maturity else None),
            'lifecycle': (lifecycle.get('status') if lifecycle else None),
            'migration_patterns': patterns_for_software.get(s['id']),
            'blocks': [block_names_by_id.get(i.get('block_id'), i.get('block_id'))
                       for i in s.get('implementations') or []],
        }, status=(s.get('review') or {}).get('status')))
    for o in organizations:
        docs.append(doc('organizations', o['id'], o['name'], {
            'description': o.get('description'), 'kind': o.get('kind'), 'homepage': o.get('homepage'),
            'github_org': o.get('github_org'), 'limitations': o.get('limitations'),
        }, status=(o.get('review') or {}).get('status')))
    for p in transitions['patterns']:
        docs.append(doc('transitions', p['id'], p['name'], {
            'definition': p.get('definition'), 'starting_conditions': p.get('starting_conditions'),
            'expected_benefits': p.get('expected_benefits'), 'prerequisites': p.get('prerequisites'),
            'clinical_and_operational_risks': p.get('clinical_and_operational_risks'),
            'accessibility_implications': p.get('accessibility_implications'),
            'data_governance_implications': p.get('data_governance_implications'),
            'rollback_considerations': p.get('rollback_considerations'),
            'evidence_required': p.get('evidence_required'), 'avoid_when': p.get('avoid_when'),
            'references': p.get('references'), 'building_blocks': p.get('building_blocks'),
            'candidate_software': p.get('candidate_software'),
        }, status='proposed', source_link='data/transitions.json'))
    for rq in transitions['research_questions']:
        docs.append(doc('migration-questions', rq['id'], rq['question'], {
            'question': rq.get('question'), 'deliverable': rq.get('deliverable'),
            'evidence_requirements': rq.get('evidence_requirements'),
            'limitations': rq.get('limitations'),
            'gap_ids': rq.get('gap_ids'), 'upstream_projects': rq.get('upstream_projects'),
        }, status='open-research-question'))
    for p in governance['principles']:
        d = doc('governance', 'principle-' + p['id'], p['statement'], {
            'statement': p.get('statement'), 'evidence': p.get('evidence'),
            'limitations': p.get('limitations'), 'related_blocks': p.get('related_blocks'),
            'related_requirements': p.get('related_requirements'),
            'related_journeys': p.get('related_journeys'),
            'unresolved_question_ids': p.get('unresolved_question_ids'),
            'related_oln': p.get('related_oln'),
        }, status=p.get('implementation_status'), governance_type='principle')
        d['url'] = 'architecture.html#principle-' + p['id']
        docs.append(d)
    for c in governance['information_categories']:
        d = doc('governance', 'category-' + c['id'], c['name'], {
            'description': c.get('description'), 'authorization': c.get('authorization'),
            'retention': c.get('retention'), 'limitations': c.get('limitations'),
        }, status='proposed', governance_type='information-category')
        d['url'] = 'architecture.html#information-continuity'
        docs.append(d)
    for ev in governance['lifecycle_events']:
        d = doc('governance', 'event-' + ev['id'], ev['event'], {
            'description': ev.get('description'), 'access_effect': ev.get('access_effect'),
            'propagation': ev.get('propagation'), 'evidence_required': ev.get('evidence_required'),
        }, status='proposed', governance_type='lifecycle-event')
        d['url'] = 'architecture.html#event-' + ev['id']
        docs.append(d)
    for st in governance['standards']:
        aliases = {
            'fhir-consent': 'consent policy consent policies privacy consent consent directive',
            'ihe-pcf': 'privacy consent policies consent policy access consent',
            'govstack-consent': 'consent policy consent policies consent management',
            'odrl-2-2': 'policy expression permissions prohibitions obligations',
        }.get(st['id'])
        d = doc('governance', 'standard-' + st['id'], st['name'], {
            'aliases': aliases,
            'intended_purpose': st.get('intended_purpose'), 'specification_status': st.get('specification_status'),
            'version_checked': st.get('version_checked'), 'implementation_maturity': st.get('implementation_maturity'),
            'governance_model': st.get('governance_model'), 'licensing': st.get('licensing'),
            'interoperability_boundaries': st.get('interoperability_boundaries'),
            'security_assumptions': st.get('security_assumptions'), 'identity_assumptions': st.get('identity_assumptions'),
            'policy_representation': st.get('policy_representation'), 'policy_enforcement': st.get('policy_enforcement'),
            'revocation': st.get('revocation'), 'offline_limitations': st.get('offline_limitations'),
            'relationship_to_other_standards': st.get('relationship_to_other_standards'),
            'independent_implementation_evidence': st.get('independent_implementation_evidence'),
            'gaps': st.get('gaps'),
        }, status='assessed-proposal', governance_type='standard', sources=st.get('sources'),
           checked_at=st.get('checked_at'), category=st.get('category'))
        d['url'] = 'assurance.html#standard-' + st['id']
        docs.append(d)
    auth = governance['authorization_model']
    d = doc('governance', 'authorization-model', 'Dynamic authorization model and enforcement components', {
        'summary': auth.get('summary'),
        'decision_inputs': [x.get('name') + ': ' + x.get('description') for x in auth.get('decision_inputs', [])],
        'representation_options': [x.get('standard') + ': ' + x.get('can_express') + ' Not: ' + x.get('cannot_express_or_enforce') for x in auth.get('representation_options', [])],
        'enforcement_architecture': auth.get('enforcement_architecture'),
        'limitations': auth.get('limitations'),
    }, status='proposed', governance_type='authorization-model')
    d['url'] = 'architecture.html#authorization-model'
    docs.append(d)
    em = governance['evidence_model']
    d = doc('governance', 'evidence-model', 'Evidence traceability for patient-centred authorization and public research', {
        'summary': em.get('summary'),
        'levels': [x.get('name') + ': ' + x.get('meaning') + ' Not implied: ' + x.get('not_implied') for x in em.get('levels', [])],
        'traceability_chain': em.get('traceability_chain'),
        'states': em.get('states'),
        'claims_to_avoid': em.get('claims_to_avoid'),
        'research_boundaries': 'Public research findings, OLN synthesis, OCC architectural proposals, experimental implementations, verified test evidence and unresolved questions are different categories. Review status and limitations travel with each research record.',
    }, status='proposed', governance_type='evidence-model')
    d['url'] = 'assurance.html#governance-evidence'
    docs.append(d)
    for rc in governance['revocation_classes']:
        d = doc('governance', 'revocation-' + rc['id'], 'Revocation: ' + rc['name'], {
            'proposed_maximum_delay': rc.get('proposed_maximum_delay'),
            'risks': rc.get('risks'), 'compensating_controls': rc.get('compensating_controls'),
        }, status='proposed', governance_type='revocation-class')
        d['url'] = 'architecture.html#revocation-' + rc['id']
        docs.append(d)
    d = doc('governance', 'procurement-acceptance', 'Government procurement of dynamic authorization capabilities', {
        'summary': 'How should a government procure dynamic authorization capabilities? Use acceptance evidence and negative cases mapped to existing OCC requirement identifiers. A requirement is not duplicated here.',
        'procurement_acceptance': [x.get('requirement_id') + ': ' + '; '.join(x.get('acceptance_evidence', [])) + ' Negative case: ' + x.get('negative_case', '') for x in governance.get('procurement_acceptance', [])],
        'limitations': ['Acceptance evidence is proposed. No OCC assessment has been executed and no procurement recommendation is implied.'],
    }, status='proposed', governance_type='procurement-acceptance')
    d['url'] = 'adoption.html#authorization-procurement'
    docs.append(d)
    d = doc('governance', 'readiness', 'Government readiness for patient-centred authorization', {
        'readiness_dimensions': [x.get('dimension') + ': ' + x.get('question') + ' Evidence: ' + x.get('evidence') + ' Warning: ' + x.get('warning') for x in governance.get('readiness_dimensions', [])],
        'limitations': ['Readiness is assessed by clinical domain and legal context, not as one score.'],
    }, status='proposed', governance_type='readiness')
    d['url'] = 'adoption.html#authorization-readiness'
    docs.append(d)
    exp = governance.get('experiment', {})
    d = doc('governance', 'experiment', 'Synthetic authorization-continuity experiment', {
        'status': exp.get('status'), 'specification': exp.get('specification'),
        'sequence': exp.get('sequence'), 'negative_cases': exp.get('negative_cases'),
        'limitations': exp.get('limitations'), 'production_readiness': exp.get('production_readiness'),
    }, status='executed-synthetic-experiment', governance_type='experiment', synthetic_only=True)
    d['url'] = 'sandbox.html#authorization-experiment'
    docs.append(d)
    for rq in governance['research_questions']:
        docs.append(doc('governance-questions', rq['id'], rq['question'], {
            'question': rq.get('question'), 'category': rq.get('category'),
            'deliverable': rq.get('deliverable'), 'evidence_requirements': rq.get('evidence_requirements'),
            'limitations': rq.get('limitations'), 'gap_ids': rq.get('gap_ids'),
            'upstream_projects': rq.get('upstream_projects'),
        }, status='open-research-question'))
    programme = load('research-programme.json')
    if programme.get('pending_elements'):
        pending = programme['pending_elements']
        d = doc('research-agenda', 'pending-from-source', 'Pending elements from the research package', {
            'pending_elements': [x.get('id') + ': ' + x.get('description', '') + ' Status: ' + x.get('status', '') + ' Next: ' + x.get('next_step', '') for x in pending],
            'note': 'Stubs keep unincorporated source-package elements visible. They are not published working papers or verified findings.',
        }, status='pending', research_type='pending-elements')
        d['url'] = 'research.html#source-pending'
        docs.append(d)
    overview = programme.get('overview') or {}
    if overview:
        d = doc('research-agenda', 'overview', overview.get('title') or 'Research programme overview', {
            'summary': overview.get('summary'), 'independence': overview.get('independence'),
            'limits': overview.get('limits'), 'methods': overview.get('methods'),
        }, status='proposed', research_type='overview')
        d['url'] = 'research.html#research-overview'
        docs.append(d)
    programme_questions = {q['id']: q for q in programme.get('questions', [])}
    programme_publications = {pub['id']: pub for pub in programme.get('publications', [])}
    for q in programme.get('questions', []):
        pub_text = ' '.join(
            programme_publications[pid]['title'] + ' ' + programme_publications[pid].get('summary', '')
            for pid in q.get('working_paper_ids', []) if pid in programme_publications)
        docs.append(doc('research-agenda', q['id'], q['question'], {
            'related_publications': pub_text,
            'theme': q.get('theme'), 'priority': q.get('priority'), 'question': q.get('question'),
            'hypothesis_or_tension': q.get('hypothesis_or_tension'), 'method': q.get('method'),
            'measure_and_disconfirm': q.get('measure_and_disconfirm'),
            'blocks': q.get('blocks'), 'gaps': q.get('gaps'), 'requirements': q.get('requirements'),
            'migration_questions': q.get('migration_questions'),
            'governance_questions': q.get('governance_questions'), 'journeys': q.get('journeys'),
            'software': q.get('software'), 'working_paper_ids': q.get('working_paper_ids'),
            'experiment_ids': q.get('experiment_ids'), 'protocol_ids': q.get('protocol_ids'),
            'reference_ids': q.get('reference_ids'),
            'standard_reference_ids': q.get('standard_reference_ids'),
            'collaboration': q.get('collaboration'), 'version': q.get('version'),
            'review_status': q.get('review_status'), 'reviewed_by': q.get('reviewed_by'),
        }, status=q.get('status'), review_status=q.get('review_status')))
    for pub in programme.get('publications', []):
        question_text = ' '.join(
            programme_questions[qid]['question'] + ' ' + (programme_questions[qid].get('method') or '') + ' ' + (programme_questions[qid].get('measure_and_disconfirm') or '')
            for qid in pub.get('question_ids', []) if qid in programme_questions)
        docs.append(doc('research-publications', pub['id'], pub['title'], {
            'summary': pub.get('summary'), 'related_questions': question_text,
            'publication_status': pub.get('publication_status'),
            'status': pub.get('status'), 'version': pub.get('version'),
            'draft_date': pub.get('draft_date'), 'path': pub.get('path'),
            'authors': pub.get('authors'), 'reviewed_by': pub.get('reviewed_by'),
            'assisted_by': pub.get('assisted_by'), 'question_ids': pub.get('question_ids'),
            'reference_ids': pub.get('reference_ids'), 'figures': pub.get('figures'),
            'source_package_path': pub.get('source_package_path'),
            'stub': pub.get('stub'), 'stub_reason': pub.get('stub_reason'),
        }, status=pub.get('publication_status'), version=pub.get('version'),
           review_status=pub.get('status'), published=pub.get('publication_status') == 'published'))
    for ref in programme.get('references', []):
        docs.append(doc('research-references', ref['id'], ref['title'], {
            'archive_id': ref.get('archive_id'), 'issuer': ref.get('issuer'),
            'url': ref.get('url'), 'type': ref.get('type'), 'access': ref.get('access'),
            'claim_scope': ref.get('claim_scope'), 'limitation': ref.get('limitation'),
            'observed_date': ref.get('observed_date'), 'review_status': ref.get('review_status'),
            'existing_research_id': ref.get('existing_research_id'),
        }, status='proposed', archive_id=ref.get('archive_id')))
    for method in programme.get('methods', []):
        docs.append(doc('research-methods', method['id'], method['title'], {
            'summary': method.get('summary'), 'path': method.get('path'),
        }, status='proposed'))
    # WHO / ITU DPI-H alignment. Keep this as one search document: the full
    # goal/component/review data lives in data/who-dpi-h-*.json and
    # api/who-dpi-h.json. One document adds discovery without disturbing the
    # calibrated rankings of the existing evaluation set.
    who_components = load('who-dpi-h.json')
    who_goals = load('who-dpi-h-goals.json')
    who_review = load('who-dpi-h-review.json')
    who_sources = load('who-dpi-h-sources.json')
    goals_text = '; '.join(
        f"{g['id']} {g['title']} (OCC editorial reading: {g['assessment']}). {g['scenario']} {g['gap']} Proposed indicator: {g['indicator']}."
        for g in who_goals.get('goals', []))
    components_text = '; '.join(
        f"{c['name']} ({c['section']}, {c['layer_name']}): {c['summary']} {c['mapping_rationale']}"
        for c in who_components)
    review_text = '; '.join(
        i.get('component_id', '') + ': ' + i.get('paraphrase', '') + ' Reviewer status: ' + i.get('reviewer_status', '')
        for i in who_review.get('items', []))
    sources_text = '; '.join(
        s.get('title', '') + ' ' + (s.get('publisher', '')) + ' ' + (s.get('edition') or 'edition not verified')
        for s in who_sources.get('sources', []))
    fr_rows = who_review.get('functional_requirement_reviews', [])
    who_adjudication = load('who-dpi-h-adjudication.json')
    adj_text = '; '.join(d['id'] + ': ' + d['theme'] + ' — ' + d['state'] + ' decision; proposed requirement ' + (d.get('proposed_requirement_id') or 'none') for d in who_adjudication.get('decisions', []))
    fr_text = f"{len(fr_rows)} proposed requirement-level comparisons for Lifelong Health Record, Terminology Service and Logical Information Model Repository; all remain not-reviewed. Many rows are unmapped to an OCC requirement." if fr_rows else ''
    docs.append(doc('who-alignment', 'overview', 'WHO DPI-H alignment: from reference architecture to implementation', {
        'summary': 'How Open Care Commons interprets the WHO and ITU DPI-H Draft V1.0: seven health goals, twelve candidate component mappings, implementation choices, federation, governance, accessibility, assurance, migration and the open Appendix C review.',
        'scope': 'Component catalogue only; Appendix C is not reviewed. Candidate mappings are not verified equivalence, conformance, product certification or endorsement.',
        'source_edition': who_goals.get('source_edition'),
        'sources': sources_text,
        'search_terms': 'WHO ITU DPIH DPI-H REDDHI LHR LIMR semantic governance climate funding financing conformance federation shared capabilities health goals candidate mapping interoperability Appendix C',
        'aliases': ['WHO DPI-H alignment','WHO/ITU DPI-H','WHO DPIH','DPI-H','DPIH','REDDHI','LHR','LIMR','semantic governance','climate resilience','health funding','health financing','conformance','federation','Does WHO endorse OCC or the proposed patient authorization model? No endorsement is established.'],
        'answers': 'What WHO and ITU specify. Why OCC selects openEHR. Whether central storage is required: no, WHO allows centralized, federated and hybrid records, and OCC favors federation. How GovStack fits. Which mappings remain provisional. Does WHO endorse OCC? Does WHO endorse OCC or the proposed patient authorization model? Does WHO or ITU endorse OCC or the proposed patient authorization model? No such endorsement is established. Who endorses the work: OCC is independent.',
        'goals': goals_text,
        'components': components_text,
        'appendix_c_review': review_text,
        'functional_requirement_review': fr_text,
        'coverage_decisions': adj_text,
        'independence': 'OCC is independent. No WHO or ITU endorsement, product certification or deployment outcome is claimed.',
        'federation': 'WHO allows centralized, federated, hybrid and virtual arrangements for the longitudinal record. OCC favors federation, with local authority and bounded permissions.',
        'limitations': 'Dated source observations, OCC paraphrases and proposed tests only. No component-level test has been executed. The PDF and online folio editions are separate; the online edition is not verified.'
    }, status='draft', review_status='draft'))
    return docs

def add_edge(edges, by_id, source, target, kind, basis='explicit', field=None):
    if source not in by_id or target not in by_id:
        return False
    edges.append({'from': source, 'to': target, 'type': kind, 'basis': basis,
                  **({'source_field': field} if field else {})})
    reverse = {
        'research.supports_journey': 'journey.supported_by_research',
        'research.uses_block': 'block.researched_by',
        'research.informs_requirement': 'requirement.researched_by',
        'research.addresses_gap': 'gap.researched_by',
        'requirement.for_block': 'block.has_requirement',
        'gap.affects_block': 'block.affected_by_gap',
        'software.implements_block': 'block.has_software',
        'gap.candidate_software': 'software.candidate_for_gap',
        'software.has_limitation': 'limitation.of_software',
        'software.has_dpg': 'dpg.of_software',
        'software.has_ohs': 'ohs.of_software',
        'pattern.uses_block': 'block.used_by_pattern',
        'pattern.researched_by': 'question.informs_pattern',
        'question.addresses_gap': 'gap.researched_by_question',
        'principle.uses_block': 'block.used_by_principle',
        'principle.informs_requirement': 'requirement.informed_by_principle',
        'principle.supports_journey': 'journey.supported_by_principle',
        'principle.supported_by_oln': 'oln.supports_principle',
        'question.investigates_software': 'software.researched_by_question',
        'governance.documents_requirement': 'requirement.documented_by_governance',
        'agenda.uses_block': 'block.used_by_agenda',
        'agenda.addresses_gap': 'gap.researched_by_agenda',
        'agenda.informs_requirement': 'requirement.researched_by_agenda',
        'agenda.links_migration_question': 'migration-question.related_agenda',
        'agenda.links_governance_question': 'governance-question.related_agenda',
        'agenda.links_journey': 'journey.related_agenda',
        'agenda.investigates_software': 'software.researched_by_agenda',
        'agenda.has_working_paper': 'publication.studies_question',
        'agenda.cites_reference': 'reference.cited_by_agenda',
        'agenda.uses_experiment': 'experiment.researched_by_agenda',
        'publication.cites_reference': 'reference.cited_by_publication',
        'reference.describes_research': 'research.described_by_reference',
        'software.originated_by': 'organization.originates',
        'software.maintained_by': 'organization.maintains',
        'software.governed_by': 'organization.governs',
        'software.sponsored_by': 'organization.sponsors',
        'software.funded_by': 'organization.funds',
        'software.copyright_held_by': 'organization.holds_copyright',
        'software.participant_organization': 'organization.participates_in',
        'software.distributed_by': 'organization.distributes',
        'software.implements_standard': 'standard.implemented_by',
        'software.has_capability': 'capability.used_by_software',
        'software.uses_language': 'language.used_by_software',
        'software.uses_framework': 'framework.used_by_software',
        'pattern.candidate_software': 'software.candidate_for_pattern',
        'software.candidate_alternative_to': 'software.candidate_alternative_for',
        'software.integrates_with': 'software.integrates_with',
        'software.tested_with': 'software.tested_with',
        'software.depends_on': 'software.depended_on_by',
        'software.shares_capability_with': 'software.shares_capability_with',
        'software.transforms_to': 'software.transformed_from',
        'software.derived_from': 'software.derived_into',
        'software.supersedes': 'software.superseded_by',
        'software.complements': 'software.complements',
        'software.shares_standard': 'software.shares_standard',
    }.get(kind)
    if reverse:
        edges.append({'from': target, 'to': source, 'type': reverse, 'basis': basis,
                      **({'source_field': field} if field else {})})
    return True

def build_relationships(docs):
    by_id = {d['id']: d for d in docs}
    edges = []
    missing = set()
    # Explicit research links.
    for d in docs:
        if d['collection'] != 'research':
            continue
        rid = d['id']
        for jid in d.get('journeys', []):
            if not add_edge(edges, by_id, rid, f'journeys:{jid}', 'research.supports_journey'):
                missing.add(f'journeys:{jid}')
        raw = next(x for x in load('research.json')['items'] if x['id'] == d['key'])
        for bid in raw.get('blocks', []):
            if not add_edge(edges, by_id, rid, f'blocks:{bid}', 'research.uses_block'):
                missing.add(f'blocks:{bid}')
        for qid in raw.get('requirements', []):
            if not add_edge(edges, by_id, rid, f'requirements:{qid}', 'research.informs_requirement'):
                missing.add(f'requirements:{qid}')
        for gid in raw.get('gaps', []):
            if not add_edge(edges, by_id, rid, f'gaps:{gid}', 'research.addresses_gap'):
                missing.add(f'gaps:{gid}')
    for r in load('requirements.json')['items']:
        src = f"requirements:{r['id']}"; target = f"blocks:{r['block_id']}"
        if not add_edge(edges, by_id, src, target, 'requirement.for_block'):
            missing.add(target)
    for g in load('gaps.json')['items']:
        for bid in g.get('blocks', []):
            if not add_edge(edges, by_id, f"gaps:{g['id']}", f'blocks:{bid}', 'gap.affects_block'):
                missing.add(f'blocks:{bid}')
    # Software -> block and inferred gap candidates.
    for s in load('software.json'):
        for impl in s.get('implementations', []):
            bid = impl.get('block_id')
            if bid and add_edge(edges, by_id, f"software:{s['id']}", f'blocks:{bid}', 'software.implements_block'):
                for g in load('gaps.json')['items']:
                    if bid in g.get('blocks', []):
                        add_edge(edges, by_id, f"gaps:{g['id']}", f"software:{s['id']}", 'gap.candidate_software', 'inferred', 'shared block')
            elif bid:
                missing.add(f'blocks:{bid}')
    # Virtual limitation/DPG nodes.
    health = {h['software_id']: h for h in load('software-health.json')['items']}
    dpg = {d['software_id']: d for d in load('dpg-status.json')['items']}
    ohs_status = load('ohs-status.json')
    ohs = {o['software_id']: o for o in ohs_status['items'] if o.get('status') == 'ohs'}
    ohs_pillars = {p['id']: p['name'] for p in ohs_status['pillars']}
    for s in load('software.json'):
        sid = f"software:{s['id']}"
        for i, limit in enumerate((s.get('review') or {}).get('limitations') or []):
            nid = f"limitation:{s['id']}:{i + 1}"
            by_id[nid] = {'id': nid, 'collection': 'limitations', 'key': str(i + 1),
                          'title': text(limit), 'url': 'software.html#' + s['id'], 'fields': {'text': text(limit)}}
            add_edge(edges, by_id, sid, nid, 'software.has_limitation')
        if dpg.get(s['id'], {}).get('status') == 'registered':
            nid = f"dpg:{s['id']}"
            by_id[nid] = {'id': nid, 'collection': 'dpg', 'key': s['id'],
                          'title': f"Registered DPG: {s['name']}", 'url': dpg[s['id']]['dpg_url'],
                          'fields': {'text': 'registered Digital Public Good'}}
            add_edge(edges, by_id, sid, nid, 'software.has_dpg')
        if s['id'] in ohs:
            o = ohs[s['id']]
            nid = f"ohs:{s['id']}"
            pillars = ', '.join(ohs_pillars.get(p, p) for p in o.get('pillars', []))
            label = 'Open Health Stack Foundation software' + (' in the AI Commons pillar' if 'AIC' in o['flags'] else '')
            by_id[nid] = {'id': nid, 'collection': 'ohs', 'key': s['id'],
                          'title': f"Open Health Stack: {s['name']}", 'url': o['ohs_url'],
                          'fields': {'text': label + (f' ({pillars})' if pillars else ''), 'flags': o['flags']}}
            add_edge(edges, by_id, sid, nid, 'software.has_ohs')
        if health.get(s['id']):
            d = by_id[sid]
            d['health'] = {k: health[s['id']].get(k) for k in ('score', 'band', 'checked_at', 'reason')}
    # Organizations, standards, technologies, capabilities and explicit related software.
    def slug(value):
        return re.sub(r'[^a-z0-9]+', '-', str(value).lower()).strip('-')
    organizations = {o['id']: o for o in load('organizations.json').get('items', [])}
    org_edge = {'originator': 'software.originated_by', 'maintainer': 'software.maintained_by',
                'governor': 'software.governed_by', 'sponsor': 'software.sponsored_by',
                'funder': 'software.funded_by', 'copyright-holder': 'software.copyright_held_by',
                'participant': 'software.participant_organization', 'distributor': 'software.distributed_by'}
    technical_by_id = {t['software_id']: t for t in load('software-technical.json').get('items', [])}
    related_map = {'candidate-alternative-to': 'software.candidate_alternative_to',
                   'integrates-with': 'software.integrates_with', 'tested-with': 'software.tested_with',
                   'depends-on': 'software.depends_on', 'shares-capability-with': 'software.shares_capability_with',
                   'transforms-to': 'software.transforms_to', 'derived-from': 'software.derived_from',
                   'supersedes': 'software.supersedes', 'complements': 'software.complements',
                   'shares-standard': 'software.shares_standard'}
    for s in load('software.json'):
        sid = f"software:{s['id']}"
        for ref in s.get('organizations') or []:
            oid = ref.get('organization_id')
            if oid not in organizations or f'organizations:{oid}' not in by_id:
                missing.add(f'organizations:{oid}')
                continue
            for role in ref.get('roles', []):
                edge_type = org_edge.get(role)
                if edge_type:
                    add_edge(edges, by_id, sid, f'organizations:{oid}', edge_type)
        for std in s.get('standards') or []:
            name = std.get('name')
            if not name:
                continue
            key = slug(name)
            nid = f'standard:{key}'
            by_id.setdefault(nid, {'id': nid, 'collection': 'standards', 'key': key, 'title': name,
                                   'url': 'software.html#software-catalogue', 'fields': {'text': name}})
            add_edge(edges, by_id, sid, nid, 'software.implements_standard')
        for cap in s.get('capabilities') or []:
            key = slug(cap.get('label', ''))
            if not key:
                continue
            nid = f'capability:{key}'
            by_id.setdefault(nid, {'id': nid, 'collection': 'capabilities', 'key': key,
                                   'title': cap.get('label'), 'url': 'software.html#' + s['id'],
                                   'fields': {'text': (cap.get('label') or '') + ' ' + (cap.get('description') or '')}})
            add_edge(edges, by_id, sid, nid, 'software.has_capability')
        tech = technical_by_id.get(s['id'], {})
        for item in tech.get('technologies') or []:
            category, key = item.get('category'), item.get('id')
            if category not in ('language', 'framework') or not key:
                continue
            label = item.get('label') or key
            nid = f'{category}:{key}'
            by_id.setdefault(nid, {'id': nid, 'collection': 'languages' if category == 'language' else 'frameworks',
                                   'key': key, 'title': label, 'url': 'software.html#software-catalogue',
                                   'fields': {'text': label}})
            add_edge(edges, by_id, sid, nid,
                     'software.uses_language' if category == 'language' else 'software.uses_framework')
        for rel in s.get('related_software') or []:
            edge_type = related_map.get(rel.get('relationship'))
            if not edge_type:
                continue
            if not add_edge(edges, by_id, sid, f"software:{rel.get('software_id')}", edge_type,
                            rel.get('basis', 'explicit')):
                missing.add(f"software:{rel.get('software_id')}")
    # Transition patterns and migration research questions.
    transitions = load('transitions.json')
    for p in transitions['patterns']:
        pid = f"transitions:{p['id']}"
        for bid in p.get('building_blocks', []):
            if not add_edge(edges, by_id, pid, f'blocks:{bid}', 'pattern.uses_block'):
                missing.add(f'blocks:{bid}')
        for rqid in p.get('research_question_ids', []):
            if not add_edge(edges, by_id, pid, f'migration-questions:{rqid}', 'pattern.researched_by'):
                missing.add(f'migration-questions:{rqid}')
        for cs in p.get('candidate_software', []):
            sid = cs.get('software_id')
            if sid and not add_edge(edges, by_id, pid, f'software:{sid}', 'pattern.candidate_software'):
                missing.add(f'software:{sid}')
    for rq in transitions['research_questions']:
        for gid in rq.get('gap_ids', []):
            if not add_edge(edges, by_id, f"migration-questions:{rq['id']}", f'gaps:{gid}', 'question.addresses_gap'):
                missing.add(f'gaps:{gid}')
    # Patient-centred information governance: principles, research questions and OLN references.
    governance = load('governance.json')
    oln_by_id = {x['id']: x for x in governance.get('related_oln', [])}
    for oid, rec in oln_by_id.items():
        nid = f'oln:{oid}'
        by_id.setdefault(nid, {'id': nid, 'collection': 'oln', 'key': oid, 'title': rec['title'],
                               'url': rec['url'], 'fields': {'text': rec.get('use', '') + ' ' + rec['title'],
                                                             'verification': rec.get('verification')}})
    for p in governance.get('principles', []):
        pid = f"governance:principle-{p['id']}"
        for bid in p.get('related_blocks', []):
            if not add_edge(edges, by_id, pid, f'blocks:{bid}', 'principle.uses_block'):
                missing.add(f'blocks:{bid}')
        for rid in p.get('related_requirements', []):
            if not add_edge(edges, by_id, pid, f'requirements:{rid}', 'principle.informs_requirement'):
                missing.add(f'requirements:{rid}')
        for jid in p.get('related_journeys', []):
            if not add_edge(edges, by_id, pid, f'journeys:{jid}', 'principle.supports_journey'):
                missing.add(f'journeys:{jid}')
        for oid in p.get('related_oln', []):
            if not add_edge(edges, by_id, pid, f'oln:{oid}', 'principle.supported_by_oln'):
                missing.add(f'oln:{oid}')
    for acc in governance.get('procurement_acceptance', []):
        rid = acc.get('requirement_id')
        if rid and not add_edge(edges, by_id, 'governance:procurement-acceptance', f'requirements:{rid}', 'governance.documents_requirement'):
            missing.add(f'requirements:{rid}')
    for rq in governance.get('research_questions', []):
        qid = f"governance-questions:{rq['id']}"
        for gid in rq.get('gap_ids', []):
            if not add_edge(edges, by_id, qid, f'gaps:{gid}', 'question.addresses_gap'):
                missing.add(f'gaps:{gid}')
        for sid in rq.get('upstream_projects', []):
            if not add_edge(edges, by_id, qid, f'software:{sid}', 'question.investigates_software'):
                missing.add(f'software:{sid}')
    # Research programme agenda, working-paper metadata and cited references.
    programme = load('research-programme.json')
    for q in programme.get('questions', []):
        qid = f"research-agenda:{q['id']}"
        for bid in q.get('blocks', []):
            if not add_edge(edges, by_id, qid, f'blocks:{bid}', 'agenda.uses_block'): missing.add(f'blocks:{bid}')
        for gid in q.get('gaps', []):
            if not add_edge(edges, by_id, qid, f'gaps:{gid}', 'agenda.addresses_gap'): missing.add(f'gaps:{gid}')
        for rid in q.get('requirements', []):
            if not add_edge(edges, by_id, qid, f'requirements:{rid}', 'agenda.informs_requirement'): missing.add(f'requirements:{rid}')
        for rid in q.get('migration_questions', []):
            if not add_edge(edges, by_id, qid, f'migration-questions:{rid}', 'agenda.links_migration_question'): missing.add(f'migration-questions:{rid}')
        for rid in q.get('governance_questions', []):
            if not add_edge(edges, by_id, qid, f'governance-questions:{rid}', 'agenda.links_governance_question'): missing.add(f'governance-questions:{rid}')
        for jid in q.get('journeys', []):
            if not add_edge(edges, by_id, qid, f'journeys:{jid}', 'agenda.links_journey'): missing.add(f'journeys:{jid}')
        for sid in q.get('software', []):
            if not add_edge(edges, by_id, qid, f'software:{sid}', 'agenda.investigates_software'): missing.add(f'software:{sid}')
        for pid in q.get('working_paper_ids', []):
            if not add_edge(edges, by_id, qid, f'research-publications:{pid}', 'agenda.has_working_paper'): missing.add(f'research-publications:{pid}')
        for rid in q.get('reference_ids', []):
            if not add_edge(edges, by_id, qid, f'research-references:{rid}', 'agenda.cites_reference'): missing.add(f'research-references:{rid}')
        for eid in q.get('experiment_ids', []):
            if not add_edge(edges, by_id, qid, 'governance:experiment', 'agenda.uses_experiment'): missing.add('governance:experiment')
    for pub in programme.get('publications', []):
        pid = f"research-publications:{pub['id']}"
        for rid in pub.get('reference_ids', []):
            if not add_edge(edges, by_id, pid, f'research-references:{rid}', 'publication.cites_reference'): missing.add(f'research-references:{rid}')
    for ref in programme.get('references', []):
        if ref.get('existing_research_id'):
            if not add_edge(edges, by_id, f"research-references:{ref['id']}", f"research:{ref['existing_research_id']}", 'reference.describes_research'):
                missing.add(f"research:{ref['existing_research_id']}")
    # Deduplicate edges deterministically.
    unique = {tuple(sorted((e['from'], e['to'], e['type'], e['basis'], e.get('source_field', '')))): e for e in edges}
    edges = sorted(unique.values(), key=lambda e: (e['from'], e['type'], e['to']))
    nodes = sorted(by_id.values(), key=lambda n: n['id'])
    return nodes, edges, sorted(missing)

def data_fingerprint():
    """Stable fingerprint of the canonical data, independent of the commit that builds it.

    A commit hash cannot be embedded in files that the same commit must contain without
    becoming self-referential or changing on every docs-only commit. The fingerprint
    changes only when data changes, which is the property the API needs.
    """
    digest = hashlib.sha256()
    for path in sorted(DATA.glob('*.json')):
        if path.name in GENERATED_DATA:  # generated or run-specific, not canonical
            continue
        digest.update(path.name.encode('utf-8'))
        digest.update(b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]

def snapshot_date():
    """Latest dated source snapshot, so a rebuild on a new day is byte-identical."""
    dates = []
    for path in sorted(DATA.glob('*.json')):
        if path.name in GENERATED_DATA:
            continue
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        for key in DATE_KEYS:
            value = data.get(key)
            if isinstance(value, str) and DATE_RE.match(value):
                dates.append(value)
    return max(dates) if dates else date.today().isoformat()

def build_knowledge():
    API.mkdir(exist_ok=True)
    vocabulary = load('vocabulary.json')
    docs = build_documents()
    nodes, edges, missing = build_relationships(docs)
    counts = {'assessments': len(load('assessments.json').get('items', []))}
    for d in docs:
        counts[d['collection']] = counts.get(d['collection'], 0) + 1
    review = {}
    for d in docs:
        if d['collection'] == 'research':
            review[d.get('review_status') or 'unknown'] = review.get(d.get('review_status') or 'unknown', 0) + 1
    manifest = {
        'schema_version': SCHEMA,
        'snapshot': snapshot_date(),
        'data_fingerprint': data_fingerprint(),
        'generated_from': ['data/blocks.json', 'data/journeys.json', 'data/research.json',
                           'data/requirements.json', 'data/gaps.json', 'data/software.json',
                           'data/software-health.json', 'data/dpg-status.json', 'data/ohs-status.json',
                           'data/assessments.json', 'data/vocabulary.json', 'data/transitions.json',
                           'data/governance.json', 'data/research-programme.json', 'data/organizations.json', 'data/who-dpi-h.json', 'data/who-dpi-h-goals.json', 'data/who-dpi-h-review.json', 'data/who-dpi-h-sources.json', 'data/who-dpi-h-adjudication.json'],
        'counts': counts,
        'relationships': len(edges),
        'review_status': review,
        'known_limitations': [
            'Lexical search only; no embeddings or semantic inference.',
            'Relationships are explicit source fields or clearly labelled inferred links.',
            'Research review status does not mean every claim was independently verified.',
            'The OCC draft is not a validated clinical architecture.',
            'Each research record cites one source. Source access, verification dates, interpretation review and recorded assistance are separate; review_note records the scope and limits of verification. A proposed record may contain accurate findings without formal approval.',
        ],
        'orphaned_references': missing,
    }
    bundle = {'manifest': manifest, 'documents': docs, 'nodes': nodes, 'edges': edges, 'vocabulary': vocabulary}
    (API / 'knowledge.json').write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + '\n')
    (API / 'search-index.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'], 'documents': docs,
        'vocabulary': vocabulary, 'counts': counts}, indent=2, ensure_ascii=False) + '\n')
    (API / 'summary.json').write_text(json.dumps({
        'name': 'Open Care Commons', 'url': 'https://mgifford.github.io/occ/',
        'mcp': 'https://occ-mcp.mike-gifford.workers.dev/mcp',
        'manifest': manifest,
        'note': 'Independent discussion draft. Lexical search is not clinical validation.'}, indent=2, ensure_ascii=False) + '\n')
    for collection, fname in [('journeys', 'journeys.json'), ('research', 'research.json'),
                              ('requirements', 'requirements.json'), ('gaps', 'gaps.json')]:
        (API / fname).write_text(json.dumps({'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
                                             'collection': collection,
                                             'items': [d for d in docs if d['collection'] == collection]},
                                            indent=2, ensure_ascii=False) + '\n')
    (API / 'software.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'items': json.loads((DATA / 'software.json').read_text())}, indent=2, ensure_ascii=False) + '\n')
    (API / 'transitions.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'collection': 'transitions',
        'items': [d for d in docs if d['collection'] in ('transitions', 'migration-questions')]},
        indent=2, ensure_ascii=False) + '\n')
    (API / 'governance.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'collection': 'governance',
        'note': 'Proposed patient-centred information governance. Not a normative consent standard, legal advice or clinical validation.',
        'items': [d for d in docs if d['collection'] in ('governance', 'governance-questions')]},
        indent=2, ensure_ascii=False) + '\n')
    (API / 'research-programme.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'collection': 'research-programme',
        'note': 'Proposed research agenda, working-paper metadata, cited references and methods. Not a results register, systematic review, clinical guidance or legal opinion.',
        'items': [d for d in docs if d['collection'] in ('research-agenda', 'research-publications', 'research-references', 'research-methods')]},
        indent=2, ensure_ascii=False) + '\n')
    (API / 'organizations.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'collection': 'organizations',
        'items': [d for d in docs if d['collection'] == 'organizations']},
        indent=2, ensure_ascii=False) + '\n')
    who_components = load('who-dpi-h.json')
    who_goals = load('who-dpi-h-goals.json')
    who_review = load('who-dpi-h-review.json')
    who_sources = load('who-dpi-h-sources.json')
    who_adjudication = load('who-dpi-h-adjudication.json')
    (API / 'who-dpi-h.json').write_text(json.dumps({
        'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
        'collection': 'who-dpi-h',
        'note': 'Local OCC interpretation of WHO/ITU DPI-H Draft V1.0. Candidate component mappings; Appendix C not reviewed; no WHO endorsement or conformance result.',
        'source_edition': who_goals.get('source_edition'),
        'components': who_components,
        'goals': who_goals,
        'appendix_c_review': who_review,
        'adjudication': who_adjudication,
        'sources': who_sources,
    }, indent=2, ensure_ascii=False) + '\n')
    technical_path = DATA / 'software-technical.json'
    if technical_path.exists():
        technical = json.loads(technical_path.read_text())
        (API / 'software-technical.json').write_text(json.dumps(technical, indent=2, ensure_ascii=False) + '\n')
        aggregate = {}
        for item in technical.get('items', []):
            for tech in item.get('technologies') or []:
                record = aggregate.setdefault(tech['id'], {
                    'id': tech['id'], 'label': tech['label'], 'category': tech['category'],
                    'roles': set(), 'software_ids': set()})
                record['roles'].add(tech.get('technical_role'))
                record['software_ids'].add(item['software_id'])
        technologies = [
            {**record, 'roles': sorted(record['roles']), 'software_ids': sorted(record['software_ids'])}
            for record in sorted(aggregate.values(), key=lambda x: (x['category'], x['id']))
        ]
        (API / 'technologies.json').write_text(json.dumps({
            'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
            'note': 'Technology identifiers detected in measured Technical Profiles; absence is not proof of non-use.',
            'technologies': technologies}, indent=2, ensure_ascii=False) + '\n')
    health = load('software-health.json')
    health_items = health.get('items', [])
    technical_path = DATA / 'software-technical.json'
    technical = json.loads(technical_path.read_text()) if technical_path.exists() else {'items': []}
    inventory = load('software-repositories.json')
    diagnostics_path = DATA / 'software-health-diagnostics.json'
    diagnostics = json.loads(diagnostics_path.read_text()) if diagnostics_path.exists() else None
    (API / 'collection-status.json').write_text(json.dumps({
        'schema_version': SCHEMA,
        'snapshot': manifest['snapshot'],
        'note': 'Collection state and coverage only. Not a quality, security or conformance assessment.',
        'datasets': {
            'software_health': {
                'snapshot': health.get('generated_at'),
                'items': len(health_items),
                'scored': sum(1 for x in health_items if x.get('score') is not None),
                'retained_after_failure': sum(1 for x in health_items if x.get('last_attempt') and x.get('score') is not None),
                'retained_metrics': sum(1 for x in health_items for obs in (x.get('observations') or {}).values()
                                        if isinstance(obs, dict) and obs.get('last_attempt')),
                'failed': sum(1 for x in health_items if x.get('score') is None),
                'last_run': diagnostics,
            },
            'software_technical': {
                'snapshot': technical.get('snapshot'),
                'items': len(technical.get('items', [])),
                'measured_or_partial': sum(1 for x in technical.get('items', []) if (x.get('coverage') or {}).get('state') != 'not-measured'),
                'not_measured': sum(1 for x in technical.get('items', []) if (x.get('coverage') or {}).get('state') == 'not-measured'),
            },
            'software_repositories': {
                'snapshot': inventory.get('snapshot'),
                'software': inventory.get('counts', {}).get('software'),
                'repositories': inventory.get('counts', {}).get('repositories'),
                'components': inventory.get('counts', {}).get('components'),
            },
        },
    }, indent=2, ensure_ascii=False) + '\n')

    software_by_id = {x['id']: x for x in load('catalogue.json').get('software', [])}
    technical_items = {x['software_id']: x for x in technical.get('items', [])}
    preview_items = []
    for item in health_items:
        obs = item.get('observations') or {}
        metrics = item.get('metrics') or {}
        tech = technical_items.get(item['software_id'], {})
        preview_items.append({
            'software_id': item['software_id'],
            'name': (software_by_id.get(item['software_id']) or {}).get('name'),
            'dimensions': {
                'activity': {
                    'commits_12m': metrics.get('commits_12m'),
                    'active_weeks_12m': (obs.get('commits_12m') or {}).get('value', {}).get('active_weeks')
                    if isinstance((obs.get('commits_12m') or {}).get('value'), dict) else None,
                    'last_commit': metrics.get('last_commit'),
                },
                'contributors': {
                    'lifetime_reported': metrics.get('contributors'),
                    'active_12m': metrics.get('active_contributors_12m'),
                    'top_contributor_share': metrics.get('top_contributor_share'),
                    'concentration_hhi': metrics.get('contributor_concentration_hhi'),
                },
                'responsiveness': {
                    'issue_closure': metrics.get('issue_closure_rate'),
                    'median_issue_response_hours': metrics.get('median_response_hours'),
                    'issue_response_proportion': metrics.get('issue_response_proportion'),
                    'pr_review_proportion': metrics.get('pr_review_proportion'),
                    'median_pr_review_hours': metrics.get('median_review_hours'),
                    'pr_merge_proportion': metrics.get('pr_merge_proportion'),
                },
                'governance': {
                    'code_of_conduct': metrics.get('code_of_conduct'),
                    'security': metrics.get('has_security'),
                    'documentation': metrics.get('has_docs'),
                    'accessibility_file': metrics.get('has_accessibility'),
                },
                'adoption_context': {
                    'stars': metrics.get('stars'),
                    'forks': metrics.get('forks'),
                    'github_release_downloads': metrics.get('release_downloads'),
                },
            },
            'technical_coverage': (tech.get('coverage') or {}).get('state'),
            'coverage': item.get('quality', {}).get('coverage'),
        })
    (API / 'community-health-v2-preview.json').write_text(json.dumps({
        'schema_version': SCHEMA,
        'snapshot': manifest['snapshot'],
        'methodology_version': '2.0-draft',
        'status': 'preview-not-scored',
        'note': 'Evidence dimensions only. No v2 composite score or ranking is published; legacy scores are unchanged.',
        'items': preview_items,
    }, indent=2, ensure_ascii=False) + '\n')
    (API / 'related.json').write_text(json.dumps({'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
                                                  'nodes': nodes, 'edges': edges}, indent=2, ensure_ascii=False) + '\n')
    try:
        card = json.loads((ROOT / '.well-known/mcp.json').read_text())
        (API / 'tools.json').write_text(json.dumps({
            'schema_version': SCHEMA, 'snapshot': manifest['snapshot'],
            'mcp_endpoint': card.get('transport', {}).get('url'),
            'server_card': 'https://mgifford.github.io/occ/.well-known/mcp.json',
            'server': card.get('serverInfo'), 'tools': card.get('tools', []),
            'note': 'Read-only public knowledge. Tool descriptions are duplicated from the canonical server card by build.'},
            indent=2, ensure_ascii=False) + '\n')
    except FileNotFoundError:
        pass
    def operation(summary):
        return {'get': {
            'summary': summary,
            'responses': {
                '200': {
                    'description': 'JSON document',
                    'content': {'application/json': {'schema': {'type': 'object'}}},
                }
            },
        }}

    endpoints = [
        ('/api/summary.json', 'Collection counts and knowledge manifest'),
        ('/api/journeys.json', 'Design-scenario journeys'),
        ('/api/research.json', 'Patient-experience research records with limits'),
        ('/api/requirements.json', 'OCC requirements'),
        ('/api/gaps.json', 'Gap register'),
        ('/api/transitions.json', 'Transition patterns and migration research questions'),
        ('/api/governance.json', 'Patient-centred governance principles, standards assessments, lifecycle events and research questions'),
        ('/api/research-programme.json', 'Proposed research agenda, working-paper metadata, cited references and methods'),
        ('/data/research-programme.json', 'Canonical research programme data: 20 questions, 6 publication records, 53 contextual references and 3 methods documents'),
        ('/api/organizations.json', 'Organizations associated with software records'),
        ('/api/related.json', 'Knowledge graph nodes and typed edges'),
        ('/api/software.json', 'Software records and evidence-backed capabilities'),
        ('/api/software-technical.json', 'Bounded Technical Profile observations'),
        ('/api/technologies.json', 'Detected technology identifiers and software membership'),
        ('/api/collection-status.json', 'Coverage and collection state for the health, technical and repository datasets'),
        ('/api/community-health-v2-preview.json', 'V2 evidence dimensions; no composite score is published'),
        ('/api/who-dpi-h.json', 'WHO/ITU DPI-H alignment: goals, candidate component mappings, Appendix C review register and source observations'),
        ('/api/search-index.json', 'Documents and vocabulary for client-side lexical search'),
        ('/api/tools.json', 'MCP endpoint and canonical tool descriptions'),
        ('/api/knowledge.json', 'Complete knowledge documents, graph and vocabulary bundle'),
        ('/data/transitions.json', 'Transition principles, pattern library, planner rules, assurance and procurement guidance'),
        ('/data/governance.json', 'Patient-centred governance principles, standards assessments, authorization model and procurement acceptance evidence'),
        ('/data/software-health.json', 'Community Health snapshot with coverage and provenance'),
        ('/data/dpg-status.json', 'Digital Public Good registry match status'),
        ('/data/ohs-status.json', 'Open Health Stack Foundation status and flags'),
        ('/api/search', 'Dynamic search served by the Worker; q, kind and limit parameters'),
    ]
    (API / 'openapi.json').write_text(json.dumps({
        'openapi': '3.1.0',
        'info': {'title': 'OCC knowledge API', 'version': SCHEMA,
                 'description': 'Static, read-only knowledge endpoints. The dynamic search endpoint is served by the OCC MCP Worker.'},
        'servers': [{'url': 'https://mgifford.github.io/occ'}, {'url': 'https://occ-mcp.mike-gifford.workers.dev'}],
        'paths': {path: operation(summary) for path, summary in endpoints},
    }, indent=2, ensure_ascii=False) + '\n')
    print(f'Knowledge: {len(docs)} documents, {len(edges)} relationships, {len(missing)} orphaned references.')
    return manifest

if __name__ == '__main__':
    build_knowledge()
