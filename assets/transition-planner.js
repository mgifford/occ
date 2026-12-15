// Deterministic transition planner. Mirrors tools/transition_planner.py.
// No network call, no external AI service, no clinical claim.
export function matchingRules(rules, scenario) {
  return rules.filter(rule => Object.entries(rule.when || {}).every(([key, values]) =>
    values.map(String).includes(String(scenario[key] ?? ''))));
}

function unique(items) {
  const out = [];
  for (const item of items) {
    if (!out.some(x => JSON.stringify(x) === JSON.stringify(item))) out.push(item);
  }
  return out;
}

export function buildPlan(transitions, scenario, softwareById = {}) {
  const patterns = transitions.patterns || [];
  const byId = Object.fromEntries(patterns.map(p => [p.id, p]));
  const matched = matchingRules(transitions.planner_rules || [], scenario);
  const selected = new Set();
  const rationale = {};
  for (const rule of matched) {
    for (const pid of rule.suggest || []) {
      if (!byId[pid]) continue;
      selected.add(pid);
      (rationale[pid] ||= []).push({ rule_id: rule.id, rationale: rule.rationale });
    }
  }
  const selectedIds = patterns.map(p => p.id).filter(id => selected.has(id));
  const selectedPatterns = selectedIds.map(id => byId[id]);

  const candidateSoftware = [];
  const seen = new Set();
  for (const p of selectedPatterns) {
    for (const cs of p.candidate_software || []) {
      const sid = cs.software_id;
      if (!sid || seen.has(sid)) continue;
      seen.add(sid);
      const record = softwareById[sid] || {};
      const enrichment = cs.name ? cs : {
        name: record.name || sid,
        licence: record.licensing?.classification || 'unknown',
        maturity: record.migration?.maturity || 'unknown',
        evidence_date: record.migration?.evidence_date || null,
      };
      candidateSoftware.push({
        project: sid,
        name: enrichment.name || record.name || sid,
        role: cs.role,
        status: cs.status,
        licence: enrichment.licence || record.licensing?.classification || 'unknown',
        maturity: enrichment.maturity || record.migration?.maturity || 'unknown',
        evidence_date: enrichment.evidence_date ?? record.migration?.evidence_date ?? null,
      });
    }
  }

  const evidence = unique([
    ...selectedPatterns.flatMap(p => p.evidence_required || []),
    ...(transitions.assurance_dimensions || []).map(d => d.id),
  ]);
  const prerequisites = unique(selectedPatterns.flatMap(p => p.prerequisites || []));
  const risks = unique(selectedPatterns.flatMap(p => p.clinical_and_operational_risks || []));
  const rollback = unique(selectedPatterns.flatMap(p => p.rollback_considerations || []));
  const blocks = unique(selectedPatterns.flatMap(p => p.building_blocks || []));
  const rqIds = unique(selectedPatterns.flatMap(p => p.research_question_ids || []));
  const packageIds = unique(selectedPatterns.flatMap(p => p.procurement_packages || []));
  const packagesById = Object.fromEntries((transitions.procurement_packages || []).map(p => [p.id, p]));
  const packages = packageIds.map(id => packagesById[id]).filter(Boolean);
  const procurementDeliverables = unique(packages.flatMap(p => p.deliverables || []));

  const condition = (transitions.starting_conditions || []).find(c => c.id === scenario.source_type);
  const alternatives = ((condition || {}).candidate_patterns || []).filter(id => !selected.has(id) && byId[id]);
  let authority = 'legacy';
  if (scenario.source_type === 'openehr_repository') authority = 'existing-openEHR-repository';
  else if (scenario.source_type === 'fhir_native') authority = 'existing-fhir-system';
  const rqById = Object.fromEntries((transitions.research_questions || []).map(r => [r.id, r]));
  const unresolved = rqIds.filter(id => rqById[id]).map(id => ({ id, question: rqById[id].question }));

  const knownLimitations = [
    'This is a deterministic candidate plan, not clinical approval, procurement advice or a production-readiness assessment.',
    'Structural validation is not clinical correctness.',
    'Patterns and candidate software are proposed and have not been validated by OCC in a healthcare deployment.',
    'Clinical authority must be named explicitly and transfer approved by the accountable clinical owner.',
  ];
  if (condition) knownLimitations.push(...(condition.considerations || []));

  return {
    schema_version: '1.0',
    status: 'proposed-not-tested',
    generated_by: 'OCC deterministic transition planner (rules from data/transitions.json)',
    scenario: { ...scenario },
    candidate_patterns: selectedIds,
    pattern_rationale: Object.fromEntries(selectedIds.map(id => [id, rationale[id] || []])),
    alternative_patterns: alternatives,
    prerequisites,
    building_blocks: blocks,
    candidate_software: candidateSoftware,
    evidence_requirements: evidence,
    clinical_authority: {
      initial_authoritative_system: authority,
      transfer_requires_approval: true,
      explicit_owner_required: true,
      note: 'The planner does not identify a named accountable clinician or approve a transfer.',
    },
    production_readiness: 'not_assessed',
    clinical_approval_claimed: false,
    known_limitations: knownLimitations,
    clinical_risks: risks,
    rollback_requirements: rollback,
    procurement_packages: packages.map(p => ({ id: p.id, title: p.title })),
    procurement_deliverables: procurementDeliverables,
    exit_criteria: [
      'source_to_target_reconciliation_passed',
      'clinical_review_recorded',
      'clinical_authority_transfer_approved',
      'rollback_rehearsed',
      'accessibility_no_regression_verified',
      'historical_record_access_verified',
    ],
    unresolved_research_questions: unresolved,
    assurance_dimensions: transitions.assurance_dimensions || [],
    readiness_checks: transitions.readiness_dimensions || [],
    fixed_foundation: {
      clinical_information: 'openEHR',
      exchange: 'HL7 FHIR',
      clinical_terminology: 'SNOMED CT (licensed editions; other code systems as required)',
    },
  };
}

function init() {
  const container = document.querySelector('#transition-interactive');
  if (!container) return;
  const dataNode = document.querySelector('#transition-data');
  if (!dataNode) return;
  const data = JSON.parse(dataNode.textContent);
  const form = document.querySelector('#transition-form');
  const status = document.querySelector('#transition-status');
  const exportButton = document.querySelector('#tp-export-plan');
  let plan = null;
  const names = Object.fromEntries((data.patterns || []).map(p => [p.id, p.name]));
  const softwareNames = Object.fromEntries(
    (data.patterns || []).flatMap(p => p.candidate_software || []).map(s => [s.software_id, s.name]));

  function list(id, items) {
    const node = document.querySelector('#' + id);
    if (!node) return;
    const frag = document.createDocumentFragment();
    for (const item of items) {
      const li = document.createElement('li');
      li.textContent = typeof item === 'string' ? item : JSON.stringify(item);
      frag.append(li);
    }
    if (!items.length) {
      const p = document.createElement('p');
      p.textContent = 'None identified by the current rules.';
      node.replaceChildren(p);
      return;
    }
    const ul = document.createElement('ul');
    ul.append(frag);
    node.replaceChildren(ul);
  }
  function linkedList(id, items, hrefFor) {
    const node = document.querySelector('#' + id);
    if (!node) return;
    if (!items.length) {
      const p = document.createElement('p');
      p.textContent = 'None identified by the current rules.';
      node.replaceChildren(p);
      return;
    }
    const ul = document.createElement('ul');
    for (const item of items) {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = hrefFor(item);
      a.textContent = item;
      li.append(a);
      ul.append(li);
    }
    node.replaceChildren(ul);
  }
  function text(id, value) {
    const node = document.querySelector('#' + id);
    if (node) node.textContent = value;
  }
  function scenarioFromForm() {
    const values = {};
    for (const field of form.querySelectorAll('select')) values[field.name] = field.value;
    return values;
  }
  function render() {
    const scenario = scenarioFromForm();
    plan = buildPlan(data, scenario, data.software || {});
    text('tp-result-status', 'Candidate plan generated. Not clinical approval and not a production-readiness assessment.');
    linkedList('tp-patterns', plan.candidate_patterns, id => `adoption.html#pattern-${id}`);
    linkedList('tp-alternatives', plan.alternative_patterns, id => `adoption.html#pattern-${id}`);
    const rationaleItems = plan.candidate_patterns.map(id => {
      const reasons = (plan.pattern_rationale[id] || []).map(r => `${r.rule_id}: ${r.rationale}`);
      return `${id}: ${reasons.join(' ')}`;
    });
    list('tp-rationale', rationaleItems);
    list('tp-prerequisites', plan.prerequisites);
    linkedList('tp-blocks', plan.building_blocks, id => `building-blocks.html#${id}`);
    const softwareNode = document.querySelector('#tp-software');
    if (softwareNode) {
      const frag = document.createDocumentFragment();
      for (const sw of plan.candidate_software) {
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = `software.html#${sw.project}`;
        a.textContent = sw.name || softwareNames[sw.project] || sw.project;
        li.append(a, document.createTextNode(` — ${sw.role}; status: ${sw.status}; licence: ${sw.licence}; maturity: ${sw.maturity}`));
        frag.append(li);
      }
      if (!frag.childNodes.length) {
        const p = document.createElement('p'); p.textContent = 'No candidate software identified.'; softwareNode.replaceChildren(p);
      } else {
        const ul = document.createElement('ul'); ul.append(frag); softwareNode.replaceChildren(ul);
      }
    }
    list('tp-evidence', plan.evidence_requirements);
    text('tp-authority', `Initial authoritative system: ${plan.clinical_authority.initial_authoritative_system}. Transfer requires explicit approval by a named accountable clinical owner. The planner does not approve a transfer.`);
    list('tp-risks', plan.clinical_risks);
    list('tp-rollback', plan.rollback_requirements);
    list('tp-procurement', plan.procurement_deliverables);
    list('tp-exit', plan.exit_criteria);
    list('tp-questions', plan.unresolved_research_questions.map(r => `${r.id}: ${r.question}`));
    list('tp-limitations', plan.known_limitations);
    list('tp-readiness', plan.readiness_checks.map(r => `${r.dimension}: ${r.question}`));
    text('tp-production-readiness', 'Production readiness: not assessed. Clinical approval claimed: no.');
    if (status) status.textContent = 'Candidate plan generated. Review prerequisites, risks and required evidence with clinical and technical owners.';
    exportButton.disabled = false;
  }
  form.addEventListener('submit', event => { event.preventDefault(); render(); });
  exportButton.addEventListener('click', () => {
    if (!plan) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2) + '\n'], { type: 'application/json' }));
    const a = document.createElement('a');
    a.href = url; a.download = 'occ-transition-plan.json';
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  container.hidden = false;
}

if (typeof document !== 'undefined') {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
}
