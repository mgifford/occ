'use strict';
// Progressive enhancement: static content remains usable without JavaScript.
const filters = document.querySelector('#catalogue-filters');
if (filters) {
  const query = document.querySelector('#search-blocks');
  const group = document.querySelector('#group-filter');
  const cards = Array.from(document.querySelectorAll('.block-card'));
  const count = document.querySelector('#catalogue-count');
  function filterCatalogue() {
    const term = query.value.trim().toLocaleLowerCase();
    let visible = 0;
    for (const card of cards) {
      const matches = (!group.value || group.value === card.dataset.group) &&
        (!term || card.textContent.toLocaleLowerCase().includes(term));
      card.hidden = !matches;
      if (matches) visible += 1;
    }
    count.textContent = `${visible} of ${cards.length} proposed capabilities shown.` +
      (visible === 0 ? ' Change your search or group to see results.' : '');
  }
  query.addEventListener('input', filterCatalogue);
  group.addEventListener('change', filterCatalogue);
  filters.hidden = false;
  filterCatalogue();
}
const swap = document.querySelector('#swap-interactive');
if (swap) {
  const scenarios = JSON.parse(document.querySelector('#scenario-data').textContent);
  const scenario = document.querySelector('#scenario-select');
  const before = document.querySelector('#before-select');
  const after = document.querySelector('#after-select');
  const diagram = document.querySelector('#result-diagram');
  const status = document.querySelector('#result-status');
  const exportButton = document.querySelector('#export-plan');
  let plan = null;
  function currentScenario() { return scenarios.find(item => item.id === scenario.value); }
  function setOptions(element, values, selectedIndex) {
    element.replaceChildren(...values.map(value => new Option(value, value)));
    element.selectedIndex = selectedIndex;
  }
  function node(title, subtitle) {
    const box = document.createElement('div');
    box.className = 'diagram-block';
    const strong = document.createElement('strong');
    strong.textContent = title;
    const small = document.createElement('span');
    small.textContent = subtitle;
    box.append(strong, small);
    return box;
  }
  function render() {
    const s = currentScenario();
    const valid = before.value !== after.value;
    const pair = document.createElement('div');
    pair.className = 'diagram-grid two';
    pair.append(node(before.value, 'Original'), node(after.value, 'Proposed replacement'));
    const arrow = document.createElement('div');
    arrow.className = 'connector';
    arrow.textContent = '\u2195';
    arrow.setAttribute('aria-hidden', 'true');
    diagram.replaceChildren(pair, arrow, node('Preserve the openEHR clinical foundation', 'Approved models, clinical meaning, terminology bindings and test fixtures'));
    document.querySelector('#result-title').textContent = s.title + ': proposed substitution';
    status.textContent = valid ? 'Not tested. No OCC assessment evidence exists for this pair; this is a candidate comparison, not a compatibility verdict.' : 'Select two different implementations to create a substitution plan.';
    document.querySelector('#result-contract').textContent = s.contract;
    document.querySelector('#result-test').textContent = s.test;
    document.querySelector('#result-warning').textContent = s.warning;
    if (s.id === 'ai' && (before.value === 'No AI' || after.value === 'No AI')) {
      document.querySelector('#result-test').textContent += ' Verify every essential clinical workflow with AI disabled and ensure the system does not send information to an inference service.';
    }
    exportButton.disabled = !valid;
    plan = valid ? {
      schema_version: '0.3.0', status: 'proposed-not-tested', capability: s.title,
      fixed_foundation: { clinical_information: 'openEHR', exchange: 'HL7 FHIR', clinical_terminology: 'SNOMED CT (licensed editions; other code systems as required)' },
      original: before.value, replacement: after.value, contract: s.contract,
      block_id: s.block_id, before_software_id: s.before_id, after_software_id: s.after_id,
      relationship: s.relationship, evidence_ids: s.evidence_ids,
      verification: document.querySelector('#result-test').textContent, limitation: s.warning,
      required_before_execution: ['Pin implementation and specification versions', 'Preserve approved openEHR models and clinical terminology bindings', 'Verify applicable terminology content licensing', 'Obtain synthetic fixtures', 'Agree clinical and security acceptance criteria', 'Identify assessor and rollback plan'], result: null
    } : null;
  }
  function selectScenario() {
    const s = currentScenario();
    setOptions(before, s.options, 0);
    setOptions(after, s.options, 1);
    render();
  }
  scenario.addEventListener('change', selectScenario);
  before.addEventListener('change', render);
  after.addEventListener('change', render);
  document.querySelector('#swap-form').addEventListener('submit', event => { event.preventDefault(); render(); });
  exportButton.addEventListener('click', () => {
    if (!plan) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2) + '\n'], {type: 'application/json'}));
    const a = document.createElement('a');
    a.href = url;
    a.download = `occ-${scenario.value}-substitution-plan.json`;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  selectScenario(); swap.hidden = false;
}

// Progressive enhancement for the software catalogue: static records remain visible without it.
const softwareFilters = document.querySelector('#software-filters');
if (softwareFilters) {
  const softwareQuery = document.querySelector('#search-software');
  const licenceFilter = document.querySelector('#licence-filter');
  const kindFilter = document.querySelector('#kind-filter');
  const roleFilter = document.querySelector('#role-filter');
  const dpgFilter = document.querySelector('#dpg-filter');
  const ohsFilter = document.querySelector('#ohs-filter');
  const languageFilter = document.querySelector('#language-filter');
  const technologyFilter = document.querySelector('#technology-filter');
  const softwareCards = Array.from(document.querySelectorAll('.software-card'));
  const softwareCount = document.querySelector('#software-count');
  function filterSoftware() {
    const term = softwareQuery.value.trim().toLocaleLowerCase();
    let visible = 0;
    for (const card of softwareCards) {
      const matches = (!licenceFilter.value || card.dataset.licence === licenceFilter.value) &&
        (!kindFilter.value || card.dataset.kind === kindFilter.value) &&
        (!roleFilter.value || card.dataset.role === roleFilter.value) &&
        (!dpgFilter.value || card.dataset.dpg === dpgFilter.value) &&
        (!ohsFilter || !ohsFilter.value || (card.dataset.ohs || 'none').split(' ').includes(ohsFilter.value)) &&
        (!languageFilter || !languageFilter.value || (card.dataset.languages || '').split(' ').includes(languageFilter.value)) &&
        (!technologyFilter || !technologyFilter.value || (card.dataset.technologies || '').split(' ').includes(technologyFilter.value)) &&
        (!term || card.textContent.toLocaleLowerCase().includes(term));
      card.hidden = !matches;
      if (matches) visible += 1;
    }
    const archived = document.querySelector('#archived-software');
    if (archived) archived.hidden = !archived.querySelector('.software-card:not([hidden])');
    const technical = (languageFilter && languageFilter.value) || (technologyFilter && technologyFilter.value);
    softwareCount.textContent = `${visible} of ${softwareCards.length} software records shown.` +
      (visible === 0 ? ' Change your search or filters to see results.' :
        ' Only records marked open-source are treated as verified open source.') +
      (technical ? ' Technical filters match only records with a measured profile.' : '');
  }
  const filterSelects = {
    licence: licenceFilter, kind: kindFilter, role: roleFilter, dpg: dpgFilter, ohs: ohsFilter,
    language: languageFilter, technology: technologyFilter,
  };
  const paramNames = {licence: 'licence', kind: 'kind', role: 'role', dpg: 'dpg', ohs: 'ohs',
    language: 'language', technology: 'technology'};
  function syncUrl() {
    const url = new URL(window.location.href);
    for (const [key, select] of Object.entries(filterSelects)) {
      if (!select) continue;
      if (select.value) url.searchParams.set(paramNames[key], select.value);
      else url.searchParams.delete(paramNames[key]);
    }
    history.replaceState(null, '', url);
  }
  function changed() {
    filterSoftware();
    syncUrl();
  }
  softwareQuery.addEventListener('input', filterSoftware);
  for (const select of Object.values(filterSelects)) {
    if (select) select.addEventListener('change', changed);
  }
  document.querySelectorAll('.filter-tag').forEach(button => {
    button.disabled = false;
    button.addEventListener('click', () => {
      const select = filterSelects[button.dataset.filterField];
      if (!select) return;
      select.value = button.dataset.filterValue;
      changed();
    });
  });
  const params = new URLSearchParams(window.location.search);
  for (const [key, select] of Object.entries(filterSelects)) {
    if (!select) continue;
    const value = params.get(paramNames[key]);
    if (value && Array.from(select.options).some(option => option.value === value)) select.value = value;
  }
  softwareFilters.hidden = false;
  filterSoftware();
}


// Progressive enhancement: sort the health table by its column headers.
const healthTable = document.querySelector('#health-table');
if (healthTable) {
  const tbody = healthTable.tBodies[0];
  const rows = Array.from(tbody.rows);
  const headers = Array.from(healthTable.tHead.rows[0].cells).filter(th => th.dataset.sortKey);
  const status = document.querySelector('#health-sort-status');
  const sortLabels = {name: 'Project', score: 'Snapshot', contributors: 'Contributors', 'last-commit': 'Last commit', licence: 'Licence', conduct: 'Code of conduct', docs: 'Docs', dpg: 'DPG'};
  const sortTypes = Object.fromEntries(headers.map(th => [th.dataset.sortKey, th.dataset.sortType]));
  function setIndicators(activeKey, direction) {
    for (const th of headers) {
      const active = th.dataset.sortKey === activeKey;
      th.setAttribute('aria-sort', active ? direction : 'none');
      const indicator = th.querySelector('.sort-indicator');
      if (indicator) indicator.textContent = active ? (direction === 'ascending' ? '↑' : '↓') : '↕';
    }
  }
  function compareRows(a, b, key, type) {
    const av = a.dataset[key] || '';
    const bv = b.dataset[key] || '';
    let result;
    if (type === 'number') result = Number(av) - Number(bv);
    else if (type === 'date') result = av.localeCompare(bv);
    else result = av.localeCompare(bv, undefined, {numeric: true, sensitivity: 'base'});
    return result || a.dataset.name.localeCompare(b.dataset.name);
  }
  function sortTable(key, direction) {
    const type = sortTypes[key];
    const sorted = [...rows].sort((a, b) => {
      const aMissing = !a.dataset[key];
      const bMissing = !b.dataset[key];
      if (aMissing !== bMissing) return aMissing ? 1 : -1;
      if (aMissing) return a.dataset.name.localeCompare(b.dataset.name);
      const result = compareRows(a, b, key, type);
      return direction === 'ascending' ? result : -result;
    });
    const frag = document.createDocumentFragment();
    for (const row of sorted) frag.append(row);
    tbody.append(frag);
    setIndicators(key, direction);
    if (status) {
      let order;
      if (type === 'number') order = direction === 'ascending' ? 'lowest first' : 'highest first';
      else if (type === 'date') order = direction === 'ascending' ? 'oldest first' : 'newest first';
      else order = direction === 'ascending' ? 'A to Z' : 'Z to A';
      status.textContent = `Sorted by ${sortLabels[key] || key}, ${order}.`;
    }
  }
  for (const th of headers) {
    const button = th.querySelector('button');
    button.addEventListener('click', () => {
      const current = th.getAttribute('aria-sort');
      const defaultDirection = th.dataset.sortType === 'number' || th.dataset.sortType === 'date' ? 'descending' : 'ascending';
      const direction = current === 'none' ? defaultDirection : current === 'ascending' ? 'descending' : 'ascending';
      sortTable(th.dataset.sortKey, direction);
    });
  }
}

// Progressive enhancement: show commit age, with the exact date kept in datetime/title.
function relativeDateText(raw) {
  if (!raw) return '';
  const then = new Date(raw + 'T00:00:00');
  if (Number.isNaN(then.getTime())) return raw;
  const now = new Date();
  const days = Math.floor((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - then) / 86400000);
  if (days <= 0) return 'today';
  if (days === 1) return 'yesterday';
  if (days < 30) return `${days} days ago`;
  if (days < 365) {
    const months = Math.floor(days / 30);
    return `${months} month${months === 1 ? '' : 's'} ago`;
  }
  return raw;
}
document.querySelectorAll('time[data-relative-date]').forEach(el => {
  const raw = el.getAttribute('datetime');
  const text = relativeDateText(raw);
  if (text && text !== raw) el.textContent = `${raw} (${text})`;
});
