#!/usr/bin/env python3
"""Generate a dependency-free static website from reviewed editorial content and JSON."""
from pathlib import Path
import json
from html import escape as e, unescape as unescape_html
from glossary import define_first_use, render_glossary
from links import SPRITE, add_source_links, host_name, mark_external
import re
from knowledge import build_knowledge, public_research
from repository_inventory import build as build_repository_inventory
from govstack_mappings import upstream_changes_by_mapping
from govstack_procurement import upstream_warning
from transition_planner import build_plan as build_transition_plan

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = json.loads((ROOT/'data/blocks.json').read_text())
SOFTWARE = json.loads((ROOT/'data/software.json').read_text())
WHO_COMPONENTS = json.loads((ROOT/'data/who-dpi-h.json').read_text())
BLOCKS_BY_ID = {b['id']: b for b in BLOCKS}
SOFTWARE_BY_ID = {s['id']: s for s in SOFTWARE}
ROLE_BY_KIND = {
    'clinical-data-repository': 'infrastructure', 'fhir-server': 'infrastructure',
    'terminology-service': 'infrastructure', 'identity-provider': 'infrastructure',
    'authorization-engine': 'infrastructure', 'workflow-engine': 'infrastructure',
    'registry': 'infrastructure', 'infrastructure': 'infrastructure', 'server': 'infrastructure',
    'application': 'application',
    'library': 'tooling', 'adapter': 'tooling', 'tooling': 'tooling',
    'ai-runtime': 'tooling', 'analysis-tool': 'tooling',
    'clinical-modelling-asset': 'specification', 'specification-resource': 'specification',
    'educational-reference': 'reference',
}
WHO_BY_ID = {w['id']: w for w in WHO_COMPONENTS}
WHO_GOALS_DOC = json.loads((ROOT/'data/who-dpi-h-goals.json').read_text())
WHO_GOALS = WHO_GOALS_DOC['goals']
WHO_GOAL_BY_ID = {g['id']: g for g in WHO_GOALS}
WHO_REVIEW_DOC = json.loads((ROOT/'data/who-dpi-h-review.json').read_text())
WHO_REVIEW_BY_COMPONENT = {i['component_id']: i for i in WHO_REVIEW_DOC['items']}
WHO_SOURCES_DOC = json.loads((ROOT/'data/who-dpi-h-sources.json').read_text())
WHO_SOURCE_BY_ID = {x['id']: x for x in WHO_SOURCES_DOC['sources']}
WHO_ADJUDICATION_DOC = json.loads((ROOT/'data/who-dpi-h-adjudication.json').read_text())
WHO_ADJUDICATION = WHO_ADJUDICATION_DOC['decisions']
GOVSTACK_SOURCES_DOC = json.loads((ROOT/'data/govstack-sources.json').read_text())
GOVSTACK_SOURCES = GOVSTACK_SOURCES_DOC['sources']
GOVSTACK_SOURCES_BY_ID = {s['id']: s for s in GOVSTACK_SOURCES}
GOVSTACK_MAPPINGS_DOC = json.loads((ROOT/'data/govstack-mappings.json').read_text())
GOVSTACK_MAPPINGS = GOVSTACK_MAPPINGS_DOC['items']
GOVSTACK_PROCUREMENT_DOC = json.loads((ROOT/'data/govstack-procurement.json').read_text())
GOVSTACK_PROCUREMENT = GOVSTACK_PROCUREMENT_DOC['items']
WHO_LAYERS = [('foundational-shared-data', 'Foundational shared data'), ('business-services', 'Business services')]
REQUIREMENTS = json.loads((ROOT/'data/requirements.json').read_text())['items']
ASSESSMENTS = json.loads((ROOT/'data/assessments.json').read_text())['items']
ASSESSMENT_TRIAGE_DOC = json.loads((ROOT/'data/assessment-triage.json').read_text())
ASSESSMENT_TRIAGE = {x['software_id']: x for x in ASSESSMENT_TRIAGE_DOC['items']}
ASSESSMENT_TRACKS = {x['id']: x for x in ASSESSMENT_TRIAGE_DOC['tracks']}
ASSESSMENTS_BY_SOFTWARE = {}
for _assessment in ASSESSMENTS:
    ASSESSMENTS_BY_SOFTWARE.setdefault(_assessment['software_id'], []).append(_assessment)
ASSESSMENT_QUEUE_LABELS = {
    'first-wave': 'in the first wave',
    'queued': 'queued',
    'waiting-on-requirements': 'waiting on OCC requirements',
}
ASSESSMENT_RESULT_LABELS = {
    'pass': 'pass',
    'fail': 'fail',
    'partial': 'partial',
    'not-tested': 'not tested',
    'not-applicable': 'not applicable',
    'inconclusive': 'inconclusive',
}
ASSESSMENT_TYPE_LABELS = {
    'proposed-test': 'proposed test',
    'api-test': 'API test',
    'automated-test': 'automated test',
    'manual-technical-review': 'manual technical review',
    'independent-conformance-testing': 'independent conformance testing',
}
ASSESSMENT_KIT_LINKS = {
    'occ-lhr-r001': ('docs/assurance/occ-lhr-r001-test-kit.md', 'Open the LHR test kit'),
    'occ-exchange-r001': ('docs/assurance/occ-exchange-r001-test-kit.md', 'Open the exchange test kit'),
    'occ-registry-r001': ('docs/assurance/occ-registry-r001-test-kit.md', 'Open the registry test kit'),
    'occ-terminology-r002': ('docs/assurance/occ-terminology-r002-test-kit.md', 'Open the terminology test kit'),
    'occ-information-mediator-r001': ('docs/assurance/occ-information-mediator-r001-test-kit.md', 'Open the mediator test kit'),
}


def assessment_result_label(assessment):
    return ASSESSMENT_RESULT_LABELS.get(
        assessment.get('result'), assessment.get('result', 'unknown'))


def assessment_type_label(assessment):
    return ASSESSMENT_TYPE_LABELS.get(
        assessment.get('assessment_type'),
        (assessment.get('assessment_type') or 'assessment').replace('-', ' '))


def assessment_result_summary():
    counts = {}
    for assessment in ASSESSMENTS:
        result = assessment.get('result', 'unknown')
        counts[result] = counts.get(result, 0) + 1
    order = ['pass', 'partial', 'fail', 'inconclusive', 'not-tested', 'not-applicable']
    return ', '.join(
        f'{counts[result]} {ASSESSMENT_RESULT_LABELS.get(result, result)}'
        for result in order if result in counts) or 'no results'


HEALTH_DOC = json.loads((ROOT/'data/software-health.json').read_text())
HEALTH = HEALTH_DOC['items']
HEALTH_BY_ID = {h['software_id']: h for h in HEALTH}
DPG = json.loads((ROOT/'data/dpg-status.json').read_text())
DPG_BY_ID = {d['software_id']: d for d in DPG['items']}
OHS = json.loads((ROOT/'data/ohs-status.json').read_text())
OHS_BY_ID = {o['software_id']: o for o in OHS['items']}
OHS_PILLARS = {p['id']: p['name'] for p in OHS['pillars']}
GLOSSARY = json.loads((ROOT/'data/glossary.json').read_text())
# Records that group several foundation tools, each in its own repository: {software_id: (tools, repositories)}.
OHS_GROUPED = {}
for _tool in OHS.get('foundation_tools', []):
    for _sid in _tool.get('in_catalogue', []):
        _tools, _repos = OHS_GROUPED.setdefault(_sid, (set(), set()))
        _tools.add(_tool['name'])
        _repos.update(_tool.get('repositories', []))
OHS_GROUPED = {k: (len(t), len(r)) for k, (t, r) in OHS_GROUPED.items() if len(t) > 1}
RESEARCH = json.loads((ROOT/'data/research.json').read_text())['items']
RESEARCH_BY_ID = {r['id']: r for r in RESEARCH}


REQUIREMENTS_BY_BLOCK = {}
for _r in REQUIREMENTS:
    REQUIREMENTS_BY_BLOCK.setdefault(_r['block_id'], []).append(_r)
GAPS = json.loads((ROOT/'data/gaps.json').read_text())
TRANSITIONS = json.loads((ROOT/'data/transitions.json').read_text())
TRANSITION_PATTERNS = {p['id']: p for p in TRANSITIONS['patterns']}
TRANSITION_PACKAGES = {p['id']: p for p in TRANSITIONS['procurement_packages']}
TRANSITION_RQ = {r['id']: r for r in TRANSITIONS['research_questions']}
GOVERNANCE = json.loads((ROOT/'data/governance.json').read_text())
GOVERNANCE_PRINCIPLES = {p['id']: p for p in GOVERNANCE['principles']}
GOVERNANCE_STANDARDS = {x['id']: x for x in GOVERNANCE['standards']}
GOVERNANCE_OLN = {x['id']: x for x in GOVERNANCE['related_oln']}
GOVERNANCE_RQ = {x['id']: x for x in GOVERNANCE['research_questions']}
REQUIREMENTS_BY_ID = {r['id']: r for r in REQUIREMENTS}
RESEARCH_PROGRAMME = json.loads((ROOT/'data/research-programme.json').read_text())
RESEARCH_QUESTIONS = {q['id']: q for q in RESEARCH_PROGRAMME['questions']}
RESEARCH_PUBLICATIONS = {pub['id']: pub for pub in RESEARCH_PROGRAMME['publications']}
RESEARCH_REFERENCES = {ref['id']: ref for ref in RESEARCH_PROGRAMME['references']}
RESEARCH_METHODS = {m['id']: m for m in RESEARCH_PROGRAMME['methods']}
NAVIGATION = [
    {
        'id': 'understand',
        'label': 'Understand OCC',
        'children': [
            {'label': 'What is OCC?', 'path': 'index.html'},
            {'label': 'Patient journeys', 'path': 'journeys.html', 'section_prefixes': ('journeys/',)},
            {'label': 'Glossary', 'path': 'glossary.html'},
            {'label': 'Community', 'path': 'community.html'},
        ],
    },
    {'id': 'get-started', 'label': 'Get started', 'path': 'adoption.html'},
    {
        'id': 'architecture',
        'label': 'Architecture',
        'children': [
            {'label': 'Architecture overview', 'path': 'architecture.html', 'related_pages': ('compare.html',)},
            {'label': 'Building blocks', 'path': 'building-blocks.html', 'related_pages': ('requirements.html',)},
            {'label': 'WHO health infrastructure alignment', 'path': 'who-dpi-h.html'},
        ],
    },
    {
        'id': 'software-tools',
        'label': 'Software & tools',
        'children': [
            {'label': 'Software catalogue', 'path': 'software.html'},
            {'label': 'Software organizations', 'path': 'organizations.html'},
            {'label': 'Explore scenarios', 'path': 'sandbox.html'},
        ],
    },
    {
        'id': 'research-evidence',
        'label': 'Research & evidence',
        'children': [
            {'label': 'Research questions and evidence', 'path': 'research.html'},
            {'label': 'Assurance and evidence', 'path': 'assurance.html'},
            {'label': 'Gaps and opportunities', 'path': 'gaps.html'},
        ],
    },
    {'id': 'search', 'label': 'Search', 'path': 'search.html', 'search': True},
]
ISSUES = 'https://github.com/mgifford/occ/issues'
SITE = 'https://mgifford.github.io/occ/'
SITE_NAME = 'Open Care Commons'
WHO = 'https://worldhealthorganization.github.io/smart-ra/en/dpi-h-ra/'
GOV = 'https://specs.govstack.global/architecture'
OPEN = 'https://specifications.openehr.org/'
FHIR = 'https://hl7.org/fhir/'
SNOMED = 'https://www.snomed.org/'
FOUNDATION = {
    'clinical_information': {'standard': 'openEHR', 'role': 'required OCC clinical foundation',
                             'replace_standard': False, 'implementation_choice': True,
                             'source': 'https://specifications.openehr.org/'},
    'exchange': {'standard': 'HL7 FHIR',
                 'role': 'complementary health information exchange and application integration',
                 'source': 'https://hl7.org/fhir/'},
    'clinical_terminology': {'standard': 'SNOMED CT',
                             'role': 'complementary clinical terminology and bindings; other code systems as required',
                             'source': 'https://www.snomed.org/', 'licensing': 'https://www.snomed.org/get-snomed'},
}

# Consolidated export is generated here so canonical records and the published
# data/catalogue.json cannot drift apart.
(ROOT/'data/catalogue.json').write_text(json.dumps({
    'schema_version': '1.0.0',
    'status': 'draft',
    'reviewed': '2026-12-04',
    'evidence_note': f'Assessment records: {assessment_result_summary()}. Recorded pass and partial results are local automated API tests, not independent verification. External specifications and assessments are referenced, not reproduced.',
    'foundation': FOUNDATION,
    'counts': {
        'blocks': len(BLOCKS),
        'govstack_blocks': sum(1 for b in BLOCKS if b['id'].startswith('govstack-')
                               and b['kind'] == 'building-block' and b['classification'] != 'research'),
        'who_components': len(WHO_COMPONENTS),
        'software': len(SOFTWARE),
        'assessments': len(json.loads((ROOT/'data/assessments.json').read_text()).get('items', [])),
        'requirements': len(REQUIREMENTS),
        'research': len(RESEARCH),
    },
    'blocks': BLOCKS,
    'requirements': REQUIREMENTS,
    'research': [public_research(r) for r in RESEARCH],
    'assessments': ASSESSMENTS,
    'assessment_triage': ASSESSMENT_TRIAGE_DOC,
    'software': SOFTWARE,
    'who_components': WHO_COMPONENTS,
    'who_goals': json.loads((ROOT/'data/who-dpi-h-goals.json').read_text())['goals'],
    'who_review': json.loads((ROOT/'data/who-dpi-h-review.json').read_text()),
    'who_adjudication': json.loads((ROOT/'data/who-dpi-h-adjudication.json').read_text()),
    'govstack_sources': GOVSTACK_SOURCES_DOC,
    'govstack_mappings': GOVSTACK_MAPPINGS_DOC,
    'govstack_procurement': GOVSTACK_PROCUREMENT_DOC,
}, indent=2, ensure_ascii=False) + '\n')

build_repository_inventory()
build_knowledge()
REPOSITORY_INVENTORY = json.loads((ROOT/'data/software-repositories.json').read_text())
REPOSITORY_BY_SOFTWARE = {x['software_id']: x for x in REPOSITORY_INVENTORY['software']}
REPOSITORY_BY_ID = {x['id']: x for x in REPOSITORY_INVENTORY['repositories']}
TECHNICAL = json.loads((ROOT/'data/software-technical.json').read_text())
TECHNICAL_BY_ID = {x['software_id']: x for x in TECHNICAL['items']}


ORGANIZATIONS = json.loads((ROOT/'data/organizations.json').read_text())
ORGANIZATION_BY_ID = {o['id']: o for o in ORGANIZATIONS['items']}
MATURITY_LABELS = {
    'not-assessed': 'Not assessed',
    'individual-experimentation': 'Individual experimentation',
    'organizational-experimentation': 'Organizational experimentation',
    'developing-shared-software': 'Developing shared software',
    'established-production-software': 'Established production software',
    'sustainable-shared-infrastructure': 'Sustainable shared infrastructure',
}
MATURITY_STATUS_LABELS = {
    'not-assessed': 'Not assessed', 'insufficient-evidence': 'Insufficient evidence',
    'provisional': 'Provisional assessment', 'reviewed': 'Reviewed assessment', 'stale': 'Stale assessment',
}
LIFECYCLE_LABELS = {
    'active': 'Active', 'maintenance-mode': 'Maintenance mode', 'dormant': 'Dormant',
    'discontinued': 'Discontinued', 'archived': 'Archived', 'superseded': 'Superseded', 'unknown': 'Unknown',
}
ORG_ROLE_LABELS = {
    'originator': 'originator', 'maintainer': 'maintainer', 'governor': 'governor', 'sponsor': 'sponsor',
    'funder': 'funder', 'copyright-holder': 'copyright holder', 'participant': 'participating organization',
    'distributor': 'distributor',
}
ORG_ROLE_ORDER = ['originator', 'maintainer', 'governor', 'sponsor', 'funder', 'copyright-holder',
                  'participant', 'distributor']
RELATED_LABELS = {
    'candidate-alternative-to': 'candidate alternative to',
    'integrates-with': 'integrates with', 'tested-with': 'tested with', 'depends-on': 'depends on',
    'shares-capability-with': 'shares a capability with', 'transforms-to': 'transforms to',
    'derived-from': 'derived from', 'supersedes': 'supersedes', 'complements': 'complements',
    'shares-standard': 'shares a standard with',
}


def slug_text(value):
    return re.sub(r'[^a-z0-9]+', '-', str(value).lower()).strip('-')


def organization_refs(software):
    return software.get('organizations') or []


def technology_ids(software_id, category=None):
    profile = TECHNICAL_BY_ID.get(software_id) or {}
    items = [t for t in (profile.get('technologies') or []) if not category or t.get('category') == category]
    return sorted({t.get('id') for t in items if t.get('id')})


def software_related(software):
    """Labelled related software: explicit relationships plus shared attributes.

    A shared language, organization or standard is never presented as a verified
    integration. Explicit relationships rank first.
    """
    results = {}

    def add(target, reason):
        if not target or target == software['id'] or target not in SOFTWARE_BY_ID:
            return
        bucket = results.setdefault(target, [])
        if reason not in bucket:
            bucket.append(reason)

    for rel in software.get('related_software') or []:
        label = RELATED_LABELS.get(rel.get('relationship'), rel.get('relationship') or 'related')
        add(rel.get('software_id'), f"{label} ({rel.get('basis', 'explicit')})")
    for other in SOFTWARE:
        for rel in other.get('related_software') or []:
            if rel.get('software_id') == software['id']:
                label = RELATED_LABELS.get(rel.get('relationship'), rel.get('relationship') or 'related')
                add(other['id'], f"{label}, listed on {other['name']} ({rel.get('basis', 'explicit')})")
        if other['id'] == software['id']:
            continue
        own_orgs = {o.get('organization_id') for o in organization_refs(software)}
        if own_orgs & {o.get('organization_id') for o in organization_refs(other)}:
            add(other['id'], 'shared organization')
        own_blocks = {i.get('block_id') for i in software.get('implementations') or []}
        if own_blocks & {i.get('block_id') for i in other.get('implementations') or []}:
            add(other['id'], 'supports the same building block')
        own_std = {x.get('name') for x in software.get('standards') or [] if x.get('name')}
        if own_std & {x.get('name') for x in other.get('standards') or []}:
            add(other['id'], 'shares a standard')
        own_caps = {c.get('label') for c in software.get('capabilities') or []}
        if own_caps & {c.get('label') for c in other.get('capabilities') or []}:
            add(other['id'], 'shares a capability')
        if set(technology_ids(software['id'], 'language')) & set(technology_ids(other['id'], 'language')):
            add(other['id'], 'uses a shared language')

    def rank(pair):
        target, reasons = pair
        joined = ' '.join(reasons)
        if '(explicit)' in joined or '(inferred)' in joined:
            best = 0
        elif 'shared organization' in joined:
            best = 1
        elif 'supports the same building block' in joined:
            best = 2
        elif 'shares a standard' in joined:
            best = 3
        elif 'shares a capability' in joined:
            best = 4
        else:
            best = 5
        return (best, -len(reasons), SOFTWARE_BY_ID[target]['name'].lower())

    return sorted(results.items(), key=rank)[:8]


def software_maturity_html(software):
    maturity = software.get('maturity')
    if not maturity:
        return '<p class="small">Maturity: not assessed. Community Health is a separate signal.</p>'
    stage = MATURITY_LABELS.get(maturity.get('stage'), maturity.get('stage'))
    status = MATURITY_STATUS_LABELS.get(maturity.get('assessment_status'), maturity.get('assessment_status'))
    assessed = maturity.get('assessed_at')
    limitations = ''.join(f'<li>{e(x)}</li>' for x in maturity.get('limitations') or [])
    advancement = ''.join(f'<li>{e(x)}</li>' for x in maturity.get('advancement_opportunities') or [])
    criteria = ''.join(f'<li>{e(x)}</li>' for x in maturity.get('advancement_criteria') or [])
    html = (f'<div class="maturity"><p class="software-metadata"><strong>Maturity:</strong> {e(stage)} '
            f'<small>({e(status)}{", assessed " + e(assessed) if assessed else ""})</small></p>'
            f'<p class="small">{e(maturity.get("rationale", ""))}</p>')
    if limitations:
        html += f'<h4>Maturity limitations</h4><ul class="candidates">{limitations}</ul>'
    if advancement or criteria:
        html += '<h4>What would support advancement</h4><ul class="candidates">' + advancement + criteria + '</ul>'
    return html + '</div>'


def software_organizations_html(software):
    refs = organization_refs(software)
    if not refs:
        return ''
    parts = []
    for ref in refs:
        oid = ref.get('organization_id')
        name = ORGANIZATION_BY_ID.get(oid, {}).get('name', oid)
        roles = ', '.join(ORG_ROLE_LABELS.get(r, r) for r in ref.get('roles') or [])
        parts.append(f'{link("organizations.html#" + oid, name)} <small>({e(roles)})</small>')
    return '<p class="software-metadata"><strong>Organizations:</strong> ' + ' · '.join(parts) + '</p>'


def software_related_html(software):
    pairs = software_related(software)
    if not pairs:
        return ''
    items = ''.join(
        f'<li>{link("software.html#" + target, SOFTWARE_BY_ID[target]["name"])} '
        f'<small>— {e("; ".join(reasons))}</small></li>'
        for target, reasons in pairs)
    return f'<h4>Related software</h4><ul class="candidates">{items}</ul>'

def hidden(text): return f'<span class="sr-only">{e(text)}</span>'
def link(url, text): return f'<a href="{e(url,quote=True)}">{e(text)}</a>'
def reltime(value):
    raw = str(value)[:10]
    return f'<time datetime="{e(raw,quote=True)}" title="{e(raw,quote=True)}" data-relative-date>{e(raw)}</time>'

def filter_tag(text, field, label, cls='neutral'):
    return (f'<button type="button" class="tag {cls} filter-tag" '
            f'data-filter-field="{e(field,quote=True)}" data-filter-value="{e(text,quote=True)}" '
            f'aria-label="Filter software by {e(label)}: {e(text)}" disabled>{e(text)}</button>')

def btn(url, text, secondary=False): return f'<a class="btn{" secondary" if secondary else ""}" href="{e(url,quote=True)}">{e(text)}</a>'
def block(title, sub='', cls=''): return f'<div class="diagram-block {cls}"><strong>{e(title)}</strong>{f"<span>{e(sub)}</span>" if sub else ""}</div>'
def arrow(): return '<div class="connector" aria-hidden="true">↕</div>'
def ul(items, cls='candidates'):
    return '<ul class="' + cls + '">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'

def card(title,body,idx=None,cls=''):
    return f'<article class="card {cls}">{f"<p class=card-index>{e(idx)}</p>" if idx else ""}<h3>{title}</h3>{body}</article>'
def grid(items,cls=''): return f'<div class="grid {cls}">{"".join(items)}</div>'
def slugify_heading(title):
    plain = unescape_html(re.sub(r'<[^>]+>', '', title))
    plain = re.sub(r'[^a-z0-9]+', '-', plain.lower()).strip('-')
    return plain

def add_h3_permalinks(body):
    used = set(re.findall(r'\bid="([^"]+)"', body))
    def repl(match):
        attrs, inner = match.group(1), match.group(2)
        plain = unescape_html(re.sub(r'<[^>]+>', '', inner)).strip()
        if not plain:
            return match.group(0)
        existing = re.search(r'\bid="([^"]+)"', attrs)
        if existing:
            hid = existing.group(1)
        else:
            base = slugify_heading(inner)[:80].strip('-') or 'section'
            hid = base
            n = 2
            while hid in used:
                hid = f'{base}-{n}'; n += 1
            used.add(hid)
            attrs += f' id="{e(hid, quote=True)}"'
        label = plain if len(plain) <= 100 else plain[:97].rstrip() + '…'
        # A card title sits inside an <article id="...">. Keep the generated
        # heading id as a legacy target, but point the permalink at the article's
        # stable record id so new links do not acquire a "-2" suffix.
        target = hid
        if re.search(r'class="[^"]*\bcard-title\b', attrs):
            article = None
            for article_match in re.finditer(r'<article\b[^>]*\bid="([^"]+)"', body[:match.start()]):
                article = article_match.group(1)
            if article:
                target = article
        return (f'<div class="heading-row heading-row-h3"><h3{attrs}>{inner}</h3>'
                f'<a class="heading-permalink heading-permalink-h3" data-pagefind-ignore href="#{e(target, quote=True)}">'
                f'<span aria-hidden="true">#</span><span class="sr-only">Permalink to {e(label)}</span></a></div>')
    return re.sub(r'<h3([^>]*)>(.*?)</h3>', repl, body, flags=re.S)

def section(title, body, intro='', cls='', ident=''):
    section_id = ident or (slugify_heading(title) if title else '')
    heading = ''
    if title:
        permalink = ''
        if section_id:
            label = re.sub(r'<[^>]+>', '', title)
            permalink = (f'<a class="heading-permalink" data-pagefind-ignore href="#{e(section_id, quote=True)}">'
                         f'<span aria-hidden="true">#</span><span class="sr-only">Permalink to {e(label)}</span></a>')
        heading = f'<div class="heading-row"><h2>{title}</h2>{permalink}</div>'
    return f'<section class="section {cls}" {f"id={e(section_id, quote=True)}" if section_id else ""}><div class="wrap">{heading}{f"<p class=section-intro>{intro}</p>" if intro else ""}{body}</div></section>'


def section_navigation_items(sections_html):
    """Return the generated top-level section ids and visible h2 labels in order."""
    starts = list(re.finditer(
        r'<section\b[^>]*\bid=(?:"([^"]+)"|\'([^\']+)\'|([^\s>]+))[^>]*>',
        sections_html, re.S,
    ))
    items = []
    for index, match in enumerate(starts):
        end = starts[index + 1].start() if index + 1 < len(starts) else len(sections_html)
        heading = re.search(r'<h2\b[^>]*>(.*?)</h2>', sections_html[match.end():end], re.S)
        if not heading:
            raise ValueError('Every top-level section in the page contents needs an h2')
        label = unescape_html(re.sub(r'<[^>]+>', '', heading.group(1))).strip()
        ident = next(group for group in match.groups() if group)
        items.append({'id': ident, 'label': label})
    if len({item['id'] for item in items}) != len(items):
        raise ValueError('Page contents section ids must be unique')
    return items


def render_section_links(items):
    return ''.join(
        f'<li{" data-pagefind-ignore" if item.get("pagefind_ignore") else ""}>'
        f'<a href="#{e(item["id"], quote=True)}">{e(item["label"])}</a></li>'
        for item in items
    )


def render_page_contents(contents_id, primary_links, topic_links, sections):
    """Render a progressively enhanced, native-disclosure page contents landmark."""
    section_ids = {item['id'] for item in sections}
    for item in [*primary_links, *topic_links]:
        if item['id'] not in section_ids:
            raise ValueError(f'Page contents shortcut target is not a major section: {item["id"]}')
    primary = render_section_links(primary_links)
    topics = render_section_links(topic_links)
    all_sections = render_section_links(sections)
    return (
        f'<nav class="page-contents" id="{e(contents_id, quote=True)}" '
        'aria-label="On this page">'
        '<p class="page-contents-title" data-pagefind-ignore>On this page</p>'
        f'<ul class="page-contents-primary">{primary}</ul>'
        '<details class="page-contents-details">'
        '<summary data-pagefind-ignore>More topics and all sections</summary>'
        f'<ul class="page-contents-topics">{topics}</ul>'
        '<p class="page-contents-label" data-pagefind-ignore>All sections</p>'
        f'<ul class="page-contents-all" data-pagefind-ignore>{all_sections}</ul>'
        '</details></nav>'
    )


def related_guidance(title, links, guidance_id):
    """Render a small contextual navigation aside for a natural decision point."""
    items = ''.join(f'<li>{link(href, label)}</li>' for href, label in links)
    return (
        f'<aside class="related-guidance" aria-labelledby="{e(guidance_id, quote=True)}" '
        'data-pagefind-ignore>'
        f'<p class="related-guidance-title" id="{e(guidance_id, quote=True)}">{e(title)}</p>'
        f'<ul>{items}</ul></aside>'
    )


def append_section_guidance(section_html, guidance):
    marker = '</div></section>'
    if section_html.count(marker) != 1:
        raise ValueError('Expected exactly one section closing marker')
    return section_html.replace(marker, f'{guidance}{marker}')
RESEARCH_RETRIEVAL_LABELS = {
    'read': 'Full text or page read',
    'abstract-only': 'Abstract or metadata only',
    'blocked': 'Source not accessible',
    'not-attempted': 'Not attempted',
}
RESEARCH_REVIEW_LABELS = {
    'proposed': 'Proposed — not formally approved',
    'reviewed': 'Reviewed interpretation',
}

def research_card(record):
    r = public_research(record)
    refs = []
    for b in r.get('blocks', []):
        if b in BLOCKS_BY_ID:
            refs.append(link('building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']))
    for rid in r.get('requirements', []):
        refs.append(link('assurance.html', rid))
    for gid in r.get('gaps', []):
        refs.append(link('gaps.html#' + gid, gid))
    retrieval = r.get('retrieval') or 'unknown'
    retrieval_label = RESEARCH_RETRIEVAL_LABELS.get(retrieval, retrieval)
    verified = r.get('verified_at') or 'not recorded'
    review_label = RESEARCH_REVIEW_LABELS.get(r.get('review_status'), r.get('review_status') or 'unknown')
    reviewer = r.get('reviewed_by') or 'not recorded'
    assistance = r.get('assisted_by') or []
    identifiers = []
    if r.get('doi'):
        identifiers.append('DOI ' + str(r['doi']))
    if r.get('pmid'):
        identifiers.append('PMID ' + str(r['pmid']))
    if r.get('pmcid'):
        identifiers.append('PMCID ' + str(r['pmcid']))
    identifier_text = '; '.join(identifiers) if identifiers else 'none recorded'
    details = ''
    if r.get('review_note'):
        details += '<h4>Verification note</h4><p>' + e(r['review_note']) + '</p>'
    details += '<h4>Research provenance</h4><ul>'
    details += f'<li><strong>Source access:</strong> {e(retrieval_label)}</li>'
    details += f'<li><strong>Source verification date:</strong> {e(verified)}</li>'
    details += f'<li><strong>Interpretation review:</strong> {e(review_label)}</li>'
    details += f'<li><strong>Accountable reviewer:</strong> {e(reviewer)}</li>'
    details += f'<li><strong>Reported identifiers:</strong> {e(identifier_text)}. Citation metadata checks do not establish that the source supports each claim.</li>'
    if assistance:
        details += '<li><strong>Recorded assistance:</strong><ul>' + ''.join(
            f'<li>{e(a.get("tool"))} / {e(a.get("model"))}: {e(a.get("role"))} ({e(a.get("at"))})</li>'
            for a in assistance) + '</ul></li>'
    else:
        details += '<li><strong>Recorded assistance:</strong> none recorded</li>'
    details += '</ul>'
    if r.get('quantitative'):
        details += '<h4>Reported figures</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in r['quantitative']) + '</ul>'
    elif record.get('quantitative'):
        details += '<p class="small">Reported figures are withheld from public summaries until interpretation review is recorded.</p>'
    details += '<h4>What it does not show</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in r.get('limitations', [])) + '</ul>'
    if r.get('counterevidence'):
        details += '<h4>Counterevidence or qualification</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in r['counterevidence']) + '</ul>'
    details += '<h4>OCC relevance</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in r.get('occ_relevance', [])) + '</ul>'
    if refs:
        details += '<p class="small">Related: ' + ' · '.join(refs) + '</p>'
    updated = f' · updated {e(r["updated"])}' if r.get('updated') else ''
    return (f'<article class="card research-card" id="research-{r["id"]}"><p class="small"><span class="tag neutral">Interpretation: {e(r["review_status"])}</span> {e(r["organization"])}</p>'
            f'<h3>{link(r["url"], r["title"])}</h3>'
            f'<p class="small">{e(r["authors"])} · {e(r["published"])}{updated}</p>'
            f'<p class="small"><strong>Source access:</strong> {e(retrieval_label)} · <strong>Source verification date:</strong> {e(verified)} · <strong>Interpretation review:</strong> {e(review_label)}</p>'
            f'<p>{e(r["methodology"])}. {e(r["geography"])}.</p>'
            + '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in r.get('findings', [])) + '</ul>'
            + f'<details><summary>Provenance, limits, figures and OCC relevance</summary>{details}</details></article>')

research_legend_html = (
    '<details class="research-legend"><summary>How to read source access, verification and interpretation status</summary>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Research provenance labels"><table><caption>Research provenance labels and what they do not establish</caption>'
    '<thead><tr><th scope="col">Label</th><th scope="col">What it records</th><th scope="col">What it does not establish</th></tr></thead><tbody>'
    '<tr><th scope="row">Source access (retrieval)</th><td>Whether the page, abstract or full text was read, was blocked or was not attempted.</td><td>Research quality or clinical validity.</td></tr>'
    '<tr><th scope="row">Source verification date</th><td>The date of the documented source verification activity.</td><td>A quality score, complete verification or clinical assurance.</td></tr>'
    '<tr><th scope="row">Interpretation review</th><td>Whether OCC has approved the research interpretation: proposed or reviewed, with a named accountable reviewer when reviewed.</td><td>That the source supports every claim, or that a reviewed interpretation is clinically valid.</td></tr>'
    '<tr><th scope="row">Citation metadata</th><td>Title, authors, journal, year and identifiers compared with PubMed, PMC or Crossref where available.</td><td>That the source supports the individual claims or that the study is high quality.</td></tr>'
    '<tr><th scope="row">Recorded assistance</th><td>Tools or models used in drafting, citation checking or source review, with roles and dates.</td><td>Independent human approval or accountability.</td></tr>'
    '<tr><th scope="row">Evidence limitations</th><td>What the source and the record do not show, including counterevidence or qualifications.</td><td>That the limitation has been resolved or that the evidence is universally applicable.</td></tr>'
    '</tbody></table></div>'
    '<p class="small">A successful build or test run is not clinical assurance. Figures are shown only after interpretation review; verification notes stay visible so readers can see what was checked. Proposed records may contain accurate findings without being formally approved.</p>'
    '</details>'
)


def figure(body,caption): return f'<figure class="diagram">{body}<figcaption>{caption}</figcaption></figure>'

ILLUSTRATION_META = {i['file']: i for i in json.loads((ROOT/'data/illustrations.json').read_text())}
def _svg_dims(name):
    head = (ROOT/'assets'/'illustrations'/name).read_text()[:512]
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', head)
    return m.group(1), m.group(2)
def illus_img(name, eager=False):
    meta = ILLUSTRATION_META[name]
    w, h = _svg_dims(name)
    load = '' if eager else ' loading="lazy" decoding="async"'
    stem = name[:-4]
    return (f'<img src="assets/illustrations/{name}" alt="{e(meta["alt"],quote=True)}" '
            f'width="{w}" height="{h}"{load} data-theme-default="assets/illustrations/{name}" '
            f'data-theme-light="assets/theme/{stem}-light.svg" data-theme-dark="assets/theme/{stem}-dark.svg">')
def illus(name, eager=False):
    """Commissioned SVG figure; alt, caption and text equivalent come from data/illustrations.json."""
    meta = ILLUSTRATION_META[name]
    return (f'<figure class="occ-illustration">{illus_img(name, eager)}'
            f'<figcaption>{e(meta["caption"])} <a href="assets/illustrations/{name}">Open the full-size diagram (SVG)</a></figcaption>'
            f'<details><summary>Text description of this diagram</summary><p>{e(meta["description"])}</p></details>'
            f'</figure>')
def alt_view(label, css_fig, note):
    """The older CSS flow diagram, kept as a secondary way to read the same concept."""
    return (f'<details class="alt-view"><summary>{label}</summary>'
            f'{css_fig}<p class="alt-note">{note} <a href="compare.html">Compare both views side by side</a>.</p></details>')
def compare_pair(svgname, css_fig, note):
    meta = ILLUSTRATION_META[svgname]
    return (f'<h2>{e(meta["title"])}</h2>'
            f'<div class="compare-pair">'
            f'<div class="compare-cell"><h3>Illustration</h3>{illus_img(svgname)}'
            f'<p class="compare-meta"><a href="assets/illustrations/{svgname}">Open the full-size illustration (SVG)</a></p></div>'
            f'<div class="compare-cell"><h3>Simplified flow diagram</h3>{css_fig}</div></div>'
            f'<p class="compare-note">{note}</p>')

def diagram(name, alt, caption, description):
    path = ROOT/'assets'/'diagrams'/name
    head = path.read_text()[:512]
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', head)
    w, h = m.group(1), m.group(2)
    stem = name[:-4]
    return (f'<figure class="occ-illustration"><img src="assets/diagrams/{name}" alt="{e(alt, quote=True)}" width="{w}" height="{h}" data-theme-default="assets/diagrams/{name}" data-theme-light="assets/theme/{stem}-light.svg" data-theme-dark="assets/theme/{stem}-dark.svg">'
            f'<figcaption>{e(caption)} <a href="assets/diagrams/{name}">Open the full-size diagram (SVG)</a></figcaption>'
            f'<details><summary>Text description of this diagram</summary><p>{e(description)}</p></details></figure>')

def callout(body,warning=False): return f'<div class="callout{" warning" if warning else ""}">{body}</div>'
def head(title,desc,label,base=''): return f'<div class="pagehead"><div class="wrap"><p class="crumb"><a href="{base}index.html">Home</a> / {e(label)}</p><p class="eyebrow">Open Care Commons / {e(label)}</p><h1>{e(title)}</h1><p class="lede">{desc}</p></div></div>'
THEME_BOOT = """<script>(function(){try{var m=localStorage.getItem('occ-theme')||'system';var d=m==='dark'||(m==='system'&&window.matchMedia('(prefers-color-scheme: dark)').matches);var r=document.documentElement;r.setAttribute('data-theme-mode',m);r.setAttribute('data-theme',d?'dark':'light');}catch(e){}})();</script>"""
THEME_SELECTOR = """<div id="theme-selector" role="group" aria-label="Colour theme" hidden>
<button type="button" class="theme-mode-btn" data-theme-value="system" aria-pressed="false">System</button>
<button type="button" class="theme-mode-btn" data-theme-value="light" aria-pressed="false">Light</button>
<button type="button" class="theme-mode-btn" data-theme-value="dark" aria-pressed="false">Dark</button>
</div>"""

def _navigation_current(item, file):
    if item.get('path') == file:
        return 'page'
    if any(file.startswith(prefix) for prefix in item.get('section_prefixes', ())):
        return 'true'
    if file in item.get('related_pages', ()):
        return 'related'
    return ''


def _navigation_context(file):
    """Return the page's relationship to a navigation destination.

    ``page`` is an exact destination, ``section`` is a page within a
    destination's section, and ``related`` is a subordinate page that is not
    itself a global-navigation destination. The relationship is data, not an
    invented ``aria-current="page"`` link.
    """
    for item in NAVIGATION:
        state = _navigation_current(item, file)
        if state:
            return {'kind': 'section' if state == 'true' else state, 'group': None, 'entry': item['id']}
        for child in item.get('children', ()):
            state = _navigation_current(child, file)
            if state:
                return {
                    'kind': 'section' if state == 'true' else state,
                    'group': item['id'],
                    'entry': child['path'],
                }
    return {'kind': 'none', 'group': None, 'entry': None}


def navigation_html(file, base):
    """Render the one structured navigation definition for the current page."""
    items = []
    search_item = None
    for item in NAVIGATION:
        if item.get('search'):
            search_item = item
            continue
        if item.get('children'):
            group_id = f'nav-group-{item["id"]}'
            links = []
            current_section = False
            related_section = False
            for child in item['children']:
                state = _navigation_current(child, file)
                current_section = current_section or state in ('page', 'true')
                related_section = related_section or state == 'related'
                aria = f' aria-current="{state}"' if state in ('page', 'true') else ''
                relation = ''
                if state == 'related':
                    relation = (' data-nav-relation="related" '
                                'aria-describedby="nav-related-page-note"')
                note = ''
                if state == 'related':
                    note = ('<span class="sr-only" id="nav-related-page-note">'
                            'This page is related to a main section, but it is not itself '
                            'a main navigation destination.</span>')
                links.append(
                    f'<li><a href="{base}{child["path"]}"{aria}{relation} '
                    f'data-nav-label="{e(child["label"], quote=True)}">{e(child["label"])}</a>{note}</li>'
                )
            if current_section:
                marker = ' <span class="sr-only">(current section)</span>'
            elif related_section:
                marker = ' <span class="sr-only">(related section)</span>'
            else:
                marker = ''
            group_classes = ['nav-group']
            if current_section or related_section:
                group_classes.append('nav-group--current')
            if related_section:
                group_classes.append('nav-group--related')
            group_class = ' '.join(group_classes)
            items.append(
                f'<li class="{group_class}">'
                f'<span class="nav-group-label">{e(item["label"])}{marker}</span>'
                f'<button type="button" class="nav-toggle" aria-expanded="false" '
                f'aria-controls="{group_id}" data-nav-label="{e(item["label"], quote=True)}" hidden>'
                f'{e(item["label"])}{marker}'
                f'<span class="nav-toggle-indicator" aria-hidden="true">▾</span></button>'
                f'<ul class="nav-submenu" id="{group_id}">{"".join(links)}</ul></li>'
            )
        else:
            state = _navigation_current(item, file)
            aria = f' aria-current="{state}"' if state else ''
            items.append(
                f'<li><a class="nav-top-link" href="{base}{item["path"]}"{aria} '
                f'data-nav-label="{e(item["label"], quote=True)}">{e(item["label"])}</a></li>'
            )
    if search_item is None:
        raise ValueError('NAVIGATION must contain one item with search=True')
    search_state = _navigation_current(search_item, file)
    search_aria = f' aria-current="{search_state}"' if search_state else ''
    return (
        '<div class="nav-controls">'
        '<button type="button" class="nav-menu-toggle" aria-expanded="false" '
        'aria-controls="primary-navigation" hidden>Menu</button>'
        f'<a class="nav-search" href="{base}{search_item["path"]}"{search_aria} '
        f'data-nav-label="{e(search_item["label"], quote=True)}">'
        f'{e(search_item["label"])}</a>'
        '</div>'
        '<ul class="nav-list" id="primary-navigation">' + ''.join(items) + '</ul>'
    )


def page(file,title,desc,body,js=False,extra_ld=None,indexable=True):
    base = '../' * file.count('/')
    body = define_first_use(body, base, GLOSSARY['entries'], skip=(file == 'glossary.html'))
    if file != 'glossary.html':
        body = add_source_links(body, GLOSSARY['entries'])
    body = add_h3_permalinks(body)
    body = re.sub(r'<div class="tablewrap">',
                  '<div class="tablewrap" tabindex="0" role="region" aria-label="Scrollable table">',
                  body)
    canonical = SITE if file == 'index.html' else SITE + file
    full_title = f'{title} | {SITE_NAME}' if title != SITE_NAME else title
    schema_type = 'WebSite' if file == 'index.html' else ('CollectionPage' if file in ('software.html', 'building-blocks.html', 'gaps.html', 'community.html') else 'WebPage')
    jsonld = {
        '@context': 'https://schema.org', '@type': schema_type,
        'name': full_title, 'description': desc, 'url': canonical,
        'inLanguage': 'en',
    }
    if schema_type != 'WebSite':
        jsonld['isPartOf'] = {'@type': 'WebSite', 'name': SITE_NAME, 'url': SITE}
    if extra_ld:
        jsonld.update(extra_ld)
    ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    og = (f'<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE_NAME}">'
          f'<meta property="og:title" content="{e(full_title, quote=True)}">'
          f'<meta property="og:description" content="{e(desc, quote=True)}">'
          f'<meta property="og:url" content="{e(canonical, quote=True)}">'
          '<meta property="og:image" content="https://mgifford.github.io/occ/brand/social.png"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Open Care Commons. Better connected care. Built around people’s needs."><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://mgifford.github.io/occ/brand/social.png"><meta name="twitter:image:alt" content="Open Care Commons. Better connected care. Built around people’s needs.">')
    nav=navigation_html(file, base)
    nav_context = _navigation_context(file)
    nav_context_attr = f' data-nav-context="{nav_context["kind"]}"'
    if nav_context['group']:
        nav_context_attr += f' data-nav-group="{nav_context["group"]}"'
    if nav_context['kind'] in ('section', 'related'):
        nav_context_attr += f' data-nav-parent="{nav_context["entry"]}"'
    footer=f'''<footer class="footer"><div class="wrap"><div class="grid"><div><h2>Open Care Commons</h2><p>Independent draft concept for person-centred, interoperable digital public infrastructure for health. Shared knowledge. Local authority. Continuing choice.</p><p>{link(ISSUES,'Discuss on GitHub')}</p></div><div><h3>Explore</h3><ul><li><a href="{base}building-blocks.html">Capability catalogue</a></li><li><a href="{base}search.html">Search the site</a></li><li><a href="{base}who-dpi-h.html">WHO DPI-H alignment</a></li><li><a href="{base}research.html">Research agenda</a></li><li><a href="{base}gaps.html">Open questions and gaps</a></li><li><a href="{base}requirements.html">Requirements register</a></li><li><a href="{base}adoption.html">Government implementation</a></li><li><a href="{base}community.html#sources">Research and references</a></li><li><a href="{base}glossary.html">Glossary and acronyms</a></li></ul></div><div><h3>Independent proposal</h3><p>An independent proposal. References to standards, software and organizations do not imply affiliation, endorsement or conformance.</p><p><a href="{base}data/catalogue.json">Catalogue JSON</a> · <a href="{base}data/gaps.json">Gap register JSON</a></p><p class="small">Code <a href="https://spdx.org/licenses/AGPL-3.0-only.html">AGPL-3.0</a> · Content <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></p></div></div><p class="bottom">Draft v0.3 · 4 December 2026 · Candidate examples are not procurement recommendations or clinical advice.</p></div></footer>'''
    main_attr = ' data-pagefind-body' if indexable else ''
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(desc,quote=True)}"><meta name="theme-color" content="#112f3b"><link rel="canonical" href="{e(canonical, quote=True)}">{og}<title>{e(full_title)}</title>{ld}<link rel="icon" href="https://mgifford.github.io/occ/brand/favicon.ico" sizes="any"><link rel="icon" href="https://mgifford.github.io/occ/brand/favicon-96.png" type="image/png" sizes="96x96"><link rel="icon" href="https://mgifford.github.io/occ/brand/favicon.svg" type="image/svg+xml" sizes="any"><link rel="apple-touch-icon" href="https://mgifford.github.io/occ/brand/apple-touch-icon.png" sizes="180x180"><link rel="license" href="https://creativecommons.org/licenses/by-sa/4.0/">{THEME_BOOT}<link rel="stylesheet" href="{base}assets/site.css"><script src="{base}assets/theme.js" defer></script><script src="{base}assets/navigation.js" defer></script>{ f'<script src="{base}assets/site.js" defer></script>' if js else ''}</head><body>{SPRITE}<a class="skip" href="#main-content">Skip to main content</a><div class="draftbar" role="region" aria-label="Draft notice"><div class="wrap"><span>DISCUSSION DRAFT · Not a product or certification</span>{link(ISSUES,'Feedback via GitHub issues')}</div></div><header class="masthead"><div class="wrap"><a class="brand" href="{base}index.html"><img src="{base}assets/mark.svg" width="40" height="40" alt=""><span>Open Care Commons<small>Care first. Choice always.</small></span></a><nav class="nav" aria-label="Main navigation"{nav_context_attr}>{nav}</nav>{THEME_SELECTOR}</div></header><main id="main-content" tabindex="-1"{main_attr}>{body}</main>{footer}</body></html>'''
    (ROOT/file).parent.mkdir(parents=True, exist_ok=True)
    head_html, sep, rest = html.partition('<body>')
    html = head_html + sep + mark_external(rest)
    (ROOT/file).write_text(html+'\n')

# Practical adoption entry points. These are illustrative, not evaluated deployments.
paths = [
    ('Extend your existing EHR', 'Keep the current system in service. Introduce one new clinical workflow, such as a community follow-up assessment, using approved openEHR templates and a new repository. Use authorized FHIR interfaces or an evaluated adapter to exchange the required information.', 'A useful new service without replacing the hospital EHR.', 'Agree the authoritative source for each record type, validate mappings and identity linkage, and preserve access to the existing clinical history.'),
    ('Start a new service', 'For a new clinic or care programme, deploy a small openEHR-backed clinical environment for a bounded patient journey. Reuse existing identity, terminology and scheduling services where they meet the requirements.', 'A focused clinical service that can grow without redesigning its record model.', 'Validate templates, clinical safety, access, accessibility, training and recovery before clinical use.'),
    ('Replace one dependency', 'Already using openEHR? Replace a clinical application, exchange adapter, terminology server or repository implementation independently. Keep the governed models, terminology bindings and relevant interface contracts.', 'More choice of implementation and support without a whole-system replacement.', 'Run version-specific conformance, semantic preservation and workflow tests. Exercise migration, rollback and operational handover as applicable.')
]
def path_cards(short=False):
    return grid([card(e(t),f'<p>{e(d)}</p><p><strong>Value:</strong> {e(v)}</p>'+('' if short else f'<p><strong>Before clinical use:</strong> {e(g)}</p>'),f'{i:02}') for i,(t,d,v,g) in enumerate(paths,1)])

# Patient-centred information governance (data/governance.json). Extends existing pages;
# no parallel governance page or schema is created.
def oln_links(ids):
    links = []
    for oid in ids or []:
        rec = GOVERNANCE_OLN.get(oid)
        if rec:
            links.append(link(rec['url'], rec['id']) + ' <small>(' + e(rec['verification']) + ')</small>')
        else:
            links.append(e(oid))
    return ' · '.join(links) if links else 'No linked OLN record.'


def governance_principle_card(p):
    ev = [
        f'{link(x["url"], x["title"])} <small>({e(x["source_type"])}; checked {e(x["checked_at"])}) — {e(x["limitation"])}</small>'
        for x in p['evidence']]
    blocks = ' · '.join(link('building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']) for b in p['related_blocks'] if b in BLOCKS_BY_ID) or 'None'
    reqs = ' · '.join(link('requirements.html#' + r, r) for r in p['related_requirements']) or 'None'
    journeys = ' · '.join(link('journeys.html#' + j, j) for j in p['related_journeys']) or 'None'
    questions = ' · '.join(link('gaps.html#grq-' + q, q) for q in p['unresolved_question_ids']) or 'None'
    return (
        f'<article class="card" id="principle-{e(p["id"])}">'
        f'<p class="small"><span class="tag neutral">Architectural principle</span> {e(p["id"])}</p>'
        f'<h3>{e(p["statement"])}</h3>'
        f'<p class="small"><strong>Implementation status:</strong> {e(p["implementation_status"])}</p>'
        '<details><summary>Evidence, limitations and related records</summary>'
        '<h4>Evidence</h4><ul class="candidates">' + ''.join(f'<li>{x}</li>' for x in ev) + '</ul>' +
        '<h4>Known limitations</h4>' + ul(p['limitations']) +
        f'<h4>Related OLN records</h4><p>{oln_links(p["related_oln"])}</p>'
        f'<h4>Related building blocks</h4><p>{blocks}</p>'
        f'<h4>Related requirements</h4><p>{reqs}</p>'
        f'<h4>Related journeys</h4><p>{journeys}</p>'
        f'<h4>Unresolved questions</h4><p>{questions}</p>'
        '<p class="small"><a href="data/governance.json">Governance evidence (JSON)</a></p>'
        '</details></article>')


governance_principles_html = section(
    'Patient-centred information governance',
    '<div class="prose"><p>These principles extend OCC\'s architecture. They are an independently testable proposal, not an internationally mandated solution and not a new universal consent standard. Information should follow the person throughout their lifetime; permission to access it should follow the person\'s current circumstances and legitimate care relationships.</p>'
    '<p>The evidence below is public standards, architecture and OLN records, with limits. OCC has not tested any combined authorization implementation. Related OLN records keep their own verification status.</p></div>'
    + grid([governance_principle_card(p) for p in GOVERNANCE['principles']], 'two')
    + '<p><a href="data/governance.json">Governance evidence and standards map (JSON)</a> · <a href="#authorization-model">Dynamic authorization model</a> · <a href="#authorization-lifecycle">Revocation limits</a></p>',
    'Continuity of information is not continuity of authorization. Retention of historical records is not a right to receive future records.',
    cls='white', ident='patient-governance')

continuity_diagram_html = section(
    'Information follows the person; permission follows current circumstances',
    figure(
        block('Longitudinal clinical information', 'openEHR record · versions · clinical authorship · provenance', 'shared') + arrow() +
        block('Current authorization decision', 'Care relationship · purpose · role · information scope · time · jurisdiction · legal authority · delegation', 'accent') + arrow() +
        block('Enforcement and accountability', 'Record service · exchange mediator · token and cache lifetime · audit · review', 'dark'),
        'A vertical flow from the longitudinal record to a current authorization decision to enforcement. The record is not a permission; the decision is not self-enforcing.')
    + figure(
        block('Former provider: historical records', 'May be retained because of law; retention does not create a subscription', 'dark') + arrow() +
        block('Information created after the relationship ends', 'No automatic access; a new care relationship or lawful basis is required', 'accent') + arrow() +
        block('New care team and current decision', 'Retrieve the relevant history under a new purpose, scope and period', 'shared'),
        'Retention of records a former provider authored is separate from access to information created elsewhere after the relationship ends.')
    + '<div class="prose"><p>A former provider may have a lawful duty to retain records it created. That duty does not entitle it to receive future records, query records created by unrelated providers, subscribe indefinitely to updates or reuse information for unrelated purposes. Previously disclosed information cannot always be recalled. Document those limits rather than promising complete technical control.</p>'
    '<h3>Four information categories</h3></div>'
    + grid([card(e(c['name']), f'<p>{e(c["description"])}</p><p><strong>Authorization:</strong> {e(c["authorization"])}</p><p><strong>Retention:</strong> {e(c["retention"])}</p><p><strong>Limit:</strong> {e(c["limitations"])}</p>') for c in GOVERNANCE['information_categories']], 'two'),
    'The same person, record and institution can have different rules for authored, disclosed, subsequently created and derived information.',
    cls='tinted', ident='information-continuity')

authorization_inputs_rows = ''.join(
    f'<tr><th scope="row">{e(x["name"])}</th><td>{e(x["description"])}</td></tr>' for x in GOVERNANCE['authorization_model']['decision_inputs'])
representation_rows = ''.join(
    f'<tr><th scope="row">{e(x["standard"])}</th><td>{e(x["can_express"])}</td><td>{e(x["cannot_express_or_enforce"])}</td></tr>'
    for x in GOVERNANCE['authorization_model']['representation_options'])
illustrative_policy_json = json.dumps(GOVERNANCE['authorization_model']['illustrative_policy'], indent=2, ensure_ascii=False)
authorization_model_html = section(
    'Dynamic authorization model',
    '<div class="prose"><p>' + e(GOVERNANCE['authorization_model']['summary']) + '</p>'
    '<p>An authorization decision should consider the following inputs. They are not a normative policy format.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Authorization decision inputs"><table><caption>Inputs to a clinical authorization decision</caption><thead><tr><th scope="col">Input</th><th scope="col">What it asks</th></tr></thead><tbody>'
    + authorization_inputs_rows + '</tbody></table></div>'
    '<div class="prose"><h3>Policy representation and policy enforcement are different</h3>'
    '<p>No single standard covers care-relationship verification, consent, delegation, legal authority, token lifetime, enforcement and audit. Combining FHIR Consent, SMART authorization, openEHR access controls and external policy engines is a design hypothesis; OCC has not shown that the combination produces consistent decisions.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Policy representation options"><table><caption>Existing standards and what they can and cannot do</caption><thead><tr><th scope="col">Standard</th><th scope="col">Can express</th><th scope="col">Does not express or enforce</th></tr></thead><tbody>'
    + representation_rows + '</tbody></table></div>'
    '<div class="prose"><h3>Conceptual example</h3><p>This synthetic example is illustrative, not a normative format and not an implemented policy.</p></div>'
    '<details><summary>Show the illustrative policy</summary><pre><code>' + e(illustrative_policy_json) + '</code></pre></details>'
    '<div class="prose"><h3>Enforcement architecture</h3></div>' + ul(GOVERNANCE['authorization_model']['enforcement_architecture'])
    + '<div class="prose"><h3>Limitations</h3></div>' + ul(GOVERNANCE['authorization_model']['limitations'])
    + '<p>' + link('docs/profiles/consent.md', 'Consent healthcare profile') + ' · ' + link('docs/profiles/identity.md', 'Identity profile') + ' · ' + link('data/governance.json', 'Authorization model (JSON)') + '</p>',
    'A recorded consent decision is not enforcement across independent systems. Verify current relationship, purpose, scope, time and authority, then test that access is actually denied.',
    cls='white', ident='authorization-model')

lifecycle_rows = ''.join(
    f'<tr id="event-{e(ev["id"])}"><th scope="row">{e(ev["event"])}</th><td>{e(ev["access_effect"])}</td><td>{e(ev["propagation"])}</td><td>{e(ev["evidence_required"])}</td></tr>'
    for ev in GOVERNANCE['lifecycle_events'])
revocation_rows = ''.join(
    f'<tr id="revocation-{e(rc["id"])}"><th scope="row">{e(rc["name"])}</th><td>{e(rc["proposed_maximum_delay"])}</td><td>{e(rc["risks"])}</td><td>' + ul(rc['compensating_controls'], 'candidates') + '</td></tr>'
    for rc in GOVERNANCE['revocation_classes'])
authorization_lifecycle_html = section(
    'Authorization lifecycle events and revocation limits',
    '<div class="prose"><p>Permissions change throughout a care relationship. The event list below extends OCC\'s existing consent and access requirements; it is not a protocol. Each event needs a decision, a propagation path, a test and an audit record.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Authorization lifecycle events"><table><caption>Lifecycle events, access effect, propagation and evidence</caption><thead><tr><th scope="col">Event</th><th scope="col">Effect on access</th><th scope="col">Propagation concerns</th><th scope="col">Evidence required</th></tr></thead><tbody>'
    + lifecycle_rows + '</tbody></table></div>'
    '<div class="prose"><h3>Maximum acceptable revocation delay</h3>'
    '<p>OCC does not imply that immediate revocation can be guaranteed across disconnected systems. The classes below are proposed evaluation targets, not standards. The offline and cache values are OCC proposals that require clinical, legal and operational review. Document the maximum acceptable delay for each use case, its risk and the compensating control.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Revocation delay classes"><table><caption>Revocation delay classes, risks and controls</caption><thead><tr><th scope="col">Class</th><th scope="col">Proposed bound</th><th scope="col">Risk</th><th scope="col">Compensating controls</th></tr></thead><tbody>'
    + revocation_rows + '</tbody></table></div>'
    '<div class="prose"><p>Cached decisions, long-lived tokens, subscriptions, queued transfers, offline devices, delayed synchronisation, exports, replicated records and derived datasets each need a documented answer. A copy already delivered or lawfully disclosed may not be recallable.</p></div>',
    'Revocation is a lifecycle and evidence problem, not a single setting. A bound that has not been tested is an assumption.',
    cls='tinted', ident='authorization-lifecycle')

standard_cards = []
for st in GOVERNANCE['standards']:
    sources = ' · '.join(link(src['url'], src['title']) for src in st['sources'])
    standard_cards.append(
        f'<article class="card" id="standard-{e(st["id"])}">'
        f'<p class="small"><span class="tag neutral">{e(st["category"])}</span> {e(st["id"])}</p>'
        f'<h3>{e(st["name"])}</h3><p>{e(st["intended_purpose"])}</p>'
        '<details><summary>Assessment: status, enforcement, revocation, gaps</summary>'
        f'<h4>Specification status</h4><p>{e(st["specification_status"])}</p>'
        f'<h4>Version checked</h4><p>{e(st["version_checked"])}</p>'
        f'<h4>Implementation maturity and OCC evidence</h4><p>{e(st["implementation_maturity"])}</p><p>{e(st["independent_implementation_evidence"])}</p>'
        f'<h4>Governance and licensing</h4><p>{e(st["governance_model"])} {e(st["licensing"])}</p>'
        f'<h4>Interoperability boundaries</h4><p>{e(st["interoperability_boundaries"])}</p>'
        f'<h4>Security and identity assumptions</h4><p>{e(st["security_assumptions"])} {e(st["identity_assumptions"])}</p>'
        f'<h4>Policy representation and enforcement</h4><p>{e(st["policy_representation"])} {e(st["policy_enforcement"])}</p>'
        f'<h4>Revocation and offline operation</h4><p>{e(st["revocation"])} {e(st["offline_limitations"])}</p>'
        f'<h4>Relationship to other standards</h4><p>{e(st["relationship_to_other_standards"])}</p>'
        f'<h4>Gaps</h4>' + ul(st['gaps']) +
        f'<h4>Sources (checked {e(st["checked_at"])})</h4><p>{sources}</p>'
        '</details></article>')

standards_evidence_html = section(
    'Standards assessment: authorization, credentials and longitudinal records',
    '<div class="prose"><p>Each standard was checked against a primary public source on 2026-12-16. This is a capability assessment, not a conformance test, legal opinion or procurement approval. No standard is added merely because it appears relevant; overlaps, complements and unresolved gaps are identified.</p>'
    '<p>FHIR Consent represents decisions but does not enforce them. SMART scopes restrict applications but do not encode care relationships. openEHR stores access settings but has no published formal shared access-control model. ODRL and verifiable credentials express policy and claims but do not enforce health law. No combination is proven until tested.</p></div>'
    + grid(standard_cards, 'two')
    + '<p><a href="data/governance.json">Standards evidence map (JSON)</a></p>',
    'A standard can represent a requirement without enforcing it. Keep specification status, implementation maturity and OCC evidence separate.',
    cls='tinted', ident='standards-evidence')

governance_evidence_rows = ''.join(
    f'<tr><th scope="row">{e(l["name"])}</th><td>{e(l["meaning"])}</td><td>{e(l["not_implied"])}</td></tr>'
    for l in GOVERNANCE['evidence_model']['levels'])
governance_trace_html = section(
    'Evidence traceability for patient-centred authorization',
    '<div class="prose"><p>OCC extends its existing assurance model. A support for a named standard is not a high maturity rating; the chain below keeps every link visible, including gaps.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Evidence levels"><table><caption>Evidence levels and what they do not imply</caption><thead><tr><th scope="col">Level</th><th scope="col">What it establishes</th><th scope="col">What it does not imply</th></tr></thead><tbody>'
    + governance_evidence_rows + '</tbody></table></div>'
    '<div class="prose"><h3>Traceability chain</h3><ol class="steps">'
    + ''.join(f'<li>{e(x)}</li>' for x in GOVERNANCE['evidence_model']['traceability_chain'])
    + '</ol><h3>States</h3><p>' + e(' · '.join(GOVERNANCE['evidence_model']['states'])) + '</p>'
    '<h3>Claims to avoid</h3>' + ul(GOVERNANCE['evidence_model']['claims_to_avoid']) + '</div>'
    '<p>' + link('data/governance.json', 'Evidence model (JSON)') + ' · ' + link('docs/reviews/governance-evidence.md', 'Governance evidence review') + '</p>',
    'Make evidence gaps visible. A capability that has not been tested is stated as not tested.',
    cls='white', ident='governance-evidence')

procurement_governance_cards = []
for item in GOVERNANCE['procurement_acceptance']:
    req = REQUIREMENTS_BY_ID.get(item['requirement_id'], {})
    procurement_governance_cards.append(
        card(e(item['requirement_id']),
             f'<p>{e(req.get("statement", ""))}</p>'
             '<p><strong>Acceptance evidence:</strong></p>' + ul(item['acceptance_evidence']) +
             f'<p><strong>Negative case:</strong> {e(item["negative_case"])}</p>'
             f'<p class="small"><a href="requirements.html#{e(item["requirement_id"])}">Requirement record</a></p>'))
procurement_governance_html = section(
    'Procurement requirements for patient-centred authorization',
    '<div class="prose"><p>These acceptance criteria extend the existing verifiable requirements and procurement templates. They reuse OCC requirement identifiers instead of duplicating requirements; the statement is the same record shown in the requirements register. Each requirement needs a negative test as well as a successful path.</p></div>'
    + grid(procurement_governance_cards, 'two')
    + '<p>' + link('docs/procurement/guidance.md', 'Procurement and implementation guidance') + ' · ' + link('data/requirements.json', 'Requirements (JSON)') + ' · ' + link('data/governance.json', 'Acceptance evidence map (JSON)') + '</p>',
    'Ask for evidence, not a standard name. A standards claim or catalogue listing does not demonstrate that patient-centred authorization works.',
    cls='tinted', ident='authorization-procurement')

readiness_governance_rows = ''.join(
    f'<tr><th scope="row">{e(x["dimension"])}</th><td>{e(x["question"])}</td><td>{e(x["evidence"])}</td><td>{e(x["warning"])}</td></tr>'
    for x in GOVERNANCE['readiness_dimensions'])
readiness_governance_html = section(
    'Institutional readiness for patient-centred authorization',
    '<div class="prose"><p>Readiness extends the existing institutional and migration readiness frameworks. It is assessed by clinical domain and legal context, not as one score. Legal authority, care-relationship records, delegation, revocation, accessibility, cross-border trust, offline emergency behaviour and procurement evidence each need an owner.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Authorization readiness dimensions"><table><caption>Institutional readiness dimensions for patient-centred authorization</caption><thead><tr><th scope="col">Dimension</th><th scope="col">Question</th><th scope="col">Evidence to look for</th><th scope="col">Warning sign</th></tr></thead><tbody>'
    + readiness_governance_rows + '</tbody></table></div>'
    '<p>' + link('docs/adoption/change-plan-template.md', 'Institutional readiness and change plan template') + ' · ' + link('data/governance.json', 'Readiness dimensions (JSON)') + '</p>',
    'Readiness is not a maturity score. Record what exists, what is missing and who owns the gap.',
    cls='white', ident='authorization-readiness')

govstack_changes = upstream_changes_by_mapping(GOVSTACK_MAPPINGS_DOC)
govstack_procurement_rows = []
for item in GOVSTACK_PROCUREMENT:
    evidence = item['evidence']
    applicability = item['applicability']
    upstream = item['upstream']
    req_links = ' · '.join(link('requirements.html#' + rid, rid) for rid in item['requirement_ids'])
    map_links = ' · '.join(link('building-blocks.html#' + mid, mid) for mid in item['mapping_ids']) or '—'
    test_links = ' · '.join(f'<code>{e(tid)}</code>' for tid in item['test_case_ids']) or 'none (acceptance steps below)'
    evidence_ref = (link(evidence['evidence_reference'], evidence['evidence_reference'])
                    if evidence.get('evidence_reference') else 'none yet')
    applicability_text = e(applicability['state']) + (
        ' — ' + e(applicability['condition']) if applicability.get('condition') else '')
    steps = '<ol>' + ''.join(f'<li>{e(step)}</li>' for step in item['acceptance_steps']) + '</ol>'
    limitations = '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in evidence['limitations']) + '</ul>'
    warning = upstream_warning(item, govstack_changes)
    warning_html = (f'<p><strong>Warning:</strong> {e(warning)} '
                    + link('building-blocks.html#document-management-1-0-rc', 'What changed') + '.</p>') if warning else ''
    govstack_procurement_rows.append(
        f'<tr id="{e(item["id"])}"><th scope="row"><code>{e(item["id"])}</code><br>'
        f'{e(item["title"])}<br><span class="small">{e(item["profile"])}</span></th>'
        f'<td><p><strong>Requirement:</strong> {req_links}</p><p>{e(item["patient_need"])}</p>'
        f'<p class="small">Mapping: {map_links}<br>Tests: {test_links}</p></td>'
        f'<td>{warning_html}<p><strong>Upstream edition:</strong> {e(upstream.get("edition") or "not established")}</p>'
        f'<p><strong>Module:</strong> {e(upstream.get("module") or "not established")}</p>'
        f'<p><strong>Level:</strong> {e(upstream.get("level") or "not established")}</p>'
        f'<p><strong>OCC addition:</strong> {e(item["occ_addition"])}</p></td>'
        f'<td><p><strong>Applicability:</strong> {applicability_text}</p>'
        f'<p><strong>Buyer question:</strong> {e(item["buyer_question"])}</p></td>'
        f'<td>{e(item["supplier_deliverable"])}</td>'
        f'<td>{steps}<p><strong>Expected result:</strong> {e(item["expected_result"])}</p></td>'
        f'<td><p><strong>Method:</strong> {e(evidence["method"])} · <strong>Outcome:</strong> '
        f'{e(evidence["outcome"])} · <strong>Independence:</strong> {e(evidence["independence"])}</p>'
        f'<p><strong>Reference:</strong> {evidence_ref}</p>'
        f'<p><strong>Product/version:</strong> {e(evidence.get("product_version_tested") or "none — no supplier product tested")}</p>'
        f'<p><strong>Date:</strong> {e(evidence.get("evaluated_on") or "not evaluated")} · '
        f'<strong>Relationship:</strong> {e(evidence["evaluator_relationship"])}</p>'
        f'<p><strong>Scope:</strong> {e(evidence["scope"])}</p></td>'
        f'<td>{limitations}<p><strong>Known failures:</strong> '
        f'{e(", ".join(evidence.get("known_failures") or []) or "none recorded")}</p>'
        f'<p><strong>Next review:</strong> {e(evidence.get("next_review") or "not set")}</p>'
        f'<p><strong>Qualification:</strong> {e(item["qualification"])}</p></td></tr>')
govstack_procurement_manual_rows = ''.join(
    f'<tr><th scope="row"><code>{e(x["id"])}</code></th><td>{e(x["task"])}</td>'
    f'<td>{e(x["criteria"])}</td><td><span class="tag gap">{e(x["status"])}</span></td></tr>'
    for x in GOVSTACK_PROCUREMENT_DOC['manual_checks'])
govstack_procurement_html = section(
    'GovStack procurement evidence: Wallet and Document Management',
    '<div class="prose"><p>' + e(GOVSTACK_PROCUREMENT_DOC['note']) + '</p>'
    '<p><strong>No total score, ranking or blanket qualification.</strong> '
    + e(GOVSTACK_PROCUREMENT_DOC['aggregation_rule']) + ' ' + e(GOVSTACK_PROCUREMENT_DOC['priority_rule'])
    + ' ' + e(GOVSTACK_PROCUREMENT_DOC['community_health_rule']) + '</p>'
    '<p><strong>Evidence method, outcome and independence are separate:</strong> '
    + e('method = ' + ', '.join(GOVSTACK_PROCUREMENT_DOC['evidence_dimensions']['method'])
        + '; outcome = ' + ', '.join(GOVSTACK_PROCUREMENT_DOC['evidence_dimensions']['outcome'])
        + '; independence = ' + ', '.join(GOVSTACK_PROCUREMENT_DOC['evidence_dimensions']['independence']))
    + '. ' + e(GOVSTACK_PROCUREMENT_DOC['evidence_dimensions']['note']) + '</p></div>'
    + '<div class="tablewrap" tabindex="0" role="region" aria-label="GovStack procurement evidence rows">'
    + '<table><caption>Procurement evidence rows for the Wallet and Document Management healthcare '
    + 'profiles; synthetic evidence is not supplier qualification</caption><thead><tr>'
    + '<th scope="col">Row and profile</th><th scope="col">Requirement and patient need</th>'
    + '<th scope="col">Upstream edition, module, level and OCC addition</th>'
    + '<th scope="col">Applicability and buyer question</th><th scope="col">Supplier deliverable</th>'
    + '<th scope="col">Acceptance steps and expected result</th>'
    + '<th scope="col">Evidence state, reference and relationship</th>'
    + '<th scope="col">Limitations, next review and qualification</th></tr></thead><tbody>'
    + ''.join(govstack_procurement_rows) + '</tbody></table></div>'
    + '<h3>Manual accessibility checks — not run</h3><p>' + e(GOVSTACK_PROCUREMENT_DOC['manual_check_criteria']) + '</p>'
    + '<div class="tablewrap" tabindex="0" role="region" aria-label="Manual accessibility checks for the two profiles">'
    + '<table><caption>Manual accessibility task checks and candidate WCAG 2.2 AA criteria; none has been verified</caption>'
    + '<thead><tr><th scope="col">Check</th><th scope="col">Task</th>'
    + '<th scope="col">Candidate criteria</th><th scope="col">Status</th></tr></thead><tbody>'
    + govstack_procurement_manual_rows + '</tbody></table></div>'
    + '<p>' + link('docs/procurement/govstack-accessibility-manual-scripts.md', 'Read the manual scripts') + '</p>'
    + '<div class="callout warning"><p><strong>Fictional counterexample:</strong> '
    + e(GOVSTACK_PROCUREMENT_DOC['counterexample']['label']) + '. '
    + e(GOVSTACK_PROCUREMENT_DOC['counterexample']['explanation']) + '</p></div>'
    + '<p><strong>Qualified suppliers:</strong> none. ' + ('No supplier is qualified by this register.' if GOVSTACK_PROCUREMENT_DOC['no_supplier_qualified'] else '') + '</p>'
    + '<p>' + link('data/govstack-procurement.json', 'Procurement evidence register (JSON)')
    + ' · ' + link('demo/govstack-procurement/procurement-evidence.md', 'Portable Markdown export')
    + ' · ' + link('docs/procurement/guidance.md', 'Procurement guidance')
    + ' · ' + link('docs/procurement/patient-criteria.md', 'Patient-experience criteria') + '</p>',
    'These rows extend the existing procurement guidance. They do not qualify a supplier, certify a '
    'draft extension or replace the existing evidence register.',
    cls='tinted', ident='govstack-procurement-evidence')

governance_rq_cards = []
for rq in GOVERNANCE['research_questions']:
    gaps = ' · '.join(link('gaps.html#' + gid, gid) for gid in rq['gap_ids'])
    ups = ' · '.join(link('software.html#' + sid, SOFTWARE_BY_ID[sid]['name']) for sid in rq.get('upstream_projects', []) if sid in SOFTWARE_BY_ID)
    governance_rq_cards.append(
        f'<article class="card" id="grq-{e(rq["id"])}"><p class="small"><span class="tag neutral">Open research question</span> {e(rq["id"])}</p>'
        f'<h3>{e(rq["question"])}</h3><p class="small"><strong>Problem type:</strong> {e(rq["category"])}</p>'
        f'<p><strong>Expected deliverable:</strong> {e(rq["deliverable"])}</p>'
        '<h4>Evidence requirements</h4>' + ul(rq['evidence_requirements']) +
        '<h4>Limitations</h4>' + ul(rq['limitations']) +
        f'<p class="small"><strong>Related gaps:</strong> {gaps}' + (f' · <strong>Upstream projects:</strong> {ups}' if ups else '') + '</p></article>')
governance_rq_html = section(
    'Research gaps for patient-centred authorization',
    grid(governance_rq_cards, 'two')
    + '<p>' + link('data/governance.json', 'Research questions and evidence requirements (JSON)') + ' · ' + link('data/gaps.json', 'Gap register (JSON)') + '</p>',
    'These questions extend OCC\'s existing gap register rather than creating a parallel register. They are open investigations informed by OLN and public standards; no answer is implied. See also the <a href="research.html">research agenda and working papers</a>.',
    cls='white', ident='governance-research-questions')

# Research programme (data/research-programme.json). This extends existing OCC research,
# gaps, requirements and governance records; it is not a parallel evidence registry.
RESEARCH_ACCESS_LABELS = {
    'official-page-excerpt': 'Official page excerpt',
    'prior-turn-excerpt': 'Prior-turn excerpt',
    'article-excerpt': 'Article excerpt',
    'official-pdf-excerpt': 'Official PDF excerpt',
    'official-summary-excerpt': 'Official summary excerpt',
    'related-reference-checked': 'Related reference checked',
    'direct-connector': 'Direct connector',
}


def programme_reference_link(rid):
    ref = RESEARCH_REFERENCES.get(rid)
    return link('research.html#ref-' + rid, rid) if ref else e(rid)


def programme_question_card(q):
    related = []
    for bid in q.get('blocks', []):
        if bid in BLOCKS_BY_ID:
            related.append('Block: ' + link('building-blocks.html#' + bid, BLOCKS_BY_ID[bid]['name']))
    for gid in q.get('gaps', []):
        related.append('Gap: ' + link('gaps.html#' + gid, gid))
    for rid in q.get('requirements', []):
        related.append('Requirement: ' + link('requirements.html#' + rid, rid))
    for rid in q.get('migration_questions', []):
        related.append('Migration question: ' + link('gaps.html#rq-' + rid, rid))
    for rid in q.get('governance_questions', []):
        related.append('Governance question: ' + link('gaps.html#grq-' + rid, rid))
    for jid in q.get('journeys', []):
        related.append('Journey: ' + link('journeys.html#' + jid, jid))
    for sid in q.get('software', []):
        if sid in SOFTWARE_BY_ID:
            related.append('Software: ' + link('software.html#' + sid, SOFTWARE_BY_ID[sid]['name']))
    for pid in q.get('working_paper_ids', []):
        pub = RESEARCH_PUBLICATIONS.get(pid)
        if pub:
            related.append('Working paper: ' + link('research.html#paper-' + pid, pid + ' — ' + pub['title']))
    for pid in q.get('protocol_ids', []):
        related.append('Protocol: ' + link('research.html#protocol-' + pid.lower(), pid))
    for eid in q.get('experiment_ids', []):
        related.append('Experiment: ' + link('sandbox.html#authorization-experiment', 'Bounded synthetic authorization experiment'))
    refs = ' · '.join(programme_reference_link(rid) for rid in q.get('reference_ids', [])) or 'No references recorded.'
    related_html = ' · '.join(related) if related else 'No linked OCC record yet.'
    hypothesis = e(q.get('hypothesis_or_tension') or 'Not recorded.')
    method = e(q.get('method') or 'Not recorded.')
    measure = e(q.get('measure_and_disconfirm') or 'Not recorded.')
    collaboration = e(q.get('collaboration') or 'Not recorded.')
    return (
        f'<article class="card" id="rq-{e(q["id"])}">'
        f'<p class="small"><span class="tag neutral">Proposed question</span> {e(q["id"])} · Theme: {e(q["theme"])} · Priority: {e(q["priority"])}</p>'
        f'<h3>{e(q["question"])}</h3>'
        '<details><summary>Hypothesis, method, disconfirming evidence and linked records</summary>'
        f'<h4>Hypothesis or tension</h4><p>{hypothesis}</p>'
        f'<h4>Method</h4><p>{method}</p>'
        f'<h4>Measure and disconfirm</h4><p>{measure}</p>'
        f'<h4>Collaboration</h4><p>{collaboration}</p>'
        f'<h4>Related OCC records</h4><p>{related_html}</p>'
        f'<h4>References</h4><p>{refs}</p>'
        f'<h4>Review status</h4><p>Version {e(q["version"])} · {e(q["review_status"])} · accountable reviewer: {e(q.get("reviewed_by") or "not assigned")} · status: {e(q["status"])}</p>'
        '</details></article>')


def programme_publication_card(pub):
    status = 'Published proposed text' if pub.get('publication_status') == 'published' else ('Stub — not yet published' if pub.get('stub') else 'Not yet published')
    if pub.get('path'):
        title = link(pub['path'], pub['title'])
    else:
        title = e(pub['title'])
    qlinks = ' · '.join(link('research.html#rq-' + qid, qid) for qid in pub.get('question_ids', []))
    figures = ', '.join(pub.get('figures') or []) or 'none recorded'
    figure_status = 'Figures not yet integrated; textual equivalents are in the published papers.' if pub.get('figures') else 'No figures are recorded for this paper.'
    assisted = pub.get('assisted_by') or {}
    if isinstance(assisted, dict):
        assistance = f'{e(assisted.get("tool", "unknown tool"))}: {e(assisted.get("role", "role not recorded"))}'
    else:
        assistance = 'assistance recorded in the source package'
    return (
        f'<article class="card" id="paper-{e(pub["id"])}">'
        f'<p class="small"><span class="tag neutral">{e(status)}</span> {e(pub["id"])} · Version {e(pub["version"])} · {e(pub.get("draft_date") or "date not recorded")}</p>'
        f'<h3>{title}</h3>'
        f'<p>{e(pub["summary"])}</p>'
        f'<p class="small"><strong>Questions:</strong> {qlinks or "none"} · <strong>Path:</strong> {e(pub.get("path") or "not published in OCC")}</p>'
        '<details><summary>Status, figures, authorship and review</summary>'
        f'<p><strong>Status:</strong> {e(pub["status"])}. <strong>Publication status:</strong> {e(status)}. <strong>Authors:</strong> {e("; ".join(pub.get("authors") or []) or "none recorded")}. <strong>Reviewer:</strong> {e(pub.get("reviewed_by") or "not assigned")}.</p>'
        + (f'<p><strong>Stub record:</strong> {e(pub.get("stub_reason") or "")}</p>' if pub.get('stub') else '')
        + f'<p><strong>Assistance recorded in the source package:</strong> {assistance}.</p>'
        f'<p><strong>Figures:</strong> {e(figures)}. {e(figure_status)}</p>'
        f'<p><strong>References:</strong> {len(pub.get("reference_ids", []))} records in the <a href="research.html#source-register">source register</a>.</p>'
        '</details></article>')


def programme_method_card(method):
    return card(link(method['path'], method['title']), f'<p>{e(method["summary"])}</p>')


def programme_reference_row(ref):
    label = RESEARCH_ACCESS_LABELS.get(ref.get('access'), ref.get('access') or 'unknown')
    existing = ''
    if ref.get('existing_research_id'):
        existing = ' · <a href="assurance.html#research-' + e(ref['existing_research_id']) + '">Existing OCC research record</a>'
    return (
        f'<tr id="ref-{e(ref["id"])}"><th scope="row">{e(ref["id"])}<br><small>{e(ref.get("archive_id") or "")}</small></th>'
        f'<td>{link(ref["url"], ref["title"])}<br><small>{e(ref.get("issuer") or "")} · {e(ref.get("type") or "")}{existing}</small></td>'
        f'<td>{e(label)}</td><td>{e(ref.get("limitation") or "")}</td></tr>')


programme_ref_counts = {}
for _ref in RESEARCH_PROGRAMME['references']:
    _label = RESEARCH_ACCESS_LABELS.get(_ref.get('access'), _ref.get('access') or 'unknown')
    programme_ref_counts[_label] = programme_ref_counts.get(_label, 0) + 1
programme_theme_counts = {}
for _q in RESEARCH_PROGRAMME['questions']:
    programme_theme_counts[_q['theme']] = programme_theme_counts.get(_q['theme'], 0) + 1
programme_publication_cards = ''.join(programme_publication_card(p) for p in RESEARCH_PROGRAMME['publications'])
programme_method_cards = ''.join(programme_method_card(m) for m in RESEARCH_PROGRAMME['methods'])
programme_reference_rows = ''.join(programme_reference_row(r) for r in RESEARCH_PROGRAMME['references'])

research_page_body = (
    head('Research programme',
         'Proposed questions, working papers, methods and cited references for open, patient-centred health infrastructure.',
         'Research') +
    section('A research agenda, not a results register',
            '<div class="prose"><p>This programme turns open questions into falsifiable studies and links them to existing OCC requirements, gaps, building blocks, software, journeys, governance questions and experiments. It is an independent proposal, not a systematic review, legal opinion, clinical guideline or procurement endorsement.</p>'
            f'<p><strong>{len(RESEARCH_PROGRAMME["questions"])} proposed questions</strong> across six themes, linked to {len(RESEARCH_PROGRAMME["references"])} contextual references and {len(RESEARCH_PROGRAMME["publications"])} working-paper records. Two working papers are published here as proposed texts; four remain planning records.</p>'
            '<p>No named accountable reviewer has approved any question or paper. All statuses are proposed. The package was drafted against OCC main <code>8f2ed23</code>; it was reconciled with current OCC on 2026-12-16. See the <a href="docs/research/research-package-reconciliation.md">reconciliation note</a> and <a href="research.html#source-pending">pending package elements</a>.</p>'
            f'<p>{e(RESEARCH_PROGRAMME["overview"]["independence"])}</p></div>'
            + callout('<p><strong>No experiment was executed by the source research package.</strong> The <a href="sandbox.html#authorization-experiment">bounded synthetic authorization experiment</a> is OCC\'s own local policy test. It partially exercises the proposed OCC-AUTH-01 protocol and research question OCC-RQ-P01; it does not complete that study or establish clinical or legal validity.</p>', True)
            + '<p>' + link('docs/research/research-protocol.md', 'Research method and publication protocol') + ' · ' + link('docs/research/review-and-corrections.md', 'Review, right of response and corrections') + ' · ' + link('docs/research/collaboration-plan.md', 'Collaboration plan') + ' · ' + link('data/research-programme.json', 'Research programme JSON') + '</p>',
            'Questions are proposed, not findings. A source link is a lead for verification, not evidence that every claim is correct.',
            cls='white', ident='research-overview') +
    section('Proposed research questions',
            '<div class="prose"><p>Themes: ' + e(' · '.join(f'{k} ({v})' for k, v in sorted(programme_theme_counts.items()))) + '.</p></div>'
            + grid([programme_question_card(q) for q in RESEARCH_PROGRAMME['questions']], 'two'),
            'Each question has a method, a way to disconfirm it and linked OCC records. Use the question ID when contributing evidence or opening an issue.',
            cls='tinted', ident='research-agenda') +
    section('Working papers',
            '<div class="prose"><p>Six working-paper records are proposed. Two are published as Markdown under <code>docs/research/</code>; the other four are listed as planning records because their full text has not been published in OCC. No paper is peer reviewed or clinically validated.</p></div>'
            + grid([programme_publication_card(p) for p in RESEARCH_PROGRAMME['publications']], 'two'),
            'A proposed working paper is a reasoned review or protocol. It is not a final conclusion, a product assessment or an endorsement by any referenced institution.',
            cls='white', ident='working-papers') +
    section('Research methods and correction',
            grid([programme_method_card(m) for m in RESEARCH_PROGRAMME['methods']], 'two')
            + '<div class="prose"><h3>Challenging a claim</h3><p>Open an issue with the paper or question ID, the claim or section, the proposed correction or question, a public supporting locator and the impact. Do not include patient records, credentials or restricted material. The proposed review process describes acknowledgement, triage, correction, withdrawal and right of response; it creates no service guarantee.</p>'
            '<p><a href="' + ISSUES + '">Report an error or submit evidence on GitHub</a> · <a href="docs/research/research-package-reconciliation.md">Reconciliation and what was not integrated</a> · <a href="docs/research/research-protocol.md">Research protocol</a></p></div>',
            'The process is proposed. No named maintainer has adopted it and no reviewer has approved these papers.',
            cls='tinted', ident='research-methods') +
    section('Authorization experiment: OCC-AUTH-01',
            '<div class="prose"><p>One proposed protocol, <strong>OCC-AUTH-01</strong>, concerns what happens to records and authorization when a care relationship ends. It is linked to question <a href="research.html#rq-OCC-RQ-P01">OCC-RQ-P01</a>.</p>'
            '<p>OCC\'s <a href="sandbox.html#authorization-experiment">bounded synthetic experiment</a> uses one fictional patient, fictional institutions and a local deterministic policy model. It tests expired and revoked access, wrong patient, unrelated provider, over-broad requests, onward disclosure, stale tokens, terminated subscriptions, compromised credentials, delegation, conflicting policies, an unavailable policy service, offline expiry, emergency access and secondary use. It is a policy-model test, not a real identity, FHIR, openEHR, device, network or legal system.</p>'
            '<p><a href="demo/authorization/README.md">Experiment specification and limits</a> · <a href="demo/authorization/evidence/authorization-report.md">Report</a> · <a href="demo/authorization/evidence/authorization-report.json">Machine-readable evidence</a></p></div>',
            'The experiment is an initial synthetic basis for OCC-RQ-P01. It does not complete the protocol or generalise to a deployment.',
            cls='white', ident='protocol-occ-auth-01') +
    section('Source register',
            '<div class="prose"><p>These are cited contextual references, not a parallel empirical evidence registry. The register records retrieval status and limits; retrieval is not verification. Where a source matches an existing OCC research record, the record is linked rather than duplicated. Archive handles <code>S01</code>–<code>S53</code> are retained beside the canonical <code>OCC-REF</code> identifiers.</p>'
            '<p><strong>Retrieval labels:</strong> ' + e(' · '.join(f'{k} ({v})' for k, v in sorted(programme_ref_counts.items()))) + '.</p></div>'
            '<div class="tablewrap" tabindex="0" role="region" aria-label="Cited research references"><table><caption>Cited references, retrieval status and limitations</caption><thead><tr><th scope="col">ID</th><th scope="col">Source</th><th scope="col">Retrieval</th><th scope="col">Limitation</th></tr></thead><tbody>'
            + programme_reference_rows +
            '</tbody></table></div>',
            'Most references were consulted as excerpts, not full text. A publication link does not establish that the source supports every claim.',
            cls='tinted', ident='source-register') +
    section('Pending from the source package',
            '<div class="prose"><p>These package elements were not published as part of the first integration. They remain tracked so they are not silently dropped. A stub record is a planning record, not a published paper or a verified finding.</p></div>'
            + grid([card(f'<span>{e(x["id"])}</span>', f'<p>{e(x["description"])}</p><p><strong>Status:</strong> {e(x["status"])}</p><p><strong>Next step:</strong> {e(x["next_step"])}</p>') for x in RESEARCH_PROGRAMME.get('pending_elements', [])], 'two'),
            'Nothing disappears merely because it is not yet published. Stubs keep the question visible without turning an unverified draft into a public claim.',
            cls='tinted', ident='source-pending') +
    section('What this programme does not claim',
            '<div class="prose"><ul class="candidates">'
            '<li>It is not a systematic review, clinical guideline, legal opinion, procurement recommendation or certification.</li>'
            '<li>No paper or question has been approved by a named human reviewer.</li>'
            '<li>The source package was AI-assisted; authors and reviewers are deliberately unassigned.</li>'
            '<li>No patient information, private transcript, credential or restricted consultation-draft content is included.</li>'
            '<li>The source package\'s snapshot counts are historical, not current measurements. Regenerate any future figure from current data.</li>'
            '<li>The programme does not create a second research, standards or software registry.</li>'
            '</ul></div>',
            'If a claim cannot be checked, keep it proposed, narrow it or remove it rather than filling the gap by assertion.',
            cls='white', ident='research-limits')
)

# Home
hero_diagram=figure(block('Person and care team','A clinical model chosen around the needs of people','shared')+arrow()+f'<div class="diagram-grid">{block("Community care","Local language and workflows","dark")}{block("Primary care","Configurable workspace","dark")}{block("Specialist care","Different applications","dark")}</div>'+arrow()+block('Interoperable service contracts','FHIR exchange · openEHR APIs · SNOMED CT terminology · shared trust','dark')+arrow()+block('openEHR: the fixed clinical foundation','Reference Model · governed archetypes and templates · longitudinal records','light')+arrow()+f'<div class="diagram-grid two">{block("openEHR repository A","Candidate implementation","dark")}{block("openEHR repository B","Candidate implementation","dark")}</div>','The clinical foundation stays openEHR. Repositories and applications can change when independently verified; optional AI is a separate service.')
hero=f'''<section class="hero hero-home"><div class="wrap"><p class="eyebrow">Care first. Choice always.</p><h1>Better connected care.<br>More choice for everyone.</h1><p>Open Care Commons explores how hospitals, health authorities and communities can gradually modernize their technology using open standards and community-supported software, while preserving the health information patients depend on throughout their lives.</p><div class="actions">{btn('adoption.html#adoption-entry',"Find your institution's starting point")}{btn('journeys.html','Explore what better care could look like',True)}</div><p class="hero-secondary-link"><a href="architecture.html">Explore the technical architecture</a></p>{hero_diagram}</div></section>'''
principles=[('Clinical knowledge before software','Healthcare teams shape clinical information using governed openEHR archetypes and templates, independent of application code.'),('Replaceable by design','Keep the openEHR clinical foundation stable while testing alternative implementations and suppliers against shared contracts. Open source alone does not remove lock-in.'),('Federation, not uniformity','National services, independent institutions and Indigenous communities can participate under appropriate governance without pooling all records.'),('Accessible and multilingual','Support local languages, clinical terminology, legislation, offline care and disability inclusion from the beginning.'),('Optional, governed AI','Local or distributed models use scoped APIs and MCP tools. Authoritative records and validated care remain usable without AI.'),('Public investment in the commons','Procurement funds integration, maintenance, clinical knowledge and upstream contributions, not just a one-off deployment.')]
entry=[('01','Specify','Architecture and health-specific capability contracts.','architecture.html'),('02','Discover','Explore candidate implementations and their limits.','building-blocks.html'),('03','Experiment','See how alternatives could be selected and verified.','sandbox.html'),('04','Assure','Require evidence of conformance, safety and exit.','assurance.html'),('05','Adopt','Organize a public-sector acquisition and delivery programme.','adoption.html'),('06','Collaborate','Prioritize missing capabilities and contribute feedback.','gaps.html')]
home_who_html = section('Building on the WHO/ITU reference architecture',
    '<div class="prose">'
    '<p>When you change clinics, your new care team needs the right information. You should be able to see what was shared, correct mistakes and understand when access ends. What infrastructure makes that possible when the clinics use different software?</p>'
    '<p>The <a href="https://cdn.who.int/media/docs/default-source/digital-health-documents/draft-for-public-comments_-reference-architecture-for-digital-public-infrastructure-for-health-guidance.pdf">WHO and ITU draft reference architecture</a> for Digital Public Infrastructure for Health helped shape Open Care Commons from the start. The project’s origin account says that discussions with a core architect of the WHO’s DPI-H initiative also informed the project.</p>'
    '<p>OCC brings those ideas into decisions that patients, healthcare teams and public institutions face. Can a clinic keep the software that works? Can it change suppliers without losing clinical history? Can people manage access to their records in their own language and with the assistance they need?</p>'
    '<p><a href="who-dpi-h.html">Explore how OCC maps to WHO DPI-H</a> · <a href="https://cdn.who.int/media/docs/default-source/digital-health-documents/draft-for-public-comments_-reference-architecture-for-digital-public-infrastructure-for-health-guidance.pdf">Read the WHO/ITU draft reference architecture (PDF, 254 pages)</a></p>'
    '<p class="small">OCC is an independent proposal. These references describe its origins and imply no endorsement.</p>'
    '</div>',
    cls='tinted', ident='who-reference-architecture')

home_lifelong_html = section(
    'Build healthcare infrastructure around the lifetime of the patient, not the lifetime of the software',
    '<div class="prose">'
    '<p>Healthcare organizations should be able to modernize their technology without losing the information, clinical knowledge or continuity of care that patients depend on.</p>'
    '<p>A person’s health information may need to remain meaningful throughout their life, even as the organizations, applications and technologies involved in their care change.</p>'
    '<p>Healthcare infrastructure should help institutions preserve that information, maintain appropriate access and adopt new technologies without unnecessarily losing clinical history.</p>'
    '<p>Patient-centred information does not require one central database. Federated, independently governed services can share information using common standards. Access remains subject to appropriate permissions, governance, clinical responsibilities and applicable requirements; compatible standards alone do not grant access.</p>'
    f'<p>{link("architecture.html#information-continuity", "How OCC approaches information continuity")} · {link("architecture.html#authorization-model", "How access is authorized")}</p>'
    '</div>',
    cls='white', ident='lifelong-information')

home_institutions_html = section(
    'Start with the systems you have',
    grid([
        card(link('adoption.html#starting-points', 'Hospitals and clinics'), '<p>Modernize one service or clinical workflow at a time while preserving continuity of care.</p>'),
        card(link('architecture.html#federate-authority-and-information', 'Regional health authorities'), '<p>Connect services across independent healthcare organizations using shared standards and evaluated interfaces.</p>'),
        card(link('architecture.html#local-adaptations-must-remain-possible', 'Indigenous nations and communities'), '<p>Support locally determined health priorities, data sovereignty, appropriate governance and culturally relevant care.</p>'),
        card(link('adoption.html#modular-acquisition-packages', 'Health ministries and public healthcare networks'), '<p>Develop shared infrastructure while preserving institutional choice, local needs and long-term interoperability.</p>'),
    ], 'two')
    + '<p class="small">Indigenous nations and communities have distinct governance arrangements and rights. These entry points do not imply consultation with, or endorsement by, any Indigenous community.</p>'
    + f'<p>{link("adoption.html#starting-points", "See three practical starting points for health institutions")} · {link("journeys.html", "Explore the patient journeys")}</p>',
    'Health institutions start from different systems, responsibilities and priorities. These are four common contexts, not four separate architectures.',
    cls='tinted', ident='institutional-starting-points')

home_objectives_html = section(
    'What institutions could work towards',
    grid([
        card(link('architecture.html#information-continuity', 'Continuity of care'),
             '<p>Preserve clinically meaningful health information as systems and care arrangements change.</p>'),
        card(link('architecture.html#structural-and-semantic-interoperability', 'Interoperability'),
             '<p>Enable independently managed services to exchange and use information through shared standards.</p>'),
        card(link('architecture.html#federate-authority-and-information', 'Digital sovereignty'),
             '<p>Retain meaningful control over data, clinical models, governance and technology decisions.</p>'),
        card(link('assurance.html#security-and-sovereignty', 'Security and resilience'),
             '<p>Support accountable maintenance, security evaluation, recovery and management of dependencies.</p>'
             f'<p>{link("assurance.html#operational-resilience", "Operational resilience")}</p>'),
        card(link('architecture.html#intelligence-is-an-optional-service', 'Future readiness'),
             '<p>Establish well-governed information that can support new services, research and responsible AI.</p>'),
        card(link('who-dpi-h.html#accessibility', 'Sustainability and accessibility'),
             '<p>Consider long-term costs, maintainability, environmental impacts and inclusion from the beginning.</p>'
             f'<p>{link("research.html#paper-OCC-WP-05", "Open research on accessibility, equity and environmental sustainability")}</p>'),
    ], 'two')
    + f'<p>{link("#six-commitments", "Read the six OCC commitments in full")} · {link("journeys.html", "See what better care could look like")}</p>',
    'These are objectives, not established or guaranteed outcomes. Each theme links to the more detailed work behind it.',
    cls='white', ident='what-institutions-can-work-towards')

home_open_source_html = section(
    'Open source can widen choice, with limits',
    '<div class="prose">'
    '<p>Community-supported open-source software can give healthcare institutions more options for maintaining, adapting and replacing technology. Shared investment in software, integration, standards and clinical knowledge may reduce dependence on individual suppliers.</p>'
    '<p>Open source alone does not establish security. An open-source licence does not guarantee a healthy community. Accessibility and sustainability require evaluation, and standards compliance must be independently assessed where appropriate. Proprietary components can participate in interoperable systems. Maintaining infrastructure and supporting upstream communities also has real operational costs.</p>'
    '<p>OCC’s software catalogue records licensing, community health observations, capabilities and limitations separately. A catalogue entry is not a recommendation: not every project listed in OCC is open source, clinically suitable or recommended for adoption.</p>'
    f'<p>{link("software.html#open-software-catalogue", "Explore the software catalogue")} · {link("software.html#community-health-labels", "How OCC labels community health")} · {link("assurance.html#evidence-strength", "How OCC weighs evidence")}</p>'
    '</div>',
    'A licence is a starting point, not a guarantee of security, accessibility, sustainability or clinical suitability.',
    cls='tinted', ident='open-source-limits')

home_ai_html = section(
    'Responsible AI needs reliable clinical information',
    '<div class="prose">'
    '<p>Future healthcare technologies, including AI, depend on reliable information. When historical records are incomplete, inconsistent or difficult to interpret, both conventional software and AI can produce misleading results.</p>'
    '<p>Shared clinical models, structured information, provenance and appropriate access controls can provide a stronger foundation for responsible innovation.</p>'
    '</div>'
    '<ul>'
    '<li><strong>Structure:</strong> data can be stored in a structured format without retaining its full clinical meaning.</li>'
    '<li><strong>Meaning:</strong> shared clinical models and terminology help care teams interpret information the same way across settings.</li>'
    '<li><strong>Accuracy and currency:</strong> the information must be correct, complete and up to date for the purpose in question.</li>'
    '<li><strong>Authorized access:</strong> an appropriately authorized service must be able to use the information for an approved purpose.</li>'
    '<li><strong>Independent evaluation:</strong> an AI application still needs assessment for its intended use before it can be relied on.</li>'
    '</ul>'
    '<div class="prose">'
    '<p>Structured information alone does not guarantee safe or effective AI. Clinical narratives, documents and other less structured information may remain important; not all healthcare information should be reduced to structured fields.</p>'
    '<p>AI is optional and separately governed in OCC. Care and authoritative clinical records must remain usable without it. The public OCC MCP server exposes the knowledge API, not patient records.</p>'
    f'<p>{link("architecture.html#intelligence-is-an-optional-service", "OCC’s optional, governed AI approach")} · {link("#use-this-with-an-ai-agent", "Use the public knowledge API with an AI agent")}</p>'
    '</div>',
    'AI may become more useful when information is reliable. It should not dominate the purpose of the infrastructure.',
    cls='tinted', ident='responsible-ai')

home_your_care_html = section('Your care should not fragment because the software does','<div class="prose"><p>Your healthcare should not become fragmented because the organisations caring for you use different computer systems. Open Care Commons explores how institutions can share clinically meaningful information, adapt their digital tools to local needs and preserve continuity as technology changes.</p><p>It uses existing open standards and interoperable components, rather than requiring every organisation to adopt the same platform. The aim is care that is easier to receive, understand and take part in, with less unnecessary administrative work.</p></div>','Care first. Choice always. The technology should be invisible when it is working, and accountable when it is not.',cls='white')
home_fragmented_html = section('What makes care feel fragmented',grid([card('You tell the story again','<p>Your history is requested at every new service because the information is not reused where it is lawful and clinically appropriate.</p>'),card('You become the filing system','<p>Several portals, printouts, forwarded letters and your own memory hold the join between organisations.</p>'),card('The referral disappears','<p>You do not know whether it was received, accepted, or who owns the next step.</p>'),card('The result arrives without context','<p>A number appears in a portal. You cannot tell whether a clinician has reviewed it or what happens next.</p>'),card('The medication list disagrees','<p>Hospital and community lists differ, and reconciling them becomes your job.</p>'),card('A smartphone is assumed','<p>Access, identity and appointments increasingly require a device, connectivity and digital confidence you may not have.</p>')],'three'),'These are coordination failures, not patient failures. They are the problems the architecture is meant to reduce.',cls='tinted')
home_questions_html = section('Four questions this project tries to answer',grid([card('Why does healthcare feel fragmented?','<p>Records live in different systems with different meanings. Exchange can move data without preserving context, and portals multiply without joining up.</p><p><a href="architecture.html">How the architecture separates structure, meaning and exchange</a></p>'),card('What could better infrastructure make possible?','<p>Authorised information reused at intake, referrals with a named owner, results with review status, corrections that keep history, and care that continues when a supplier changes.</p><p><a href="journeys.html">Follow the patient journeys</a></p>'),card('How could institutions begin?','<p>Start with one bounded service, keep existing systems, agree who is authoritative, and test substitution and fallback before expanding.</p><p><a href="adoption.html">See incremental adoption</a></p>'),card('What evidence exists?','<p>Standards and reference implementations are documented; OCC has executed a limited EHRbase flow. Patient outcomes, terminology conformance and DHIS2 remain untested.</p><p><a href="assurance.html">Read the evidence boundaries</a></p>')],'two'),'The project is a discussion draft. It does not claim clinical readiness, institutional endorsement or that these approaches have been validated with patients.',cls='white')
home_freedoms_html = section('Four freedoms, one goal',grid([card('Freedom for the person','<p>Understandable, accessible and coordinated care through the channel that works for them — digital, telephone, in person or paper.</p>'),card('Freedom for healthcare teams','<p>Adapt working environments around clinical needs and governed information models, not around a supplier\'s roadmap.</p>'),card('Freedom for communities','<p>Participate in shared infrastructure while retaining authority, language and cultural relevance.</p>'),card('Freedom for institutions','<p>Select, maintain and replace interoperable software and suppliers without losing clinical information independence.</p>')],'two'),'These freedoms interact. Institutional replacement must not reduce patient access; team configuration must not break shared semantics; shared infrastructure must not override community authority.',cls='white')
home_architecture_html = section('A different kind of health infrastructure',grid([card('One platform','<p>Even an open-source monolith can bind clinical information, workflows, configuration and support to one implementation.</p>'),card('A common clinical foundation','<p>Use openEHR for longitudinal clinical records and govern reusable archetypes and locally adapted templates. FHIR and SNOMED CT complement this foundation.</p>'),card('Many possible solutions','<p>Choose compatible applications, openEHR repositories, exchange services, trust services and optional AI. Test each replacement while preserving clinical information.</p>',cls='card-accent')])+illus('01-patient-first.svg',eager=True),'OCC is not another EHR, a mandatory distribution or a single vendor marketplace. It is a proposal for making alternatives practical.')
home_start_html = section('Start where you are',path_cards(True)+'<div class="actions">'+btn('adoption.html','Plan a first increment')+'</div>','No nationwide replacement programme is required. Start with an independently useful service or a single dependency, while retaining a stable long-term clinical architecture.','tinted',ident='start')
home_ecosystem_html = section('Explore the proposed ecosystem',grid([card(f'<a href="{url}">{title}</a>',f'<p>{description}</p>',n) for n,title,description,url in entry]),'Inspired by GovStack’s specifications, testing, market discovery, learning and implementation approach. OCC has its own independent identity and proposed scope.','white')
home_commitments_html = section('Six commitments',grid([card(e(t),f'<p>{e(d)}</p>') for t,d in principles]),cls='tinted')
home_agent_html = section('Use this with an AI agent','<p>OCC exposes a read-only MCP server over the same public JSON: catalogue, requirements, gaps and research. It is a reference implementation, not a clinical service.</p>''<p><code>https://occ-mcp.mike-gifford.workers.dev/mcp</code></p>''<pre><code>claude mcp add --transport http occ https://occ-mcp.mike-gifford.workers.dev/mcp</code></pre>''<p><a href="llms.txt">llms.txt</a> · <a href=".well-known/mcp.json">MCP server card</a> · <a href="api/summary.json">Knowledge API</a> · <a href="search.html">Search OCC</a></p>','Optional AI is not required for care, and the server exposes no patient data.',cls='white')
home_foundations_html = section('Built on existing foundations',grid([card('Reuse, do not reinvent','<p>OCC is an adoption approach, not a new clinical or interoperability standard. Select existing standards for their strengths, use their published conformance mechanisms and contribute gaps back to their communities.</p><p><a href="community.html#sources">Research and references</a></p>'),card('GovStack',f'<p>Provides an approach to reusable specifications, building blocks, implementation, testing and public procurement.</p><p>{link("https://govstack.global/offerings/","Explore GovStack")}</p>'),card('openEHR, FHIR and SNOMED CT',f'<p>openEHR is the required clinical information architecture in OCC. FHIR provides interoperability and SNOMED CT supplies clinical terminology. These roles complement one another.</p><p>{link(OPEN,"openEHR")} · {link(FHIR,"FHIR")} · {link(SNOMED,"SNOMED International")}</p>')]),cls='white')
home_feedback_html = section('Help shape the next iteration',f'<p class="lede">Which blocks are ready? Which interfaces lack evidence? Which governance requirements are missing? We welcome critical feedback from clinical teams, public health authorities, Indigenous communities, standards groups and maintainers.</p><div class="actions">{btn(ISSUES,"Share feedback on GitHub")}{btn("gaps.html","Review the gap register",True)}</div>')
page('index.html','Better connected care. More choice for everyone.','Open Care Commons explores how healthcare institutions can modernize their technology without losing clinically meaningful information or continuity of care.',(
    hero
    + home_lifelong_html
    + home_institutions_html
    + home_objectives_html
    + home_open_source_html
    + home_ai_html
    + home_your_care_html
    + home_fragmented_html
    + home_questions_html
    + home_freedoms_html
    + home_architecture_html
    + home_who_html
    + home_start_html
    + home_ecosystem_html
    + home_commitments_html
    + home_agent_html
    + home_foundations_html
    + home_feedback_html
))

# Patient journeys
JOURNEYS = json.loads((ROOT / 'data/journeys.json').read_text())['items']

# WHO / ITU DPI-H alignment page and its shared contextual note.
JOURNEY_BY_ID = {j['id']: j for j in JOURNEYS}
GAP_BY_ID = {g['id']: g for g in GAPS['items']}

def who_alignment_note(text=''):
    """Short contextual link used from related pages, with the exact navigation label."""
    lead = ('<strong><a href="who-dpi-h.html">WHO DPI-H alignment</a></strong>: ')
    return callout('<p>' + lead + e(text) + '</p>') if text else callout('<p>' + lead +
           'How OCC relates to the WHO and ITU draft reference architecture, with goals, components, choices and evidence limits.</p>')

def _who_req_link(rid):
    return link('requirements.html#' + rid, rid)

def _who_gap_link(gid):
    g = GAP_BY_ID.get(gid)
    return link('gaps.html#' + gid, gid + ' — ' + g['name']) if g else e(gid)

def _who_journey_link(jid):
    j = JOURNEY_BY_ID.get(jid)
    return link('journeys.html#' + jid, j['title']) if j else e(jid)

def _who_goal_link(gid, text=None):
    g = WHO_GOAL_BY_ID.get(gid)
    return link('who-dpi-h.html#goal-' + gid, text or (gid + ' — ' + g['title'] if g else gid))

def _who_component_link(cid, text=None):
    c = WHO_BY_ID.get(cid)
    return link('who-dpi-h.html#who-' + cid, text or (c['name'] if c else cid))

def _who_layer_table(layer_id, layer_label):
    rows = []
    for w in WHO_COMPONENTS:
        if w['layer'] != layer_id:
            continue
        blocks = ' · '.join(link('building-blocks.html#' + bid, BLOCKS_BY_ID[bid]['name']) for bid in w['block_ids'])
        rows.append(
            f'<tr id="who-row-{w["id"]}"><th scope="row"><a href="#who-{w["id"]}">{e(w["name"])}</a>'
            f'<br><span class="small">{e(w["id"])}</span></th>'
            f'<td>{blocks}</td><td>{e(w["proposed_check"])}</td></tr>')
    return ('<div class="tablewrap" tabindex="0" role="region" aria-label="' + e(layer_label) + '">'
            '<table><caption>' + e(layer_label) + ': WHO/ITU DPI-H components and candidate OCC blocks</caption>'
            '<thead><tr><th scope="col">WHO/ITU component</th><th scope="col">OCC building block</th>'
            '<th scope="col">Proposed check</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')

def _who_component_notes(w):
    bids = w['block_ids']
    reqs = [r for r in REQUIREMENTS if r['block_id'] in bids]
    assists = [a for a in ASSESSMENTS if set(a.get('requirement_ids', [])) & {r['id'] for r in reqs}]
    journey_hits = [j for j in JOURNEYS if set(j.get('blocks', [])) & set(bids)]
    software_hits = []
    for bid in bids:
        for sid in BLOCKS_BY_ID[bid].get('software_ids', []):
            if sid not in software_hits:
                software_hits.append(sid)
    review_item = WHO_REVIEW_BY_COMPONENT.get(w['id'])
    if review_item:
        review_link = link('who-dpi-h.html#review-' + review_item['id'], 'Appendix C review entry (proposed; not reviewed)')
    else:
        review_link = 'Appendix C review not started. See the explicit unreviewed list below.'
    def refs(items, formatter):
        return ' · '.join(formatter(x) for x in items) if items else '<span>None recorded.</span>'
    return (f'<details class="card" id="who-{w["id"]}"><summary><strong>{e(w["name"])}</strong>'
            f' — candidate mapping, checks and evidence</summary>'
            f'<p><strong>What WHO/ITU Draft V1.0 says:</strong> {e(w["summary"])} '
            f'<span class="small">(OCC summary; source {e(w["source"]["section"])}, Draft V1.0)</span>' + (f' <span class="small">Source name: “{e(w["source_name"])}”.</span>' if w.get('source_name') else '') + '</p>'
            f'<p><strong>OCC mapping rationale:</strong> {e(w["mapping_rationale"])}</p>'
            f'<p><strong>Proposed check:</strong> {e(w["proposed_check"])}</p>'
            f'<p class="small">Source checked on {e(w["review"]["source_checked_on"])}; mapping recorded '
            f'{e(w["review"]["reviewed_at"])}; reviewer status: {e(w["review"]["reviewer_status"])}; '
            f'mapping status: {e(w["mapping_status"])}.</p>'
            f'<h4>Related OCC records (derived, not verified matches)</h4>'
            f'<p><strong>Requirements:</strong> {refs(reqs, lambda r: _who_req_link(r["id"]))}</p>'
            f'<p><strong>Journeys using a mapped block:</strong> {refs(journey_hits, lambda j: link("journeys.html#" + j["id"], j["title"]))}</p>'
            f'<p><strong>Candidate software from mapped blocks:</strong> {refs(software_hits, lambda s: link("software.html#" + s, SOFTWARE_BY_ID[s]["name"]))} '
            f'<span class="small">(OCC candidates; no currency, conformance or endorsement claim)</span></p>'
            f'<p><strong>Proposed assessments involving a mapped requirement:</strong> '
            f'{refs(assists, lambda a: link("assurance.html#assessment-" + a["id"], a["id"]) + " (" + assessment_result_label(a) + ")")}</p>'
            f'<p><strong>Appendix C review:</strong> {review_link}</p>'
            f'<h4>Limitations</h4><ul class="candidates">' +
            ''.join(f'<li>{e(x)}</li>' for x in w['review']['limitations']) +
            '</ul></details>')

def _who_goal_card(g):
    comps = ' · '.join(link('building-blocks.html#' + WHO_BY_ID[c]['block_ids'][0], WHO_BY_ID[c]['name']) for c in g['components'])
    journeys = ' · '.join(_who_journey_link(j) for j in g['journey_ids']) or '<span>No existing OCC journey is linked.</span>'
    rqs = ' · '.join(link('research.html#rq-' + rid, rid) for rid in g['research_question_ids']) or '<span>No linked research question yet.</span>'
    gaps = ' · '.join(_who_gap_link(gid) for gid in g['gap_ids']) or '<span>No linked gap yet.</span>'
    return (f'<article class="card" id="goal-{g["id"]}">'
            f'<p class="statusline"><span class="tag neutral">OCC reading: {e(g["assessment"])}</span>'
            f'<span class="tag gap">editorial, not a WHO rating</span></p>'
            f'<h3>{e(g["id"])}: {e(g["title"])}</h3>'
            f'<p class="small">Source wording: “{e(g["source_phrase"])}”. This heading is a shortened OCC paraphrase.</p>'
            f'<p><strong>Proposed indicator:</strong> {e(g["indicator"])}</p>'
            f'<p><strong>Components:</strong> {comps}</p>'
            f'<p><strong>Journeys:</strong> {journeys}</p>'
            f'<p><strong>Research questions:</strong> {rqs}</p>'
            f'<p><strong>Gaps:</strong> {gaps}</p></article>')

who_goal_rows = ''.join(
    f'<tr id="goal-row-{g["id"]}"><th scope="row"><a href="#goal-{g["id"]}">{e(g["title"])}</a>'
    f'<br><span class="small">{e(g["id"])} · {e(g["assessment"])} <span>(OCC editorial reading)</span></span></th>'
    f'<td>{e(g["scenario"])}</td><td>{e(g["gap"])}</td></tr>'
    for g in WHO_GOALS)
who_goal_table = (
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Seven DPI-H health goals">'
    '<table><caption>Seven priority health goals: OCC paraphrase, example and open question</caption>'
    '<thead><tr><th scope="col">Health goal</th><th scope="col">Example</th>'
    '<th scope="col">What we still need to establish</th></tr></thead><tbody>'
    + who_goal_rows + '</tbody></table></div>')

who_goal_cards = grid([_who_goal_card(g) for g in WHO_GOALS], 'two')

who_component_sections = ''
for lid, label in WHO_LAYERS:
    who_component_sections += ('<h3>' + e(label) + '</h3>' + _who_layer_table(lid, label))

who_component_notes = grid([_who_component_notes(w) for w in WHO_COMPONENTS], 'two')

# Three distinctions hidden by a shared block.
who_hidden_distinctions = (
    '<div class="callout"><p><strong>Three distinctions to keep visible.</strong> A facility may close while a practitioner remains licensed; a practitioner may change employer while remaining at the same location. Products and suppliers have separate histories, and supplier suspension does not change a previously delivered product’s identity. An aggregate postpartum report can support planning, but outbreak response needs an accountable investigator and response. Each is a separate responsibility within a shared block; test them separately.</p></div>')

review_cards = []
for item in WHO_REVIEW_DOC['items']:
    rel_html = ''
    for rel in item['relationships']:
        reqs = ' · '.join(_who_req_link(rid) for rid in rel['requirement_ids'])
        uncovered = ''.join(f'<li>{e(x)}</li>' for x in rel['uncovered_parts'])
        rel_html += (
            f'<p><strong>Proposed relationship:</strong> <code>{e(rel["relationship"])}</code> → '
            f'{link("building-blocks.html#" + rel["block_id"], BLOCKS_BY_ID[rel["block_id"]]["name"])} '
            f'({e(rel["block_id"])})</p>'
            f'<p><strong>Requirement discovery links:</strong> {reqs or "None"}. These are not verified matches.</p>'
            f'<p><strong>Rationale:</strong> {e(rel["rationale"])}</p>'
            f'<p><strong>Uncovered parts:</strong></p><ul class="candidates">{uncovered}</ul>')
    review_cards.append(
        f'<article class="card" id="review-{item["id"]}">'
        f'<p class="statusline"><span class="tag neutral">local ID</span>'
        f'<span class="tag gap">reviewer status: {e(item["reviewer_status"])}</span></p>'
        f'<h3>{_who_component_link(item["component_id"])} — Appendix C note</h3>'
        f'<p class="small"><code>{e(item["id"])}</code> · {e(item["id_authority"])}</p>'
        f'<p><strong>Locator:</strong> {e(item["locator"])}</p>'
        f'<p><strong>OCC paraphrase:</strong> {e(item["paraphrase"])}</p>'
        + rel_html +
        f'<p><strong>Reviewer:</strong> {e(item["reviewer"] or "none recorded")}; <strong>reviewed on:</strong> '
        f'{e(item["reviewed_on"] or "not reviewed")}; <strong>evidence:</strong> none recorded.</p>'
        f'<p><strong>Next step:</strong> {e(item["next_step"])}</p></article>')
review_cards_html = grid(review_cards, 'two')
unreviewed_items = []
for cid in WHO_REVIEW_DOC['unreviewed_components']:
    if cid in WHO_BY_ID:
        unreviewed_items.append('<li>' + _who_component_link(cid) + '</li>')
unreviewed_sections = ''.join('<li>' + e(x) + '</li>' for x in WHO_REVIEW_DOC['unreviewed_sections'])


WHO_FR = WHO_REVIEW_DOC['functional_requirement_reviews']
WHO_FR_BY_COMPONENT = {}
for _row in WHO_FR:
    WHO_FR_BY_COMPONENT.setdefault(_row['component_id'], []).append(_row)
for _rows in WHO_FR_BY_COMPONENT.values():
    _rows.sort(key=lambda r: r['source_number'])

def _who_fr_table(component_id):
    rows = WHO_FR_BY_COMPONENT.get(component_id, [])
    if not rows:
        return ''
    out = ['<div class="tablewrap" tabindex="0" role="region" aria-label="Proposed Appendix C functional requirement comparison for ' + e(WHO_BY_ID[component_id]['name']) + '"><table class="who-fr-table">',
           '<caption>Proposed row-level comparison with the WHO/ITU DPI-H Draft V1.0 Appendix C functional requirements. All entries remain unreviewed.</caption>',
           '<thead><tr><th scope="col">WHO row</th><th scope="col">WHO requirement</th><th scope="col">WHO status</th>'
           '<th scope="col">Proposed OCC relationship</th><th scope="col">Rationale and uncovered</th></tr></thead><tbody>']
    for row in rows:
        reqs = ' · '.join(_who_req_link(rid) for rid in row['occ_requirement_ids']) if row['occ_requirement_ids'] else '<span class="tag gap">unmapped</span>'
        rel = (f'<code>{e(row["relationship"])}</code> → {reqs}' if row['occ_requirement_ids']
               else f'<code>{e(row["relationship"])}</code>')
        uncovered = '; '.join(row['uncovered_parts'])
        ext = (' · '.join('<code>' + e(x) + '</code>' for x in row.get('source_external_ids', [])) or '—')
        out.append(
            f'<tr id="{e(row["id"])}"><th scope="row">{e(str(row["source_number"]))}'
            f'<br><span class="small">{e(row["id"])}</span></th>'
            f'<td><strong>{e(row["title"])}</strong><br><span class="small">{e(row["paraphrase"])}</span>'
            f'<br><span class="small">Source refs: {ext}</span></td>'
            f'<td><span class="tag neutral">{e(row["source_status"])}</span></td>'
            f'<td>{rel}</td>'
            f'<td>{e(row["rationale"])}<br><span class="small">{e(uncovered)}</span></td></tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)

_who_fr_mapped = sum(1 for r in WHO_FR if r['relationship'] != 'unmapped')
_who_fr_unmapped = sum(1 for r in WHO_FR if r['relationship'] == 'unmapped')
who_functional_review_html = (
    '<h4 id="appendix-c-functional-requirements">Appendix C functional requirement review — first pass</h4>'
    '<div class="prose"><p>OCC has paraphrased and compared all <strong>' + str(len(WHO_FR)) + '</strong> functional requirements in the Draft V1.0 Appendix C entries for the three starting components. '
    'There are <strong>' + str(_who_fr_mapped) + '</strong> rows with a proposed relationship to an existing OCC requirement and '
    '<strong>' + str(_who_fr_unmapped) + '</strong> rows recorded as <code>unmapped</code>. '
    'These are analyst proposals, not reviewer-approved matches or a completion score. Source status is the WHO/ITU status column, not OCC adoption. Unmapped rows are collected in ' + link('gaps.html#G32', 'gap G32') + '.</p>'
    '<p>Every row has a local OCC ID, the source row number, a paraphrase, proposed relationship, rationale, uncovered parts and reviewer status. '
    'No independent reviewer has checked these comparisons and no row is marked reviewed. The counts cover only these three components.</p></div>'
)
for _review in WHO_REVIEW_DOC['items']:
    _cid = _review['component_id']
    _rows = WHO_FR_BY_COMPONENT.get(_cid, [])
    if not _rows:
        continue
    who_functional_review_html += (
        '<h5 id="fr-' + e(_cid) + '">' + e(WHO_BY_ID[_cid]['name']) + ' — ' + str(len(_rows)) + ' functional requirements</h5>'
        '<details><summary>Open the proposed Appendix C requirement comparison for ' + e(WHO_BY_ID[_cid]['name']) + '</summary>'
        + _who_fr_table(_cid) + '</details>')

WHO_FR_BY_ID = {r['id']: r for r in WHO_FR}
_who_adj_row_ids = {rid for d in WHO_ADJUDICATION for rid in d['requirement_review_ids']}
_who_adj_unresolved = sum(1 for r in WHO_FR if r['relationship'] == 'unmapped' and r['id'] not in _who_adj_row_ids)

def _who_adjudication_card(d):
    row_links = ' · '.join(link('#' + rid, rid) for rid in d['requirement_review_ids'])
    pid = d.get('proposed_requirement_id')
    req = REQUIREMENTS_BY_ID.get(pid) if pid else None
    if req:
        req_html = ('<p><strong>Proposed new OCC requirement:</strong> ' + link('requirements.html#' + pid, pid) +
                    ' <span class="tag neutral">status: ' + e(req['status']) + '</span></p><p>' + e(req['statement']) + '</p>')
    else:
        req_html = '<p><strong>Proposed new OCC requirement:</strong> none</p>'
    tp = d['test_proposal']
    return ('<article class="card" id="adjudication-' + e(d['id']) + '">'
            '<p class="statusline"><span class="tag neutral">' + e(d['id']) + '</span>'
            '<span class="tag gap">decision: ' + e(d['state']) + '</span>'
            '<span class="tag neutral">' + e(d['priority']) + ' priority</span></p>'
            '<h5>' + e(d['theme']) + '</h5>'
            '<p><strong>Proposed outcome:</strong> <code>' + e(d['outcome']) + '</code></p>'
            '<p><strong>WHO/ITU requirement review rows:</strong> ' + row_links + '</p>'
            + req_html +
            '<p><strong>Rationale:</strong> ' + e(d['rationale']) + '</p>'
            '<h6>Proposed test</h6><p>' + e(tp['method']) + '</p>'
            '<p><strong>Acceptance criteria</strong></p><ul class="candidates">' +
            ''.join('<li>' + e(x) + '</li>' for x in tp['acceptance_criteria']) + '</ul>'
            '<p><strong>Negative cases</strong></p><ul class="candidates">' +
            ''.join('<li>' + e(x) + '</li>' for x in tp['negative_cases']) + '</ul>'
            '<p class="small"><strong>Reviewer:</strong> ' + e(d['reviewer'] or 'not assigned') + '; <strong>owner:</strong> ' +
            e(d['owner'] or 'not assigned') + '; <strong>decided on:</strong> ' + e(d['decided_on'] or 'not yet') +
            '; <strong>evidence:</strong> none recorded.</p>'
            '<p class="small"><strong>Next step:</strong> ' + e(d['next_step']) + '</p></article>')

who_adjudication_html = (
    '<h4 id="coverage-decisions">Adjudication and high-priority coverage decisions</h4>'
    '<div class="prose"><p>This first proposed decision batch links <strong>' + str(len(_who_adj_row_ids)) +
    '</strong> of the <strong>' + str(_who_fr_unmapped) + '</strong> previously unmapped functional requirement rows to '
    '<strong>' + str(len(WHO_ADJUDICATION)) + '</strong> proposed new OCC requirements. Each decision includes an outcome, a rationale, a proposed synthetic test with acceptance criteria and negative cases, and an unassigned owner and reviewer.</p>'
    '<p>All decisions remain <code>proposed</code>: no reviewer has accepted them, no evidence has been recorded and the new OCC requirement text is also status <code>proposed</code>. ' +
    str(_who_adj_unresolved) + ' unmapped rows still lack a coverage decision. Decisions do not change the first-pass relationship counts and are not a conformance judgment.</p></div>'
    + grid([_who_adjudication_card(d) for d in WHO_ADJUDICATION], 'two')
    + '<p class="small">Register: <a href="data/who-dpi-h-adjudication.json">coverage decisions (JSON)</a>.</p>')

source_rows = []
for src in WHO_SOURCES_DOC['sources']:
    edition = e(src.get('edition') or 'not verified')
    refs = link(src['url'], src['id'])
    if src.get('digest'):
        digest = '<code>' + e(src['digest']['algorithm']) + ':' + e(src['digest']['value'][:16]) + '…</code>'
    else:
        digest = '—'
    source_rows.append(
        f'<tr><th scope="row">{link(src["url"], src["title"])}<br><span class="small">{e(src["publisher"])} · '
        f'{e(src["kind"])}</span></th><td>{edition}</td><td>{e(src["retrieved_at"])}</td>'
        f'<td>{e(src["verified_on"])}</td><td>{digest}<br><span class="small">{e(src["verification_scope"])}'
        f'</span></td></tr>')
who_source_table = (
    '<div class="tablewrap" tabindex="0" role="region" aria-label="WHO DPI-H source register">'
    '<table><caption>WHO/ITU DPI-H source observations on 2026-12-18</caption>'
    '<thead><tr><th scope="col">Source</th><th scope="col">Edition</th><th scope="col">Retrieved</th>'
    '<th scope="col">Verified</th><th scope="col">Scope, digest and limits</th></tr></thead><tbody>'
    + ''.join(source_rows) + '</tbody></table></div>')

who_toc_items = [
    ('origins', 'Origins'), ('goals', 'Seven goals'), ('components', 'Twelve components'),
    ('appendix-c-review', 'Appendix C review'), ('appendix-c-functional-requirements', 'Appendix C requirements'), ('coverage-decisions', 'Coverage decisions'), ('implementation-choices', 'Implementation choices'),
    ('federation', 'Federation'), ('governance', 'Governance'), ('accessibility', 'Accessibility'),
    ('assurance', 'Assurance'), ('migration', 'Migration'), ('gaps', 'Gaps'),
    ('research', 'Research'), ('corrections', 'Corrections'), ('sources', 'Sources')]
who_toc = ('<nav aria-label="Page contents"><p><strong>On this page</strong></p><ul class="candidates">'
           + ''.join(f'<li><a href="#{a}">{e(t)}</a></li>' for a,t in who_toc_items) + '</ul></nav>')

who_page = (
    head('From reference architecture to implementation',
         'How Open Care Commons interprets the WHO and ITU DPI-H draft: seven goals, twelve candidate component mappings, OCC choices and the evidence still missing.',
         'WHO DPI-H alignment')
    + section('On this page', who_toc, cls='tinted')
    + '<div class="who-diagram-scroll" role="region" aria-label="WHO DPI-H alignment diagram; scroll horizontally on narrow screens" tabindex="0">' + diagram('who-dpi-h-alignment.svg',
        'A vertical alignment chain from WHO and ITU health goals and national and community governance to shared capabilities, OCC implementation choices, clinical models and terminology, exchange and shared services, candidate implementations, independent tests, procurement and transition, and outcomes for people and care teams. A feedback arrow returns from outcomes to governance.',
        'The alignment is a loop: goals and governance shape capabilities; OCC choices and candidate implementations are tested before procurement; outcomes feed back to governance. It is not a conformance or endorsement claim.',
        'WHO and ITU health goals lead to shared capabilities. National and community governance also informs shared capabilities. Shared capabilities lead to OCC implementation choices. Those choices branch into two connected work areas: clinical models and terminology, and exchange and shared services. Both lead to candidate implementations, then independent tests, then procurement and transition, then outcomes for people and care teams. Outcomes and feedback return to governance. The diagram is a conceptual alignment; it does not show a certified conformance result, an evidence outcome or a deployment.')
    + '</div>'
    + '<p class="small">On a narrow screen, scroll the diagram horizontally, open the full-size SVG, or use the text equivalent below.</p>'
    + section('The alignment chain as text',
        '<ol class="steps">'
        '<li><strong>WHO/ITU health goals</strong> set the priority outcomes.</li>'
        '<li><strong>National and community governance</strong> informs the shared capabilities that carry them.</li>'
        '<li><strong>Shared capabilities</strong> are the twelve components and their governance responsibilities.</li>'
        '<li><strong>OCC implementation choices</strong> select openEHR, FHIR and federation as OCC proposals, not WHO requirements.</li>'
        '<li><strong>Clinical models and terminology</strong> and <strong>exchange and shared services</strong> are two connected work areas.</li>'
        '<li><strong>Candidate implementations</strong> lead to <strong>independent tests</strong>, then <strong>procurement and transition</strong>.</li>'
        '<li><strong>Outcomes for people and care teams</strong> feed back into governance.</li>'
        '</ol>'
        '<p class="small">This text restates the diagram. The diagram adds no evidence of conformance, safety or better outcomes.</p>',
        cls='tinted')
    + section('What connects OCC and WHO DPI-H?',
        '<div class="prose"><p>The World Health Organization and International Telecommunication Union’s draft reference architecture describes shared capabilities that countries can use to improve healthcare. Open Care Commons explores one way to put those capabilities into practice while preserving local authority, clinical knowledge and the freedom to change suppliers.</p>'
        '<p>The WHO/ITU draft and conversations with a core architect of the WHO’s DPI-H initiative helped shape OCC. GovStack’s approach to independently replaceable building blocks suggested a practical question: could a public institution buy or replace one part of a health system while keeping the rest working safely?</p>'
        '<p class="small"><strong>Attribution limit:</strong> the statement that conversations informed OCC comes from the OCC creator. This page makes no claim of quotation, formal authorship, approval or endorsement. The draft is a WHO/ITU product, not an OCC standard.</p>'
        '<p>OCC is an independent proposal. These references describe its origins and imply no endorsement.</p></div>'
        '<h3>How the pieces fit together</h3>'
        '<div class="prose"><p>WHO and ITU identify health goals, governance responsibilities and shared services. Countries decide how those services fit their institutions. OCC proposes a federated approach in which different organizations can operate their own systems and participate through agreed interfaces.</p>'
        '<p>GovStack informs the design of reusable infrastructure. openEHR provides OCC’s clinical information foundation. HL7 FHIR supports information exchange. Terminology services help participants interpret clinical concepts consistently, including through SNOMED CT where appropriate and licensed. Clinical teams govern the models and terms they use.</p>'
        '<p>Suppliers can demonstrate how their software meets a requirement. Public institutions can use that evidence when buying services, evaluating changes and planning their exit. Patients and care teams can help determine whether those services actually improve care.</p></div>',
        'The mapping is an interpretation of a draft, not a WHO assessment. Both organizations contributed to the source guidance.',
        cls='white', ident='origins')
    + section('Seven goals for health systems',
        '<div class="prose"><p>The questions below connect priorities in section 1.5 of the draft to practical decisions. They identify work for OCC and its contributors. Goal labels are shortened OCC paraphrases; the exact source phrases are in the linked goal cards. The “Strong”, “Partial” and “Limited” readings are editorial judgments, not WHO ratings, measurements or a composite score.</p></div>'
        + who_goal_table
        + '<h3>Goal details, proposed indicators and OCC links</h3>'
        + '<p>Each card links to the components that may contribute, proposed indicators and existing OCC journeys, research questions and gaps. The links are leads for testing, not evidence of performance.</p>'
        + who_goal_cards,
        'These are OCC readings of the draft. They describe the reviewed design, not a deployed national system or a validated outcome.',
        cls='white', ident='goals')
    + section('Twelve shared components',
        '<div class="prose"><p>OCC has proposed a relationship for each component in section 3.5 of the draft. A single OCC block may support several responsibilities. We need to check them separately. The proposed checks are test ideas, not results; component-to-block links are candidates, not verified equivalence claims.</p></div>'
        + who_component_sections
        + who_hidden_distinctions
        + '<h3>Component mapping notes and evidence</h3>'
        + '<p>Expand a component for its source locator, mapping rationale, review status, limitations, requirement links, candidate software and proposed assessments. Candidate software is derived from the mapped OCC block and is not an assessment of fitness for this WHO component.</p>'
        + who_component_notes
        + '<h3 id="appendix-c-review">Appendix C review</h3>'
        + '<div class="prose"><p>The component catalogue above is not a review of Appendix C. This register records local paraphrases and proposed relationships only for Lifelong Health Record, Terminology Service and Logical Information Model Repository. No reviewer has approved any entry. The other nine Appendix C sections are explicitly unreviewed. For the three starting components, a first-pass requirement-level comparison is also included below; background and governance prose remains context only.</p></div>'
        + review_cards_html
        + who_functional_review_html
        + who_adjudication_html
        + '<h3>Explicitly unreviewed Appendix C sections</h3>'
        + '<div class="grid two"><div><p><strong>Components without an Appendix C review entry</strong></p><ul class="candidates">'
        + ''.join(unreviewed_items) + '</ul></div><div><p><strong>Unreviewed sections and scope</strong></p><ul class="candidates">'
        + unreviewed_sections + '</ul></div></div>'
        + '<p class="small">Local record: <a href="data/who-dpi-h-review.json">Appendix C review register (JSON)</a>. The local IDs are OCC identifiers; WHO supplied no requirement IDs in these paraphrases.</p>',
        'WHO leaves the implementation model open in several places. OCC’s choices narrow that space; they do not thereby become WHO requirements.',
        cls='white', ident='components')
    + section('Why does OCC require openEHR?',
        '<div class="prose"><p>Consider a blood pressure reading. A receiving system needs to distinguish the two values, preserve their units and understand the circumstances of measurement. A terminology service helps describe what each concept means. A clinical model describes how those concepts fit together. Both need versioning and clinical oversight.</p>'
        '<p>WHO recognizes several ways to express clinical models. OCC chooses openEHR for the authoritative longitudinal record. This lets us investigate whether institutions can retain their models and clinical histories while replacing applications and repositories. A successful exchange of today’s reading is only one test. We also need to retrieve earlier versions, corrections and their provenance after the switch.</p>'
        '<p><strong>This is an OCC choice, not a WHO requirement.</strong> ' + link('requirements.html#OCC-LHR-R001', 'OCC-LHR-R001') + ' requires the authoritative longitudinal clinical record to be represented in openEHR, independent of the application or repository product.</p>'
        '<p>Structured persistence may make switching suppliers easier, but implementation-specific queries, proprietary extensions, incomplete exports and terminology licenses can still impede exit. Require evidence for claims about portability. Preserve existing systems at the boundary using versioned FHIR profiles and clinical review of lossy mappings; a FHIR integration alone cannot demonstrate preservation of record history.</p>'
        '<h3 id="what-occ-adds">What OCC adds</h3>'
        '<p>Our procurement questions include the cost of leaving a supplier, the health of the open-source communities responsible for maintenance and the ability to continue essential care if an AI service is removed. We also ask how health systems can respond to environmental hazards while reducing unnecessary computing, storage and hardware replacement.</p></div>',
        'openEHR is OCC’s proposed clinical foundation. It is not a selection mandated by the WHO/ITU draft.',
        cls='white', ident='implementation-choices')
    + section('Where does the record live?',
        '<div class="prose"><p>WHO allows several arrangements for longitudinal records. OCC favors federation. An authorized clinical view can draw from independently governed sources. A country can begin with a single service, connect it to existing systems and expand when it has evidence that the approach works.</p>'
        '<p>When someone moves between care teams or countries, a former provider may have duties to retain earlier records. That does not automatically grant access to later care. People should be able to see who has access, challenge errors and obtain assistance. Each jurisdiction must establish the legal basis, scope, expiry and audit requirements for sharing.</p>'
        '<p>Federation is distributed accountability. Distinguish custody of a historical record from permission to see new encounters, and test a patient’s move between providers, bounded emergency access, delegated authority and exceptional legal duties.</p>'
        '<p>' + link('journeys.html', 'Follow a care journey') + ' · ' + link('adoption.html', 'Plan a transition') + '</p></div>',
        'Federation is a governance choice as well as an architecture choice. WHO does not require a single central store.',
        cls='tinted', ident='federation')
    + section('Who makes decisions?',
        '<div class="prose"><p>National institutions, communities, Indigenous authorities, patients and clinicians may have different responsibilities. A deployment needs to say who approves changes to clinical models, who may authorize access, who resolves disputes and how affected people can challenge a decision.</p>'
        '<p>People should be able to receive care without a smartphone. Clinical, administrative and patient interfaces must work for people with disabilities. Testing should include local languages, assistive technology and interrupted connectivity.</p>'
        '<p>Governance must identify who decides, who can appeal and who funds maintenance. Community and Indigenous governance require locally agreed authority, decision rights and redress; hosting location alone cannot establish those rights.</p></div>',
        'No governance model is endorsed by this page. Each jurisdiction and community must establish authority, decision rights and redress.',
        cls='white', ident='governance')
    + section('Accessibility is part of the design',
        '<div class="prose"><p>OCC makes explicit commitments for clinical and permission interfaces. Include disabled professionals and patients in keyboard, screen reader and assisted-service testing, in local languages and with interrupted connectivity.</p>'
        '<p>Accessibility claims need evidence. Test the same essential tasks with disabled patients, clinicians and administrators before and after a supplier switch. Automated checks cannot establish complete WCAG conformance; OCC records no manual assistive-technology review of this alignment page.</p>'
        '<p>' + link('docs/assurance/manual-review-plan.md', 'OCC manual accessibility and review plan') + '</p></div>',
        'Accessibility is a requirement to test and assign, not a slogan or an automated score.',
        cls='tinted', ident='accessibility')
    + section('What evidence would establish that this works?',
        '<div class="prose"><p>A buyer should be able to follow a requirement to its standard, test procedure, software version and result. A successful test of a system receiving information tells us little about its ability to send it. We need evidence in both directions where both are claimed. We also need evidence that the change benefits people, such as fewer referrals lost between clinics.</p>'
        '<p>WHO distinguishes service outcomes, actor roles and evidence at different levels. Test each supported actor role separately and preserve failures, unsupported functions, versions and exceptions. Never infer initiating capability from responding capability. Reuse applicable IHE profiles and test tooling where available.</p>'
        '<p>The OCC evidence tiers and result states on ' + link('assurance.html', 'Assurance and evidence') + ' remain in use. There is no single composite conformance score. Dates, versions, scope and limitations belong with every observation.</p>'
        '<p>' + link('assurance.html', 'Review assurance methods') + ' · ' + link('sandbox.html', 'Explore replacement scenarios') + ' · ' + link('gaps.html', 'Review open gaps') + '</p></div>',
        'A mapping, a successful exchange and a better outcome are different claims. Each needs its own evidence.',
        cls='white', ident='assurance')
    + section('What would a transition require?',
        '<div class="prose"><p>Version retrieval tests part of the OCC record requirement. A migration is a separate claim. A proposed exercise would pin two repository versions, models, terminology bindings and an AQL query set; create a synthetic observation and correct it; add a second encounter and record authorship; and compare both versions and provenance. It would then export through the supported interface, import into the second repository under a documented migration plan, and reconcile the full version graph, template references, audit evidence, permission enforcement and normalized query results.</p>'
        '<p>Simulate interrupted import, retries and rollback. A clinical reviewer evaluates discrepancies. Stop on lost versions, changed meaning, unexplained mismatches or unauthorized access, and preserve the original system until reconciliation and acceptance. Publish synthetic inputs, procedure, configuration, software versions, digests, expected and actual results, differences, scope, limitations and the reviewer decision. Repeat independently before publishing a substitution claim.</p>'
        '<p><strong>What has actually been executed:</strong> ' + link('demo/migration/README.md', 'OCC’s bounded synthetic legacy migration experiment') + ' ran on 2026-12-15 on one blood-pressure domain with 17 synthetic source records. It did not import into EHRbase, test full openEHR versioning or access control, or receive independent or clinical review. Its own scope and blockers are recorded in the ' + link('demo/migration/evidence/reconciliation-report.md', 'reconciliation report') + '. The proposed two-repository exercise above has not been executed.</p>'
        '<p>' + link('assurance.html#migration-assurance', 'Migration assurance') + ' · ' + link('sandbox.html#transition-planner', 'Transition planner') + '</p></div>',
        'Do not present a migration plan as a demonstrated substitution. OCC has not run the two-repository exercise described here.',
        cls='tinted', ident='migration')
    + section('What remains open',
        '<div class="prose"><p>The mapping covers the component catalogue. It does not show that services work in a particular direction, that independent suppliers can substitute for one another or that people receive better care. The full Appendix C audit remains open, beginning with the record, models and terminology.</p>'
        '<p>National workforce operations, financing, logistics, outbreak response and environmental health need more work. These are provisional judgments about the reviewed design; they do not assess a deployed national system.</p>'
        '<p>Use the ' + link('gaps.html', 'open gap register') + ' for the existing gaps and investment questions. This alignment adds no validated outcome measure and no conformance result. Each goal card above links to candidate gaps, but does not claim those gaps are complete.</p></div>',
        'The alignment is useful precisely because its limits are visible. Do not turn a candidate mapping into a conformance claim.',
        cls='white', ident='gaps')
    + section('Research',
        '<div class="prose"><p>These scenarios are fictional proposals. Use synthetic fixtures. Record the relevant jurisdiction, purpose, decision maker, permitted data, language and non-digital options, and confirm clinical and legal assumptions locally. They are not completed studies or tested journeys.</p></div>'
        + '<div class="grid two">'
        + card('1. A heat alert reaches community care teams', '<p>A validated environmental alert identifies an affected area. Local teams identify people who may need support under the applicable authority. Workers receive time-limited assignments; patients receive accessible outreach by their chosen channel. During an outage, workers record actions locally within bounded permissions; on reconnection, reconcile duplicates and conflicts. Test a screen reader user, a person who cannot receive text messages, a stale alert, a lost connection and a withdrawn assignment.</p><p class="small">Links: G7 · G2 · ' + link('requirements.html#OCC-OFFLINE-R002', 'OCC-OFFLINE-R002') + ' · ' + link('requirements.html#OCC-GOVSTACK-MESSAGING-R001', 'OCC-GOVSTACK-MESSAGING-R001') + '</p>')
        + card('2. From cluster to response', '<p>Surveillance receives synthetic laboratory notifications from two clinics. Deduplicate and check a signal against the local case definition. An authorized investigator reviews it, records a decision, coordinates a response and closes the case. Test a false alarm and a late correction; define who can access case details and when that access ends.</p><p class="small">Links: G7 · G1 · population and terminology.</p>')
        + card('3. A medicine shortage', '<p>A clinic reports low stock during an outage. On reconnection the inventory service reconciles deliveries, checks product identity and flags a suspended supplier. A pharmacist reviews any clinically appropriate alternative. Test a recalled lot and an accessible notice in the person’s preferred language; verify historical traceability.</p><p class="small">Links: G5 · ' + link('requirements.html#OCC-PRODUCTS-R001', 'OCC-PRODUCTS-R001') + '</p>')
        + card('4. A professional changes employers', '<p>A clinician retains a valid license but leaves one facility. Update affiliation, privileges and payroll through separate authorities. Try a cached token from the former facility. Confirm that the new role does not inherit unrelated patient access, and retain attribution of past actions.</p><p class="small">Links: G2 · ' + link('requirements.html#OCC-FACILITY-R001', 'OCC-FACILITY-R001') + ' · ' + link('requirements.html#OCC-IDENTITY-R004', 'OCC-IDENTITY-R004') + '</p>')
        + card('5. A disputed benefit', '<p>A policy changes after treatment. Reconstruct the rule at service date and present an accessible explanation of the determination. Accept an assisted appeal, record review and reconcile any adjustment without duplicate payment. Track time to resolution and unresolved balances.</p><p class="small">Links: G6 · ' + link('requirements.html#OCC-BENEFITS-R001', 'OCC-BENEFITS-R001') + '</p>')
        + card('6. A patient moves between jurisdictions', '<p>A person shares a referral with a new care team, limits the information disclosed and changes delegated access. Test a former provider’s attempt to read later encounters, a delayed subscription, an offline client and an exceptional access attempt. Confirm retention of legally required historical information without blanket continuing access. Provide a readable access history, correction route and assisted channel.</p><p class="small">Links: G3 · G4 · ' + link('requirements.html#OCC-LHR-R004', 'OCC-LHR-R004') + ' · ' + link('requirements.html#OCC-PATIENT-R012', 'OCC-PATIENT-R012') + ' · ' + link('requirements.html#OCC-EXCHANGE-R003', 'OCC-EXCHANGE-R003') + ' · ' + link('requirements.html#OCC-GOVSTACK-CONSENT-R002', 'OCC-GOVSTACK-CONSENT-R002') + '</p>')
        + '</div>'
        + '<h3>Research questions linked from the goals</h3>'
        + '<ul class="candidates">' + ''.join(
            '<li>' + link('research.html#rq-' + rid, rid) + ' — ' + e(RESEARCH_QUESTIONS[rid]['question']) + '</li>'
            for rid in sorted({rid for g in WHO_GOALS for rid in g['research_question_ids']})) + '</ul>'
        + '<h3>Suggestions for the WHO/ITU review</h3>'
        + '<div class="prose"><p>These are proposed discussion points from the OCC handoff. No submission has been made to WHO or ITU.</p><ol>'
        + ''.join('<li>' + e(x) + '</li>' for x in [
            'Publish versioned requirements and persistent machine-readable identifiers.',
            'Encourage worked profiles with explicit local adaptations and alternatives.',
            'Include supplier exit tests that preserve history, meaning, authorizations and configuration.',
            'Publish reusable, openly licensed fixtures and actor-specific conformance tests.',
            'Address community and Indigenous decision rights alongside national authority.',
            'Make accessibility measurable for patients, staff and infrastructure administrators.',
            'Include the environmental footprint of digital services alongside health resilience.',
            'Ask implementers to document long-term operating costs and upstream maintenance.'
        ]) + '</ol></div>',
        'These scenario probes match proposed ideas to existing records. They are not executed tests.',
        cls='white', ident='research')
    + section('Corrections and review',
        '<div class="prose"><p>Our ' + link('research.html', 'research program') + ' welcomes reproducible tests, counterexamples and corrections. No WHO/ITU or external review has approved this interpretation. The review dates in the register record source checking, not independent approval.</p>'
        '<p><a href="' + ISSUES + '">Propose a correction on GitHub</a>. Include the source version, section, affected OCC record and proposed change. Use synthetic examples and exclude personal health information. Do not send patient information, credentials or restricted community knowledge.</p>'
        '<p>When the source changes, record the previous interpretation rather than silently overwriting it. No later edition has been confirmed at this date; the online folio and the Draft V1.0 PDF are kept as separate source records.</p></div>',
        'Corrections are part of the evidence. Keep the affected ID, source version and prior interpretation visible.',
        cls='tinted', ident='corrections')
    + section('Source and status',
        '<div class="prose"><p>This mapping interprets the ' + link(WHO_SOURCE_BY_ID['who-itu-dpi-h-draft-v1']['url'], 'WHO/ITU Draft V1.0 (PDF, 254 pages)') + '. It covers the component catalogue. Detailed review of Appendix C remains open. OCC is independent. No WHO endorsement, product certification or deployment outcome is claimed.</p>'
        '<p>The draft was developed jointly by the World Health Organization and the International Telecommunication Union. The online folio is recorded separately; its edition is not verified and it is not given a Draft V1.0 label. The source register records retrieval and verification dates, a SHA-256 digest for the PDF, and what was checked.</p></div>'
        + who_source_table
        + '<p class="small">Machine-readable records: ' + link('data/who-dpi-h.json', 'component mappings (JSON)') + ' · ' + link('data/who-dpi-h-goals.json', 'goals (JSON)') + ' · ' + link('data/who-dpi-h-review.json', 'Appendix C review register (JSON)') + ' · ' + link('data/who-dpi-h-sources.json', 'sources (JSON)') + '</p>',
        'Dated observations, not a claim of WHO approval. Check the source register before reuse.',
        cls='white', ident='sources')
)

page('who-dpi-h.html', 'From reference architecture to implementation',
     'How OCC interprets WHO and ITU DPI-H Draft V1.0: seven goals, twelve candidate component mappings, OCC choices and evidence limits.',
     who_page,
     extra_ld={'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [
         {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE},
         {'@type': 'ListItem', 'position': 2, 'name': 'WHO DPI-H alignment', 'item': SITE + 'who-dpi-h.html'}]}})
JOURNEY_ART = json.loads((ROOT / 'data/journey-illustrations.json').read_text())['items']
JOURNEY_ART_BY_TITLE = {x['title']: x for x in JOURNEY_ART}


def journey_section(j):
    refs = ' · '.join(link('building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']) for b in j['blocks'])
    optional = [('person', 'Person and context'), ('matters', 'What matters to them'),
                ('barriers', 'Current barriers'), ('current', 'Current journey'),
                ('future', 'Proposed future journey'), ('fallback', 'Human fallback'),
                ('safety', 'Patient safety'), ('evaluation', 'Evaluation')]
    extra = ''.join(f'<dt>{label}</dt><dd>{e(j[key])}</dd>' for key, label in optional if key in j)
    if j.get('research'):
        rlinks = ' · '.join(link('assurance.html#research-' + rid, RESEARCH_BY_ID[rid]['title']) for rid in j['research'] if rid in RESEARCH_BY_ID)
        extra += f'<dt>Research</dt><dd>{rlinks}</dd>'
    body = (f'<p>{e(j["scenario"])}</p><dl class="journey-facts">'
            + extra +
            f'<dt>People</dt><dd>{e(j["people"])}</dd>'
            f'<dt>Information</dt><dd>{e(j["information"])}</dd>'
            f'<dt>Building blocks</dt><dd>{refs}</dd>'
            f'<dt>Standards</dt><dd>{e(j["standards"])}</dd>'
            f'<dt>Failure and fallback</dt><dd>{e(j["failure"])}</dd>'
            f'<dt>Accessibility</dt><dd>{e(j["access"])}</dd>'
            f'<dt>Evidence status</dt><dd>{e(j["status"])}</dd></dl>')
    if j.get('stages'):
        body += ('<details><summary>Stages, authorization changes and evidence</summary>'
                 + ''.join(
                     f'<h3>Stage {e(str(s["stage"]))}: {e(s["title"])}</h3>'
                     + '<ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in s.get('demonstration', [])) + '</ul>'
                     + f'<p><strong>Authorization:</strong> {e(s.get("authorization", ""))}</p>'
                     + f'<p><strong>Evidence required:</strong> {e(s.get("evidence", ""))}</p>'
                     for s in j['stages'])
                 + '</details>')
    if j.get('governance_notes'):
        body += '<h3>Governance boundaries</h3><ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in j['governance_notes']) + '</ul>'
    if j.get('synthetic_only'):
        body += '<p class="small"><strong>Data:</strong> Synthetic and fictional only. No real patient information is used.</p>'
    art = JOURNEY_ART_BY_TITLE.get(j['title'])
    if art:
        body += f'<p><a href="journeys/{e(art["id"])}.html">View the illustrated version of this journey</a></p>'
    return section(j['title'], body, cls='white', ident=j.get('id'))

JOURNEYS_DOC = json.loads((ROOT / 'data/journeys.json').read_text())
transition_journeys_html = section(
    'Care continuity during modernization',
    '<div class="prose"><p>These design scenarios extend the patient journeys to show what must remain true during incremental migration. They are proposed scenarios, not tested deployments. No patient is responsible for resolving infrastructure inconsistencies; the institution owns authority, provenance, fallback and accessible communication.</p></div>' +
    grid([
        card(e(j['title']),
             f'<p><strong>Situation:</strong> {e(j["situation"])}</p>'
             f'<p><strong>What continues:</strong> {e(j["what_continues"])}</p>'
             '<details><summary>Responsibility, provenance, accessibility and evidence</summary>'
             f'<h4>Responsibility</h4><p>{e(j["responsibility"])}</p>'
             f'<h4>Provenance</h4><p>{e(j["provenance"])}</p>'
             f'<h4>Accessibility</h4><p>{e(j["accessibility"])}</p>'
             '<h4>Evidence required</h4><ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in j['evidence_required']) + '</ul>'
             '</details>')
        for j in JOURNEYS_DOC.get('transition_scenarios', [])], 'two') +
    '<p><a href="adoption.html#pattern-strangler_fig">Transition patterns</a> · <a href="sandbox.html#transition-planner">Transition planner</a> · <a href="assurance.html#migration-assurance">Migration assurance</a></p>',
    'The institution, not the patient, resolves migration inconsistencies. Accessibility, authority and provenance must continue across coexistence.',
    cls='tinted', ident='continuity-during-modernization')

permission_accessibility_html = section(
    'Permission management has to be usable',
    '<div class="prose"><p>Patient-centred authorization fails if people cannot understand or operate it. Present permissions in understandable groups based on who is asking, why they need access, what information they want, how long access will last and what happens when it ends. Use progressive disclosure for people who want more detail; do not present hundreds of technical settings.</p></div>'
    + grid([
        card('Who is asking and why','<p>Use the care team or service name and a plain-language purpose. Do not show only client identifiers, scopes or role codes.</p>'),
        card('What and for how long','<p>Describe the information group and the time period. Explain expiry, review and what happens after the care relationship ends.</p>'),
        card('Accessible interaction','<p>WCAG 2.2 AA as the baseline, AAA improvements where feasible, keyboard and assistive-technology support, accessible authentication, large text, focus visibility, user colour and contrast preferences, and reduced motion.</p>'),
        card('Alternatives and assistance','<p>Support multilingual interfaces, low digital literacy and cognitive disabilities. Offer accessible alternatives to QR codes, non-smartphone routes and assisted authorization. Never require shared credentials for support.</p>'),
        card('Confirmation and recovery','<p>Confirm changes in plain language, explain what remains because of legal retention, and provide an accessible way to correct mistakes or ask for help.</p>'),
        card('Include disabled people','<p>Evaluate permission workflows with disabled people, older people, carers and people with low digital confidence. Automated tests and scanners are not user evidence.</p>')
    ], 'two'),
    'No smartphone, perfect vision, fast connection or high digital confidence is a precondition for understanding or changing permissions.',
    cls='white', ident='accessible-permissions')

delegation_html = section(
    'Delegated authority changes across a lifetime',
    '<div class="prose"><p>A family relationship does not automatically create authority, and patients and caregivers must not have to share accounts. Record authority separately from authentication and distinguish viewing information, making healthcare decisions, granting access to others, managing appointments and acting in an emergency.</p>'
    '<p>Guardianship, supported decision-making, temporary incapacity, long-term incapacity, powers of attorney, age thresholds, conflicting claims, safeguarding and death must be recorded with their scope, evidence, review date and applicable jurisdiction. A single delegation model is not universally lawful.</p></div>'
    + grid([
        card('Parents and guardians','<p>Guardian authority is scoped and reviewed. A guardian does not automatically gain every data category or the child\'s future authority.</p>'),
        card('Family and professional caregivers','<p>Use separate, revocable credentials. Scope access to what the task needs. Do not assume the caregiver sees billing, stigmatised conditions or the whole record.</p>'),
        card('Supported decision-making','<p>Assist the person to decide without taking over. Distinguish support from substituted decision-making and record who decided.</p>'),
        card('Age thresholds','<p>Plan the transition to the young person\'s own authority. Explain the change, review old grants and end access that is no longer justified.</p>'),
        card('Conflicting claims','<p>Escalate for human review. Do not resolve conflicting authority by granting the broadest access or by letting one party overwrite another.</p>'),
        card('Jurisdiction and death','<p>Authority types and records differ by law. A death requires a defined process for access, retention and disclosure, not indefinite account inheritance.</p>')
    ], 'two'),
    'Authority to view, decide, grant, manage appointments and act in an emergency are different permissions. Record each on purpose.',
    cls='tinted', ident='delegation-authority')

page('journeys.html', 'Patient journeys',
     'Start with the person: practical journeys that identify architectural requirements before integration diagrams.',
     head('Start with the patient',
          'These journeys describe what a person needs, what information moves, which building blocks are involved and what happens when something fails. They are design scenarios, not tested deployments.',
          'Patient journeys') +section('The patient should not be the interoperability layer',diagram('12-patient-interoperability.svg','Two panels: without direct exchange the patient carries printouts between a clinic and hospital; with authorised exchange the organisations share directly while the patient can still see a summary.','Fragmented care makes the patient the courier. Coordinated care exchanges information directly, with patient-held summaries as an option.','On the left, a community clinic and a regional hospital keep separate records and portals with no direct exchange. The patient and caregiver carry printouts, repeat history, call to confirm and reconcile lists. On the right, the organisations exchange authorised information through FHIR with consent and provenance; the patient can see a summary and corrections but is not required to be the courier. A lost phone, missing QR code or inaccessible portal must not prevent essential care. Patient-held summaries supplement provider-to-provider exchange rather than replacing it. Repeating history, reconciling medicines and chasing referrals are institutional failures, not patient tasks.'),'The person should not be the integration engine. Institutional coordination comes first; patient-controlled sharing is additional.',cls='tinted') +
     section('The person in the ecosystem',diagram('02-patient-ecosystem.svg','Person and goals at the centre of community, primary, specialist and caregiver relationships, contributing to an authorised shared clinical view while each organisation keeps its own record.','Care relationships around the person, with authorised sharing rather than a central database.','A person and their goals sit above four care relationships: community care, primary care, specialist care, and family or caregivers. Each contributes to an authorised shared clinical view limited to what the person permits, for a stated purpose and period. Each organisation keeps its own record and governance authority; information is shared through contracts and consent rather than pooled by default. The person can see who accessed their information and request a correction. No central database is required, and assisted and offline channels remain available.'),'The person, not the platform, is the centre of the architecture. Shared information is not the same as pooled information.',cls='white') +
     section('Why journeys come first',
             '<p>Architecture is only useful if it helps someone receive care, understand their record or move between services. Each journey below ends with an explicit evidence status so that a described flow is never mistaken for a working one.</p>'
             '<p>None of these journeys requires a national digital identity, a personal smartphone or continuous internet access as a precondition for essential care.</p>') +
     ''.join(journey_section(j) for j in JOURNEYS) + permission_accessibility_html + delegation_html +
     section('The work has to fit the person',diagram('13-workload-capacity.svg','Two columns: healthcare workload on the left and personal capacity on the right; when workload exceeds capacity, care is missed and burden falls unevenly.','Apps and forms can add work. Infrastructure should remove unnecessary work rather than move it to patients and caregivers.','Work the system creates includes appointments and travel, forms and repeated intake, accounts and passwords, calls and chasing, reconciling conflicting information, and costs, connectivity and devices. Personal capacity includes health and energy, time and caring responsibilities, money, support, skills and language, and a device, connection and electricity. When workload exceeds capacity, care is missed and the burden falls unevenly. Measure time, steps, accounts, cost and anxiety before and after a change. An institution saving time is not an improvement if patients or caregivers do more.'),'A digital service is not an improvement if it moves work to the person. Measure the total burden, not only institutional efficiency.',cls='white')+section('Correcting a record without erasing history',diagram('14-correction-workflow.svg','Five steps: patient notices an error and requests correction; a clinician reviews; a new openEHR version preserves prior history; downstream summaries reconcile; the patient receives a plain-language outcome.','Correction is a workflow, not an overwrite. The patient can challenge; a named clinician decides; history and disagreement remain.','The patient notices an error and submits an accessible request by portal, phone, paper or assisted service. A named clinician reviews and accepts, declines or escalates with a reason, recording reviewer and date. If accepted, a new openEHR version is created while the earlier version and provenance remain; disagreement is recorded rather than silently overwritten. Downstream summaries and recipients are reconciled so a corrected result does not stay stale, with sync failures visible and retried. The patient receives a plain-language outcome explaining what changed, why and whom to contact if unresolved. Patients contribute information but do not overwrite clinically verified records; the institution decides, explains and remains accountable. Test unauthorised correction, concurrent update, duplicate request, wrong-patient match, stalled notification and delayed downstream sync.'),'Version history is necessary but not sufficient. Resolution needs a named human process and an accessible outcome.',cls='white')+section('Closed-loop care: delivery is not follow-up',diagram('15-closed-loop-care.svg','Six stages: transmitted, received, reviewed, responsibility accepted, action completed and patient informed, with failures and escalation.','A referral or result is not complete when the message is sent. It is complete when the action is done and the person knows.','Stage 1 is transmission: the interface accepted the message, which proves transport, not care. Stage 2 is receipt in the right service with a recorded acknowledgement. Stage 3 is clinical review, with reviewer and time visible. Stage 4 is accepted responsibility, with a named person owning the next step. Stage 5 is the action completed: appointment, treatment or reconciliation. Stage 6 is the patient informed, with a plain-language outcome and contact route. Each later stage needs an owner, timestamp, visible status and escalation. Foreseeable failures include a message delivered but never read, a visible but unreviewed result, a referral accepted by nobody, a cancelled appointment without notice, an unpropagated correction and a patient left to chase. Escalation and a named human fallback are part of the workflow.'),'Successful API delivery establishes only transmission. Test review, ownership, completion and patient notification.',cls='tinted')+section('One record, several ways in',diagram('16-access-channels.svg','A person reaches care through digital, telephone, in-person, paper, community worker or caregiver routes, all working with the same governed clinical record.','Different access channels, one clinical meaning. No channel is a precondition for essential care.','A person can reach care through a digital app, telephone, in-person or assisted desk, paper, a community health worker or a caregiver with separate scoped access. Each channel works with the same governed openEHR record, with provenance, versioning, access controls and audit. The channel can change without changing the clinical meaning. Assisted and paper routes are not inferior versions of care; they are part of the same service. Accessibility, language and authentication must work on every route. A smartphone, email address or digital identity is not assumed.'),'No channel is a precondition. Design the assisted route as a real service, not an exception.',cls='white')+section('Where accessibility meets clinical risk','<div class="prose"><p>Disability is often invisible, temporary or situational. A clinician may be colour-blind, hard of hearing, working in glare, recovering from an injury or carrying a high cognitive load. Those conditions change what is noticed and what is misread.</p><ul><li>A colour-only abnormal result can be missed by a colour-blind clinician or washed out by sunlight on a monitor.</li><li>An audible alert alone excludes a hard-of-hearing clinician; a visual alert alone excludes someone looking away.</li><li>A small dose field, crowded screen or one-handed temporary injury increases entry errors and misreads.</li><li>A dashboard that assumes a large screen or precise pointer excludes mobile, low-vision and motor-impaired users.</li></ul><p>Target WCAG 2.2 AA, and AAA for critical tasks where feasible. Test with disabled people and assistive technologies; never rely on colour, sound or pointer precision alone.</p></div>','Invisible and situational disabilities belong in clinical risk analysis, not only in a compliance checklist.',cls='tinted')+section('What these journeys do not show',
             '<p>They do not show procurement, legal basis, clinical validation, operational staffing or cost. Those belong in adoption planning and conformance evidence, and remain outstanding.</p>'
             '<div class="actions">' + btn('adoption.html', 'Adoption pathways') + btn('software.html', 'Software catalogue', True) + '</div>',
             cls='tinted'))

# Architecture
layers=[('Patient and service interfaces','Patient portals, clinician applications, mobile and community health worker tools, accessible public interfaces, offline and assisted channels.'),('Healthcare-specific services','Clinical record services, knowledge management, terminology, clinical interoperability, care coordination, referrals, diagnostics, medication and public health reporting.'),('Foundational clinical information','openEHR archetypes and templates, conforming repositories, AQL, clinical metadata, provenance and versioned clinical information.'),('Reusable digital public infrastructure','Identity, consent, registries, information mediation, workflow, messaging, payments, trust services and credentials, reused from GovStack where suitable.'),('Operational infrastructure','Hosting, security, observability, backup and recovery, deployment automation, configuration and offline synchronisation.')]
layer_html=''.join(f'<div class="stack-layer"><h3>{e(a)}</h3><p>{e(b)}</p></div>'+ (arrow() if i<len(layers)-1 else '') for i,(a,b) in enumerate(layers))

models=figure(block('Clinical community','Define and review clinical concepts','shared')+arrow()+block('Reusable archetypes','Blood pressure · Medication use · Symptoms · Care goals')+arrow()+f'<div class="diagram-grid">{block("Community visit","Relevant observations")}{block("Maternal care","Context-specific assessment")}{block("Specialist care","Detailed clinical context")}</div>'+arrow()+block('Different openEHR templates and applications','Shared meaning; local selection, constraints and presentation','light'),'Illustrative modelling pattern. Templates can combine and constrain multiple archetypes; the examples are not approved clinical models.')
fed=figure(block('Shared public capabilities','Common standards, registries, trust, knowledge and verification','shared')+arrow()+block('Policy-governed exchange','Authorized FHIR / openEHR interfaces · identity resolution · audit','accent')+arrow()+ '<div class="diagram-grid">'+''.join(f'<div class="federation-node"><h3>{e(t)}</h3><p>{e(d)}</p>{block("openEHR clinical record","Governed locally")}{block("Care workspace","Locally configured","light")}{block("Optional AI","Locally authorized","light")}</div>' for t,d in [('Community health service','Community authority and languages'),('Regional hospital','Specialist services and regional obligations'),('Primary care network','Organizational stewardship and team autonomy')])+'</div>'+arrow()+block('Person and authorized care team','Access appropriate information across services','shared'),'A federation of independently governed services, not necessarily a national database. Exchange policies and law determine what may be disclosed.')
ai_flow=figure(block('Clinical team or patient','Question, task or configuration request','shared')+arrow()+block('Local or distributed AI','Task router · model selection · abstention')+arrow()+block('Restricted APIs and MCP tools','Authorization · purpose · minimum data · audit','accent')+arrow()+f'<div class="diagram-grid two">{block("Clinical record","AQL / FHIR")}{block("Clinical knowledge","Approved models and guidance")}{block("Local policy","Versioned legislation and permissions")}{block("Terminology","Codes and reviewed translations")}</div>','Use authoritative data and deterministic services where possible. A model may assist with retrieval or structured drafting, but cannot become the clinical or legal authority.')
page('research.html','Research programme','Proposed questions, working papers, methods and cited references for open, patient-centred health infrastructure.',who_alignment_note('The alignment page links the seven WHO/ITU goals to OCC research questions and records what remains unverified.') +research_page_body)
page('architecture.html','The architecture','A person-centred clinical foundation, interoperable services and independently governed deployments.',head('Clinical information before software','openEHR is the required clinical information foundation. Use existing health standards and GovStack-inspired implementation practices to deliver independently replaceable capabilities.','Architecture') +who_alignment_note('See how OCC’s openEHR requirement, federation and governance choices relate to the WHO and ITU draft reference architecture.') +section('Architecture at a glance',diagram('01-five-layers.svg','Five stacked layers: patient and service interfaces, healthcare-specific services, the openEHR clinical information foundation, reusable GovStack digital public infrastructure, and operational infrastructure, with a cross-cutting obligations band.','Five conceptual layers, with openEHR fixed as the clinical foundation and GovStack reused for shared digital infrastructure.','Layer 1 covers patient portals, clinician applications, mobile and community health worker tools, accessible public interfaces and offline or assisted channels. Layer 2 covers clinical records, knowledge management, terminology, interoperability, care coordination, referrals, diagnostics, medication and public health reporting. Layer 3 is the openEHR clinical information foundation: archetypes and templates, conforming repositories, AQL, clinical metadata, provenance and versioning. Layer 4 is reusable GovStack infrastructure: identity, consent, registries, information mediation, workflow, messaging, payments, credentials and trust services. Layer 5 is operational infrastructure: hosting, security, observability, backup and recovery, deployment, configuration and synchronisation. A cross-cutting band covers accessibility, privacy and security, clinical safety, sustainability, governance and resilience.'),'The layers are responsibilities, not a mandatory deployment order. A small service can start with one layer and expand. Key terms in this diagram are AQL, FHIR and SNOMED CT; each is expanded on first use and linked in the glossary.',cls='white') +section('Standards and their responsibilities',diagram('03-standards-roles.svg','openEHR holds the longitudinal record, FHIR carries exchange and application interfaces, and terminology supplies codes used by both; the openEHR to FHIR mapping declares loss.','Three different jobs: the record, the exchange and the codes. Do not treat them as interchangeable.','openEHR is the longitudinal, versioned clinical record with archetypes, governed templates, AQL, provenance and history, and is the fixed foundation. FHIR provides profiles and APIs for exchange, external systems and patient access, as a bounded view of the record. A mapping connects openEHR and FHIR but declares loss and carries no round-trip guarantee. Terminology, including SNOMED CT, LOINC, ICD and UCUM, supplies codes and bindings used by both; licensed editions and national extensions apply. FHIR can also persist data, but that does not make it the OCC clinical foundation. Mappings are clinical and technical artefacts, not equivalence claims.'),'Each standard has a job. Using FHIR for exchange does not make it the record, and terminology licensing is separate from software licensing.',cls='tinted') +section('Coexistence with existing systems',diagram('08-legacy-coexistence.svg','Existing EHR and applications on the left, a FHIR boundary with versioned profiles and declared loss in the middle, and the openEHR foundation with new applications on the right.','Legacy systems stay authoritative within an agreed scope while an openEHR service is added alongside.','An existing EHR keeps its clinical applications, workflows, records and contracts in service. A FHIR boundary carries versioned profiles, declared mapping loss, identity and consent; it must be validated before use. The openEHR foundation holds the longitudinal record, templates, versions, AQL and provenance for a new bounded service, one clinical domain at a time. Authority is agreed per information domain: who may read, who may write, and which system is authoritative. Migration is optional; legacy records remain authoritative within scope until an approved, tested transition, and read-only exchange is a legitimate long-term arrangement. Every change needs validation, reconciliation, fallback and human oversight.'),'Keep what works. Add one bounded capability. Agree who is authoritative before the first exchange.',cls='white') +section('Build on what already exists',f'<div class="layout-split"><div><p>Healthcare infrastructure combines specialized clinical services with shared government capabilities. OCC uses existing standards for their intended purposes instead of creating a competing clinical or exchange specification.</p><p>Start with the services and systems already in place. For clinical information in OCC, use openEHR as the common foundation. Legacy records remain under their existing stewardship until an approved migration or exchange arrangement is in place. Hosting and storage topology can vary.</p><p>Reuse relevant GovStack building blocks and published health standards. Agree the versions, profiles, supported operations and tests needed for the selected service. Contribute missing requirements and improvements to the appropriate upstream communities.</p><p>{link(GOV,"Explore the GovStack architecture")}</p></div>{figure(layer_html,"Illustrative view of the capabilities OCC brings together. The groups are not a mandatory deployment order or a new technical standard.")}</div>')+section('Clinically led design',"<div class=\"prose\"><p class=\"tagline\">If the data is not meaningful to the clinician recording it, it will not be safe for the clinician receiving it.</p><p>Recording is a clinical act. A form, default, code or alert changes what a clinician notices and hands over. If the data model serves reporting rather than care, clinicians work around it, and the next clinician and public health receive a weaker record.</p><ul><li>Start from the care decision and the handover, then define the data elements.</li><li>Clinicians, patients and caregivers review fields, terminology, defaults, alerts and correction routes; clinical sign-off is separate from technical sign-off.</li><li>Every coded field has a definition, code system, allowable unknown and a reason to exist.</li><li>The record supports transfer of information, responsibility and accountability, not only export.</li><li>Clinicians see what happened to the data: corrections, quality feedback and aggregate results.</li></ul><p>A national strategy needs a clinically defined minimum data set, one recording with multiple governed uses, national clinical governance, terminology stewardship and local adaptation without forking the clinical model. Parallel reporting forms, indicators without denominators and dashboards without feedback undermine both care and public health.</p><p><a href=\"docs/research/clinically-led-design.md\">Clinically led design and national public-health strategy</a> sets out the evidence, failure modes and tests. The evidence is moderate and heterogeneous; OCC has not run a clinical usability or handover study.</p></div>","Clinical leadership is not a communications workstream. It determines which data exists, what it means and whether it is safe to reuse.",cls='white')+section('Structural and semantic interoperability','<div class="prose"><p>Structural interoperability moves data between systems. Semantic interoperability preserves what the data means. OCC needs both, and they are different tests.</p><p>openEHR defines the structure and persistence of the clinical record. FHIR defines exchange and terminology interfaces. SNOMED CT supplies clinical concepts, LOINC many observations and laboratory tests, UCUM units, and ICD classification for statistics. A terminology service resolves, validates and expands those concepts; it is not the patient record.</p><div class="tablewrap"><table><caption>Responsibilities at the semantic boundary</caption><thead><tr><th scope="col">Component</th><th scope="col">Responsibility</th><th scope="col">Not responsible for</th></tr></thead><tbody><tr><th scope="row">openEHR</th><td>Clinical information model and persistence</td><td>Terminology content or licensing</td></tr><tr><th scope="row">FHIR</th><td>Exchange and terminology interfaces</td><td>Being the authoritative record</td></tr><tr><th scope="row">SNOMED CT</th><td>Clinical concepts and relationships</td><td>Record structure or local governance</td></tr><tr><th scope="row">Terminology service</th><td>Lookup, validation, expansion, mapping</td><td>Owning the clinical record</td></tr><tr><th scope="row">DHIS2</th><td>Aggregate population-health reporting</td><td>Patient-level clinical care</td></tr></tbody></table></div><p>A stored clinical fact keeps the code, code-system identifier, edition or version and the display term as recorded. A later terminology release must not silently rewrite that history. When the service is unavailable, care continues with cached validated bindings or an explicit unknown state, never an invented code.</p><p><a href="docs/profiles/terminology.md">Terminology profile</a> and <a href="docs/research/terminology-licensing.md">licensing evidence</a> set out the capability tiers, OCL and Snowstorm comparison, and rights checklist. No candidate service has been tested by OCC.</p></div>','Terminology supports the record; it does not become the record. Preserve what was recorded, and degrade explicitly when a service is unavailable.',cls='white')+section('The same meaning across applications',diagram('11-preserving-meaning.svg','A patient encounter becomes coded facts using SNOMED CT, LOINC and UCUM, stored in a versioned openEHR record and read later by another team using another application, with code, system, version and display retained.','A person, a coded encounter, a versioned openEHR record and later care in another application: the meaning survives the software change.','A patient encounter is recorded as coded clinical facts using SNOMED CT concepts, LOINC observations and UCUM units, each with its code system and version. The facts are stored in a versioned openEHR composition with provenance and author, and a correction keeps its history. A later care team in another region, using another application, reads the same meaning because the code, code system, edition or version and the display term as recorded are retained. The application can be replaced without erasing the clinical fact; a later terminology release must not silently rewrite the record. Terminology supports the record, FHIR carries exchange, and openEHR is the record.'),'Start with the person and the encounter, not the server. The technical boundary exists so the meaning can survive.',cls='tinted')+section('The clinical model belongs to the care community',f'<div class="prose"><p><strong>openEHR is the required clinical foundation of OCC.</strong> Its Reference Model, archetypes, templates, longitudinal record semantics and AQL provide a clinical information architecture independent of any repository product. Care teams adapt templates under clinical governance. Independent conformant repositories can be replaced; openEHR itself is not a substitution target.</p><p><strong>HL7 FHIR</strong> supports exchange and application integration through resources, profiles and APIs. FHIR can also persist information and openEHR also has APIs. Within OCC, FHIR representations complement the authoritative openEHR clinical record, rather than replacing it.</p><p><strong>SNOMED CT</strong> supplies clinically meaningful concepts, identifiers, relationships and terminology bindings used by both openEHR and FHIR. It is not a record model or exchange protocol. Maintain terminology editions, national extensions, reference sets and mappings. Other code systems, such as LOINC, ICD and UCUM, are used where required.</p><p>A mapping is a clinical and technical artifact, not a guarantee of equivalence. Validate the chosen concepts, context, units, identifiers, missing information and provenance.</p><p>{link("https://specifications.openehr.org/releases/AM/latest/Overview.html","Archetype technology")} · {link("https://www.nature.com/articles/s44482-026-00037-3","FHIRconnect research")} · {link("https://www.snomed.org/what-is-snomed-ct","SNOMED CT")}</p></div>'+illus('02-clinical-models.svg')+alt_view('Simplified flow diagram: archetypes to applications', models, 'This version shows the chain from clinical community to archetypes, templates and applications, with several example archetypes. The illustration above follows one blood-pressure example through three care settings.'),cls='white')+section('What stays fixed, what can change',grid([card('Fixed: openEHR clinical foundation','<p>Preserve the Reference Model, versioned archetypes, approved templates, record history, provenance, clinical queries and terminology bindings across implementation changes. Govern model evolution explicitly; fixed does not mean frozen.</p>'),card('Complementary: FHIR and SNOMED CT','<p>Maintain versioned exchange profiles and clinical terminology bindings. Replace servers or adapters, not the meaning of the data. FHIR-only systems can interoperate at the boundary without replacing the OCC clinical record. Billing, identity, scheduling and other nonclinical services need not use openEHR for their own internal data.</p>'),card('Replaceable: implementations and suppliers','<p>Choose among compatible openEHR repositories, clinical applications, integration services, terminology servers, infrastructure and optional AI. Demonstrate semantic and operational continuity before accepting a replacement.</p>')])+illus('03-architecture.svg')+callout('<p><strong>Illustrative example:</strong> A clinician records a clinical observation in an openEHR template. A SNOMED CT binding identifies a coded clinical finding where appropriate; a FHIR profile represents the relevant information for an authorized exchange. If the clinical application or repository changes, the record, context and codes must remain intact.</p>')+ '<p>SNOMED CT content is licensed separately from open-source terminology software. Register use and verify applicable national and affiliate licensing, distribution rights and fees, especially outside member territories. '+link('https://www.snomed.org/get-snomed','SNOMED CT licensing')+'</p>',cls='tinted')+section('Trust boundaries',diagram('10-trust-boundaries.svg','Four zones: person, care team, organisation, and external or public-health recipients, separated by consent, role and aggregate boundaries.','Every boundary enforces a decision: consent and purpose, role and authorization, or aggregation without identifiers.','The person holds goals, preferences and consent choices and can refuse or withdraw; assisted and printed channels remain. The care team accesses the record through a care relationship with role and purpose checks; emergency access is time-bound and reviewed. The organisation stewards the record, applies lawful basis and retention, and needs an agreement for transfers rather than a login. External and public-health recipients receive aggregates without patient identifiers, with small-number suppression; individual-level reporting needs explicit justification. Audit every access and disclosure, keep the minimum data, and support correction and withdrawal. A valid login is not authorization, consent is not the only lawful basis, and aggregation is not anonymisation by default. If consent, identity or exchange is unavailable, care continues through an audited fallback.'),'Access is a decision, not a connection. The boundaries apply even when the same supplier runs both sides.',cls='white')+section('Federate authority and information',illus('07-federated-care.svg')+alt_view('Simplified flow diagram: federation and governance', fed, 'This version foregrounds shared public capabilities and policy-governed exchange. The illustration foregrounds the person and the authority each organisation keeps over its own record.')+grid([card('National and regional','<p>Coordinate shared services, regulation and investments. Do not assume unrestricted access to every record.</p>'),card('Indigenous and community','<p>Respect independent jurisdiction, collective data rights and community-defined protocols. No one governance model fits all peoples.</p>'),card('Institution, team and individual','<p>Institutions steward information; authorized teams shape workflows. Patients have applicable rights to access, privacy and participation. Clinical autonomy is not ownership of patient data.</p>')]),'Participation in shared infrastructure need not require uniform hosting or governance.','tinted')+section('Local adaptations must remain possible',grid([card('Language and terminology','<p>Separate translatable interface text from versioned clinical codes and validated translations. Support right-to-left scripts, regional formats, language tags and locally governed terminology.</p>'),card('Law and community policy','<p>Maintain jurisdiction-specific policy packages with source, effective date, owner and approval. Resolve overlapping authorities through agreed legal and governance processes, not blind inheritance.</p>'),card('Accessibility by default','<p>Target WCAG 2.2 AA; critical clinical tasks should meet AAA where feasible. Design for invisible, temporary and situational disability—colour vision, hearing, glare, injury and cognitive load—and test with disabled people and assistive technologies, not only scanners.</p>')]),cls='white')+section('Intelligence is an optional service',illus('09-optional-ai.svg')+alt_view('Simplified flow diagram: the AI request path', ai_flow, 'This version makes the request path and the four knowledge sources explicit. The illustration makes clear that essential care continues when AI is switched off.')+'<p>Small language models may support local summarization, translation and drafting with appropriate validation. Distributed inference, federated learning and federated retrieval are different techniques. Prioritize local or independently hosted task-specific models, and keep all essential care functional with AI disabled.</p><p>MCP standardizes tool access, not clinical semantics, authorization or truth. Constrain tools, verify returned evidence, use deterministic validation, handle missing evidence and require human review. Hallucinations cannot be guaranteed away.</p><p>'+link('https://modelcontextprotocol.io/','Model Context Protocol')+'</p>'+section('Cross-cutting requirements','<ul class="candidates"><li><strong>Accessibility:</strong> WCAG 2.2 AA for interfaces and ATAG-informed authoring; test with disabled people, not only scanners.</li><li><strong>Privacy and security:</strong> purpose limitation, minimum data, role- and context-aware authorization, audit and emergency access.</li><li><strong>Clinical safety:</strong> validation, human review and safe failure states; no AI or automation becomes the clinical authority.</li><li><strong>Sustainability:</strong> efficient infrastructure, low-bandwidth and offline operation, device longevity and sustainable maintenance.</li><li><strong>Data governance and rights:</strong> lawful basis, community authority, correction, retention and jurisdiction-specific rules.</li><li><strong>Resilience and internationalisation:</strong> graceful degradation, recovery and local language support.</li></ul>','These obligations apply across every layer and are architecture requirements, not optional product features.','tinted') + governance_principles_html + continuity_diagram_html + authorization_model_html + authorization_lifecycle_html))

# Comparison
compare_body = head('Two views of one concept','The same concepts are drawn twice: a detailed SVG illustration and a simplified flow diagram. They are companions for different readers, not competing versions.','Comparison')
compare_body += section('Why keep both', grid([
    card('The illustration adds detail','<p>The SVG shows more relationships at once: who acts, what is exchanged and where authority sits. Its labels are positioned inside the artwork.</p>'),
    card('The flow diagram adds simplicity','<p>The HTML/CSS version reduces each concept to a few blocks and a sentence. It uses page text, so it reflows, survives translation and stays legible on a small screen.</p>', cls='card-accent')]),
    'Neither drawing carries the full meaning; the prose around each one holds the requirements. The two views offer different routes into the same idea.', cls='white')
compare_body += section('Side by side',
    compare_pair('02-clinical-models.svg', models, 'The flow version keeps the archetype-to-template chain and names several example archetypes; the illustration follows a single blood-pressure example into three care settings.')
    + compare_pair('07-federated-care.svg', fed, 'The flow version foregrounds shared capabilities and policy-governed exchange; the illustration foregrounds the person and each organisation keeping authority over its own record.')
    + compare_pair('09-optional-ai.svg', ai_flow, 'The flow version makes the request path and four knowledge sources explicit; the illustration makes clear that care continues with AI switched off.'),
    'Shown at equal column width. The illustrations are drawn on a 1000-unit canvas, so their labels appear smaller here than at full size; open one to read it at scale.', cls='tinted compare-wide')
compare_body += section('Where they appear','<p>Each illustration is the primary diagram on <a href="architecture.html">the architecture page</a>, with its simplified flow diagram in a disclosure underneath. The written description under every illustration remains the authoritative text alternative for both views.</p>')
page('compare.html','Two views of one concept','Compare the detailed SVG illustrations with the simplified CSS flow diagrams drawn from the same content.',compare_body)

# Building block catalogue
CATEGORY_LABEL = {
    'shared-public-infrastructure': 'Shared public infrastructure',
    'healthcare-specific-infrastructure': 'Healthcare-specific infrastructure',
    'proposed-occ-capability': 'Proposed OCC capabilities',
}
CLASS_LABEL = {
    'direct-reuse': 'Direct reuse',
    'healthcare-profile': 'Healthcare profile',
    'extension': 'Extension',
    'healthcare-native': 'Healthcare-native',
    'cross-cutting': 'Cross-cutting',
    'research': 'Research',
}
STATUS_LABEL = {
    'required-foundation': 'Required foundation',
    'occ-proposed': 'OCC proposal',
    'upstream-specification': 'Upstream specification',
}
def block_card(b):
    spec = (b.get('specifications') or [None])[0]
    spec_html = ''
    if spec:
        spec_html = (f'<p class="small">Specification: {link(spec["url"], spec["organization"])} · '
                     f'{e(spec.get("version") or "version not verified")} · '
                     f'{e(spec.get("maturity") or "maturity unknown")}</p>')
    if b['software_ids']:
        sw = ('<h4>Software identified</h4><ul class="candidates">' + ''.join(
            f'<li><a href="software.html#{sid}">{e(SOFTWARE_BY_ID[sid]["name"])}</a> '
            f'<small>{e(SOFTWARE_BY_ID[sid]["licensing"]["classification"])}</small></li>'
            for sid in b['software_ids']) + '</ul>')
    else:
        sw = ('<h4>Software identified</h4><p>None in this draft. This records a gap; it does not claim that no '
              'implementation exists.</p>')
    who = ''
    if b['who_components']:
        who = ('<h4>WHO DPI-H components</h4><ul class="candidates">' + ''.join(
            f'<li>{e(WHO_BY_ID[w]["name"])}</li>' for w in b['who_components']) + '</ul>')
    rel = ''
    if b['related_blocks']:
        rel = ('<p class="small">Related blocks: ' + ' · '.join(
            link('building-blocks.html#' + r, BLOCKS_BY_ID[r]['name']) for r in b['related_blocks']) + '</p>')
    contract = (f'<h4>Proposed capability contract</h4><p>{e(b["capability_contract"])}</p>'
                if b.get('capability_contract') else '')
    reqs = ''
    if REQUIREMENTS_BY_BLOCK.get(b['id']):
        items = ''.join(f'<li><code>{e(r["id"])}</code> <small>{e(r["type"])}</small> {e(r["statement"])}</li>'
                        for r in REQUIREMENTS_BY_BLOCK[b['id']])
        reqs = f'<h4>Requirements</h4><ul class="candidates">{items}</ul>'
    tests = (f'<h4>Acceptance evidence</h4><p>{e(b["acceptance_tests"][0])}</p>'
             if b.get('acceptance_tests') else '')
    gap = (f'<h4>Missing or uncertain</h4><p>{e(b["known_gap"])}</p>' if b.get('known_gap') else '')
    profile = (f'<p class="small">Healthcare profile: <a href="{e(b["profile_document"], quote=True)}">read the profile</a></p>'
               if b.get('profile_document') else '')
    health = b['healthcare_application']
    extra = ''.join(f'<li>{e(x)}</li>' for x in health['additional_requirements'])
    return (f'<article class="card block-card" id="{b["id"]}" data-group="{b["category"]}">'
            f'<p class="statusline"><span class="tag neutral">{e(CATEGORY_LABEL[b["category"]])}</span>'
            f'<span class="tag gap">{e(STATUS_LABEL[b["status"]])}</span>'
            f'<span class="tag neutral">{e(CLASS_LABEL[b["classification"]])}</span></p>'
            f'<h3 class="card-title">{e(b["name"])}</h3><p class="reqs">Capability: {e(b["role"])}</p>'
            f'<p>{e(b["purpose"])}</p>{spec_html}<div class="details">{contract}{reqs}{sw}'
            f'<h4>Healthcare application</h4><p>{e(health["summary"])}</p><ul class="candidates">{extra}</ul>'
            f'{who}{tests}{gap}{rel}{profile}</div></article>')

cards = [block_card(b) for b in BLOCKS]

def who_row(w):
    mapped = ' · '.join(link('building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']) for b in w['block_ids'])
    return f'<tr><th scope="row"><a href="who-dpi-h.html#who-{w["id"]}">{e(w["name"])}</a></th><td>{e(w["summary"])}</td><td>{mapped}</td></tr>'
who_table = ('<div class="tablewrap" tabindex="0" role="region" aria-label="WHO DPI-H components and mapped blocks">'
             '<table><caption>WHO DPI-H components and candidate OCC block mappings</caption>'
             '<thead><tr><th scope="col">Component</th><th scope="col">Purpose</th><th scope="col">Mapped blocks</th></tr></thead><tbody>'
             + ''.join(who_row(w) for w in WHO_COMPONENTS) + '</tbody></table></div>')

filters = ('''<div class="filters" id="catalogue-filters" hidden><div class="field">'''
           '''<label for="search-blocks">Search capabilities, specifications or software</label>'''
           '''<input type="search" id="search-blocks" placeholder="e.g. FHIR, consent or registry"></div>'''
           '''<div class="field"><label for="group-filter">Architectural category</label><select id="group-filter">'''
           '''<option value="">All categories</option>'''
           '''<option value="shared-public-infrastructure">Shared public infrastructure</option>'''
           '''<option value="healthcare-specific-infrastructure">Healthcare-specific infrastructure</option>'''
           '''<option value="proposed-occ-capability">Proposed OCC capabilities</option></select></div></div>'''
           f'<p class="small" id="catalogue-count" role="status">{len(BLOCKS)} building blocks: '
           f'{sum(1 for b in BLOCKS if b["classification"] == "direct-reuse")} GovStack capabilities, '
           f'{sum(1 for b in BLOCKS if b["classification"] in {"healthcare-profile", "healthcare-native", "extension"})} healthcare and OCC blocks, '
           f'{sum(1 for b in BLOCKS if b["classification"] == "research")} research candidates and '
           f'{sum(1 for b in BLOCKS if b["classification"] == "cross-cutting")} shared architecture baseline.</p>')

def govstack_observed_value(observation):
    if observation['state'] == 'present':
        return observation['value']
    return {
        'missing': 'missing',
        'unknown': 'unknown',
        'explicitly-absent': 'explicitly absent',
    }.get(observation['state'], observation['state'])

govstack_source_rows = []
govstack_discrepancies = []
for source in GOVSTACK_SOURCES:
    block_id = source.get('block_id')
    if block_id and block_id in BLOCKS_BY_ID:
        block_cell = link('building-blocks.html#' + block_id, BLOCKS_BY_ID[block_id]['name'])
    else:
        block_cell = '—'
    published = (link(source['canonical_url'], 'published page') if source['canonical_url']
                 else 'no published page found')
    status = ('Draft preview' if source['publication_status'] == 'draft-preview' else 'Published')
    status += f" · {source['review_status']}"
    govstack_source_rows.append(
        f'<tr><th scope="row">{link(source["preview_url"], source["title"])} '
        f'<span class="small">({published})</span></th>'
        f'<td>{e(govstack_observed_value(source["declared_version"]))}</td>'
        f'<td>{e(source["ref"])}</td>'
        f'<td><code>{e(source["displayed_revision"])}</code></td>'
        f'<td><code>{e(source["snapshot_id"])}</code></td>'
        f'<td>{block_cell}</td>'
        f'<td>{e(status)}<br><span class="small">{e(source["checked_at"])}</span></td></tr>')
    for note in source.get('discrepancies', []):
        govstack_discrepancies.append(f'<li><strong>{e(source["title"])}:</strong> {e(note)}</li>')

govstack_source_section = section(
    'GovStack beta preview provenance',
    '<p>Three GovStack beta previews were rechecked on 2026-12-22. The table records what the preview '
    'page itself displayed, its repository ref and snapshot, and which OCC block, if any, the source '
    'can describe. These are <strong>draft previews, not released specifications</strong>; the content '
    'of the published pages was not compared with them. The published addresses and versions were '
    'checked on 2026-12-30 and are listed under recorded discrepancies. '
    + link('data/govstack-sources.json', 'Read the source register (JSON)')
    + ' · ' + link('data/catalogue.json', 'Catalogue export (JSON)')
    + ' · ' + link('docs/upstream/govstack-provenance.md', 'Provenance method and questions') + '.</p>'
    + '<div class="tablewrap" tabindex="0" role="region" aria-label="GovStack beta preview provenance">'
    + '<table><caption>GovStack beta previews observed 2026-12-22; declarations are not a release or '
    + 'maturity claim</caption><thead><tr>'
    + '<th scope="col">Specification (preview; published page)</th>'
    + '<th scope="col">Declared version</th><th scope="col">Repository ref</th>'
    + '<th scope="col">Displayed revision</th><th scope="col">Content snapshot</th>'
    + '<th scope="col">OCC block</th><th scope="col">Status and checked date</th>'
    + '</tr></thead><tbody>' + ''.join(govstack_source_rows) + '</tbody></table></div>'
    + ('<h3>Recorded discrepancies</h3><ul class="candidates">' + ''.join(govstack_discrepancies) + '</ul>'
       if govstack_discrepancies else ''),
    'Draft observations stay separate from published references. Every value is either sourced or '
    'recorded as missing, unknown or explicitly absent.',
    cls='white', ident='govstack-beta-preview-provenance')

govstack_mapping_rows = []
govstack_mapping_details = []
govstack_mapping_counts = {
    key: sum(1 for item in GOVSTACK_MAPPINGS if item['relationship'] == key)
    for key in GOVSTACK_MAPPINGS_DOC['relationship_definitions']
}
govstack_working_label_rows = []
for label in GOVSTACK_MAPPINGS_DOC.get('provisional_working_labels', []):
    source = GOVSTACK_SOURCES_BY_ID.get(label['source_key'])
    locator = label['locator']
    label_commit = govstack_observed_value(source['immutable_commit']) if source else ''
    label_url = None
    if source and label_commit:
        label_url = source['repository'].rstrip('/') + '/blob/' + label_commit + '/' + locator['file']
        if locator.get('line'):
            label_url += f"#L{locator['line']}"
    mapping_links = ' · '.join(
        link('#' + mapping_id, mapping_id) for mapping_id in label.get('mapping_ids', [])
    ) or '—'
    title = link(label_url, label['title']) if label_url else e(label['title'])
    govstack_working_label_rows.append(
        f'<tr><td><code>{e(label["label"])}</code></td><td>{title}</td>'
        f'<td>{e(label["upstream_level"])} / {e(label["upstream_status"])}</td>'
        f'<td>{e(locator["file"])} line {locator.get("line", "—")}</td>'
        f'<td>{mapping_links}</td></tr>')
for mapping in sorted(GOVSTACK_MAPPINGS, key=lambda item: item['id']):
    source = GOVSTACK_SOURCES_BY_ID.get(mapping['source_key'])
    locator = mapping.get('upstream_locator')
    commit = govstack_observed_value(source['immutable_commit']) if source else ''
    upstream_url = None
    if source and locator and commit:
        upstream_url = (source['repository'].rstrip('/') + '/blob/' + commit + '/'
                        + locator['file'])
        if locator.get('line'):
            upstream_url += f"#L{locator['line']}"
    if mapping.get('upstream_requirement_id'):
        upstream_text = 'Wallet requirement ' + mapping['upstream_requirement_id']
    elif mapping.get('upstream_working_label'):
        upstream_text = mapping['upstream_working_label'] + ' (provisional working label)'
    elif mapping['relationship'] == 'occ-addition':
        upstream_text = 'No upstream requirement; OCC addition'
    else:
        upstream_text = 'No matching upstream requirement located'
    upstream_html = link(upstream_url, upstream_text) if upstream_url else e(upstream_text)
    level = mapping.get('upstream_level') or 'not assigned'
    upstream_status = mapping.get('upstream_status') or 'not assigned'
    condition_text = '; '.join(mapping.get('conditions') or []) or 'none'
    evidence = mapping.get('evidence_refs') or []
    evidence_html = (' · '.join(link(ref, ref) for ref in evidence) if evidence
                     else 'none recorded; no test run')
    reviewer = mapping.get('reviewer_status') or 'not-reviewed'
    if mapping.get('reviewer'):
        reviewer += ' — ' + mapping['reviewer']
    govstack_mapping_rows.append(
        f'<tr><td><a href="#{e(mapping["id"])}"><code>{e(mapping["id"])}</code></a></td>'
        f'<td>{e(mapping["check_label"])}</td>'
        f'<td>{link("requirements.html#" + mapping["occ_requirement_id"], mapping["occ_requirement_id"])}</td>'
        f'<td>{upstream_html}</td>'
        f'<td>{e(level)} / {e(upstream_status)}</td>'
        f'<td>{e(mapping["relationship"])}</td>'
        f'<td>{e(mapping["test_outcome"])}</td></tr>')
    change_note = ''
    if mapping['id'] in govstack_changes:
        change, row = govstack_changes[mapping['id']]
        change_note = (f'<p><strong>Removed upstream.</strong> Not in version {e(change["published_version"])}, checked '
                       f'{e(change["checked_at"])}. {e(row["not_covered"])}</p>')
    govstack_mapping_details.append(
        f'<details class="mapping-detail" id="{e(mapping["id"])}">'
        f'<summary><code>{e(mapping["id"])}</code> · {e(mapping["check_label"])} · '
        f'{e(mapping["relationship"])}</summary>{change_note}'
        f'<p><strong>Rationale.</strong> {e(mapping["rationale"])}</p>'
        f'<p><strong>Conditions.</strong> {e(condition_text)}</p>'
        f'<p><strong>Verification method.</strong> {e(mapping["verification_method"])}</p>'
        f'<p><strong>Upstream wording.</strong> {upstream_html}'
        + (f' — {e(locator["file"])}'
           + (f' line {locator["line"]}' if locator.get('line') else '')
           + f' ({e(locator["detail"])})' if locator else '')
        + f'. Declared level: {e(level)}; upstream status: {e(upstream_status)}.</p>'
        f'<p><strong>Test outcome.</strong> {e(mapping["test_outcome"])}; evidence: {evidence_html}. '
        f'<strong>Reviewer status.</strong> {e(reviewer)}.</p>'
        f'<p class="small">Source: {link(source["preview_url"], source["title"])} '
        f'({e(source["declared_version"]["value"])}, revision '
        f'<code>{e(source["displayed_revision"])}</code>).</p></details>')

govstack_change_html = ''
for change in GOVSTACK_MAPPINGS_DOC.get('upstream_changes', []):
    rows = ''
    for row in change['mappings']:
        closest = '<br>'.join(
            f'{link(x["url"], x["requirement_id"])} ({e(x["level"])}, {e(x["module"])})' for x in row['closest']) or 'None found'
        check = next(m['check_label'] for m in GOVSTACK_MAPPINGS if m['id'] == row['mapping_id'])
        rows += (f'<tr><th scope="row"><a href="#{e(row["mapping_id"])}"><code>{e(row["mapping_id"])}</code></a><br>{e(check)}</th>'
                 f'<td>{closest}</td><td>{e(row["not_covered"])}</td></tr>')
    title = f'Document Management {change["published_version"]}'
    govstack_change_html += section(
        f'What changed in {e(title)}',
        f'<div class="callout warning"><p>{e(change["summary"])}</p></div>'
        f'<p>The mappings in the crosswalk stay as a dated record of the 0.6 draft. The closest requirements were found on '
        f'{e(change["checked_at"])} and are <strong>unreviewed candidates</strong>, not new mappings. Those in '
        f'<code>records-management</code> apply only to software that claims that extension. '
        + link(change['changelog_url'], 'Read the GovStack changelog') + '.</p>'
        + f'<div class="tablewrap" tabindex="0" role="region" aria-label="{e(title)} changes">'
        + f'<table class="readable-table"><caption>Mappings whose source section was removed, and the closest requirements in {e(change["published_version"])}</caption>'
        + '<thead><tr><th scope="col">Mapping</th><th scope="col">Closest requirement</th>'
        + '<th scope="col">What is not covered</th></tr></thead><tbody>' + rows + '</tbody></table></div>',
        cls='white', ident='document-management-1-0-rc')

govstack_mapping_section = section(
    'GovStack requirement crosswalk',
    '<p>' + str(len(GOVSTACK_MAPPINGS)) + ' candidate mapping rows connect existing proposed OCC '
    'requirements to the Wallet 2.0-draft preview at <code>180a420b</code> and the Document '
    'Management 0.6-draft test preview at <code>3785bbd1</code>. The Wallet rows cover four '
    'independently testable checks: minimum disclosure, status checking, offline freshness and '
    'record-access denial. The Document Management research rows add status without content, '
    'requester-scoped time-limited grants, release history and supersession notifications. The '
    'rows are candidates for review, not evidence that any product implements the outcome. '
    'Upstream level, OCC obligation and actual test outcome are separate fields; every row is '
    'still <code>not-tested</code>. Existing WHO/ITU Appendix C traces are unchanged.</p>'
    + '<p class="small"><strong>Relationship counts (rows, not products):</strong> '
    + ' · '.join(f'{e(key)}: {value}' for key, value in govstack_mapping_counts.items()) + '.</p>'
    + '<div class="tablewrap" tabindex="0" role="region" aria-label="GovStack requirement crosswalk">'
    + '<table><caption>Candidate mapping rows against the pinned Wallet and Document Management '
    + 'previews</caption><thead><tr>'
    + '<th scope="col">Mapping</th><th scope="col">Check</th><th scope="col">OCC requirement</th>'
    + '<th scope="col">Upstream requirement</th><th scope="col">Upstream level / status</th>'
    + '<th scope="col">Relationship</th><th scope="col">Test outcome</th></tr></thead><tbody>'
    + ''.join(govstack_mapping_rows) + '</tbody></table></div>'
    + '<h3>Provisional Document Management working labels</h3>'
    + '<p class="small">DOC-1 to DOC-9 are working labels from YAML comments at the pinned '
    + 'Document Management source, not issued upstream ids. The level and DRAFT status are from '
    + 'that source.</p>'
    + '<div class="tablewrap" tabindex="0" role="region" aria-label="Provisional Document Management working labels">'
    + '<table><caption>Document Management working labels recorded as provisional, not issued ids</caption>'
    + '<thead><tr><th scope="col">Working label</th><th scope="col">Subject</th>'
    + '<th scope="col">Level / status</th><th scope="col">Source locator</th>'
    + '<th scope="col">Mapping</th></tr></thead><tbody>'
    + ''.join(govstack_working_label_rows) + '</tbody></table></div>'
    + '<h3>Mapping rationale and checks</h3>' + ''.join(govstack_mapping_details)
    + '<p class="small">'
    + link('data/govstack-mappings.json', 'Read the mapping register (JSON)')
    + ' · ' + link('data/govstack-sources.json', 'Source register (JSON)')
    + ' · ' + link('docs/upstream/govstack-mappings.md', 'Mapping method and missing-value rules')
    + '</p>',
    'A candidate row is one edge between an OCC requirement and an upstream requirement or a '
    'recorded gap. One requirement may have many rows; one upstream requirement may later link '
    'to more than one OCC requirement.',
    cls='white', ident='govstack-wallet-requirement-crosswalk')

page('building-blocks.html', 'Building blocks',
     'Explore the normalized catalogue of shared, healthcare-specific and proposed OCC capabilities.',
     head('Choose capabilities, not products',
          'A block describes a responsibility and an interface. GovStack provides reusable shared infrastructure; WHO DPI-H and openEHR inform the healthcare layer; OCC proposes what is missing. openEHR remains the required clinical foundation.',
          'Building blocks') +
     section('How the pieces combine',
             diagram('04-govstack-infrastructure.svg',
                     'Nine reusable GovStack blocks in a grid, with identity, consent, registries and information mediation marked as needing a healthcare profile.',
                     'Reusable GovStack infrastructure, with healthcare profiles only where the generic block is insufficient.',
                     'Nine reusable blocks: identity, consent and registries in the first row; information mediator, workflow and messaging in the second; payments, credentials and trust services in the third. Identity, consent, registries and information mediation carry a healthcare profile. A note states that generic blocks are necessary but not sufficient: identity is not patient matching, consent is not the only lawful basis, a registry is not a clinical record, and an information mediator does not provide clinical semantics by itself.') +
             diagram('05-clinical-to-dhis2.svg',
                     'Four steps from a patient-level openEHR record through an AQL aggregate, an approved indicator mapping and a DHIS2 aggregate submission, with a correction loop and no patient identifiers.',
                     'Clinical record to aggregate: AQL, indicator mapping and DHIS2, with the identifier boundary made explicit.',
                     'The clinical record stays in openEHR with templates, versions and provenance. An AQL aggregate counts or measures by period and organisation unit and removes identifiers. An approved indicator definition maps the value to a DHIS2 data element and period, with a small-number check. DHIS2 receives an aggregate and applies validation rules and audit history. Corrections re-submit the period value and leave the prior value in the audit trail. Patient identifiers do not enter DHIS2 by default; individual-level reporting needs an explicit justification.'),
             'Reusable infrastructure surrounds the clinical foundation. Aggregate reporting leaves identifiers behind.', cls='white') +
     section('Capability catalogue',
             callout('<p><strong>Evidence status:</strong> All OCC combinations are untested. GovStack specifications are upstream references, not OCC certifications. The listed projects are research candidates, not approved suppliers or certified DPGs. Some are complementary tools rather than alternatives, and some have commercial or source-available restrictions. Verify licences, versions, profiles and governance. Preserve openEHR clinical models and SNOMED CT bindings in every applicable comparison.</p>', True) +
             filters + grid(cards, 'two') +
             '<p class="small">' + link('data/catalogue.json', 'Download the consolidated catalogue (JSON)') + ' · ' +
             link('data/who-dpi-h.json', 'WHO DPI-H mapping (JSON)') + '</p>',
             'Every record states its origin, specification reference, healthcare application and the software identified so far. Missing software is recorded as a gap rather than filled with a plausible-looking example.') +
     section('Do not confuse compatibility with interchangeability',
             '<p>For a real replacement, compare exact versions, profile support, operations, migration and rollback. A terminology service may share some FHIR operations with another while using different code-system versions or content licences. An identity provider may support OIDC without implementing clinical authorization.</p><div class="actions">' +
             btn('sandbox.html', 'Explore swap scenarios') + btn('software.html', 'Browse the software catalogue') + btn('gaps.html', 'View missing capabilities', True) + '</div>', cls='tinted') + section('WHO DPI-H components', who_table, 'All twelve components from the WHO/ITU DPI-H Draft V1.0 are mapped to candidate OCC blocks. These are investigation leads, not verified equivalence claims. Read the <a href="who-dpi-h.html">WHO DPI-H alignment</a> for goals, mapping notes and Appendix C review status.', cls='white') + govstack_source_section + govstack_change_html + govstack_mapping_section, True)

# Software catalogue
LICENCE_ORDER = ['open-source', 'open-core', 'source-available', 'proprietary', 'unknown']
KIND_ORDER = ['clinical-data-repository', 'fhir-server', 'terminology-service', 'identity-provider',
              'authorization-engine', 'application', 'server', 'library', 'adapter', 'tooling',
              'workflow-engine', 'ai-runtime', 'registry', 'analysis-tool', 'infrastructure',
              'clinical-modelling-asset', 'specification-resource', 'educational-reference']
def software_icon(name):
    if name == 'capabilities':
        paths = '<path d="M12 3 3 8l9 5 9-5-9-5Z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>'
    else:
        paths = '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'
    return (f'<svg class="software-section-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" aria-hidden="true" focusable="false">{paths}</svg>')

def capability_status_label(status):
    return {
        'upstream-documented': 'Upstream documented',
        'occ-observed': 'OCC observed',
        'occ-tested': 'OCC tested',
        'unverified': 'Unverified',
    }.get(status, 'Unverified')

def software_capabilities_html(software):
    capabilities = software.get('capabilities') or []
    heading = '<h4 class="software-section-heading">' + software_icon('capabilities') + 'Capabilities</h4>'
    if not capabilities:
        return ('<div class="software-capabilities">' + heading +
                '<p class="small">Capabilities have not yet been documented by OCC. Building-block mappings below '
                'describe possible fit, not concrete functions.</p></div>')
    items = []
    evidence = []
    for cap in capabilities:
        label = cap.get('label')
        if not label:
            continue
        status = cap.get('evidence_status', 'unverified')
        qualifier = ' <small>(unverified)</small>' if status == 'unverified' else ''
        items.append(f'<li>{e(label)}{qualifier}</li>')
        sources = ' · '.join(link(u, u) for u in cap.get('sources', []))
        evidence.append(
            f'<li><strong>{e(label)}</strong> <small>{e(capability_status_label(status))}</small>'
            f'<p>{e(cap.get("description", ""))}</p>'
            f'<p class="small">{sources}</p></li>')
    if not items:
        return ('<div class="software-capabilities">' + heading +
                '<p class="small">Capabilities have not yet been documented by OCC.</p></div>')
    return ('<div class="software-capabilities">' + heading +
            '<ul class="capability-list">' + ''.join(items) + '</ul>' +
            '<details class="capability-evidence"><summary>Capability evidence and sources</summary>'
            '<ul class="candidates">' + ''.join(evidence) + '</ul></details></div>')

def health_file_status(value):
    if value is True:
        return 'Present'
    if value is False:
        return 'Not found'
    return 'Unknown'

def health_metric_count(value):
    # Written out in full: an abbreviation such as 2.7k hid the exact number in a tooltip.
    return 'Unknown' if value is None else f'{value:,}'

def health_docs_status(value):
    if value is True:
        return 'Present'
    if value is False:
        return 'No docs folder or link'
    return 'Unknown'

def health_downloads_status(m):
    downloads = m.get('release_downloads')
    if downloads is None:
        return 'Unknown'
    if downloads > 0:
        return f'{downloads:,}'
    if m.get('release_assets') == 0:
        return 'No release files'
    return 'None counted'

HEALTH_UNSCORED = {
    'specification-resource': 'Not scored: a specification resource, not a code repository.',
    'no-consolidated-repository': 'Not scored: no consolidated repository identified.',
    'no-public-repository': 'Not scored: no public repository identified.',
    'metadata-unavailable': 'Not scored: repository metadata unavailable.',
    'unsupported-forge': 'Not scored: the public repository is on a forge OCC does not inspect yet.',
    'invalid-url': 'Not scored: no valid public repository URL could be parsed.',
    'rate-limited': 'Not scored: the collection was rate-limited; retry later.',
    'repository-not-found': 'Not scored: the repository was not found at its canonical URL.',
    'metadata-pending': 'Not scored: GitHub is still computing repository metadata; retry later.',
    'timeout': 'Not scored: the collection timed out; retry later.',
    'archived': 'Not scored: archived on GitHub. The repository is read-only and accepts no changes.',
}

def health_unscored_text(software_id, health):
    if software_id in OHS_GROUPED and (health or {}).get('reason') != 'archived':
        tools, repos = OHS_GROUPED[software_id]
        return (f'Not scored: this record groups {tools} Open Health Stack tools kept in {repos} separate '
                'repositories, so no single repository speaks for it.')
    return HEALTH_UNSCORED.get((health or {}).get('reason'), 'Not scored: no health snapshot available.')

HEALTH_FOOTER = ('<div class="community-health-footer"><p>Built from a few facts that are easy to read on GitHub. '
                 'It cannot tell you whether a lively community stands behind the project.</p>'
                 '<p><a href="software.html#health-method">How this is scored</a></p></div>')

HEALTH_UNMEASURED_LABELS = {
    'contributors': 'contributors',
    'last_commit': 'last commit',
    'stars': 'stars',
    'forks': 'forks',
    'code_of_conduct': 'code of conduct',
    'has_security': 'security file',
    'has_accessibility': 'accessibility file',
    'has_docs': 'documentation',
    'release_downloads': 'release downloads',
    'releases_12m': 'release cadence',
    'issue_closure_rate': 'issue closure',
    'median_response_hours': 'issue response time',
    'accessibility_assessment': 'accessibility assessment',
}
HEALTH_ACCESSIBILITY_LABELS = {
    'not-assessed': 'Not assessed',
    'self-declared': 'Self-declared',
    'third-party-audited': 'Third-party audited',
    'tested': 'Tested',
}

def health_coverage(health):
    q = (health or {}).get('quality') or {}
    coverage = q.get('coverage') or {}
    measured = coverage.get('measured')
    total = coverage.get('total')
    if measured is None or total is None:
        return ''
    unmeasured = [HEALTH_UNMEASURED_LABELS.get(x, x) for x in coverage.get('unmeasured', [])]
    suffix = (' Not measured: ' + ', '.join(unmeasured) + '.') if unmeasured else ''
    return f'<p class="community-health-coverage">Evidence coverage: {e(str(measured))} of {e(str(total))} signals measured.{e(suffix)}</p>'

def health_accessibility(health):
    status = ((health or {}).get('quality') or {}).get('accessibility', {}).get('assessment_status', 'not-assessed')
    return e(HEALTH_ACCESSIBILITY_LABELS.get(status, 'Not assessed'))

def render_community_health(software_id, health):
    # A heading, not a named region: one landmark per card crowded the page's landmark list.
    heading_id = f'community-health-{software_id}'
    def row(label, value_html):
        return (f'<div class="community-health-row"><dt>{e(label)}</dt>'
                f'<dd>{value_html}</dd></div>')
    opening = ('<div class="community-health">'
               f'<h4 id="{e(heading_id, quote=True)}" class="community-health-title">Community Health</h4>')
    m = (health or {}).get('metrics') or {}
    if not health or (health.get('score') is None and not m):
        return (opening + f'<p class="community-health-unavailable">{e(health_unscored_text(software_id, health))}</p>'
                + HEALTH_FOOTER + '</div>')
    if health.get('score') is None:
        summary = f'<p class="community-health-unavailable">{e(health_unscored_text(software_id, health))}</p>'
    else:
        band = health.get('band', 'unknown')
        band_class = str(band).lower().replace(' ', '-')
        summary = (f'<div class="community-health-score"><p class="community-health-score-value">'
                   f'<span class="community-health-score-label">Score</span> '
                   f'<strong>{e(str(health["score"]))}<span aria-hidden="true">/100</span>'
                   '<span class="sr-only"> out of 100</span></strong></p>'
                   f'<span class="community-health-band {e(band_class)}">{e(band)}</span></div>')
    checked = health.get('checked_at')
    observations = health.get('observations') or {}
    commits = (observations.get('commits_12m') or {}).get('value') or {}
    issue_sample = (observations.get('issues') or {}).get('value') or {}
    issue_closure = m.get('issue_closure_rate')
    issue_response = m.get('median_response_hours')
    issue_proportion = m.get('issue_response_proportion')
    pull_sample = (observations.get('pull_requests') or {}).get('value') or {}
    review_proportion = m.get('pr_review_proportion')
    review_hours = m.get('median_review_hours')
    merge_proportion = m.get('pr_merge_proportion')
    rows = [
        row('Contributors (lifetime)', health_metric_count(m.get('contributors'))),
        row('Active contributors (12 months)', health_metric_count(m.get('active_contributors_12m'))) if m.get('active_contributors_12m') is not None else '',
        row('Top contributor share', f'{round(m.get("top_contributor_share") * 100)}%') if m.get('top_contributor_share') is not None else '',
        row('Last commit', reltime(m['last_commit']) if m.get('last_commit') else 'Unknown'),
        row('Commits (12 months)', health_metric_count(commits.get('commits_12m'))) if commits.get('commits_12m') is not None else '',
        row('Active weeks (12 months)', health_metric_count(commits.get('active_weeks'))) if commits.get('active_weeks') is not None else '',
        row('Issue closure (sample)', f'{round(issue_closure * 100)}%') if issue_closure is not None else '',
        row('Median first response', f'{issue_response:g} hours') if issue_response is not None else '',
        row('Issue response proportion', f'{round(issue_proportion * 100)}%') if issue_proportion is not None else '',
        row('Issue sample', f'{issue_sample.get("sampled")} issues, {issue_sample.get("unanswered")} unanswered') if issue_sample.get('sampled') else '',
        row('PR review (sample)', f'{round(review_proportion * 100)}%') if review_proportion is not None else '',
        row('Median first review', f'{review_hours:g} hours') if review_hours is not None else '',
        row('PR merge (sample)', f'{round(merge_proportion * 100)}%') if merge_proportion is not None else '',
        row('PR sample', f'{pull_sample.get("sampled")} pulls, {pull_sample.get("review_errors")} review errors') if pull_sample.get('sampled') else '',
        row('Stars', health_metric_count(m.get('stars'))),
        row('Forks', health_metric_count(m.get('forks'))),
        row('Accessibility file', health_file_status(m.get('has_accessibility'))),
        row('Accessibility assessment', health_accessibility(health)),
        row('SECURITY.md', health_file_status(m.get('has_security'))),
        row('Code of conduct', health_file_status(bool(m.get('code_of_conduct')) if m.get('code_of_conduct') is not None else None)),
        row('Documentation', health_docs_status(m.get('has_docs'))),
        row('GitHub release downloads', health_downloads_status(m)),
        row('Checked', f'<time datetime="{e(checked, quote=True)}">{e(checked)}</time>' if checked else 'Unknown'),
    ]
    tracker = (SOFTWARE_BY_ID.get(software_id) or {}).get('issue_tracker')
    if tracker and tracker.get('url'):
        rows.insert(-1, row('Issue tracker', link(tracker['url'], tracker.get('name') or 'External tracker')
                            + ' <small>(not measured)</small>'))
    channel = (SOFTWARE_BY_ID.get(software_id) or {}).get('release_channel')
    if channel and channel.get('url'):
        rows.insert(-1, row('Release channel', link(channel['url'], channel.get('name') or 'External channel')
                            + ' <small>(not measured)</small>'))
    quality = health.get('quality') or {}
    source = (quality.get('provenance') or {}).get('source', 'GitHub repository metadata')
    source = 'GitHub repository metadata' if source == 'GitHub REST API' else source
    retrieved = (quality.get('provenance') or {}).get('retrieved_at') or checked
    source_html = (f'<p class="community-health-source">Source: {e(source)}; retrieved {e(retrieved or "unknown")}. '
                   'Repository signals, not an audit. An accessibility file is not a conformance assessment.</p>')
    return (opening + summary + health_coverage(health)
            + '<dl class="community-health-metrics">' + ''.join(rows) + '</dl>'
            + source_html + HEALTH_FOOTER + '</div>')

def licence_text(spdx, classification=None):
    # SPDX's NOASSERTION means no single licence could be stated for the project.
    if spdx == 'NOASSERTION':
        return 'No single licence identified'
    if spdx:
        return spdx
    if classification and classification != 'unknown':
        return classification
    return 'licence not verified'

def technical_profile_html(s):
    profile = TECHNICAL_BY_ID.get(s['id']) or {}
    if not profile or (profile.get('coverage') or {}).get('state') == 'not-measured':
        return ''
    technologies = profile.get('technologies') or []
    primary_ids = {r['repository_id'] for r in (profile.get('repositories') or []) if r.get('primary')}
    languages = [t for t in technologies if t['category'] == 'language'
                 and t['technical_role'] == 'runtime'
                 and (not primary_ids or t['scope'].get('repository_id') in primary_ids)]
    delivery = [t for t in technologies if t['category'] in ('build', 'deployment', 'package-ecosystem')]
    other = [t for t in technologies if t['category'] not in ('language', 'build', 'deployment', 'package-ecosystem')]
    def names(items):
        seen = set()
        parts = []
        for item in items:
            if item['id'] in seen:
                continue
            seen.add(item['id'])
            parts.append(f"{e(item['label'])}" +
                         (f" {e(str(item.get('percent')))}%" if item.get('percent') is not None else ''))
        return ', '.join(parts) or 'Not detected'
    rows = ''.join(
        f'<tr><th scope="row">{e(t["label"])}</th><td>{e(t["category"])}</td>'
        f'<td>{e(t["evidence"]["method"])}</td>'
        f'<td>{link(t["evidence"]["source"], t["evidence"]["source"])}</td></tr>'
        for t in technologies)
    evidence = (f'<div class="tablewrap" tabindex="0" role="region" aria-label="Technical evidence for {e(s["name"])}">'
                '<table><caption>Technical assertions and provenance</caption>'
                '<thead><tr><th scope="col">Technology</th><th scope="col">Category</th>'
                '<th scope="col">Detection</th><th scope="col">Source</th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div>') if rows else ''
    return (f'<details class="technical-profile"><summary>Technical profile</summary>'
            f'<p><strong>Languages:</strong> {names(languages)}</p>'
            f'<p><strong>Build and deployment:</strong> {names(delivery)}</p>'
            f'<p><strong>Frameworks and integrations:</strong> {names(other)}</p>'
            f'<p class="small">Bounded manifest and language scan; not a runtime, security, conformance or '
            f'clinical assessment. Coverage: {e(profile["coverage"]["state"])}. '
            f'<a href="data/software-technical.json">Technical profile JSON</a>.</p>'
            + evidence + '</details>')

REPOSITORY_ROLE_LABELS = {
    'core': 'Core source',
    'frontend': 'Frontend',
    'backend': 'Backend',
    'sdk': 'SDK',
    'library': 'Library',
    'integration': 'Integration',
    'runtime': 'Runtime',
    'tooling': 'Tooling',
    'documentation': 'Documentation',
    'specification': 'Specification',
    'auxiliary': 'Auxiliary tooling',
    'unknown': 'Role unknown',
}


def repository_assessment_label(value):
    return {
        'not-measured': 'Not assessed',
        'upstream-documented': 'Upstream documented',
        'independently-reviewed': 'Independently reviewed',
        'tested': 'Tested',
        'not-applicable': 'Not applicable',
    }.get(value, 'Not assessed')


def repository_inventory_html(s):
    entry = REPOSITORY_BY_SOFTWARE.get(s['id']) or {}
    repos = entry.get('repositories') or []
    components = entry.get('components') or []
    if len(repos) <= 1 and not components:
        return ''
    rows = []
    if components:
        for component in components:
            links = ' · '.join(
                link(REPOSITORY_BY_ID[repo_id]['url'],
                     REPOSITORY_BY_ID[repo_id]['url'].replace('https://github.com/', 'github.com/'))
                for repo_id in component.get('repositories', []) if repo_id in REPOSITORY_BY_ID
            ) or '—'
            rows.append(
                f'<tr><th scope="row">{e(component["name"])}<br>'
                f'<small>{e(component.get("kind") or "component")}</small></th>'
                f'<td>{links}</td><td>{repository_assessment_label(component.get("assessment_state"))}</td></tr>')
        summary = f'Repositories and components ({len(components)})'
        note = ('No single Community Health score is calculated for this group. '
                'Component evidence and the Community Health label are separate.')
    else:
        for repo in repos:
            record = REPOSITORY_BY_ID.get(repo['repository_id'], {})
            label = REPOSITORY_ROLE_LABELS.get(repo.get('role'), 'Role unknown')
            marker = ' · primary' if repo.get('primary') else ''
            link_html = link(record.get('url', repo['repository_id']),
                             record.get('url', repo['repository_id']).replace('https://github.com/', 'github.com/'))
            rows.append(f'<tr><th scope="row">{e(label)}{e(marker)}</th><td>{link_html}</td>'
                        f'<td>{repository_assessment_label(record.get("assessment_state"))}</td></tr>')
        summary = f'Repositories ({len(repos)})'
        note = ('Community Health uses the primary source repository only. '
                'Repository-level implementation evidence is not yet assessed here.')
    return (f'<details class="repository-inventory"><summary>{e(summary)}</summary>'
            f'<p class="small">{e(note)}</p>'
            f'<div class="tablewrap" tabindex="0" role="region" '
            f'aria-label="Repositories and components for {e(s["name"])}">'
            f'<table><caption>{e(s["name"])}: repositories and components</caption>'
            '<thead><tr><th scope="col">Role or component</th><th scope="col">Repository</th>'
            '<th scope="col">Assessment</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></div></details>')

def software_migration_html(s):
    m = s.get('migration')
    if not m:
        return ''
    maintenance = m.get('maintenance') or {}
    def maybe(value):
        return e(value) if value not in (None, '') else 'unknown'
    subst = ''.join(f'<li>{e(x)}</li>' for x in (m.get('substitution_capabilities') or []))
    sources = ' · '.join(link(u, u) for u in (m.get('sources') or []))
    return (
        '<details class="migration-profile"><summary>Migration role and evidence</summary>'
        f'<p><strong>Intended migration role:</strong> {maybe(m.get("role"))}</p>'
        f'<p><strong>Maturity classification:</strong> {maybe(m.get("maturity"))}'
        f' · evidence date {maybe(m.get("evidence_date"))}. This is a classification, not a score or production-readiness verdict.</p>'
        f'<p><strong>Basis:</strong> {e(m.get("maturity_basis", "unknown"))}</p>'
        f'<p><strong>Maintenance checked:</strong> {maybe(maintenance.get("checked_at"))}; '
        f'archived: {"yes" if maintenance.get("archived") else "no"}; last commit: {maybe(maintenance.get("last_commit_at"))}; '
        f'latest release: {maybe(maintenance.get("latest_release"))}.</p>'
        f'<p class="small">{e(maintenance.get("notes", ""))}</p>'
        f'<p><strong>Release stability:</strong> {e(m.get("release_stability", "unknown"))}</p>'
        f'<p><strong>Standards maturity:</strong> {e(m.get("standards_maturity", "unknown"))}</p>'
        f'<p><strong>Operational deployment evidence:</strong> {e(m.get("operational_deployment_evidence", "unknown"))}</p>'
        f'<p><strong>Independent clinical assurance:</strong> {e(m.get("independent_clinical_assurance", "none recorded"))}</p>'
        f'<p><strong>Accessibility evidence:</strong> {e(m.get("accessibility_evidence", "not assessed"))}</p>'
        f'<p><strong>Substitution capabilities:</strong></p>' + (f'<ul class="candidates">{subst}</ul>' if subst else '<p>None identified.</p>') +
        f'<p><strong>Resource requirements:</strong> {e(m.get("resource_requirements", "unknown"))}</p>'
        f'<p class="small">Sources: {sources or e("not recorded")}</p>'
        '</details>')

def software_assessment_html(s):
    """Show OCC's assessment work without turning an empty record into a verdict."""
    sid = s['id']
    records = ASSESSMENTS_BY_SOFTWARE.get(sid, [])
    triage = ASSESSMENT_TRIAGE.get(sid)
    bits = ['<div class="software-assessment">']
    if records:
        entries = []
        for a in records:
            requirements = ' · '.join(
                link('requirements.html#' + rid, rid) for rid in a.get('requirement_ids', [])
            ) or 'requirement not specified'
            result = ASSESSMENT_RESULT_LABELS.get(a.get('result'), a.get('result', 'unknown'))
            entries.append(
                '<li>' + link('assurance.html#assessment-' + a['id'], 'OCC assessment record') +
                f': {requirements} — {e(result)}.</li>'
            )
        bits.append('<p class="small"><strong>OCC assessment records:</strong></p>'
                    '<ul class="candidates small">' + ''.join(entries) + '</ul>')
    else:
        bits.append(
            '<p class="small"><strong>OCC assessment:</strong> No requirement-level assessment is '
            'recorded yet. This is OCC work still to do, not a finding about this project. '
            + link('assurance.html#assessment-programme', 'How the assessment programme works') +
            '.</p>'
        )
    if triage:
        track = ASSESSMENT_TRACKS.get(triage['track'], {})
        queue = ASSESSMENT_QUEUE_LABELS.get(triage['queue'], triage['queue'])
        bits.append(
            '<p class="small"><strong>Assessment route:</strong> '
            + link('assurance.html#assessment-programme', e(track.get('label', triage['track'])))
            + ' · ' + e(queue) + '.</p>'
        )
    bits.append('</div>')
    return ''.join(bits)


def software_card(s):
    lic = s['licensing']
    spdx = licence_text(lic.get('spdx_expression'), lic.get('classification'))
    impl = ''.join(
        f'<li>{link("building-blocks.html#" + i["block_id"], BLOCKS_BY_ID[i["block_id"]]["name"])} '
        f'<small>{e(i["role"])}, coverage {e(i["coverage"])}</small></li>' for i in s['implementations'])
    repositories = s.get('repositories') or []
    repos = ''.join(f'<li>{link(r["url"], r["url"].replace("https://github.com/", "github.com/"))}</li>' for r in repositories)
    std = ''.join(f'<li>{link(x["url"], x["name"])}</li>' for x in (s.get('standards') or []))
    limits = ''.join(f'<li>{e(x)}</li>' for x in s['review']['limitations'])
    limits_html = (f'<h4>Recorded limitations</h4><ul class="candidates">{limits}</ul>'
                   if limits else '')
    std_html = f'<h4>Standards</h4><ul class="candidates">{std}</ul>' if std else ''
    repos_html = (f'<h4>Source {"repositories" if len(repositories) > 1 else "repository"}</h4>'
                  f'<ul class="candidates">{repos}</ul>') if repos else ''
    external = ''
    for x in s.get('external_registries') or []:
        bits = [e(x.get('registry', 'External assessment'))]
        if x.get('status'): bits.append(e(x['status']))
        if x.get('assessed_at'): bits.append('assessed ' + e(x['assessed_at']))
        if x.get('specification_version'): bits.append('spec ' + e(x['specification_version']))
        external += f'<li>{link(x["url"], " · ".join(bits))}<small>{e(x.get("result", ""))}</small></li>'
    ext_html = f'<h4>External assessment (third-party, not OCC)</h4><ul class="candidates">{external}</ul>' if external else ''
    health = HEALTH_BY_ID.get(s['id'])
    dpg = DPG_BY_ID.get(s['id'], {})
    if dpg.get('status') == 'registered':
        dpg_html = (f'<p class="software-dpg"><a href="{dpg["dpg_url"]}">Registered DPG{hidden(" entry for " + s["name"])}</a>'
                    f' · checked {e(DPG["checked_at"])}</p>')
        dpg_tag = (f'<a class="tag dpg" href="{e(dpg["dpg_url"])}">'
                   f'DPG{hidden(" registry entry for " + s["name"])}</a>')
    elif dpg.get('status') == 'not-found':
        dpg_html = ''
        dpg_tag = ''
    else:
        dpg_html = '<p class="software-dpg small">DPG status: unknown</p>'
        dpg_tag = ''
    # Open Health Stack Foundation software (OHS), and its AI Commons pillar (AIC): affiliation,
    # not vetting, so neither is part of the health score.
    ohs = OHS_BY_ID.get(s['id'], {})
    ohs_flags = ohs.get('flags', []) if ohs.get('status') == 'ohs' else []
    ohs_html = ohs_tag = ''
    if ohs_flags:
        pillars = ', '.join(OHS_PILLARS.get(p, p) for p in ohs.get('pillars', []))
        ohs_html = (
            f'<p class="software-ohs small"><a href="{e(ohs["ohs_url"], quote=True)}">Open Health Stack</a>'
            + (f' · {e(pillars)}' if pillars else '')
            + (' · experimental: AI work changes quickly' if 'AIC' in ohs_flags else '')
            + f' · checked {e(OHS["checked_at"])}</p>')
        ohs_tag = (
            f'<a class="tag ohs" href="{e(ohs["ohs_url"], quote=True)}">'
            f'OHS{hidden(" project listing for " + s["name"])}</a>')
        if 'AIC' in ohs_flags:
            ohs_tag += ('<span class="tag aic"><abbr title="OHS AI Commons">AIC</abbr>'
                        '<span class="sr-only"> (AI Commons, the foundation\'s experimental AI pillar)</span></span>')
    inventory_html = repository_inventory_html(s)
    tech_profile = TECHNICAL_BY_ID.get(s['id']) or {}
    tech_items = tech_profile.get('technologies') or []
    language_ids = sorted({item['id'] for item in tech_items if item.get('category') == 'language'})
    technology_ids = sorted({item['id'] for item in tech_items if item.get('category') != 'language'})
    language_attr = e(' '.join(language_ids), quote=True)
    technology_attr = e(' '.join(technology_ids), quote=True)
    maturity_display = MATURITY_LABELS.get((s.get('maturity') or {}).get('stage', 'not-assessed'), 'Not assessed')
    lifecycle_display = LIFECYCLE_LABELS.get((s.get('lifecycle') or {}).get('status', 'unknown'), 'Unknown')
    organization_attr = e(' '.join(o.get('organization_id', '') for o in organization_refs(s)), quote=True)
    standards_attr = e(' '.join(slug_text(x.get('name', '')) for x in s.get('standards') or [] if x.get('name')), quote=True)
    blocks_attr = e(' '.join(i.get('block_id', '') for i in s.get('implementations') or []), quote=True)
    capabilities_attr = e(' '.join(slug_text(c.get('label', '')) for c in s.get('capabilities') or []), quote=True)
    health_band_attr = e((HEALTH_BY_ID.get(s['id']) or {}).get('band') or 'not-scored', quote=True)
    archived_tag = ('<span class="tag gap">archived</span>'
                    if (health or {}).get('reason') == 'archived' else '')
    return (f'<article class="card block-card software-card" id="{s["id"]}" data-licence="{lic["classification"]}" data-kind="{s["kind"]}" data-role="{ROLE_BY_KIND.get(s["kind"],"other")}" data-dpg="{DPG_BY_ID.get(s["id"],{}).get("status","unknown")}" data-ohs="{" ".join(f.lower() for f in ohs_flags) or "none"}" data-languages="{language_attr}" data-technologies="{technology_attr}" data-maturity="{e(maturity_display, quote=True)}" data-lifecycle="{e(lifecycle_display, quote=True)}" data-organizations="{organization_attr}" data-standards="{standards_attr}" data-blocks="{blocks_attr}" data-capabilities="{capabilities_attr}" data-health-band="{health_band_attr}" data-aliases="{e(' '.join(s.get('aliases') or []), quote=True)}">'
            f'<div class="software-card-header"><p class="statusline">{filter_tag(s["kind"], "kind", "software type")}'
            f'{filter_tag(ROLE_BY_KIND.get(s["kind"], "other"), "role", "capability role")}'
            f'{filter_tag(lic["classification"], "licence", "licence classification", "gap")}'
            f'{filter_tag(maturity_display, "maturity", "maturity stage")}'
            f'{filter_tag(lifecycle_display, "lifecycle", "lifecycle state")}' + dpg_tag + ohs_tag + archived_tag + '</p>'
            f'<h3 class="card-title">{e(s["name"])}</h3><p class="software-summary">{e(s["summary"])}</p>'
            f'<p class="software-metadata"><strong>Licence:</strong> {e(spdx)} · <strong>Review:</strong> {e(s["review"]["status"])}</p>'
            + software_assessment_html(s)
            + software_organizations_html(s) +
            f'<label class="compare-check" hidden><input type="checkbox" data-compare-id="{e(s["id"], quote=True)}" aria-label="Compare {e(s["name"], quote=True)}"> Compare</label></div>'
            + software_capabilities_html(s) + technical_profile_html(s) + software_migration_html(s) +
            f'<div class="software-card-body"><div class="software-details details">'
            f'<h4 class="software-section-heading">{software_icon("blocks")}Building blocks supported</h4><ul class="candidates">{impl}</ul>'
            f'{std_html}{inventory_html or repos_html}{ext_html}'
            f'{limits_html}{software_maturity_html(s)}{software_related_html(s)}{dpg_html}{ohs_html}'
            f'<h4>Homepage</h4><p class="small">{link(s["homepage"], s["homepage"])}</p></div>'
            + render_community_health(s['id'], health) + '</div></article>')

def is_archived(s):
    return HEALTH_BY_ID.get(s['id'], {}).get('reason') == 'archived'
# Archived repositories are read-only upstream: listed apart from the main catalogue, not removed.
software_cards = [software_card(s) for s in SOFTWARE if not is_archived(s)]
archived_cards = [software_card(s) for s in SOFTWARE if is_archived(s)]
archived_html = ('<div class="software-archived" id="archived-software">'
                 '<h3>Archived upstream</h3>'
                 '<p>These repositories are archived on GitHub: read-only, so they take no fixes or security '
                 'updates there. They stay listed for reference until a reviewer decides whether to remove them.</p>'
                 + grid(archived_cards, 'software-catalogue-grid') + '</div>') if archived_cards else ''
kinds = [k for k in KIND_ORDER if any(s['kind'] == k for s in SOFTWARE)]
licences = [l for l in LICENCE_ORDER if any(s['licensing']['classification'] == l for s in SOFTWARE)]
_language_options = {}
_technology_options = {}
for _profile in TECHNICAL['items']:
    for _tech in _profile.get('technologies') or []:
        if _tech['category'] == 'language':
            _language_options[_tech['id']] = _tech['label']
        else:
            _technology_options[_tech['id']] = f"{_tech['label']} ({_tech['category']})"
language_options = sorted(_language_options.items(), key=lambda item: item[1].lower())
technology_options = sorted(_technology_options.items(), key=lambda item: item[1].lower())
_maturity_counts = {}
_lifecycle_counts = {}
_org_counts = {}
_org_names = {}
_std_counts = {}
_std_names = {}
_block_counts = {}
_cap_counts = {}
_cap_names = {}
_health_band_counts = {}
for _s in SOFTWARE:
    _m = MATURITY_LABELS.get((_s.get('maturity') or {}).get('stage', 'not-assessed'), 'Not assessed')
    _maturity_counts[_m] = _maturity_counts.get(_m, 0) + 1
    _l = LIFECYCLE_LABELS.get((_s.get('lifecycle') or {}).get('status', 'unknown'), 'Unknown')
    _lifecycle_counts[_l] = _lifecycle_counts.get(_l, 0) + 1
    _band = (HEALTH_BY_ID.get(_s['id']) or {}).get('band') or 'not-scored'
    _health_band_counts[_band] = _health_band_counts.get(_band, 0) + 1
    for _o in organization_refs(_s):
        _oid = _o.get('organization_id')
        if _oid in ORGANIZATION_BY_ID:
            _org_counts[_oid] = _org_counts.get(_oid, 0) + 1
            _org_names[_oid] = ORGANIZATION_BY_ID[_oid]['name']
    for _x in _s.get('standards') or []:
        if _x.get('name'):
            _key = slug_text(_x['name'])
            _std_counts[_key] = _std_counts.get(_key, 0) + 1
            _std_names[_key] = _x['name']
    for _i in _s.get('implementations') or []:
        _bid = _i.get('block_id')
        if _bid in BLOCKS_BY_ID:
            _block_counts[_bid] = _block_counts.get(_bid, 0) + 1
    for _c in _s.get('capabilities') or []:
        _key = slug_text(_c.get('label', ''))
        if _key:
            _cap_counts[_key] = _cap_counts.get(_key, 0) + 1
            _cap_names[_key] = _c.get('label', '')


def _counted_options(counter, names):
    order = sorted(names, key=lambda key: names[key].lower())
    return ''.join(f'<option value="{e(key, quote=True)}">{e(names[key])} ({counter[key]})</option>' for key in order)


def _labelled_options(values, counts):
    return ''.join(f'<option value="{e(v, quote=True)}">{e(v)} ({counts.get(v, 0)})</option>' for v in values)


_band_order = ['strong', 'moderate', 'limited', 'weak', 'unknown', 'not-scored']
_band_names = {'strong': 'Strong', 'moderate': 'Moderate', 'limited': 'Limited', 'weak': 'Weak',
               'unknown': 'Unknown', 'not-scored': 'Not scored'}

software_filters = (
    '<div class="filters" id="software-filters" hidden>'
    '<div class="field"><label for="search-software">Search software, standards, organizations or blocks</label>'
    '<input type="search" id="search-software" placeholder="e.g. FHIR, CRS4, Rust or repository"></div>'
    '<div class="field"><label for="maturity-filter">Maturity stage</label><select id="maturity-filter">'
    '<option value="">All maturity stages</option>' + _labelled_options(list(MATURITY_LABELS.values()), _maturity_counts) + '</select></div>'
    '<div class="field"><label for="organization-filter">Organization</label><select id="organization-filter">'
    '<option value="">All organizations</option>' + _counted_options(_org_counts, _org_names) + '</select></div>'
    '<div class="field"><label for="licence-filter">Licensing classification</label><select id="licence-filter">'
    '<option value="">All classifications</option>' + ''.join(f'<option value="{l}">{l}</option>' for l in licences) + '</select></div>'
    '<div class="field"><label for="kind-filter">Software type</label><select id="kind-filter">'
    '<option value="">All types</option>' + ''.join(f'<option value="{k}">{k}</option>' for k in kinds) + '</select></div>'
    '<div class="field"><label for="language-filter">Programming language</label><select id="language-filter">'
    '<option value="">All languages</option>' + ''.join(f'<option value="{e(value, quote=True)}">{e(label)}</option>' for value, label in language_options) + '</select></div>'
    '<div class="field"><label for="group-software">Group results by</label><select id="group-software">'
    '<option value="">No grouping</option><option value="organization">Organization</option>'
    '<option value="language">Programming language</option><option value="maturity">Maturity stage</option>'
    '<option value="capability">Capability</option><option value="standard">Standard</option></select></div>'
    '<div class="field"><label for="software-view">View</label><select id="software-view">'
    '<option value="detailed">Detailed cards</option><option value="compact">Compact list</option></select></div>'
    '<div class="field"><button type="button" class="btn secondary" id="clear-software-filters">Clear all filters</button></div>'
    '<details class="advanced-filters"><summary>More filters</summary><div class="filters">'
    '<div class="field"><label for="lifecycle-filter">Lifecycle state</label><select id="lifecycle-filter">'
    '<option value="">All lifecycle states</option>' + _labelled_options(list(LIFECYCLE_LABELS.values()), _lifecycle_counts) + '</select></div>'
    '<div class="field"><label for="health-band-filter">Community Health band</label><select id="health-band-filter">'
    '<option value="">All bands</option>' + ''.join(f'<option value="{b}">{_band_names[b]} ({_health_band_counts.get(b, 0)})</option>' for b in _band_order) + '</select></div>'
    '<div class="field"><label for="role-filter">Capability role</label><select id="role-filter">'
    '<option value="">All roles</option><option value="infrastructure">Infrastructure</option>'
    '<option value="application">Application</option><option value="tooling">Tooling</option>'
    '<option value="specification">Specification</option><option value="reference">Reference or educational</option></select></div>'
    '<div class="field"><label for="dpg-filter">Digital Public Good</label><select id="dpg-filter">'
    '<option value="">All DPG statuses</option><option value="registered">Registered</option>'
    '<option value="not-found">Not found</option><option value="unknown">Unknown</option></select></div>'
    '<div class="field"><label for="ohs-filter">Open Health Stack</label><select id="ohs-filter">'
    '<option value="">All records</option><option value="ohs">OHS: foundation software</option>'
    '<option value="aic">AIC: AI Commons</option><option value="none">Not OHS</option></select></div>'
    '<div class="field"><label for="standard-filter">Standard</label><select id="standard-filter">'
    '<option value="">All standards</option>' + _counted_options(_std_counts, _std_names) + '</select></div>'
    '<div class="field"><label for="block-filter">Building block</label><select id="block-filter">'
    '<option value="">All building blocks</option>' + _counted_options(_block_counts, {k: BLOCKS_BY_ID[k]['name'] for k in _block_counts}) + '</select></div>'
    '<div class="field"><label for="capability-filter">Capability</label><select id="capability-filter">'
    '<option value="">All capabilities</option>' + _counted_options(_cap_counts, _cap_names) + '</select></div>'
    '<div class="field"><label for="technology-filter">Technology</label><select id="technology-filter">'
    '<option value="">All technologies</option>' + ''.join(f'<option value="{e(value, quote=True)}">{e(label)}</option>' for value, label in technology_options) + '</select></div>'
    '</div></details></div>'
    f'<p class="small" id="software-count" role="status">{len(SOFTWARE)} software records. '
    'Only records marked open-source are treated as verified open source. Filters combine with AND; '
    'each facet takes one selection. Unknown values remain discoverable through the Not assessed, '
    'Unknown and Not scored options.</p>')

_compare_data = []
for _s in SOFTWARE:
    _m = _s.get('maturity') or {}
    _l = _s.get('lifecycle') or {}
    _tech = TECHNICAL_BY_ID.get(_s['id']) or {}
    _h = HEALTH_BY_ID.get(_s['id']) or {}
    _metrics = _h.get('metrics') or {}
    _compare_data.append({
        'id': _s['id'], 'name': _s['name'], 'kind': _s['kind'],
        'licence': _s['licensing'].get('spdx_expression') or _s['licensing']['classification'],
        'organizations': [((ORGANIZATION_BY_ID.get(_o.get('organization_id'), {}) or {}).get('name', _o.get('organization_id'))
                           + ' (' + ', '.join(_o.get('roles') or []) + ')') for _o in organization_refs(_s)],
        'maturity': MATURITY_LABELS.get(_m.get('stage', 'not-assessed'), 'Not assessed'),
        'maturity_status': MATURITY_STATUS_LABELS.get(_m.get('assessment_status', 'not-assessed'), 'Not assessed'),
        'lifecycle': LIFECYCLE_LABELS.get(_l.get('status', 'unknown'), 'Unknown'),
        'languages': sorted({t.get('label') or t.get('id') for t in _tech.get('technologies') or [] if t.get('category') == 'language'}),
        'standards': sorted({x.get('name') for x in _s.get('standards') or [] if x.get('name')}),
        'blocks': sorted({BLOCKS_BY_ID[i['block_id']]['name'] for i in _s.get('implementations') or [] if i.get('block_id') in BLOCKS_BY_ID}),
        'health': (_h.get('score'), _h.get('band') or 'not scored'),
        'security': ('documented' if _metrics.get('has_security') else ('not documented' if _metrics else 'not measured')),
        'accessibility': ('file present' if _metrics.get('has_accessibility') else ('not present' if _metrics else 'not measured')),
        'deployment': ((_s.get('migration') or {}).get('operational_deployment_evidence') or 'not recorded'),
        'limitations': list((_s.get('review') or {}).get('limitations') or []),
        'homepage': _s['homepage'],
    })
software_compare_data = json.dumps(_compare_data, ensure_ascii=False).replace('</', '<\\/')
software_group_labels = json.dumps({
    'organizations': {o['id']: o['name'] for o in ORGANIZATIONS['items']},
    'languages': {value: label for value, label in language_options},
    'standards': _std_names,
    'capabilities': _cap_names,
}, ensure_ascii=False).replace('</', '<\\/')
software_compare_html = (
    '<div id="software-compare" hidden>'
    + section('Compare software',
              '<p class="small">Select two to four software records with the checkboxes in the catalogue. '
              'The comparison shows their recorded evidence and unknown values; it does not rank unlike software '
              'or combine them into a score. A migration library and a clinical repository are not direct substitutes.</p>'
              '<p class="small" id="software-compare-status" role="status" aria-live="polite"></p>'
              '<button type="button" class="btn secondary" id="clear-software-compare">Clear comparison</button>'
              '<div id="software-compare-table"></div>',
              '', cls='tinted', ident='software-compare-region')
    + '</div>')

health_checked = sum(1 for h in HEALTH if h['score'] is not None)
health_sorted = sorted(HEALTH, key=lambda h: (h['score'] is None, -(h['score'] or 0)))
def health_cell(h):
    if h['score'] is None:
        if h['software_id'] in OHS_GROUPED and h.get('reason') != 'archived':
            label = 'Several repos'
        else:
            label = {'specification-resource': 'Specification', 'archived': 'Archived',
                     'no-consolidated-repository': 'No single repo',
                     'no-public-repository': 'No public repo'}.get(h.get('reason'), 'Not checked')
        return f'<span class="health-score unknown">{label}</span>'
    return f'<span class="health-score {e(h["band"])}">{h["score"]}/100</span>'
def unscored_note(h):
    name = SOFTWARE_BY_ID[h['software_id']]['name']
    if h['software_id'] in OHS_GROUPED and h.get('reason') != 'archived':
        tools, repos = OHS_GROUPED[h['software_id']]
        return f'{e(name)} ({tools} tools in {repos} repositories)'
    why = {'archived': 'archived', 'specification-resource': 'a specification',
           'no-consolidated-repository': 'no consolidated repository',
           'no-public-repository': 'no public repository'}.get(h.get('reason'), 'not checked')
    return f'{e(name)} ({why})'
health_unscored = [unscored_note(h) for h in HEALTH if h['score'] is None]
health_signal_rows = ''.join(
    f'<tr><th scope="row">{e(x["label"])}</th><td>{x["points"]}</td><td>{e(x["rule"])}</td></tr>'
    for x in HEALTH_DOC['signals'])
health_method = (
    '<h3 id="health-method">How the score works</h3>'
    '<p>The score adds up the community signals in each panel, out of 100. Licence and homepage are part of '
    'each record, not of the panel, so they are not scored. An archived repository is not scored.</p>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Community Health points">'
    '<table class="health-signals"><caption>Points per signal</caption><thead><tr><th scope="col">Signal</th>'
    '<th scope="col">Points</th><th scope="col">How the points are given</th></tr></thead><tbody>'
    + health_signal_rows + '</tbody></table></div>'
    '<p class="small">Bands: 75 or more strong, 50–74 moderate, 25–49 limited, below 25 weak. '
    'Facts that could not be read show as “Unknown” and score zero. '
    'GitHub release downloads count only files attached to the latest GitHub releases. Projects that publish '
    'through package registries, app stores, mirrors or their own website show none, so “None counted” is not '
    'evidence of low use. Downloads are not installs. '
    + link('https://github.com/mgifford/occ/blob/main/docs/software/health-snapshot.md', 'Full method and limits')
    + ' · ' + link('data/software-health.json', 'Download snapshot (JSON)') + '</p>')
def named_link(url, before, unseen, after='', host=True):
    """Link that names its destination and also names its subject for people who hear links out of context."""
    return f'<a href="{e(url, quote=True)}">{e(before)}{hidden(unseen)}{e(after + (host_name(url) if host else ""))}</a>'


def health_row(h):
    sw = SOFTWARE_BY_ID[h['software_id']]
    homepage = sw.get('homepage') or h['metrics'].get('homepage')
    dpg_status = DPG_BY_ID.get(h['software_id'], {}).get('status', 'unknown')
    return (
        f'<tr id="health-{e(h["software_id"])}" data-name="{e(sw["name"].lower())}" '
        f'data-score="{h["score"] if h["score"] is not None else ""}" '
        f'data-contributors="{h["metrics"].get("contributors", "") if h["metrics"].get("contributors") is not None else ""}" '
        f'data-last-commit="{e(h["metrics"].get("last_commit") or "")}" '
        f'data-licence="{e(h["metrics"].get("license") or "")}" '
        f'data-conduct="{"yes" if h["metrics"].get("code_of_conduct") else "no"}" '
        f'data-docs="{"yes" if h["metrics"].get("has_docs") else "no"}" '
        f'data-dpg="{e(dpg_status)}">'
        f'<th scope="row">{link("#" + h["software_id"], sw["name"])}</th>'
        f'<td>{health_cell(h)}</td>'
        f'<td>{h["metrics"].get("contributors") if h["metrics"].get("contributors") is not None else "—"}</td>'
        f'<td>{reltime(h["metrics"]["last_commit"]) if h["metrics"].get("last_commit") else "—"}</td>'
        f'<td>{e(h["metrics"].get("license")) if h["metrics"].get("license") else "—"}</td>'
        f'<td>{named_link(h["metrics"]["code_of_conduct"], "Yes, ", sw["name"] + " code of conduct ", "on ") if h["metrics"].get("code_of_conduct") else "—"}</td>'
        f'<td class="health-docs">{"Yes" if h["metrics"].get("has_docs") else "—"}</td>'
        f'<td>{named_link(DPG_BY_ID[h["software_id"]]["dpg_url"], "Yes, ", sw["name"] + " is ", "in the DPG registry", host=False) if dpg_status == "registered" else ("—" if dpg_status == "not-found" else "Unknown")}</td>'
        f'<td>{named_link(homepage, "Visit ", sw["name"] + " at ") if homepage else "—"}</td></tr>')

health_rows = ''.join(health_row(h) for h in health_sorted)
health_headers = (
    '<th scope="col" data-sort-key="name" data-sort-type="text" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="name">Project'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="score" data-sort-type="number" aria-sort="descending">'
    '<button type="button" class="sort-button" data-sort-key="score">Snapshot'
    '<span class="sort-indicator" aria-hidden="true">↓</span></button></th>'
    '<th scope="col" data-sort-key="contributors" data-sort-type="number" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="contributors">Contributors'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="last-commit" data-sort-type="date" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="last-commit">Last commit'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="licence" data-sort-type="text" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="licence">Licence'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="conduct" data-sort-type="text" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="conduct">Code of conduct'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="docs" data-sort-type="text" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="docs">Docs'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col" data-sort-key="dpg" data-sort-type="text" aria-sort="none">'
    '<button type="button" class="sort-button" data-sort-key="dpg">DPG'
    '<span class="sort-indicator" aria-hidden="true">↕</span></button></th>'
    '<th scope="col">Site</th>'
)

page('software.html', 'Software catalogue',
     'Discover open source and candidate implementations for shared, healthcare-specific and OCC building blocks.',
     head('Software is separate from the capability',
          'A building block defines a responsibility; software implements it. One project may support several blocks, and one block may have competing implementations. Licensing, evidence and limitations are recorded per project.',
          'Software') +
     who_alignment_note('See the WHO/ITU DPI-H alignment, including candidate software derived from mapped blocks. These candidates are not recommendations.') +
     section('Community Health labels',f'<p>{health_checked} of {len(HEALTH)} health-snapshot records scored; {len(SOFTWARE)} software records are catalogued. Not scored in the snapshot: {", ".join(health_unscored)}. DPG status is separate third-party vetting and is not part of the score. Migration maturity classifications are separate evidence-based labels, not scores.</p>'
+'<div class="tablewrap" tabindex="0" role="region" aria-label="Open-source health snapshot"><table class="health-table" id="health-table"><caption>Health snapshot generated ' + e(next((h['checked_at'] for h in HEALTH if h.get('checked_at')), 'unknown')) + '. Checked projects are sorted by snapshot score. Use the column buttons to change the sort order. <span class="table-note">On small screens, contributor, commit, licence, conduct, docs and site columns are hidden; full data is in the JSON.</span></caption><thead><tr>'
+ health_headers + '</tr></thead><tbody>'
+ health_rows + '</tbody></table></div><p id="health-sort-status" class="sr-only" role="status" aria-live="polite"></p>'
+ health_method,'Each record has a Community Health panel: a few community facts that are quick to read from GitHub, such as how many people contribute, how recently, and which community files exist. They are clues, not a verdict. Whether a lively community stands behind a project, with people answering questions, reviewing changes and deciding in the open, takes reading its own channels. A low score can mean missing metadata rather than a struggling project, and no score speaks to clinical suitability or security.',cls='tinted')+section('Open software catalogue',
             callout('<p><strong>Not an endorsement or assessment.</strong> Records combine upstream sources with an OCC review note. An open-source licence does not establish clinical suitability, GovStack compliance or DPG recognition. Unknown values mean the fact was not verified, not that it is absent.</p>'
                     '<p><strong>No assessment recorded is not a negative finding.</strong> It means OCC has not done that work yet. Each record shows its assessment route, any recorded result and its limits. '
                     + link('assurance.html#assessment-programme', 'Read how OCC routes every record into assessment') + '.</p>', True) +
             software_filters + grid(software_cards, 'software-catalogue-grid') + archived_html + software_compare_html + '<script type="application/json" id="software-compare-data">' + software_compare_data + '</script>' + '<script type="application/json" id="software-group-labels">' + software_group_labels + '</script>' +
             '<p class="small">' + link('organizations.html', 'Organizations and their software') + ' · ' + link('data/software.json', 'Download software records (JSON)') + ' · ' +
             link('data/catalogue.json', 'Consolidated catalogue (JSON)') + '</p>',
             'Filtering is a progressive enhancement; every record is present in the static page. Each project has a stable anchor so building block records can link to it directly.') +
     section('How records are classified',
             grid([card('Open-source', '<p>An OSI-approved licence verified against the upstream project. This is the primary discovery filter, not a claim of clinical fitness.</p>'),
                   card('Open-core and source-available', '<p>Some components are open while editions, modules or production use are restricted. They remain visible but are excluded from the verified open-source filter.</p>'),
                   card('Unknown', '<p>The licence or upstream repository could not be verified at the research snapshot. Treat the record as a lead, not a recommendation.</p>')]) +
             f'<p>OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: {assessment_result_summary()}. Every record shows its assessment route; '
             + link('docs/assurance/assessment-programme.md', 'read the assessment programme') +
             '. A missing assessment is OCC work still to do, not a limitation of the project.</p>',
             cls='tinted') +
     section('Submit or correct a record',
             '<p>The catalogue is maintained through GitHub issues and pull requests. Submissions need a name, canonical source, short description, relevant blocks, licensing evidence and known limitations.</p><div class="actions">' +
             btn('https://github.com/mgifford/occ/blob/main/CONTRIBUTING.md', 'Read the contribution guide') +
             btn('https://github.com/mgifford/occ/issues/new/choose', 'Open a submission', True) + '</div>'),
     True)


# Organizations discovered from the canonical software records.
kind_labels = {'company': 'Company', 'research-centre': 'Research centre', 'foundation': 'Foundation',
               'community': 'Community', 'government': 'Government', 'other': 'Organization', 'unknown': 'Unknown'}
org_cards = []
concentration_rows = []
for _o in ORGANIZATIONS['items']:
    _oid = _o['id']
    _software = [s for s in SOFTWARE if any(ref.get('organization_id') == _oid for ref in organization_refs(s))]
    from collections import Counter as _Counter
    _role_counts = _Counter()
    rows = []
    for _s in _software:
        _roles = [r for ref in organization_refs(_s) if ref.get('organization_id') == _oid for r in ref.get('roles') or []]
        for _r in _roles:
            _role_counts[_r] += 1
        rows.append(f'<li>{link("software.html#" + _s["id"], _s["name"])} '
                    f'<small>({e(", ".join(ORG_ROLE_LABELS.get(r, r) for r in _roles))})</small></li>')
    _stds = sorted({x.get('name') for _s in _software for x in _s.get('standards') or [] if x.get('name')})
    _caps = sorted({c.get('label') for _s in _software for c in _s.get('capabilities') or [] if c.get('label')})
    _langs = sorted({t.get('label') for _s in _software for t in (TECHNICAL_BY_ID.get(_s['id'], {}).get('technologies') or [])
                     if t.get('category') == 'language'})
    _evidence = ''.join(
        f'<li>{link(ev["url"], ev["url"])} <small>observed {e(ev["observed_at"])}'
        + (f' — {e(ev.get("note", ""))}' if ev.get('note') else '') + '</small></li>'
        for ev in _o.get('evidence') or [])
    _limits = ''.join(f'<li>{e(x)}</li>' for x in _o.get('limitations') or [])
    _roles_summary = ', '.join(f'{ORG_ROLE_LABELS.get(r, r)} ({n})' for r, n in _role_counts.items())
    org_cards.append(
        f'<article class="card organization-card" id="{e(_oid)}">'
        f'<h3>{e(_o["name"])}</h3>'
        f'<p class="small">{e(kind_labels.get(_o.get("kind"), _o.get("kind", "Unknown")))} · '
        f'Record review: {e((_o.get("review") or {}).get("status", "pending"))}</p>'
        f'<p>{e(_o.get("description", ""))}</p>'
        + (f'<p class="small"><strong>Website:</strong> {link(_o["homepage"], _o["homepage"])}</p>' if _o.get('homepage') else '')
        + (f'<p class="small"><strong>GitHub organization:</strong> {link(_o["github_org"], _o["github_org"])}</p>' if _o.get('github_org') else '')
        + (f'<p class="small"><strong>Roles recorded in software records:</strong> {e(_roles_summary)}</p>' if _roles_summary else '')
        + f'<h4>Software records ({len(_software)})</h4><ul class="candidates">{"".join(rows)}</ul>'
        + (f'<p class="small"><strong>Shared standards:</strong> {e("; ".join(_stds))}</p>' if _stds else '')
        + (f'<p class="small"><strong>Languages in Technical Profiles:</strong> {e(", ".join(_langs))}</p>' if _langs else '')
        + (f'<p class="small"><strong>Capabilities:</strong> {e("; ".join(_caps))}</p>' if _caps else '')
        + (f'<h4>Evidence for the organization record</h4><ul class="candidates">{_evidence}</ul>' if _evidence else '')
        + (f'<h4>Limitations</h4><ul class="candidates">{_limits}</ul>' if _limits else '')
        + '</article>')
    concentration_rows.append(
        f'<tr><th scope="row">{link("organizations.html#" + _oid, _o["name"])}</th>'
        f'<td>{len(_software)}</td><td>{e(", ".join(sorted({r.split(" (")[0] for r in _roles_summary.split(", ")})) if _roles_summary else "not recorded")}</td>'
        f'<td>{e("; ".join(_stds[:3]) + ("; …" if len(_stds) > 3 else "")) if _stds else "none recorded"}</td></tr>')

page('organizations.html', 'Organizations', 'Organizations associated with OCC software records, with roles, shared standards and evidence.',
     head('Who develops, maintains and governs the software?',
          'Organization records separate the GitHub organization, originating developer, current maintainer, sponsor, funder and governing institution. They are roles recorded per software record from public evidence; a shared organization is a concentration consideration, not a claim of shared governance.',
          'Organizations') +
     section('Organizations in the catalogue',
             '<div class="prose"><p>Every organization below is referenced by at least one software record. Roles are recorded on the software record; nothing here is a partnership, endorsement or verified deployment claim. Open the organization anchor for the evidence and limits. The ecosystem concentration findings are in <a href="docs/reviews/ecosystem-concentration.md">the concentration review</a>.</p></div>'
             + grid(org_cards, 'two'),
             '', cls='white') +
     section('Concentration at a glance',
             '<div class="tablewrap"><table><caption>Organizations with software records in the catalogue</caption>'
             '<thead><tr><th scope="col">Organization</th><th scope="col">Software records</th><th scope="col">Recorded roles</th><th scope="col">Shared standards (sample)</th></tr></thead><tbody>'
             + ''.join(concentration_rows) + '</tbody></table></div>'
             '<p class="small">Several records from one organization are not independent maintenance communities. Community Health scores are per repository and do not offset that concentration.</p>',
             '', cls='tinted', ident='concentration') +
     section('How to contribute organization evidence',
             '<p>Add or correct an organization through the software record that references it: role, evidence URL and observation date. Organization records are <code>pending</code> until an owner reviews them; no record is promoted automatically.</p>',
             '', cls='white'),
     True)


# Sandbox
SCENARIO_DEFS = [
    ('record', 'openEHR repository implementation', 'lhr', 'ehrbase', 'cabolabs-ehrserver',
     'Same required openEHR clinical model, independent repository products',
     'Candidate replacement only. Swap repository products, never the openEHR clinical foundation. API versions and full-history migration may differ.'),
    ('fhir', 'FHIR service', 'exchange', 'hapi-fhir', 'medplum',
     'One FHIR exchange profile, two servers; openEHR remains the clinical foundation',
     'Candidate replacement only. Server capabilities, search behaviour and operational features differ.'),
    ('terminology', 'Terminology server', 'terminology', 'snowstorm', 'open-concept-lab',
     'Same licensed SNOMED CT edition and bindings, independent services',
     'Overlap in operations, not full interchangeability. Keep clinical codes and meaning; verify legal access to content and licences.'),
    ('identity', 'Identity provider', 'identity', 'keycloak', 'authentik',
     'Same application sign-in, different providers',
     'Protocol-level candidate. A login provider does not enforce health-data permissions.'),
    ('ai', 'Optional inference', 'ai', 'llama-cpp', 'localai',
     'Same bounded assistance task, alternate runtime',
     'Inference interface compatibility is not model equivalence or clinical approval.'),
]
scenario_json = []
for sid, title, block_id, before_id, after_id, context, warn in SCENARIO_DEFS:
    b = BLOCKS_BY_ID[block_id]
    scenario_json.append({
        'id': sid, 'title': title, 'context': context,
        'options': [SOFTWARE_BY_ID[before_id]['name'], SOFTWARE_BY_ID[after_id]['name']] + (['No AI'] if sid == 'ai' else []),
        'contract': b['capability_contract'], 'test': b['acceptance_tests'][0], 'warning': warn,
        'block_id': block_id, 'before_id': before_id, 'after_id': after_id,
        'relationship': 'supporting-component' if sid == 'ai' else 'same-capability',
        'evidence_ids': [],
    })
scenarios = [(x['id'], x['title'], x['context'], x['options'][0], x['options'][1],
              x['contract'], x['test'], x['warning']) for x in scenario_json]

# Transition planner data. One source of truth: data/transitions.json.
planner_options = {
    'source_type': [{'value': s['id'], 'label': s['label']} for s in TRANSITIONS['starting_conditions']],
    'data_access': [
        {'value': 'read_only_replica', 'label': 'Read-only replica'},
        {'value': 'database_views', 'label': 'Database views'},
        {'value': 'controlled_export', 'label': 'Controlled export'},
        {'value': 'api_access', 'label': 'API access'},
        {'value': 'limited_or_unknown', 'label': 'Limited or unknown access'},
    ],
    'clinical_domain': [
        {'value': 'vital_signs', 'label': 'Vital signs'},
        {'value': 'prescribing', 'label': 'Prescribing'},
        {'value': 'laboratory', 'label': 'Laboratory services'},
        {'value': 'patient_access', 'label': 'Patient access'},
        {'value': 'document_records', 'label': 'Document-based records'},
        {'value': 'mixed', 'label': 'Mixed clinical domains'},
    ],
    'objective': [
        {'value': 'improve_data_quality', 'label': 'Improve data quality'},
        {'value': 'improve_interface_access', 'label': 'Improve interface access'},
        {'value': 'replace_application', 'label': 'Replace an application'},
        {'value': 'partial_capability_replacement', 'label': 'Replace one clinical capability'},
        {'value': 'replace_repository', 'label': 'Replace a repository implementation'},
        {'value': 'reduce_supplier_dependence', 'label': 'Reduce supplier dependence'},
        {'value': 'migrate_to_openehr_repository', 'label': 'Move to an openEHR repository'},
        {'value': 'infrastructure_change', 'label': 'Change hosting or infrastructure'},
    ],
    'clinical_criticality': [
        {'value': 'high', 'label': 'High: direct patient safety impact'},
        {'value': 'medium', 'label': 'Medium'},
        {'value': 'low', 'label': 'Low'},
    ],
    'clinical_disruption_tolerance': [
        {'value': 'minimal', 'label': 'Minimal disruption'},
        {'value': 'moderate', 'label': 'Moderate disruption'},
        {'value': 'flexible', 'label': 'Flexible'},
    ],
    'technical_capacity': [
        {'value': 'low', 'label': 'Limited local capacity'},
        {'value': 'medium', 'label': 'Some local capacity'},
        {'value': 'high', 'label': 'Strong local capacity'},
    ],
    'connectivity': [
        {'value': 'reliable', 'label': 'Reliable connectivity'},
        {'value': 'intermittent', 'label': 'Intermittent connectivity'},
        {'value': 'offline_required', 'label': 'Offline operation required'},
    ],
    'data_sovereignty': [
        {'value': 'local_only', 'label': 'Data must remain local or in-jurisdiction'},
        {'value': 'regional_allowed', 'label': 'Regional or approved hosting allowed'},
        {'value': 'unknown', 'label': 'Not yet determined'},
    ],
    'accessibility_requirements': [
        {'value': 'wcag_aa_target', 'label': 'WCAG 2.2 AA target'},
        {'value': 'aaa_where_practical', 'label': 'WCAG 2.2 AA plus AAA improvements where practical'},
        {'value': 'unknown', 'label': 'Not yet defined'},
    ],
    'existing_contracts': [
        {'value': 'clear', 'label': 'Data access and reuse rights are clear'},
        {'value': 'restrictive_or_unknown', 'label': 'Restrictive, unclear or unverified'},
    ],
}
planner_patterns = []
for p in TRANSITIONS['patterns']:
    software_items = []
    for cs in p['candidate_software']:
        s = SOFTWARE_BY_ID.get(cs['software_id'], {})
        sm = s.get('migration') or {}
        software_items.append({
            'software_id': cs['software_id'], 'name': s.get('name', cs['software_id']),
            'role': cs['role'], 'status': cs['status'],
            'licence': (s.get('licensing') or {}).get('classification', 'unknown'),
            'maturity': sm.get('maturity', 'unknown'),
            'evidence_date': sm.get('evidence_date'),
        })
    planner_patterns.append({
        'id': p['id'], 'name': p['name'], 'definition': p['definition'],
        'starting_conditions': p['starting_conditions'], 'prerequisites': p['prerequisites'],
        'candidate_software': software_items, 'evidence_required': p['evidence_required'],
        'accessibility_implications': p['accessibility_implications'],
        'clinical_and_operational_risks': p['clinical_and_operational_risks'],
        'rollback_considerations': p['rollback_considerations'],
        'evidence_required': p['evidence_required'],
        'procurement_packages': p.get('procurement_packages', []), 'research_question_ids': p['research_question_ids'],
        'building_blocks': p['building_blocks'], 'avoid_when': p['avoid_when'],
    })
transition_software_ids = {cs['software_id'] for p in TRANSITIONS['patterns']
                            for cs in p.get('candidate_software', [])}
transition_software = {
    sid: {
        'name': SOFTWARE_BY_ID[sid].get('name', sid),
        'licensing': {'classification': (SOFTWARE_BY_ID[sid].get('licensing') or {}).get('classification', 'unknown')},
        'migration': {
            'maturity': (SOFTWARE_BY_ID[sid].get('migration') or {}).get('maturity', 'unknown'),
            'evidence_date': (SOFTWARE_BY_ID[sid].get('migration') or {}).get('evidence_date'),
        },
    }
    for sid in sorted(transition_software_ids) if sid in SOFTWARE_BY_ID
}
transition_planner = {
    'schema_version': '1.0',
    'software': transition_software,
    'status': 'illustrative-unvalidated',
    'note': 'Deterministic, client-side planning rules from data/transitions.json. The plan is a proposal, not clinical approval or production readiness.',
    'options': planner_options,
    'patterns': planner_patterns,
    'planner_rules': TRANSITIONS['planner_rules'],
    'starting_conditions': TRANSITIONS['starting_conditions'],
    'procurement_packages': TRANSITIONS['procurement_packages'],
    'assurance_dimensions': TRANSITIONS['assurance_dimensions'],
    'readiness_dimensions': TRANSITIONS['readiness_dimensions'],
    'research_questions': [{'id': r['id'], 'question': r['question'], 'gap_ids': r['gap_ids']} for r in TRANSITIONS['research_questions']],
    'clinical_authority_note': 'Clinical authority must be named explicitly by domain. This planner never asserts that a transfer has been approved.',
}
(ROOT/'data/scenarios.json').write_text(json.dumps({'status':'illustrative-unvalidated','foundation':FOUNDATION,'scenarios':scenario_json,'transition_planner':transition_planner},indent=2,ensure_ascii=False)+'\n')
static_cards=[]
# Static examples are available without scripts.
for x in scenario_json:
    a, b = x['options'][0], x['options'][1]
    provenance = (f'<p class="small">Block: {link("building-blocks.html#" + x["block_id"], BLOCKS_BY_ID[x["block_id"]]["name"])} · '
                  f'Software: {link("software.html#" + x["before_id"], a)} vs {link("software.html#" + x["after_id"], b)} · '
                  f'Evidence: none recorded.</p>')
    static_cards.append(card(e(x['title']),f'<p>{e(x["context"])}</p>'+figure('<div class="diagram-grid two">'+block(a,'Implementation A')+block(b,'Implementation B')+'</div>'+arrow()+block('Shared contract',x['contract']),'Candidate comparison, not a validated swap.')+f'<p><strong>Verification:</strong> {e(x["test"])}</p><p class="small">{e(x["warning"])}</p>'+provenance))
opts=''.join(f'<option value="{x["id"]}">{e(x["title"])}</option>' for x in scenario_json)
encoded_scenarios=json.dumps(scenario_json).replace('</','<\\/')
config=f'''<div id="swap-interactive" hidden class="scenario"><form class="config-form" id="swap-form"><fieldset><legend>Choose a capability</legend><div class="field"><label for="scenario-select">Building block</label><select id="scenario-select">{opts}</select></div><div class="field"><label for="before-select">Original implementation</label><select id="before-select"></select></div><div class="field"><label for="after-select">Proposed replacement</label><select id="after-select"></select></div><button type="submit" class="btn">Compare replacement</button></fieldset></form><div class="config-output" id="swap-result"><div class="card"><h3 id="result-title">Proposed substitution</h3><div id="result-diagram"></div><p id="result-status" class="status-message" role="status"></p><h4>Interface to preserve</h4><p id="result-contract"></p><h4>Acceptance test</h4><p id="result-test"></p><h4>Known uncertainty</h4><p id="result-warning"></p><button class="btn secondary" id="export-plan" type="button">Download test plan (JSON)</button></div></div></div><script type="application/json" id="scenario-data">{encoded_scenarios}</script>'''

tp_defaults = {
    'source_type': 'relational_database', 'data_access': 'read_only_replica',
    'clinical_domain': 'vital_signs', 'objective': 'improve_data_quality',
    'clinical_criticality': 'high', 'clinical_disruption_tolerance': 'minimal',
    'technical_capacity': 'medium', 'connectivity': 'reliable',
    'data_sovereignty': 'unknown', 'accessibility_requirements': 'wcag_aa_target',
    'existing_contracts': 'restrictive_or_unknown',
}
tp_labels = {
    'source_type': 'Existing infrastructure', 'data_access': 'Available database or API access',
    'clinical_domain': 'Clinical domain', 'objective': 'Migration objective',
    'clinical_criticality': 'Clinical criticality', 'clinical_disruption_tolerance': 'Tolerance for service disruption',
    'technical_capacity': 'Available local technical capacity', 'connectivity': 'Connectivity constraints',
    'data_sovereignty': 'Data sovereignty requirements', 'accessibility_requirements': 'Accessibility requirements',
    'existing_contracts': 'Existing supplier contracts and data rights',
}
def tp_select(key):
    options = planner_options[key]
    selected = tp_defaults.get(key)
    opts = ''.join(f'<option value="{e(o["value"], quote=True)}"{ " selected" if o["value"] == selected else ""}>{e(o["label"])}</option>' for o in options)
    return (f'<div class="field"><label for="tp-{e(key)}">{e(tp_labels[key])}</label>'
            f'<select id="tp-{e(key)}" name="{e(key)}">{opts}</select></div>')
tp_fields = ''.join(tp_select(k) for k in tp_labels)
encoded_transition = json.dumps(transition_planner, ensure_ascii=False).replace('</', '<\\/')
static_plan = build_transition_plan(TRANSITIONS, tp_defaults, SOFTWARE_BY_ID)
static_patterns = ' · '.join(link('adoption.html#pattern-' + pid, TRANSITION_PATTERNS[pid]['name']) for pid in static_plan['candidate_patterns'])
transition_planner_html = section(
    'Transition planner',
    callout('<p><strong>No live clinical systems are connected and no external AI service is used.</strong> This deterministic planner generates a candidate transition plan from the starting conditions you describe. It does not approve a clinical transfer, assess production readiness or validate a supplier. <strong>Fixed foundation:</strong> openEHR clinical information, with FHIR exchange and SNOMED CT terminology as complementary standards.</p>', True) +
    '<div id="transition-interactive" hidden class="scenario">'
    '<form class="config-form" id="transition-form"><fieldset><legend>Describe your starting conditions</legend>'
    '<div class="grid two">' + tp_fields + '</div>'
    '<button type="submit" class="btn">Generate transition plan</button></fieldset></form>'
    '<p id="transition-status" class="status-message" role="status" aria-live="polite">Describe your starting conditions, then generate a candidate plan.</p>'
    '<div class="config-output" id="transition-result"><div class="card">'
    '<h3>Candidate transition plan</h3><p id="tp-result-status" class="status-message"></p>'
    '<h4>Candidate patterns</h4><div id="tp-patterns"></div>'
    '<h4>Why these patterns were suggested</h4><div id="tp-rationale"></div>'
    '<h4>Alternative or complementary patterns</h4><div id="tp-alternatives"></div>'
    '<h4>Prerequisites</h4><div id="tp-prerequisites"></div>'
    '<h4>Relevant OCC building blocks</h4><div id="tp-blocks"></div>'
    '<h4>Candidate software (requires verification)</h4><div id="tp-software"></div>'
    '<h4>Required evidence</h4><div id="tp-evidence"></div>'
    '<h4>Clinical authority</h4><p id="tp-authority"></p>'
    '<h4>Clinical and operational risks</h4><div id="tp-risks"></div>'
    '<h4>Rollback requirements</h4><div id="tp-rollback"></div>'
    '<h4>Procurement deliverables</h4><div id="tp-procurement"></div>'
    '<h4>Exit criteria</h4><div id="tp-exit"></div>'
    '<h4>Unresolved research questions</h4><div id="tp-questions"></div>'
    '<h4>Known limitations</h4><div id="tp-limitations"></div>'
    '<h4>Readiness checks to complete locally</h4><div id="tp-readiness"></div>'
    '<p id="tp-production-readiness"></p>'
    '<button class="btn secondary" id="tp-export-plan" type="button" disabled>Download transition plan (JSON)</button>'
    '</div></div></div>'
    '<script type="application/json" id="transition-data">' + encoded_transition + '</script>'
    '<script type="module" src="assets/transition-planner.js"></script>'
    '<noscript><p class="no-js">The interactive planner requires JavaScript. A static candidate example is provided below; the same rules and data are in <a href="data/scenarios.json">the sandbox JSON</a> and <a href="data/transitions.json">the transition guidance JSON</a>.</p></noscript>',
    'Rules are deterministic and inspectable. Review every suggestion with clinical, privacy, security and accessibility owners before acting.', cls='white', ident='transition-planner') + section(
    'Example transition plan (static)',
    f'<div class="card"><p class="small"><span class="tag neutral">Proposed, not tested</span> Example starting conditions: relational database, read-only replica, vital signs, improve data quality, high clinical criticality, minimal disruption.</p>'
    f'<h3>Candidate patterns</h3><p>{static_patterns}</p>'
    '<p>Candidate software includes an experimental contract-validation tool and established data-discovery tools, each with unverified OCC suitability. Evidence requirements include source-to-target reconciliation, clinical semantic fidelity, provenance preservation, accessibility and rollback verification. The initial authoritative system is the legacy system; transfer requires approval. Production readiness is not assessed.</p>'
    f'<details><summary>Show the example candidate plan (machine-readable)</summary><pre><code>{e(json.dumps(static_plan, indent=2))}</code></pre></details></div>',
    'This is a deterministic example, not a recommendation. See the research and limits before adopting any pattern or tool.', cls='tinted', ident='transition-plan-example')


oos = TRANSITIONS['openehr_on_sql']
oos_status = oos['governance_and_status']
oos_workflow = '<ol class="steps">' + ''.join(
    f'<li><strong>{e(st["step"])}</strong> {e(st["detail"])} <span class="small">(status: {e(st["status"])})</span></li>'
    for st in oos['demonstrated_workflow']) + '</ol>'
oos_classes = oos['capability_classes']
oos_class_labels = {
    'demonstrated_by_reference_implementation': 'Demonstrated by the reference implementation (as documented upstream)',
    'supported_by_underlying_dependencies': 'Supported by underlying dependencies',
    'proposed_or_documented_but_not_verified_by_occ': 'Proposed or documented, not verified by OCC',
    'unsupported_or_explicitly_limited_in_upstream_documents': 'Unsupported or explicitly limited upstream',
    'not_provided_by_design': 'Not provided by design',
    'unknown': 'Unknown',
}
oos_class_html = ''.join(
    f'<h4>{e(oos_class_labels.get(k, k))}</h4>' + ul(v)
    for k, v in oos_classes.items())
oos_workflow_text = '\n'.join(f'- {x["step"]}: {x["status"]} — {x["detail"]}' for x in oos['demonstrated_workflow'])
openehr_on_sql_html = section(
    'openEHR on SQL: what is demonstrated and what is not',
    '<div class="prose"><p><strong>Status:</strong> ' + e(oos_status['summary']) + '</p>'
    '<p><strong>Observed version:</strong> ' + e(oos_status['implementation_version_observed']) + '. '
    '<strong>Specification status as published:</strong> ' + e(oos_status['spec_status_as_published']) + '.</p>'
    '<p>On 2026-12-15 OCC ran the pinned upstream <code>ehrsql</code> 0.1.0 quickstart against DuckDB. It compiled the upstream Blood Pressure template into a 3-table ODCS v3.2.0 contract, passed 88/88 validation checks, rejected a deliberately invalid position value with a named 87/88 failure, and exported one composition in dry-run mode. PostgreSQL, a live CDR commit, clinical fidelity and other templates were not tested. See <a href="demo/its-sql-experiment/README.md">the bounded upstream experiment</a>.</p>'
    '<p>The workflow below is documented upstream. OCC\'s separate synthetic experiment in <a href="demo/migration/README.md">demo/migration</a> uses a smaller hand-authored contract and is not an <code>ehrsql</code> reproduction.</p>' +
    diagram('17-migration-architecture.svg',
            'Proposed synthetic migration architecture: legacy SQL, read-only profiling, mapping and contracts, validation and reconciliation, FHIR facade and openEHR repository, accessible interface and OCC evidence, with implemented, illustrative and untested status labels.',
            'Proposed reference migration architecture, with steps marked as implemented in the synthetic experiment, illustrative, or not tested.',
            'A synthetic legacy SQL database feeds read-only extraction and profiling. The result feeds clinical mapping and data contracts, then validation and reconciliation. Validated records branch to an illustrative FHIR facade and a proposed openEHR repository, then an accessible clinical interface and OCC assurance evidence. Rejected, quarantined and unsupported records are preserved with reasons. Status labels distinguish implemented, illustrative and not tested steps; the EHRbase import was not tested in this migration experiment (Docker was unavailable at the time).') +
    '<h3>Documented workflow</h3>' + oos_workflow +
    '<h3>Capability distinctions</h3>' + oos_class_html +
    '<h3>Architectural limits</h3>' + ul(oos['architecture_limits']) +
    '<h3>Existing database compatibility</h3>' + ul(oos['existing_database_compatibility']['supported_approaches']) +
    '<p>' + e(oos['existing_database_compatibility']['caution']) + '</p>'
    '<h3>Licensing and governance</h3>' + ul(oos_status['licence_notes']) +
    f'<p>{link("docs/research/openehr-on-sql.md", "Read the research note and sources")} · {link(oos["repository"], "Upstream repository")} · {link(oos["specification"], "Published ITS-SQL specification")}</p></div>',
    'Relational data validated against generated contracts does not necessarily provide the full functionality of an openEHR clinical data repository.',
    cls='tinted', ident='openehr-on-sql')

AUTHORIZATION_REPORT = json.loads((ROOT / 'demo/authorization/evidence/authorization-report.json').read_text())
authorization_summary = AUTHORIZATION_REPORT['summary']
authorization_sequence_rows = ''.join(
    f'<tr><th scope="row">{e(x["request_id"])}</th><td>{e(x["as_of"])}</td><td>{e(x["requester"])}</td><td>{e(x["decision"])}</td><td>{e(", ".join(x["reasons"]) or "—")}</td></tr>'
    for x in AUTHORIZATION_REPORT['sequence'])
authorization_negative_rows = ''.join(
    f'<tr><th scope="row">{e(x["case_id"])}</th><td>{e(x["description"])}</td><td>{e(x["decision"])}</td><td>{e(", ".join(x["reasons"]))}</td><td>{"yes" if x["passed"] else "no"}</td></tr>'
    for x in AUTHORIZATION_REPORT['negative_case_results'])
authorization_experiment_html = section(
    'Synthetic authorization-continuity experiment',
    '<div class="prose"><p>This bounded experiment uses synthetic information only. One fictional patient, three fictional care institutions and an unrelated institution exercise a deterministic local policy evaluator. It extends the existing Sandbox rather than adding a new platform. The report states <strong>synthetic only</strong>, <strong>clinical validation claimed: false</strong> and <strong>production readiness: not assessed</strong>.</p>'
    f'<p><strong>Result:</strong> {authorization_summary["requests"]} requests; {authorization_summary["allowed"]} permitted; {authorization_summary["denied"]} denied; {authorization_summary["negative_cases_passed"]} of {authorization_summary["negative_cases_total"]} negative cases passed.</p>'
    '<p>The experiment shows that clinical information can remain available to a current care team while a former provider is denied information created after its relationship ends. It does not show that a real identity system, FHIR server, openEHR repository, network, device or legal regime behaves this way. The offline and policy-service cases are simulated flags, not failed real services.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Synthetic authorization sequence"><table><caption>Sequence decisions</caption><thead><tr><th scope="col">Request</th><th scope="col">Date</th><th scope="col">Requester</th><th scope="col">Decision</th><th scope="col">Reasons</th></tr></thead><tbody>'
    + authorization_sequence_rows + '</tbody></table></div>'
    '<details><summary>Show all negative-case results</summary>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Synthetic authorization negative cases"><table><caption>Negative cases</caption><thead><tr><th scope="col">Case</th><th scope="col">Description</th><th scope="col">Decision</th><th scope="col">Reasons</th><th scope="col">Passed</th></tr></thead><tbody>'
    + authorization_negative_rows + '</tbody></table></div></details>'
    '<div class="prose"><h3>What is not demonstrated</h3>' + ul(AUTHORIZATION_REPORT['not_demonstrated']) +
    '<h3>Limitations</h3>' + ul(AUTHORIZATION_REPORT['limitations']) +
    '<p><code>python3 tools/authorization_experiment.py</code> reproduces the result. '
    + link('demo/authorization/README.md', 'Experiment specification') + ' · '
    + link('demo/authorization/evidence/authorization-report.md', 'Human-readable report') + ' · '
    + link('demo/authorization/evidence/authorization-report.json', 'Machine-readable evidence') + '</p></div>',
    'A synthetic denial is not proof of a secure system. It is a reproducible test that the policy model separates information continuity from authorization continuity.',
    cls='white', ident='authorization-experiment')

journey=[('Community enrolment','Local identity, appropriate authorization and patient preferences.'),('Offline visit','Capture observations using a governed clinical template; secure local storage.'),('Record and reconcile','Store validated openEHR compositions in the community repository and reconcile the offline queue; preserve clinical terminology bindings.'),('Referral','Send a limited FHIR referral and relevant information to an independently governed hospital.'),('Specialist care','Use a different clinical workspace and preserve relevant clinical provenance.'),('Return to community','Exchange an authorized follow-up summary. Reject an unrelated request for information.'),('Substitution','Replace one service, repeat the same journey, test failure and rollback.')]
page('sandbox.html','Sandbox and use cases','Explore hypothetical substitutions and an end-to-end community care workflow.',head('What would a real swap look like?','This is a design sandbox, not a deployed clinical system. Compare implementations that preserve the required openEHR clinical foundation. The planner does not offer a switch to another clinical data architecture.','Sandbox')+section('Terminology comparison, without live calls','<div class="prose"><p>This table records what upstream documentation says. <strong>No terminology server was called and no OCC test was executed.</strong> Versions: OCL API 2.3.282, Snowstorm 11.0.0, both checked 2026-12-04.</p><div class="tablewrap"><table><caption>OCL and Snowstorm: documented capabilities, not conformance evidence</caption><thead><tr><th scope="col">Capability</th><th scope="col">Open Concept Lab</th><th scope="col">Snowstorm</th></tr></thead><tbody><tr><th scope="row">Collaborative dictionary management</th><td>Documented</td><td>Not its primary purpose</td></tr><tr><th scope="row">Cross-terminology mapping</th><td>Documented (ConceptMap, <code>$translate</code>)</td><td>Unknown</td></tr><tr><th scope="row">FHIR terminology API</th><td>Documented, beta</td><td>Documented, read-only</td></tr><tr><th scope="row">SNOMED CT-specific services</th><td>Unknown</td><td>Documented (ECL, branches, editions)</td></tr><tr><th scope="row">Value set expansion</th><td>Documented</td><td>Documented</td></tr><tr><th scope="row">Subsumption</th><td>Unknown</td><td>Specialist API documented; FHIR <code>$subsumes</code> not verified</td></tr><tr><th scope="row">Self-hosting</th><td>Documented</td><td>Documented (Docker, Elasticsearch)</td></tr><tr><th scope="row">AI / MCP</th><td>OCL Mapper, beta</td><td>snowstorm-mcp-server</td></tr><tr><th scope="row">Offline operation</th><td>Unknown</td><td>Unknown</td></tr></tbody></table></div><p>Neither product is interchangeable with the other. See <a href="docs/profiles/terminology.md">the terminology profile</a> for deployment models and failure handling.</p></div>','Documented capability is not tested conformance. OCL and Snowstorm overlap, but they are not interchangeable.',cls='tinted')+section('Interactive substitution planner',callout('<p><strong>No live clinical systems are connected.</strong> This planner generates a proposed test plan. It does not execute a conformance test or certify a product. <strong>Fixed foundation:</strong> openEHR clinical information, with FHIR exchange and SNOMED CT terminology as complementary standards.</p>',True)+config+'<noscript><p class="no-js">The interactive planner requires JavaScript. The same candidate examples and proposed verification steps are provided below.</p></noscript>')+section('Five candidate replacement scenarios',illus('04-component-substitution.svg')+grid(static_cards,'two'),cls='white')+transition_planner_html+section('First end-to-end demonstrator: maternal and community care','<p>Extend GovStack’s postpartum and infant care use case (HLTC-1) with a longitudinal clinical record and federated governance. Use synthetic patients only. Co-design any real pilot with participating healthcare teams and communities.</p><ol class="steps">'+''.join(f'<li><strong>{e(t)}</strong>{e(d)}</li>' for t,d in journey)+'</ol><p>'+link('https://govstack.gitbook.io/use-cases/use-cases/hltc-1-postpartum-and-infant-care','GovStack HLTC-1')+' · '+link('https://github.com/synthetichealth/synthea','Synthea synthetic patient generator')+'</p>',cls='tinted')+openehr_on_sql_html+authorization_experiment_html+section('What the sandbox should become','<p>A future reproducible sandbox should pin software versions and clinical artifacts, provide synthetic records and mock interfaces, execute independent tests and publish evidence of success, failure, incompatible combinations and known limitations.</p>'+btn('assurance.html','Explore the evidence framework')),True)

# Assurance
assurance=[('Interface conformance','Versioned specifications, OpenAPI contracts, FHIR capability statements and observable requirements.'),('Clinical semantics','Clinically reviewed fixtures, archetype validation, mapping loss, codes, units, timing and provenance.'),('Workflow and safety','Representative patient journeys, safety review, exceptional conditions and appropriate human oversight.'),('Substitution and exit','Switch an implementation or supplier while preserving openEHR models, records, history, provenance and terminology bindings. Restore, measure disruption and roll back.'),('Equity and inclusion','WCAG 2.2 AA and ATAG-informed authoring, multilingual tests, low bandwidth and disabled user participation.'),('Security and sovereignty','Threat models, least privilege, data residency, audit, emergency access and community-approved uses.'),('Operational resilience','Backup recovery, upgrades, incident response, resource use, offline reconciliation and continuity.'),('AI assurance','Task-specific evaluation, model replacement, evidence quality, refusal on missing evidence, security and no-AI baseline.')]
EVIDENCE_TIERS = [
    ('documented-capability', 'The capability is described in documentation.', 'A source link and version.'),
    ('maintainer-claim', 'The maintainer asserts compliance or support.', 'A dated, attributable statement.'),
    ('community-report', 'Implementers report it works in practice.', 'A public report and context.'),
    ('automated-test', 'A reproducible test passed for a stated scope.', 'Method, fixtures, version and result.'),
    ('manual-assessment', 'A person assessed usability, accessibility or safety.', 'Method, assessor, date and limitations.'),
    ('independent-verification', 'A party independent of the supplier verified the claim.', 'Assessor independence, report and scope.'),
    ('production-deployment', 'It operates in a real service.', 'Site, scope, period and operational evidence.'),
    ('unknown', 'No admissible evidence exists.', 'A review date; never rendered as a pass.'),
    ('failed', 'A requirement was tested and failed.', 'Method, result and remediation status.'),
]
def assessment_card(a):
    sw = SOFTWARE_BY_ID.get(a['software_id'], {})
    block = BLOCKS_BY_ID.get(a['block_id'], {})
    reqs = ' · '.join(link('requirements.html#' + rid, rid) for rid in a.get('requirement_ids', []))
    result = a.get('result', 'unknown')
    kit_doc = ASSESSMENT_KIT_LINKS.get(a.get('kit_id'))
    kit_link = link(kit_doc[0], kit_doc[1]) if kit_doc else ''
    if result == 'not-tested':
        result_status = (
            '<span class="tag neutral">' + e(assessment_type_label(a)) + '</span>'
            '<span class="tag gap">not tested</span>')
        result_details = ('<p class="small">No result. No assessor, environment or acceptance date '
                          'is assigned.</p>')
    else:
        result_status = (
            '<span class="tag neutral">' + e(assessment_type_label(a)) + '</span>'
            '<span class="tag neutral">result: ' + e(assessment_result_label(a)) + '</span>')
        result_details = (
            '<p class="small"><strong>Assessment date:</strong> '
            + e(a.get('assessment_date') or 'not recorded')
            + ' · <strong>Assessor:</strong> ' + e(a.get('assessor') or 'not recorded')
            + ' · <strong>Assessor independence:</strong> '
            + e(a.get('assessor_independence') or 'unknown')
            + ' · <strong>Evidence type:</strong> ' + e(a.get('evidence_type') or 'unknown') + '</p>'
        )
        if a.get('artifacts'):
            result_details += (
                '<h4>Artifacts</h4><ul class="candidates">'
                + ''.join(f'<li>{link(x, x)}</li>' for x in a['artifacts'])
                + '</ul>')
    return (f'<article class="card assessment-card" id="assessment-{e(a["id"])}">'
            f'<p class="statusline">{result_status}</p>'
            f'<h3>{e(sw.get("name", a["software_id"]))} with {e(block.get("name", a["block_id"]))}</h3>'
            f'<p><strong>Requirement:</strong> {reqs or e("Not specified")}</p>'
            f'<p><strong>Specification:</strong> {link(a["specification"]["url"], a["specification"]["name"])} '
            f'{e(a["specification"].get("version") or "version not pinned")}</p>'
            f'<p><strong>{"Proposed method" if result == "not-tested" else "Method"}:</strong> {e(a["test_method"])}</p>'
            f'<h4>Acceptance evidence</h4><ul class="candidates">' +
            ''.join(f'<li>{e(x)}</li>' for x in a.get('acceptance_criteria', [])) + '</ul>'
            + result_details +
            f'<h4>Limitations</h4><ul class="candidates">' +
            ''.join(f'<li>{e(x)}</li>' for x in a.get('limitations', [])) + '</ul>'
            f'<p class="small"><a href="data/assessments.json">Assessment record</a>'
            + (f' · {kit_link}' if kit_link else '') + '</p></article>')

assessment_cards = [assessment_card(a) for a in ASSESSMENTS]
assessment_section = section('Assessment starter pack',
    (grid(assessment_cards, 'two') if ASSESSMENTS else '<p>No proposed assessments are recorded.</p>'),
    f'{len(ASSESSMENTS)} assessment records are shown here: {assessment_result_summary()}. '
    'The pass and partial records are local automated API tests, not independent verification. '
    'They test one requirement at the recorded version, fixture and scope; they are not product-wide '
    'conformance, pass results for every requirement, or procurement recommendations. '
    + link('docs/reviews/assessment-starter-review.md', 'Read the assessment starter review') + '. '
    + link('docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md', 'Read the CaboLabs LHR finding') +
    ' and the ' + link('demo/lhr-assessment/evidence/ehrbase-run.json', 'EHRbase LHR run') + '.',
    cls='white')

evidence_rows = ''.join(
    f'<tr><th scope="row">{e(t)}</th><td>{e(what)}</td><td>{e(fields)}</td></tr>'
    for t, what, fields in EVIDENCE_TIERS)
evidence_section = section('Evidence strength',
    '<p>Evidence is classified by what it establishes, not by who supplied it. The tiers are not a score: '
    'a production deployment does not prove conformance, and an automated test covers only its stated scope. '
    'Failed and unknown are first-class states.</p>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Evidence tiers"><table>'
    '<caption>Evidence tiers and minimum fields</caption><thead><tr><th scope="col">Tier</th>'
    '<th scope="col">What it establishes</th><th scope="col">Minimum fields</th></tr></thead><tbody>'
    + evidence_rows + '</tbody></table></div>'
    + f'<p>{len(ASSESSMENTS)} assessment records exist: {assessment_result_summary()}. The recorded pass and partial results are local automated API tests, not independent verification or product-wide conformance.</p>'
    + '<p>' + link('data/assessments.json', 'Download the assessment records (JSON)') + '</p>',
    'This model separates documented capability, claims, automated tests, manual review, independent verification and production evidence.',
    'white')

ILLUSTRATED_JOURNEYS = [j for j in JOURNEYS if j['title'] in JOURNEY_ART_BY_TITLE]


def journey_pager(index, position='top'):
    prev_j = ILLUSTRATED_JOURNEYS[index - 1] if index > 0 else None
    next_j = ILLUSTRATED_JOURNEYS[index + 1] if index + 1 < len(ILLUSTRATED_JOURNEYS) else None
    prev_art = JOURNEY_ART_BY_TITLE[prev_j['title']] if prev_j else None
    next_art = JOURNEY_ART_BY_TITLE[next_j['title']] if next_j else None
    parts = [f'<nav class="journey-pager" aria-label="Journey slides, {position}">']
    if prev_j:
        parts.append(f'<a rel="prev" href="{prev_art["id"]}.html">← Previous: {e(prev_j["title"])}</a>')
    else:
        parts.append('<span class="journey-pager-disabled">Start of journeys</span>')
    parts.append(f'<span class="journey-pager-count">Illustrated journey {index + 1} of {len(ILLUSTRATED_JOURNEYS)}</span>')
    if next_j:
        parts.append(f'<a rel="next" href="{next_art["id"]}.html">Next: {e(next_j["title"])} →</a>')
    else:
        parts.append('<span class="journey-pager-disabled">End of journeys</span>')
    parts.append('<a href="../journeys.html">All journeys</a></nav>')
    return ''.join(parts)


def journey_detail_page(index, j):
    art = JOURNEY_ART_BY_TITLE[j['title']]
    person = j.get('person') or j.get('people') or 'People affected by this scenario.'
    current = j.get('current') or j['scenario']
    barriers = j.get('barriers') or ' '.join(art.get('friction', [])) or 'See the illustrated comparison.'
    future = j.get('future') or 'The illustration proposes: ' + ' '.join(art.get('proposed', []))
    safety = j.get('safety') or 'No clinical safety test has been run for this scenario.'
    evaluation = j.get('evaluation') or 'Define task success, failure and accessibility measures before testing.'
    fallback = j.get('fallback') or art.get('fallback', '')
    blocks = ' · '.join(link('../building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']) for b in j['blocks'])
    research = ' · '.join(link('../assurance.html#research-' + rid, RESEARCH_BY_ID[rid]['title'])
                         for rid in j.get('research', []) if rid in RESEARCH_BY_ID)
    research_html = (f'<p><strong>Research:</strong> {research}</p>' if research
                     else '<p><strong>Research:</strong> No linked research record; this is a design scenario.</p>')
    body = (head(j['title'], 'An illustrated, fictional OCC journey. A proposed experience, not a validated deployment.', 'Illustrated journey', base='../') +
            journey_pager(index) +
            section('The person, not the portal',
                    f'<div class="prose"><p><strong>{e(person)}</strong></p>'
                    f'<p>{e(j["scenario"])}</p>'
                    f'<p>This is a fictional design scenario, not patient testimony. The illustration is a proposed experience; OCC has not tested this journey.</p></div>',
                    cls='white') +
            section('Illustrated comparison',
                    f'<figure class="occ-illustration journey-illustration">'
                    f'<img src="../{e(art["theme_default"])}" data-theme-default="../{e(art["theme_default"])}" '
                    f'data-theme-light="../{e(art["theme_light"])}" data-theme-dark="../{e(art["theme_dark"])}" '
                    f'width="{art["width"]}" height="{art["height"]}" loading="eager" '
                    f'alt="{e(art["alt"])}">'
                    f'<figcaption>{e(art["caption"])} <a href="../{e(art["theme_default"])}">Open the full-size SVG</a></figcaption>'
                    f'<details><summary>Text description of this illustration</summary><p>{e(art["description"])}</p></details></figure>',
                    'A proposed improvement, not a validated deployment. The full journey text remains on the journeys page.',
                    cls='tinted') +
            section('What is happening',
                    f'<div class="grid two"><article class="card"><h3>Today</h3><p>{e(current)}</p>'
                    f'<p><strong>Barriers:</strong> {e(barriers)}</p></article>'
                    f'<article class="card"><h3>What is lost</h3><p>{e(" · ".join(art.get("losses", [])))}</p>'
                    f'<p>{e(" ".join(art.get("friction", [])))}</p></article></div>',
                    cls='white') +
            section('What would be better',
                    f'<div class="prose"><p>{e(future)}</p><p><strong>Proposed in the illustration:</strong> {e(" ".join(art.get("proposed", [])))}</p>'
                    f'<p><strong>What makes it possible:</strong> {e(j["standards"])}</p>'
                    f'<p><strong>Building blocks:</strong> {blocks}</p></div>',
                    cls='tinted') +
            section('When things go wrong',
                    f'<div class="prose"><p><strong>Failure and fallback:</strong> {e(j["failure"])}</p>'
                    f'<p><strong>Safety:</strong> {e(safety)}</p>'
                    f'<p><strong>Fallback:</strong> {e(fallback)}</p></div>',
                    'Care continues through a human route; nothing is silently merged.', cls='white') +
            section('Access, people and evidence',
                    f'<div class="prose"><p><strong>People:</strong> {e(j["people"])}</p>'
                    f'<p><strong>Information:</strong> {e(j["information"])}</p>'
                    f'<p><strong>Accessibility and access:</strong> {e(j["access"])}</p>'
                    f'<p><strong>How we would know:</strong> {e(evaluation)}</p>'
                    f'<p><strong>Evidence status:</strong> {e(j["status"])}</p>'
                    f'{research_html}</div>',
                    cls='tinted') +
            section('Illustration status',
                    '<p>This illustrated page is a design prototype. It is fictional, not patient testimony, and has not been clinically or usability tested. The full text journey remains the authoritative description.</p>'
                    f'<p><a href="../journeys.html#{e(j["id"])}">Read the full journey text</a> · <a href="../journeys.html">All journeys</a></p>',
                    cls='white') +
            journey_pager(index, 'bottom'))
    return body

for index, j in enumerate(ILLUSTRATED_JOURNEYS):
    art = JOURNEY_ART_BY_TITLE[j['title']]
    page(f'journeys/{art["id"]}.html', j['title'] + ': illustrated journey',
         f'An illustrated, fictional OCC journey: {j["scenario"]}',
         journey_detail_page(index, j))


migration_assurance_rows = ''.join(
    f'<tr><th scope="row">{e(x["dimension"])}</th><td>{e(x["evidence"])}</td></tr>'
    for x in TRANSITIONS['assurance_dimensions'])
migration_assurance_html = section(
    'Migration assurance',
    '<div class="prose"><p>Migration-specific assurance extends the existing evidence framework. The dimensions below are distinct obligations; a pass on one does not imply another. Structural validation must not be classified as clinical correctness, and documentary evidence must not be presented as implementation or production evidence.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Migration assurance dimensions"><table><caption>Migration assurance dimensions and required evidence</caption><thead><tr><th scope="col">Assurance dimension</th><th scope="col">Required evidence</th></tr></thead><tbody>'
    + migration_assurance_rows + '</tbody></table></div>'
    '<div class="prose"><h3>Evidence states are not interchangeable</h3>'
    '<p>Keep these states separate in every claim:</p>'
    '<ul class="candidates">'
    '<li><strong>Proposed:</strong> a method, pattern or assessment idea exists.</li>'
    '<li><strong>Documented:</strong> an upstream source describes a capability or requirement.</li>'
    '<li><strong>Implemented:</strong> code or configuration exists and can be inspected.</li>'
    '<li><strong>Tested:</strong> a reproducible test ran with a stated scope and result.</li>'
    '<li><strong>Independently reproduced:</strong> a party other than the author reproduced the result.</li>'
    '<li><strong>Clinically reviewed:</strong> a named clinical reviewer assessed meaning and safety in a defined scope.</li>'
    '<li><strong>Production demonstrated:</strong> the capability operated in a real service with operational evidence.</li>'
    '</ul>'
    '<p>A successful structural validation is not automatically clinical correctness. OCC has not independently reproduced, clinically reviewed or production-demonstrated any migration.</p>'
    f'<p>{link("demo/migration/README.md", "Synthetic legacy migration experiment and its actual results")} · {link("demo/migration/evidence/reconciliation-report.md", "Reconciliation report")} · {link("data/transitions.json", "Migration assurance dimensions (JSON)")}</p></div>',
    'Use the existing evidence tiers and record limitations; do not conflate proposed, documented, implemented, tested, reviewed and production-demonstrated states.',
    cls='white', ident='migration-assurance')

_assessment_track_counts = {}
for _triage_item in ASSESSMENT_TRIAGE_DOC['items']:
    _assessment_track_counts[_triage_item['track']] = _assessment_track_counts.get(_triage_item['track'], 0) + 1
_assessment_queue_counts = {}
for _triage_item in ASSESSMENT_TRIAGE_DOC['items']:
    _assessment_queue_counts[_triage_item['queue']] = _assessment_queue_counts.get(_triage_item['queue'], 0) + 1
_assessment_track_rows = ''.join(
    f'<tr><th scope="row">{e(track["label"])}</th><td>{_assessment_track_counts.get(track["id"], 0)}</td>'
    f'<td>{e(track["description"])}</td></tr>'
    for track in ASSESSMENT_TRIAGE_DOC['tracks'])
_first_wave_links = ' · '.join(
    link('software.html#' + item['software_id'], SOFTWARE_BY_ID[item['software_id']]['name'])
    for item in ASSESSMENT_TRIAGE_DOC['items'] if item['queue'] == 'first-wave')
assessment_programme_section = section(
    'Software assessment programme',
    '<div class="prose"><p><strong>Assessment status describes OCC’s work, not the quality of a project.</strong> '
    f'Independent verification is still outstanding. Assessment records: {assessment_result_summary()}. '
    'Recorded pass and partial results are local automated API tests. EHRbase passed its LHR checks; '
    'CaboLabs EHRServer was partial after a corrected composition was not returned by the documented endpoint; '
    'HAPI FHIR passed its exchange checks, including rejection of a profile-invalid Bundle. FerroEHR passed the '
    'shared LHR checks with a disclosed FLAT fixture adaptation. OpenCR passed 41 of 42 registry checks: '
    'duplicate, conflict and reversal behaviour worked, but the manual merge wrote no new AuditEvent. '
    'Snowstorm passed all 10 terminology checks using a microtest subset. X-Road passed 21 of 23 mediator '
    'checks: authorized provenance and access denial worked, but purpose and clinical-profile validation did not. '
    'A missing assessment is work OCC has not done, not a finding against the project. The software catalogue shows that neutral status '
    'and the assessment route for every record.</p>'
    '<p>The programme tests one named requirement at a time. It does not produce a single “OCC conformant” '
    'label. A result applies only to the recorded software version, specification version, fixture and method. '
    + link('docs/assurance/assessment-programme.md', 'Read the assessment programme and triage method') + '.</p></div>'
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Software assessment routes">'
    '<table><caption>Assessment routes for ' + str(len(SOFTWARE)) + ' software records, checked '
    + e(ASSESSMENT_TRIAGE_DOC['checked_at']) + '</caption>'
    '<thead><tr><th scope="col">Assessment route</th><th scope="col">Records</th>'
    '<th scope="col">What the route does</th></tr></thead><tbody>'
    + _assessment_track_rows + '</tbody></table></div>'
    '<p><strong>First wave:</strong> ' + _first_wave_links + '. '
    + str(len(ASSESSMENTS)) + ' assessment records exist: ' + assessment_result_summary() + '. '
    + 'The first executable methods are the '
    + link('docs/assurance/occ-lhr-r001-test-kit.md', 'OCC-LHR-R001 longitudinal-record test kit')
    + ', ' + link('docs/assurance/occ-exchange-r001-test-kit.md', 'OCC-EXCHANGE-R001 exchange test kit')
    + ', ' + link('docs/assurance/occ-registry-r001-test-kit.md', 'OCC-REGISTRY-R001 registry test kit')
    + ', ' + link('docs/assurance/occ-terminology-r002-test-kit.md', 'OCC-TERMINOLOGY-R002 terminology test kit')
    + ' and the ' + link('docs/assurance/occ-information-mediator-r001-test-kit.md', 'OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 mediator test kit') + '. '
    + 'Local runs on 2026-12-21 recorded an EHRbase 2.39.0 pass (11 checks), a CaboLabs EHRServer 2.3 partial '
    + '(13 of 14), a HAPI FHIR 9.0.0 pass (14 checks, including rejection of an invalid Bundle), a '
    + 'FerroEHR 5.7.0 pass (11 checks), an OpenCR partial (41 of 42 registry checks), a Snowstorm 12.0.1 pass '
    + '(10 terminology checks) and an X-Road 7.8.1 partial (21 of 23 mediator checks). '
    + link('demo/lhr-assessment/evidence/ehrbase-run.json', 'EHRbase run') + ' · '
    + link('demo/lhr-assessment/evidence/cabolabs-run.json', 'CaboLabs run') + ' · '
    + link('docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md', 'CaboLabs finding') + ' · '
    + link('demo/exchange-assessment/evidence/hapi-run.json', 'HAPI FHIR exchange run') + ' · '
    + link('demo/lhr-assessment/evidence/ferroehr-run.json', 'FerroEHR run') + ' · '
    + link('demo/registry-assessment/evidence/opencr-run.json', 'OpenCR registry run') + ' · '
    + link('demo/terminology-assessment/evidence/snowstorm-run.json', 'Snowstorm terminology run') + ' · '
    + link('demo/xroad-assessment/evidence/xroad-run.json', 'X-Road run') +
    '. These are not independent verification or product-wide conformance. '
    + link('data/assessment-triage.json', 'Assessment triage data (JSON)') + ' · '
    + link('docs/assurance/assessment-programme.md', 'Assessment programme') + '.</p>'
    + '<p class="small">Queue: ' + str(_assessment_queue_counts.get('first-wave', 0)) + ' in the first wave, '
    + str(_assessment_queue_counts.get('queued', 0)) + ' queued and '
    + str(_assessment_queue_counts.get('waiting-on-requirements', 0))
    + ' waiting on an OCC requirement. Queue order is not a quality ranking.</p>',
    'Not yet assessed is a statement about OCC’s work, not a result for the project.',
    cls='white', ident='assessment-programme')

page('assurance.html','Assurance and evidence','Test the capability, the integration and the institution separately.',head('Interoperability is a claim. Evidence makes it credible.','OCC proposes independent verification with explicit scope and version. A product label, licence or registry entry cannot substitute for a safe and usable clinical service.','Assurance')+who_alignment_note('See proposed checks and the evidence limits for the WHO/ITU DPI-H alignment.') +section('Patient experience and research evidence','<div class="prose"><p>These records summarise research that shapes OCC requirements. They are not evidence that OCC works. Each record states its method, geography, limits and what it does not show; unverified figures are labelled as reported claims.</p><p><a href="docs/research/patient-experience.md">Patient experience evidence note</a> · <a href="data/research.json">Research records (JSON)</a> · <a href="docs/reviews/research-integration-fit.md">How this research maps to phases</a> · <a href="research.html">Research agenda and working papers</a></p></div>'+research_legend_html+grid([research_card(r) for r in RESEARCH],'two'),'Read the limits before the numbers. A study about fragmented care is not evidence that a particular implementation fixes it.',cls='tinted')+section('What to verify',grid([card(e(t),f'<p>{e(d)}</p>') for t,d in assurance],'two')+illus('05-repository-independence.svg'))+migration_assurance_html+assessment_programme_section+section('A requirement should lead to a test',figure(block('Clinical or service requirement','What outcome must the health system provide?','shared')+arrow()+block('Versioned implementation profile','Existing specifications · versions · required behaviour')+arrow()+f'<div class="diagram-grid two">{block("Observable evidence","API and workflow tests")}{block("Auditable evidence","Governance, code and operational review")}</div>'+arrow()+block('Versioned evidence bundle','Implementation versions · test fixtures · results · limitations','accent')+arrow()+block('Procurement and clinical acceptance','Independent assessment and accountable decision','shared'),'Proposed traceability mechanism informed by GovSpecs 2.0. Requirements and tests should have stable IDs.')+'<p>'+link('https://govstack.global/news/govstack-2-0-0-core-specifications-are-live-heres-the-rollout-and-alignment-plan/','GovSpecs 2.0 framework')+' · '+link('https://developer.openehr.org/conformance/','openEHR conformance resources')+' · '+link('https://inferno-framework.github.io/','Inferno FHIR testing')+'</p><p>Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and results. Seven local automated API-test results are recorded: an EHRbase pass, a CaboLabs partial, a HAPI FHIR pass, a FerroEHR pass, an OpenCR partial, a Snowstorm pass and an X-Road partial. None is independent verification; the CaboLabs finding is recorded.</p>',cls='white')+section('Separate decisions, separate evidence',grid([card('Product maturity and DPG recognition','<p>Assess the core solution’s licence, governance, roadmap, maintenance and applicable DPG criteria. Recognition is not local clinical approval.</p>'),card('Supplier stewardship','<p>Assess funded maintainers, actual contributions, maintenance capability, knowledge transfer and ability to support the relevant projects. Avoid raw commit-count incentives.</p>'),card('Institutional readiness','<p>Assess architecture ownership, legal authority, community governance, clinical assurance, procurement capacity and sustainable budgets.</p>')]),cls='tinted')+section('Proposed evidence record','<div class="tablewrap" tabindex="0" role="region" aria-label="Evidence record fields"><table><caption>Illustrative evidence schema</caption><thead><tr><th scope="col">Field</th><th scope="col">Meaning</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a,b in [('Requirement ID and version','The exact requirement evaluated.'),('Component / profile / version','Implementation and applicable normative references.'),('Test method and fixtures','Reproducible inputs; synthetic data only for public test artifacts.'),('Result','Pass, fail, not tested or not applicable with justification.'),('Assessor and date','Evidence origin and independence.'),('Exceptions and limitations','Unsupported operations, deviations, unresolved risks.'),('Artifact references','Logs, configuration, test scripts and review records; protect sensitive information.')])+'</tbody></table></div><p>Do not publish patient data, credentials, confidential security details or community-restricted knowledge as test evidence.</p>') + assessment_section + evidence_section + standards_evidence_html + governance_trace_html)

# Gaps
blocks_by_id=BLOCKS_BY_ID
gap_cards=[]
for g in GAPS['items']:
    references=' · '.join(link('building-blocks.html#'+k,blocks_by_id[k]['name']) for k in g['blocks'])
    if g.get('software_ids'):
        references += ' · Software: ' + ' · '.join(link('software.html#'+sid, SOFTWARE_BY_ID[sid]['name']) for sid in g['software_ids'])
    mig = g.get('migration') or {}
    migration_html = ''
    if mig:
        rqs = ' · '.join(link('gaps.html#rq-' + rid, rid) for rid in mig.get('research_question_ids', []))
        ups = ' · '.join(link('software.html#' + sid, SOFTWARE_BY_ID[sid]['name']) for sid in mig.get('upstream_projects', []) if sid in SOFTWARE_BY_ID)
        migration_html = (
            '<details class="migration-extension"><summary>Migration extension for ' + e(g['id']) + '</summary>'
            f'<p>{e(mig.get("extension", ""))}</p>'
            '<h4>Research questions</h4><p>' + rqs + '</p>'
            '<h4>Evidence requirements</h4>' + ''.join(f'<ul class="candidates"><li>{e(x)}</li></ul>' if i == 0 else '' for i, x in enumerate([])) +
            '<ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in mig.get('evidence_requirements', [])) + '</ul>'
            '<h4>Limitations</h4><ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in mig.get('limitations', [])) + '</ul>'
            + ('<h4>Upstream projects</h4><p>' + ups + '</p>' if ups else '') + '</details>')
    residual_html = ''
    if g.get('residual_work'):
        residual_html = ('<h4>Residual work</h4><ul class="candidates">'
                         + ''.join(f'<li>{e(x)}</li>' for x in g['residual_work']) + '</ul>')
    progress_html = ''
    if g.get('progress'):
        progress_html = ('<h4>Progress</h4><ul class="candidates">'
                         + ''.join(f'<li>{e(x)}</li>' for x in g['progress']) + '</ul>')
    gap_cards.append(f'<article class="card gap-card" id="{g["id"]}"><span class="tag gap">{e(g["priority"])}</span><p class="small">{e(g["id"])} · Proposed investigation</p><h3>{e(g["name"])}</h3><p>{e(g["why"])}</p><dl><dt>Proposed deliverable</dt><dd>{e(g["deliverable"])}</dd><dt>Evidence of completion</dt><dd>{e(g["proof"])}</dd><dt>Related capabilities</dt><dd>{references}</dd></dl>{progress_html}{residual_html}{migration_html}</article>')
rq_cards = []
for rq in TRANSITIONS['research_questions']:
    gap_links = ' · '.join(link('gaps.html#' + gid, gid) for gid in rq.get('gap_ids', []))
    ups = ' · '.join(link('software.html#' + sid, SOFTWARE_BY_ID[sid]['name']) for sid in rq.get('upstream_projects', []) if sid in SOFTWARE_BY_ID)
    rq_cards.append(
        f'<article class="card" id="rq-{e(rq["id"])}"><p class="small"><span class="tag neutral">Open research question</span> {e(rq["id"])}</p>'
        f'<h3>{e(rq["question"])}</h3>'
        f'<p><strong>Expected deliverable:</strong> {e(rq["deliverable"])}</p>'
        '<h4>Evidence requirements</h4><ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in rq['evidence_requirements']) + '</ul>'
        '<h4>Limitations</h4><ul class="candidates">' + ''.join(f'<li>{e(x)}</li>' for x in rq['limitations']) + '</ul>'
        f'<p class="small"><strong>Related gaps:</strong> {gap_links}' + (f' · <strong>Upstream projects:</strong> {ups}' if ups else '') + '</p></article>')
research_questions_html = section(
    'Migration research questions',
    grid(rq_cards, 'two') + '<p>' + link('data/transitions.json', 'Research questions and evidence requirements (JSON)') + '</p>',
    'These questions extend the existing gap register rather than creating a parallel register. They are open investigations; no answer is implied.',
    cls='white', ident='migration-research-questions')

def requirement_card(r):
    block = BLOCKS_BY_ID.get(r.get('block_id'), {})
    src = r.get('source') or {}
    source = ''
    if isinstance(src, dict) and src.get('reference'):
        source = f"<p class='small'>Source: {e(src['reference'])}</p>"
    trace = r.get('derived_from') or []
    trace_html = ''
    if trace:
        trace_links = ' · '.join(link('who-dpi-h.html#' + fid, fid) for fid in trace)
        trace_html = ("<p class='small'><strong>WHO/ITU DPI-H Appendix C trace:</strong> " + trace_links +
                      " <span class=\"tag neutral\">candidate; not reviewed</span></p>")
    return (f'<article class="card" id="{e(r["id"])}"><p class="small"><span class="tag neutral">{e(r.get("type", "requirement"))}</span> '
            f'{e(r.get("id"))}</p><h3>{e(r.get("statement", ""))}</h3>'
            f'<p>{e(r.get("rationale", ""))}</p>'
            f'<p class="small"><strong>Block:</strong> <a href="building-blocks.html#{e(r.get("block_id", ""))}">{e(block.get("name", r.get("block_id", "")))}</a></p>'
            f'<p class="small"><strong>Verification:</strong> {e(r.get("verification", ""))}</p>{source}{trace_html}</article>')

page('search.html', 'Search the site',
     'Search every Open Care Commons page and the structured knowledge records behind the API.',
     head('Search Open Care Commons',
          'Find pages, sections and knowledge records across the draft. Search runs in your browser: the indexes are static files, no external model is used and no patient data is involved.',
          'Search') +
     section('Search the site',
             '<span id="knowledge-query" class="sr-only">Knowledge record search query</span>'
             '<form class="search-form" role="search" action="search.html" method="get">'
             '<label for="site-query">Words or a phrase</label>'
             '<div class="search-row"><input id="site-query" name="q" type="search" autocomplete="off" placeholder="e.g. four freedoms, patient experience, offline">'
             '<button class="btn" type="submit">Search</button></div>'
             '<p class="small" id="search-hint">Both indexes are searched together, and results are grouped because they rank differently. '
             'The knowledge-record search supports <code>"exact phrase"</code>, <code>&amp;</code> for AND, <code>|</code> for OR, '
             '<code>-term</code> to exclude and stable record IDs.</p></form>'
             '<p id="search-status" role="status" aria-live="polite" aria-atomic="true">Enter a query to search.</p>'
             '<div id="search-results">'
             '<section class="search-group" id="page-results" aria-labelledby="page-results-heading" hidden>'
             '<h2 id="page-results-heading">Pages</h2>'
             '<p class="small" id="page-results-note" hidden></p>'
             '<ol class="search-results" id="page-results-list"></ol>'
             '</section>'
             '<section class="search-group" id="knowledge-results" aria-labelledby="knowledge-results-heading" hidden>'
             '<h2 id="knowledge-results-heading">Knowledge records</h2>'
             '<p class="small" id="knowledge-results-note" hidden></p>'
             '<ol class="search-results" id="knowledge-results-list"></ol>'
             '</section>'
             '</div>'
             '<p class="small search-index-links"><a href="api/search-index.json">Knowledge search index (JSON)</a> · '
             '<a href="api/summary.json">Knowledge API</a> · <a href="pagefind/pagefind-entry.json">Page search index metadata</a></p>'
             '<noscript><p class="no-js">JavaScript is needed for interactive search. The '
             '<a href="api/search-index.json">static knowledge search index</a> and '
             '<a href="api/summary.json">API summary</a> remain available.</p></noscript>',
             'Page search covers the text of the site. Knowledge-record search covers the structured fields, '
             'including synonyms, limitations and counterevidence, used by the API.', cls='white', ident='search') +
     '<script type="module" src="assets/search-ui.js"></script>',
     indexable=False)

page('requirements.html', 'Requirements register',
     'Stable identifiers and verification expectations for OCC requirements.',
     head('Requirements with stable identifiers',
          'Each requirement belongs to a building block and states how it could be verified. Requirements are proposed, not evidence of implementation.',
          'Requirements') +
     who_alignment_note('See which OCC requirements are linked to the twelve WHO/ITU DPI-H components, with their provisional status.') +
     section('Requirements register', grid([requirement_card(r) for r in REQUIREMENTS], 'two'),
             'Use these identifiers in procurement, issues and assessment records. Requirement status is shown as proposed unless a record says otherwise.', cls='white') +
     section('Related registers', '<p><a href="building-blocks.html">Capability catalogue</a> · <a href="gaps.html">Gap register</a> · <a href="assurance.html">Assurance and evidence</a></p>', cls='tinted'))

page('gaps.html','Gaps and roadmap','Identify missing integration, clinical governance, testing and public stewardship capabilities.',head('Where investment could make a difference','The greatest opportunity may be the work between projects: common clinical models, portable configuration, tested interfaces, governance and continuing maintenance.','Gaps')+who_alignment_note('See the evidence gaps for the WHO/ITU DPI-H goals, including the unreviewed Appendix C sections.') +section('Open gap register',grid(gap_cards,'two')+'<p>'+link('data/gaps.json','Download the gap register (JSON)')+'</p>','These are provisional gaps, not claims that no relevant project exists. Help identify overlooked implementations, documented evidence and upstream work. Priorities refer to the proposed first demonstrator, not clinical or procurement rankings.')+research_questions_html+governance_rq_html+section('Terminology evidence','<div class="prose"><p>Test the operations, the versions and the failure behaviour separately. Record the server and release, the terminology edition, the value set, the request and the result.</p><ul><li>Lookup, validation and expansion return the expected result for the same authorized edition.</li><li>An inactive code, wrong code system, stale version and missing translation produce explicit errors or unknown states.</li><li>With the service removed, the documented fallback works and no code is invented.</li><li>A release change does not rewrite the historical record.</li><li>Mappings are reviewed and their loss and direction are recorded; matching identifiers are not treated as clinical equivalence.</li></ul><p>Protocol conformance is not clinical interoperability. Neither OCL nor Snowstorm has been executed by OCC; the planned fixtures are in <a href="demo/terminology/README.md">demo/terminology</a>.</p></div>','A successful HTTP response is not semantic equivalence. Evidence covers operations, versions, failure and review.',cls='white')+section('Handover and data-quality tests',"<div class=\"prose\"><p>Four synthetic scenarios test whether the receiver can act safely: community referral, hospital discharge, medication reconciliation and result follow-up. Each lists required information, simulated omissions, the expected safe response and one indicator link.</p><p>Measures include unsafe omissions, wrong facts, explicit unknown handling, time to a named next action, duplicate entry, indicator traceability and accessibility barriers. Any unsafe omission is a design failure, not a participant error. An indicator that cannot be reconstructed from clinical records is not ready for public reporting.</p><p><a href=\"docs/assurance/handover-test-design.md\">Test design and method</a> · <a href=\"demo/handover/scenarios.json\">Synthetic scenarios (JSON)</a>. No handover simulation or data-quality audit has been run.</p></div>","Test the handover, not only the database. The receiving clinician is the acceptance test.",cls='tinted')+section('Sequence work around evidence','<ol class="steps">'+''.join(f'<li><strong>{e(t)}</strong>{e(d)}</li>' for t,d in [('Map and agree','Map care needs to existing GovStack interfaces and clinical standards. Identify genuine gaps and engage upstream communities before defining additional requirements.'),('Select a minimum implementation profile','Pin standards and requirements for a synthetic community-to-hospital workflow. Make clinical and local governance explicit.'),('Assemble two implementations','Use existing projects where practical and document configuration, versions and dependencies.'),('Test substitutions','Run shared tests and publish failures as well as successes. Improve upstream projects rather than maintain unnecessary forks.'),('Adapt and procure','Work with public institutions and communities on readiness, financing, procurement, accessibility and legal review.'),('Expand only with evidence','Add more health capabilities, local languages and optional AI as justified.')])+'</ol><div class="actions">'+btn(ISSUES,'Suggest a missing project or gap')+'</div>',cls='tinted'))

# Adoption
# A sequence that can coexist with an existing health system.
transition = [
    ('1. Keep current services', 'Existing EHR and workflows stay in operation. Document interfaces, clinical responsibilities, records and access rules.', 'A baseline and a bounded clinical use case.'),
    ('2. Introduce an openEHR foundation for one use case', 'Select approved archetypes and templates, configure a repository and deliver a small clinical application. Use SNOMED CT bindings and other code systems as appropriate.', 'New clinical information in a portable, governed model.'),
    ('3. Connect safely', 'Use agreed FHIR profiles or validated adapters to share appropriate information with existing services. Identify the authoritative source for each data type and define reconciliation; avoid ungoverned dual writes.', 'A new service working alongside existing systems.'),
    ('4. Expand or replace selectively', 'Add further templates, applications and services. Migrate historical records only when clinically justified and validated; retain required history and legal retention obligations. Exercise rollback before retiring anything.', 'More capabilities and less dependency, without an arbitrary replacement deadline.')
]
transition_html = '<ol class="steps">'+''.join(f'<li><strong>{e(t)}</strong><p>{e(d)}</p><p class="small"><strong>Outcome:</strong> {e(v)}</p></li>' for t,d,v in transition)+'</ol>'
coexist = figure(block('Existing systems','Keep current EHR, patient services and clinical history','light')+arrow()+block('Authorized exchange','Versioned FHIR profiles or validated adapters','accent')+arrow()+block('First OCC clinical service','One bounded workflow and one accountable care team','shared')+arrow()+block('openEHR clinical foundation','Approved templates · clinical records · terminology bindings','light'),'A staged transition: existing systems coexist with an openEHR-backed service. Extend the service or replace selected dependencies when justified, not before.')
lots=[('Clinical information','Required openEHR longitudinal record, Reference Model, governed archetypes and templates, AQL, and SNOMED CT terminology services.'),('Federation and exchange','Registries, interoperability, identity resolution and governed mapping.'),('Care environments','Configurable workspaces, patient access, offline care and local language.'),('Trust and operations','Clinical authorization, hosting, security, recovery and support.'),('Assurance and optional AI','Independent verification and separately scoped optional intelligence services.')]

def ul(items, cls='candidates'):
    return '<ul class="' + cls + '">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'

def pattern_card(p):
    blocks = ' · '.join(link('building-blocks.html#' + b, BLOCKS_BY_ID[b]['name']) for b in p['building_blocks'] if b in BLOCKS_BY_ID)
    sw = ' · '.join(
        link('software.html#' + cs['software_id'], SOFTWARE_BY_ID[cs['software_id']]['name']) + f' <span class="small">({e(cs["status"])})</span>'
        for cs in p['candidate_software'] if cs['software_id'] in SOFTWARE_BY_ID)
    refs = ' · '.join(link(r['url'], r['title']) for r in p['references'])
    return (
        f'<article class="card pattern-card" id="pattern-{e(p["id"])}">'
        f'<p class="small"><span class="tag neutral">Proposed pattern</span> {e(p["name"])}</p>'
        f'<h3>{e(p["name"])}</h3>'
        f'<p><strong>Definition:</strong> {e(p["definition"])}</p>'
        f'<details><summary>Starting conditions, risks, evidence and references for {e(p["name"])}</summary>'
        f'<h4>Appropriate starting conditions</h4>{ul(p["starting_conditions"])}'
        f'<h4>Expected benefits</h4>{ul(p["expected_benefits"])}'
        f'<h4>Prerequisites</h4>{ul(p["prerequisites"])}'
        f'<h4>Clinical and operational risks</h4>{ul(p["clinical_and_operational_risks"])}'
        f'<h4>Accessibility implications</h4>{ul(p["accessibility_implications"])}'
        f'<h4>Data governance implications</h4>{ul(p["data_governance_implications"])}'
        f'<h4>Rollback considerations</h4>{ul(p["rollback_considerations"])}'
        f'<h4>Relevant OCC building blocks</h4><p>{blocks or e("None specified")}</p>'
        f'<h4>Candidate software</h4><p>{sw or e("No candidate software identified")}</p>'
        f'<h4>Required evidence</h4>{ul(p["evidence_required"])}'
        f'<h4>Do not use when</h4>{ul(p["avoid_when"])}'
        f'<h4>References</h4><p>{refs}</p>'
        f'<p class="small">References checked {e(p.get("source_checked_at", ""))}. OCC has not validated this pattern in a healthcare deployment; candidate software is not endorsed.</p>'
        f'</details></article>')

transition_principles_html = section(
    'Transition principles',
    '<ol class="steps">' + ''.join(f'<li><strong>{e(x["statement"])}</strong></li>' for x in TRANSITIONS['principles']) + '</ol>',
    'These principles extend the existing adoption pathways. They are not a mandatory sequence, a maturity score or a claim that replacement is required.',
    cls='tinted', ident='transition-principles')

strangler_html = section(
    'Keep what works, and replace only what needs to change',
    '<div class="prose"><p>Keep the systems that work. Introduce new capabilities gradually, and replace existing components only when the evidence supports it.</p>'
    '<p>Existing and new systems can operate alongside one another, allowing institutions to change selected capabilities without replacing everything at once.</p></div>'
    + illus('10-strangler-fig.svg') +
    '<div class="prose"><p><strong>Strangler Fig</strong> modernization retains a functioning legacy system, establishes boundaries around individual capabilities, introduces stable interfaces and shared clinical models, and replaces those capabilities independently. Existing and new services can operate concurrently. Legacy components are retired only when clinical fidelity, operational safety and continuity of care have been verified. Complete replacement is not implied or required.</p>'
    '<p>In healthcare, the boundaries must be clinical capabilities rather than database tables. A bounded example is <strong>patient access, vital signs, prescribing and laboratory services</strong>. An institution might introduce shared openEHR models and integration for vital signs and patient access first, while prescribing and laboratory services remain in the legacy system. New services can be introduced behind stable interfaces, compared with the existing path, and retired only when evidence supports it. Prescribing and laboratory may remain in use indefinitely if they continue to provide value.</p>'
    '<ol class="steps">'
    '<li><strong>Retain functioning legacy capabilities.</strong> Keep existing services authoritative within an agreed scope.</li>'
    '<li><strong>Establish boundaries around individual clinical services.</strong> Define what each capability owns and how information crosses the boundary.</li>'
    '<li><strong>Introduce stable interfaces and shared clinical models.</strong> Use versioned interfaces, openEHR models and explicit mapping loss.</li>'
    '<li><strong>Replace bounded capabilities independently.</strong> Move one capability at a time, with rollback available.</li>'
    '<li><strong>Operate existing and new services concurrently where necessary.</strong> Define clinical authority and reconciliation.</li>'
    '<li><strong>Verify clinical fidelity before transferring responsibility.</strong> Structural validation alone is insufficient.</li>'
    '<li><strong>Retire legacy components only when justified.</strong> Some components may remain indefinitely.</li>'
    '</ol>'
    f'<p>{link("https://martinfowler.com/bliki/StranglerFigApplication.html", "StranglerFigApplication (Martin Fowler)")} · {link("https://martinfowler.com/articles/patterns-legacy-displacement/", "Patterns of Legacy Displacement (Martin Fowler)")}</p>'
    f'<p class="small">These are upstream references, not evidence that OCC patterns have been validated in a healthcare deployment.</p></div>'
    f'<p>{btn("adoption.html#pattern-strangler_fig", "Read the Strangler Fig pattern card")}</p>',
    'Retain what works. Replace only bounded capabilities, with explicit authority and evidence. This approach is commonly called the Strangler Fig pattern: replace selected capabilities, not everything.', cls='white', ident='strangler-fig-overview')

df = TRANSITIONS['data_first_modernization']
data_first_html = section(
    'Data-first modernization: another entry point',
    '<div class="prose"><p>' + e(df['summary']) + '</p></div>' +
    grid([
        card('Application-first migration', '<ol class="steps">' + ''.join(f'<li>{e(x)}</li>' for x in df['application_first_sequence']) + '</ol>'),
        card('Data-first modernization', '<ol class="steps">' + ''.join(f'<li>{e(x)}</li>' for x in df['data_first_sequence']) + '</ol>'),
    ], 'two') +
    '<div class="prose"><p>' + e(df['relationship']) + '</p>'
    '<h3>Why it can increase choice</h3>' + ul(df['expected_choice_benefits']) +
    '<h3>Limitations</h3>' + ul(df['limitations']) +
    '<h3>Cautions</h3>' + ul(df['cautions']) +
    '<h3>Deployment contexts for data-first work</h3>'
    + '<ul class="steps">'
    + '<li><strong>Application-owned database.</strong> The application keeps its own tables; clinical data is mapped to a contract and validated in place. No CDR is involved yet.</li>'
    + '<li><strong>Application edge.</strong> Views, scheduled exports or a mapping service expose existing data through the contract without making the database the record of truth.</li>'
    + '<li><strong>Analytical data lake.</strong> Bronze/silver/gold layers use the contract for quality gates; this is not where clinical work is recorded.</li>'
    + '</ul>'
    + '<div class="prose"><p>Clinical modelling can start before a repository decision: an institution can agree shared archetypes and templates, compile contracts, map and validate data, and export selected information to an openEHR repository when appropriate. '
    + 'This can benefit organisations that do not immediately operate a CDR. Two cautions remain: a relational projection is not a complete openEHR clinical data repository (versioning, audit, access control and repository APIs are absent or assigned elsewhere), and contract validation plus export is not proven lossless migration. '
    + 'The shared source of truth for shared care stays with a conforming record; do not treat a validated dataset or data lake as that record.</p></div>'
    + f'<p>{link("docs/research/openehr-on-sql.md", "openEHR on SQL research and limits")} · {link("docs/research/healthcare-data-discovery.md", "Data discovery, quality and general infrastructure research")} · {link("demo/migration/README.md", "Synthetic legacy migration experiment")} · {btn("sandbox.html#transition-planner", "Open the transition planner")}</p></div>',
    'Data-first work can improve information before an application decision. It is not always cheaper, safer or more appropriate than application-first migration. An institution can also begin by improving the quality and portability of its existing clinical information. This can make it easier to evaluate future applications, introduce new services and reduce dependence on individual implementations.',
    cls='tinted', ident='data-first')

pattern_library_html = section(
    'Transition pattern library',
    '<div class="prose"><p>These complementary patterns can be combined. Each card records appropriate starting conditions, benefits, prerequisites, clinical and operational risks, accessibility and data-governance implications, rollback, OCC building blocks, candidate software, required evidence and when <strong>not</strong> to use it.</p><p><a href="sandbox.html#transition-planner">Generate a candidate transition plan in the Sandbox</a> · <a href="data/transitions.json">Transition guidance JSON</a></p></div>' +
    grid([pattern_card(p) for p in TRANSITIONS['patterns']], 'two'),
    'No pattern requires microservices, Kubernetes, cloud hosting or a particular deployment model.', cls='white', ident='pattern-library')

readiness_rows = ''.join(
    f'<tr><th scope="row">{e(r["dimension"])}</th><td>{e(r["question"])}</td><td>{e(r["evidence"])}</td><td>{e(r["warning"])}</td></tr>'
    for r in TRANSITIONS['readiness_dimensions'])
readiness_html = section(
    'Migration readiness is an institutional capability',
    '<div class="prose"><p>Migration readiness extends the existing institutional readiness framework. It is assessed by clinical domain, not as one institutional score: an institution may have strong laboratory interoperability but weak prescribing portability. Reassess it continuously, including before contract renewal and major infrastructure changes.</p></div>'
    '<div class="tablewrap"><table><caption>Migration readiness dimensions and evidence</caption><thead><tr><th scope="col">Dimension</th><th scope="col">Question</th><th scope="col">Evidence to look for</th><th scope="col">Warning sign</th></tr></thead><tbody>'
    + readiness_rows + '</tbody></table></div>'
    f'<p>{link("docs/adoption/change-plan-template.md", "Transition readiness and change plan template")} · {link("data/transitions.json", "Readiness dimensions (JSON)")}</p>',
    'Readiness is not a single maturity score. Record what exists, what is missing and who owns the gap.', cls='tinted', ident='migration-readiness')

migration_assets = TRANSITIONS['migration_assets']
assets_html = section(
    'Reusable migration assets as shared infrastructure',
    '<div class="prose"><p>Migration assets can become shared public infrastructure when they are openly licensed, independently usable and sustainably maintained. Potential assets include:</p>'
    + ul(migration_assets['asset_types']) +
    '<h3>Licensing</h3>' + ul(migration_assets['licence_considerations']) +
    '<h3>Governance and maintenance</h3>' + ul(migration_assets['governance_considerations']) +
    '<p>' + e(migration_assets['dpg_note']) + '</p></div>',
    'Do not publish patient information, confidential schemas or sensitive operational details. OCC does not claim any asset is a recognised Digital Public Good.', cls='white', ident='migration-assets')

dhcf = TRANSITIONS['dhcf_alignment']
dhcf_html = section(
    'Institutional stewardship and the Digital Health Commons Forum',
    '<div class="prose"><p>OCC reviewed the Digital Health Commons Forum (DHCF) publications directly. DHCF describes a shared Commons approach and custodians: not-for-profit stewardship organisations that govern open digital health assets. It proposes governance templates, conformance and assurance models, investment structures and peer support, while stating that DHCF is not a regulator or certifier. Citizen rights, participation and control of health data are framing themes.</p>'
    '<p>These are <strong>proposed governance arrangements</strong>. OCC verified published proposals and organisational statements, not any operational certification scheme, assessment outcome or legal status. OCC technical evidence could complement institutional assurance work, but OCC claims no endorsement, partnership or affiliation and is not creating a competing certification scheme.</p>'
    + ul(dhcf['proposals_summarised']) +
    f'<p>{link("docs/research/dhcf-alignment.md", "Read the DHCF alignment note and limits")} · {link("https://dhcf.eu/publications/", "DHCF publications")}</p></div>',
    'Institutional assurance and technical evidence are different contributions. Neither establishes endorsement.', cls='tinted', ident='dhcf')

migration_procurement_html = section(
    'Migration procurement packages',
    '<div class="prose"><p>These modular packages extend the existing procurement guidance. They can be combined or separated according to market capacity and risk. Require institutions to retain sufficient rights to reuse clinical models, mappings, data contracts, transformation scripts, synthetic fixtures, tests, deployment documentation and recovery procedures.</p></div>' +
    grid([
        card(e(pkg['title']),
             '<p><strong>Deliverables:</strong></p>' + ul(pkg['deliverables']) +
             '<details><summary>Acceptance, evidence, rights and exit for ' + e(pkg['title']) + '</summary>'
             '<h4>Acceptance criteria</h4>' + ul(pkg['acceptance_criteria']) +
             '<h4>Required evidence</h4>' + ul(pkg['required_evidence']) +
             '<h4>Ownership and licensing</h4><p>' + e(pkg['ownership_licensing']) + '</p>'
             '<h4>Documentation</h4>' + ul([pkg['documentation']]) +
             '<h4>Security and privacy</h4>' + ul([pkg['security_privacy']]) +
             '<h4>Accessibility</h4>' + ul([pkg['accessibility']]) +
             '<h4>Supplier exit</h4>' + ul([pkg['supplier_exit']]) +
             '<h4>Upstream contribution</h4>' + ul([pkg['upstream_contribution']]) +
             '</details>')
        for pkg in TRANSITIONS['procurement_packages']], 'two') +
    f'<p>{link("docs/procurement/guidance.md", "Procurement and implementation guidance")} · {link("data/transitions.json", "Procurement packages (JSON)")}</p>',
    'Do not require publication of confidential patient information, proprietary schemas that cannot lawfully be disclosed, or sensitive operational details.', cls='white', ident='migration-procurement')


adoption_entry_html = section(
    'Find a useful place to begin',
    '''<div class="prose">
<p>Your organization does not need to replace every existing healthcare system to begin moving towards open standards. Start with a clearly defined problem that matters to patients or healthcare teams. Evaluate whether an independently useful service can be introduced alongside existing systems, and expand only when clinical and operational evidence supports it.</p>
</div>
<p class="small"><strong>New to the terminology?</strong> OCC proposes openEHR as its clinical information foundation, FHIR for exchange and SNOMED CT for clinical terminology. <a href="architecture.html#standards-and-their-responsibilities">How these standards fit together</a> · <a href="glossary.html">Read the glossary</a>.</p>
<p class="small">You do not have to replace your existing electronic health record (EHR) system or implement every building block to get started. Adopt an openEHR-based clinical foundation for a bounded service, connect it to what you already have, and expand when the evidence supports it.</p>
<!-- ADOPTION_PAGE_CONTENTS -->
<p class="small">These routes summarise the detailed guidance below. Reading this page does not establish institutional readiness or a decision to proceed.</p>''',
    cls='white', ident='adoption-entry')

adoption_first_steps_html = section(
    'A practical first-step pathway',
    '''<ol class="steps">
<li><strong>Identify one useful problem</strong>
<ul class="candidates"><li>What is the clinical or operational problem?</li><li>Who experiences it?</li><li>Why does it matter?</li><li>How would an improvement be recognized?</li></ul>
<p>Examples might include community follow-up assessments, referral coordination or access to a particular category of clinical information. Reuse OCC's existing patient journeys as illustrative scenarios; they are not validated case studies.</p></li>
<li><strong>Understand current systems and clinical information</strong>
<ul class="candidates"><li>Identify the existing applications, repositories and interfaces.</li><li>Determine which systems and care teams are authoritative for particular information.</li><li>Identify data quality, mapping and terminology challenges.</li><li>Establish existing access and governance arrangements.</li><li>Understand constraints imposed by incumbent technology, contracts and available expertise.</li></ul>
<p>Do not assume that the institution can immediately access or export every record.</p></li>
<li><strong>Evaluate one bounded service</strong>
<ul class="candidates"><li>Select an independently useful capability.</li><li>Establish appropriate clinical models and interfaces.</li><li>Evaluate software against explicit requirements.</li><li>Determine what information is exchanged, retained and updated.</li><li>Test using synthetic or otherwise appropriately governed test information.</li></ul>
<p>Do not transfer authoritative clinical responsibilities merely because a technical demonstration works.</p></li>
<li><strong>Validate before expanding</strong>
<ul class="candidates"><li>Clinical meaning and fidelity.</li><li>Patient safety and continuity.</li><li>Identity linkage and authorization.</li><li>Data quality, reconciliation and provenance.</li><li>Security and privacy.</li><li>Accessibility and language needs.</li><li>Workflow suitability.</li><li>Operational readiness and training.</li><li>Maintenance and whole-life costs.</li><li>Recovery, rollback and supplier exit.</li></ul>
<p>Expansion, replacement or retirement of existing components is conditional on appropriate evidence and approval. If the conditions are not met, retain the existing service and address the identified gaps.</p></li>
</ol>
<div class="prose">
<p><a href="#transition">Detailed transition guidance</a> · <a href="#migration-readiness">Migration readiness</a> · <a href="#authorization-readiness">Authorization readiness</a> · <a href="#an-incremental-implementation-playbook">Incremental implementation playbook</a></p>
</div>''',
    'This is a summary and navigation aid, not a replacement for the detailed implementation guidance below.',
    cls='white', ident='first-step-pathway')

adoption_example_html = section(
    'What a first increment could look like',
    '''<div class="prose"><p>An existing hospital could introduce a <strong>community follow-up assessment</strong> alongside its current electronic health record system. This is an illustrative possibility, not a completed or validated implementation.</p></div>
<ol class="steps">
<li><strong>Identify a bounded clinical workflow.</strong> Start with a defined follow-up need, not a whole-system replacement.</li>
<li><strong>Establish suitable governed clinical models.</strong> Agree the clinical information needed and who is accountable for its meaning.</li>
<li><strong>Evaluate an appropriate application and repository.</strong> Compare candidates against explicit clinical, technical and operational requirements.</li>
<li><strong>Establish validated interfaces with the incumbent system.</strong> Use explicit exchange profiles or an evaluated adapter and agree who owns each record.</li>
<li><strong>Define authoritative information sources and reconciliation.</strong> Record which system is authoritative for each type of information and how corrections, identity and terminology are handled.</li>
<li><strong>Validate the workflow and operational responsibilities.</strong> Review clinical safety, privacy, accessibility, language, training, support and fallback.</li>
<li><strong>Decide whether to retain, expand or discontinue the increment.</strong> Base the decision on evidence and appropriate approval. Retain the existing service if the conditions are not met.</li>
</ol>
<div class="prose">
<p>This is an illustrative institutional possibility, not a claim that the proposed workflow is clinically validated. The synthetic migration experiment and the ANC EHRbase preflight are bounded technical checks, not evidence of clinical safety, production readiness or lossless migration for a real institution.</p>
<p><a href="journeys/community-clinic.html">Community clinic patient journey</a> · <a href="sandbox.html#transition-planner">Transition planner</a> · <a href="demo/migration/README.md">Synthetic migration experiment</a> · <a href="demo/anc-pilot/ehrbase/README.md">ANC EHRbase preflight</a></p>
</div>''',
    cls='tinted', ident='illustrative-starting-point')

adoption_decisions_html = section(
    'What should our organization investigate first?',
    '''<ul class="candidates">
<li><strong>Institutional readiness:</strong> <a href="#migration-readiness">migration readiness</a> and <a href="#authorization-readiness">institutional readiness for patient-centred authorization</a>.</li>
<li><strong>Clinical leadership:</strong> <a href="#clinical-leadership-and-the-national-strategy">clinical leadership and the national strategy</a>.</li>
<li><strong>Patient and community participation:</strong> the <a href="docs/adoption/patient-charter.md">patient experience design charter</a> and the <a href="docs/adoption/patient-burden.md">patient burden worksheet</a>.</li>
<li><strong>Software discovery:</strong> the <a href="software.html#open-software-catalogue">open software catalogue</a> and <a href="#organize-before-selecting-software">organize before selecting software</a>.</li>
<li><strong>Procurement and supplier stewardship:</strong> <a href="#modular-acquisition-packages">modular acquisition packages</a> and <a href="#supplier-stewardship-require-continuing-evidence">continuing supplier evidence</a>.</li>
<li><strong>Migration assurance:</strong> <a href="assurance.html#migration-assurance">migration assurance</a>.</li>
<li><strong>Authorization and patient rights:</strong> <a href="#authorization-readiness">authorization readiness</a> and the <a href="architecture.html#authorization-model">authorization model</a>.</li>
<li><strong>Governance:</strong> <a href="architecture.html#patient-governance">patient-centred information governance</a> and <a href="#dhcf">institutional stewardship</a>.</li>
<li><strong>Sustainability:</strong> long-term costs, maintenance and supplier exit in <a href="#modular-acquisition-packages">modular acquisition packages</a>, and <a href="research.html#paper-OCC-WP-05">open research on accessibility, equity and environmental sustainability</a>.</li>
<li><strong>Implementation evidence:</strong> <a href="assurance.html#evidence-strength">how OCC weighs evidence</a> and the <a href="#an-incremental-implementation-playbook">incremental implementation playbook</a>.</li>
</ul>
<p class="small">These links point to existing guidance and prompts, not a new checklist. They do not establish readiness, approval or an assurance result.</p>''',
    cls='white', ident='what-to-investigate-first')

adoption_pagehead_html = head('Modernize one useful service at a time.','Start small. Keep your options open. A practical route for an existing hospital, clinic or health organization to modernize one useful service at a time.','Adoption')
adoption_who_note_html = who_alignment_note('Compare WHO/ITU DPI-H goals and components with OCC adoption, procurement and migration decisions.')
adoption_terminology_html = section('Terminology adoption pathways','<div class="prose"><p><strong>Initial.</strong> Use openEHR with appropriately licensed terminology, a small reviewed value set and existing local codes. Evaluate openly accessible identifiers and CIEL only where clinical requirements allow; this is not full SNOMED CT.</p><p><strong>Collaborative.</strong> Several institutions share dictionaries, local concepts, reviewed mappings and value sets. Open Concept Lab is a candidate for this layer; its FHIR service is documented as beta.</p><p><strong>Advanced.</strong> Where licensed and clinically justified, add SNOMED CT relationships, hierarchies, ECL and national extensions. Snowstorm is a candidate for this layer, not a prerequisite for the first.</p><p><strong>National.</strong> Establish institutional ownership, sustainable funding, multilingual releases, clinical review, approved extensions and mapping governance. Procurement must preserve export and transition rights.</p><p>Each stage builds on the openEHR foundation. Do not buy a terminology server before the content licence, the clinical value sets and the review process are settled.</p></div>','Terminology can be introduced in stages. Full SNOMED CT capabilities are not a prerequisite for a safe first deployment.',cls='tinted')
adoption_five_pathways_html = section('Five programme pathways',diagram('07-adoption-pathways.svg','Five pathways A to E: improve population health reporting, introduce an openEHR repository, improve patient access, shared healthcare infrastructure, and build a new service, all converging on the shared openEHR foundation and reusable infrastructure.','Five independent entry points that converge on the same architecture without a fixed sequence.','Pathway A improves population health reporting through DHIS2 aggregates while keeping existing clinical applications. Pathway B introduces an openEHR repository for one clinical domain with safe exchange and fidelity checks. Pathway C improves patient access through standards-based APIs, accessible interfaces and identity or consent. Pathway D establishes shared healthcare infrastructure: registries, trust, information exchange and gradual clinical data standards. Pathway E builds a new service on openEHR and reused GovStack infrastructure, with DHIS2 where needed. All converge on the shared OCC architecture, not a single product. There is no fixed order, existing systems are retained, and every stage needs validation, reconciliation, fallback and human oversight. A jurisdiction may combine, pause or stop.'),'The three practical starting points above sit inside these five programme pathways. A pathway describes the wider change; a starting point describes the first increment.', cls='white')
adoption_starting_points_html = section('Three ways to begin',path_cards(),'Choose the entry point that matches your current infrastructure and clinical priorities. The examples are illustrative and require local clinical and technical validation.',ident='starting-points')
adoption_transition_html = section('A practical transition alongside existing systems',f'<div class="layout-split"><div>{transition_html}</div>{coexist}</div>'+illus('06-incremental-adoption.svg')+callout('<p><strong>Do not force migration.</strong> Existing records and services remain authoritative within their agreed scope until an authorized, tested transition. Use read-only exchange where appropriate, define who can write each record, and maintain provenance and continuity of care. No blanket claim of compatibility with a legacy product is made.</p>'),'Each increment should create value for a patient or care team and preserve future choices. Expand only after acceptance, training and operational readiness.',cls='tinted',ident='transition')
adoption_organize_html = section('Organize before selecting software',grid([card('Public architecture ownership','<p>Appoint a public product owner, clinical informatics lead, data stewards, technical architect, procurement and community representatives. Retain interface and integration authority.</p>'),card('Readiness and local law','<p>Identify legal authority, consent arrangements, Indigenous jurisdiction, clinical risk, procurement rules, local languages and accountable decision-makers.</p>'),card('Market and lifecycle','<p>Investigate existing public assets and upstream communities. Fund whole-lifecycle costs, integration, training, maintenance and supplier exit.</p>')]))
adoption_modular_html = section('Modular acquisition packages',grid([card(e(t),f'<p>{e(d)}</p>') for t,d in lots],'two'),'Illustrative lots can be combined or separated based on market capacity and integration risk. Specify openEHR as the OCC clinical foundation, with versioned FHIR exchange profiles and SNOMED CT bindings. Compete implementations and support, not incompatible clinical record models. Avoid creating a single proprietary integration layer. Local procurement law still governs technical specifications and equivalent-evidence procedures.',cls='white')
adoption_playbook_html = section('An incremental implementation playbook','<ol class="steps">'+''.join(f'<li><strong>{e(t)}</strong>{e(d)}</li>' for t,d in [('Mandate and discovery','Agree care outcomes, existing infrastructure, clinical journeys and community participation.'),('Readiness and market engagement','Assess governance, skills, law and funding. Invite suppliers and maintainers to provide evidence.'),('Solicitation and evaluation','Define versioned capability contracts, mandatory conditions, representative demonstrations and equivalent evidence routes.'),('Reference implementation','Start with synthetic information, validate interfaces and establish integration responsibilities.'),('Clinical pilot','Complete safety, privacy, accessibility, security and community authorization reviews before real use.'),('Independent acceptance','Test data portability, component and supplier substitution, operations, training and rollback.'),('Federate and sustain','Onboard additional services when ready. Reassess quarterly, fund upstream work and keep exit plans current.')])+'</ol>',cls='tinted')
adoption_leadership_html = section('Clinical leadership and the national strategy',"<div class=\"prose\"><p>Public-health reporting should reuse clinically meaningful data, not create a second recording burden. A national strategy needs:</p><ul><li>a minimum data set derived from care pathways and handovers;</li><li>national clinical governance for definitions, indicators and changes;</li><li>versioned openEHR templates, FHIR exchange profiles and terminology editions;</li><li>local workflow, language and template adaptation without forking the clinical model;</li><li>feedback of aggregate results and data-quality findings to recording teams;</li><li>procurement that tests handover, correction and data quality, not only dashboards.</li></ul><p>Missing data often reflects missing access, not missing need. Publish coverage and missingness with indicators, and do not penalise under-served services for data they could not collect.</p><p><a href=\"docs/research/clinically-led-design.md\">Read the position and evidence limits</a>.</p></div>","One clinical recording, multiple governed uses. The indicator is accountable to the clinical definition, not the other way round.",cls='tinted')
adoption_experience_html = section('Require patient experience evidence',"<div class=\"prose\"><p>Ask suppliers to demonstrate representative care journeys with synthetic data, failure paths included. A portal feature is not evidence of continuity, correction, delegation or safe follow-up.</p><ul><li>A person moves between providers without unnecessary repetition.</li><li>A referral is acknowledged, accepted, delayed and escalated.</li><li>A result is reviewed, corrected and explained, with a contact route.</li><li>A caregiver gets scoped access and revocation without sharing credentials.</li><li>A person completes essential care without a smartphone.</li><li>A disabled person completes the same essential task.</li><li>A record error is corrected and propagated.</li><li>Records and outstanding actions survive a component replacement.</li><li>Terminology or exchange is unavailable and care continues safely.</li></ul><p>Score gates, not one aggregate: a critical safety, privacy or accessibility failure cannot be offset by a high technical score. Ask for the same evidence from incumbents and new entrants.</p><p><a href=\"docs/procurement/patient-criteria.md\">Patient-experience criteria</a> · <a href=\"docs/adoption/reference-configurations.md\">Reference configurations</a> · <a href=\"docs/adoption/patient-burden.md\">Burden worksheet</a></p></div>","A feature list is not a care journey. Test the failure paths as well as the happy path.",cls='white')
adoption_stewardship_html = section('Supplier stewardship: require continuing evidence',illus('08-evidence-and-stewardship.svg')+'<p>Require a funded maintenance and contribution plan with named staff, relevant projects, milestones and evidence. Review it throughout the contract, not just during tender evaluation.</p><div class="tablewrap" tabindex="0" role="region" aria-label="Supplier stewardship review"><table><caption>Illustrative supplier review schedule</caption><thead><tr><th scope="col">Area</th><th scope="col">Evidence</th><th scope="col">Cadence</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a,b,c in [('Upstream participation','Relevant issues, reviews, patches, documentation, translations and governance contributions.','Quarterly'),('Maintenance and security','Release tracking, dependency remediation, patch plans and incident handling.','Quarterly'),('Resourcing','Funded maintainer time, named responsibilities, succession and subcontractor obligations.','Quarterly'),('Operational independence','Reproducible deployment, configuration and records export, documentation and training.','At acceptance and annually'),('Public value','Contributions tied to shared needs and reduced downstream divergence.','Annually')])+'</tbody></table></div><p>Use quality and relevance rather than volume. Accept equivalent evidence from new entrants. Do not penalize suppliers solely because upstream maintainers decline a contribution. Protect security-sensitive evidence.</p>')
adoption_resources_html = section('Further procurement resources',grid([card('DITAP',f'<p>Adapt digital acquisition workforce training to local law and public health.</p><p>{link("https://github.com/usds/ditap-curriculum-update","Open curriculum")}</p>'),card('DPG and maturity',f'<p>Assess solutions separately from institutions and suppliers.</p><p>{link("https://www.digitalpublicgoods.net/standard","DPG Standard")} · {link("https://maturity.digitalpublicgoods.net/","Maturity tool")}</p>'),card('Open-source contracting',f'<p>Support upstream work, reuse and knowledge transfer.</p><p>{link("https://mgifford.github.io/open-source-contracting/","Contracting principles")} · {link("https://unicef.github.io/publicgoods-toolkit/procurement/","UNICEF toolkit")}</p>')]),cls='white')

ADOPTION_PRIMARY_LINKS = [
    {'id': 'starting-points', 'label': 'Find a starting point'},
    {'id': 'first-step-pathway', 'label': 'Follow the four-step pathway'},
]
ADOPTION_TOPIC_LINKS = [
    {'id': 'transition', 'label': 'See an incremental transition'},
    {'id': 'strangler-fig-overview', 'label': 'Explore the Strangler Fig approach'},
    {'id': 'data-first', 'label': 'Explore data-first modernization'},
    {'id': 'migration-readiness', 'label': 'Assess institutional readiness', 'pagefind_ignore': True},
    {'id': 'modular-acquisition-packages', 'label': 'Plan procurement', 'pagefind_ignore': True},
    {'id': 'an-incremental-implementation-playbook', 'label': 'Prepare for implementation', 'pagefind_ignore': True},
]

readiness_html = append_section_guidance(
    readiness_html,
    related_guidance(
        'Put readiness in context',
        [
            ('architecture.html#standards-and-their-responsibilities',
             'Understand how the standards fit together'),
            ('assurance.html#migration-assurance', 'Review migration assurance'),
        ],
        'readiness-related-guidance',
    ),
)
adoption_modular_html = append_section_guidance(
    adoption_modular_html,
    related_guidance(
        'Move from requirements to capabilities and software',
        [
            ('building-blocks.html', 'Understand capabilities'),
            ('software.html#software-filters', 'Explore candidate software'),
        ],
        'procurement-related-guidance',
    ),
)
adoption_playbook_html = append_section_guidance(
    adoption_playbook_html,
    related_guidance(
        'Connect plans with evidence and care journeys',
        [
            ('assurance.html#evidence-strength', 'Review evidence strength'),
            ('journeys.html', 'Explore patient journeys'),
        ],
        'playbook-related-guidance',
    ),
)

adoption_page_blocks = [
    adoption_entry_html,
    adoption_starting_points_html,
    adoption_first_steps_html,
    strangler_html,
    data_first_html,
    adoption_example_html,
    adoption_decisions_html,
    adoption_transition_html,
    transition_principles_html,
    adoption_terminology_html,
    adoption_five_pathways_html,
    adoption_who_note_html,
    pattern_library_html,
    readiness_html,
    readiness_governance_html,
    assets_html,
    dhcf_html,
    adoption_organize_html,
    adoption_modular_html,
    migration_procurement_html,
    procurement_governance_html,
    govstack_procurement_html,
    adoption_playbook_html,
    adoption_leadership_html,
    adoption_experience_html,
    adoption_stewardship_html,
    adoption_resources_html,
]
adoption_sections = section_navigation_items(''.join(adoption_page_blocks))
adoption_contents_html = render_page_contents(
    'adoption-contents',
    ADOPTION_PRIMARY_LINKS,
    ADOPTION_TOPIC_LINKS,
    adoption_sections,
)
if adoption_page_blocks[0].count('<!-- ADOPTION_PAGE_CONTENTS -->') != 1:
    raise ValueError('The Adoption entry needs exactly one page contents placeholder')
adoption_entry_html = adoption_page_blocks[0].replace('<!-- ADOPTION_PAGE_CONTENTS -->', adoption_contents_html)
adoption_page_blocks[0] = adoption_entry_html

page('adoption.html','Modernize one useful service at a time.','Incremental modernization for healthcare institutions: start with one useful service, keep the systems that work and test evidence before expanding.',(
    adoption_pagehead_html + ''.join(adoption_page_blocks)
))

# Community
sources=[('WHO / ITU DPI-H reference architecture',WHO,'Background reference on digital public infrastructure for health. Not an endorsement of OCC.'),('WHO AI governance guidance','https://www.who.int/publications/i/item/9789240084759','Background on AI governance in health.'),('GovStack offerings and specifications','https://govstack.global/offerings/','Inspiration for the site’s functional organization.'),('GovSpecs 2.0','https://govstack.global/news/govstack-2-0-0-core-specifications-are-live-heres-the-rollout-and-alignment-plan/','Core specification framework, published March 2026; verify individual block versions.'),('openEHR specifications',OPEN,'Clinical information models, interfaces and querying.'),('openEHR developer tools','https://developer.openehr.org/tooling/comparison-table/','Tool types, licensing and documented maturity.'),('HL7 FHIR',FHIR,'Health information models, exchange and APIs; complementary to the OCC openEHR foundation.'),('SNOMED CT',SNOMED,'Clinical terminology used in both openEHR and FHIR; not a competing clinical information architecture.'),('SNOMED CT licensing','https://www.snomed.org/get-snomed','Content licensing, national membership, fees and exemptions must be checked separately from software licensing.'),('FHIRconnect research','https://www.nature.com/articles/s44482-026-00037-3','Research on explicit mappings between openEHR and FHIR.'),('OHS Player architecture','https://docs.ohs.foundation/ohs-player/architecture/','Independent existing initiative with reusable application components.'),('Digital Public Goods Standard','https://www.digitalpublicgoods.net/standard','DPG assessment; does not certify local implementations.'),('CARE principles','https://www.gida-global.org/careprinciples','Indigenous data governance principles.'),('First Nations OCAP principles','https://fnigc.ca/ocap-training/','A First Nations-specific framework, not a universal Indigenous standard.'),('WCAG 2.2','https://www.w3.org/TR/WCAG22/','Web accessibility baseline.'),('ATAG 2.0','https://www.w3.org/TR/ATAG20/','Accessible authoring and support for accessible outputs.'),('Web Sustainability Guidelines','https://www.w3.org/TR/web-sustainability-guidelines/','Sustainability considerations; consult the current publication status.'),('Open Learning Network','https://mgifford.github.io/oln/','Public research and knowledge discovery. Important claims should be checked against primary sources.'),('DPI Ecosystem Atlas','https://mgifford.github.io/dpg-dpi-govstack-map/','Potential complementary catalogue of capabilities and standards.')]
page('community.html','Community and references','A discussion draft. We need practical evidence, critical review and contributions from affected communities.',head('Help shape Open Care Commons','OCC is an independent proposal, not an established consortium or software platform. The aim is to test whether a GovStack-inspired health implementation ecosystem can preserve continuing choice.','Community')+section('Who owns what',diagram('09-occ-oln-upstream.svg','GovStack, openEHR and HL7, and WHO above; OCC in the centre; OLN and software communities below, with references flowing to OCC and evidence or contributions flowing back.','OCC maps and evaluates. It does not own the specifications, the software or the research corpus.','GovStack owns its specifications, framework, software discovery and testing. openEHR and HL7 own the clinical information and FHIR standards. WHO owns the DPI-H reference architecture and SMART Guidelines. OCC owns healthcare mappings, requirements, implementation guidance and evidence, and is an independent proposal. The Open Learning Network owns cross-domain research and leads; its records remain unverified. Software communities own code, licences, releases, security and support. OCC cites upstream work, tests it and contributes evidence back rather than restating it.'),'Specifications, research, code and evidence have different owners. OCC is the mapping and evidence layer, not another standards body.',cls='tinted')+section('Who should contribute?',grid([card('People and communities','<p>What would give you more agency over care, language, accessibility and appropriate use of your information? Indigenous communities determine their own governance and participation.</p>',cls='audience'),card('Care teams and institutions','<p>Which clinical workflows need local flexibility? Which changes currently depend on a vendor? What would be required to safely replace a component?</p>',cls='audience'),card('Maintainers, standards communities and suppliers','<p>Which existing projects already support a block? What versions, interfaces, licences and limitations can you document? Which tests should be contributed upstream?</p>',cls='audience')]))+section('Terminology communities','<div class="prose"><p>Contribute terminology corrections, mappings and integration evidence upstream rather than building an OCC-specific terminology stack.</p><ul><li><a href="https://openconceptlab.org/">Open Concept Lab</a> — dictionary management, mapping and FHIR terminology; start with <a href="https://github.com/OpenConceptLab/ocl_issues">ocl_issues</a>.</li><li><a href="https://www.snomed.org/">SNOMED International</a> — SNOMED CT content, GPS, licensing and national editions.</li><li><a href="https://github.com/IHTSDO/snowstorm">Snowstorm</a> and <a href="https://github.com/IHTSDO/snowstorm-mcp-server">snowstorm-mcp-server</a> — terminology services and tools.</li><li><a href="https://specifications.openehr.org/">openEHR</a> and <a href="https://github.com/ehrbase/ehrbase">EHRbase</a> — binding and validation behaviour in the clinical repository.</li><li><a href="https://dhis2.org/">DHIS2</a> and <a href="https://ohie.org/">OpenHIE</a> — aggregate reporting and exchange architecture.</li></ul><p>These links are not endorsements or confirmed partnerships.</p></div>','Work with the communities that own the terminology, the record and the exchange. OCC should contribute evidence, not a parallel standard.',cls='tinted')+section('Share feedback',f'<p>Open an issue on GitHub with comments, corrections, candidate projects or evidence. Please refer to Open Care Commons and the relevant block or gap ID where possible.</p><div class="actions">{btn(ISSUES,"Discuss OCC on GitHub")}</div>'+callout('<p>Do not share patient records, credentials, confidential procurement information or restricted community knowledge. Share public links and synthetic examples instead.</p>')+'<p>There is no public registration form, tracking or clinical data collection on this site. No endorsement by any referenced organization is implied.</p>',cls='tinted')+section('Research and references','<ol class="source-list">'+''.join(f'<li>{link(url,t)}<small>{e(note)}</small></li>' for t,url,note in sources)+'</ol>','Selected primary references and related public knowledge resources. The capability catalogue links to additional project documentation. OCC is a way to implement and combine existing standards, not a proposal for another clinical standard. Candidate links are not a complete licensing, clinical or security audit.',ident='sources')+section('Publication status','<p>Draft v0.3, 4 December 2026. All OCC-specific interfaces, gap priorities, governance proposals and substitution examples are preliminary. No actual deployments, clinical tests or formal institutional affiliations are claimed.</p><p>The public site is intended for review and discussion, and is deliberately implemented with simple static web technology. Accessibility and multilingual support are goals of the proposed infrastructure; the initial site is in English and requires further accessibility and translation review.</p>'))

page('glossary.html', 'Glossary and acronyms',
     'Definitions for acronyms and specialised terms used across Open Care Commons, including alternative senses.',
     head('Glossary and acronyms',
          'The first mention of a known acronym on each page is expanded and linked here. Terms can have more than one meaning; the context is stated.',
          'Glossary') +
     section('A shared vocabulary, with context',
             '<p class="section-intro">This glossary explains how OCC uses each term. It also records other common senses where an acronym is ambiguous. A definition here does not certify a product or standard.</p>'
             + render_glossary(GLOSSARY),
             'First-use links point to the closest sense; the full entry shows alternatives.',
             cls='white') +
     section('How first-use definitions work',
             '<p>Body text is processed when the static page is built. The first visible use of a known acronym is expanded, for example “Archetype Query Language (AQL)”, and the acronym links to its glossary entry. The expansion is skipped inside code, links, tags, buttons and existing expansions. Later mentions remain short.</p>'
             '<p>Definitions are not shown in navigation, image alt text, metadata or code. If a term is missing, add it to <code>data/glossary.json</code> with a primary sense and any alternatives.</p>',
             cls='tinted'))

# Generated sitemap: every indexable HTML page, including nested journey pages.
_sitemap_files = sorted(
    p.relative_to(ROOT).as_posix()
    for p in list(ROOT.glob('*.html')) + list((ROOT / 'journeys').glob('*.html'))
    if p.name != '404.html')
_sitemap_urls = ''.join(
    f'  <url><loc>{SITE if name == "index.html" else SITE + name}</loc></url>\n'
    for name in _sitemap_files)
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + _sitemap_urls + '</urlset>\n')
