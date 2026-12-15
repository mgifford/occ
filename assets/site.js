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
  const q = id => document.querySelector('#' + id);
  const controls = {
    licence: q('licence-filter'), kind: q('kind-filter'), role: q('role-filter'),
    dpg: q('dpg-filter'), ohs: q('ohs-filter'), language: q('language-filter'),
    technology: q('technology-filter'), maturity: q('maturity-filter'), lifecycle: q('lifecycle-filter'),
    organization: q('organization-filter'), health: q('health-band-filter'), standard: q('standard-filter'),
    block: q('block-filter'), capability: q('capability-filter'),
  };
  const paramFor = {
    licence: 'licence', kind: 'kind', role: 'role', dpg: 'dpg', ohs: 'ohs', language: 'language',
    technology: 'technology', maturity: 'maturity', lifecycle: 'lifecycle', organization: 'org',
    health: 'health', standard: 'standard', block: 'block', capability: 'capability',
  };
  const attr = {
    licence: 'licence', kind: 'kind', role: 'role', dpg: 'dpg', ohs: 'ohs', language: 'languages',
    technology: 'technologies', maturity: 'maturity', lifecycle: 'lifecycle', organization: 'organizations',
    health: 'healthBand', standard: 'standards', block: 'blocks', capability: 'capabilities',
  };
  const search = q('search-software');
  const groupSelect = q('group-software');
  const viewSelect = q('software-view');
  const clearButton = q('clear-software-filters');
  const count = q('software-count');
  const grid = document.querySelector('.software-catalogue-grid');
  const softwareCards = Array.from(document.querySelectorAll('.software-card'));
  const mainCards = softwareCards.filter(card => !card.closest('#archived-software'));
  const originalOrder = new Map(mainCards.map((card, index) => [card, index]));
  const labelsNode = q('software-group-labels');
  const labels = labelsNode ? JSON.parse(labelsNode.textContent) : {};
  const compareDataNode = q('software-compare-data');
  const compareData = compareDataNode ? JSON.parse(compareDataNode.textContent) : [];
  const compareById = Object.fromEntries(compareData.map(row => [row.id, row]));
  const compareRegion = q('software-compare');
  const compareStatus = q('software-compare-status');
  const compareTable = q('software-compare-table');
  const compareClear = q('clear-software-compare');
  const compareBoxes = Array.from(document.querySelectorAll('[data-compare-id]'));
  for (const label of document.querySelectorAll('.compare-check')) label.hidden = false;

  function cardMatches(card) {
    const term = search.value.trim().toLocaleLowerCase();
    const searchable = (card.textContent + ' ' + (card.dataset.aliases || '')).toLocaleLowerCase();
    if (term && !searchable.includes(term)) return false;
    for (const key of Object.keys(controls)) {
      const control = controls[key];
      if (!control || !control.value) continue;
      const data = card.dataset[attr[key]] || '';
      const value = control.value;
      if (key === 'ohs') {
        if (value === 'none') { if (data !== 'none') return false; }
        else if (!data.split(' ').includes(value)) return false;
      } else if (['language', 'technology', 'organization', 'standard', 'block', 'capability'].includes(key)) {
        if (!data.split(' ').includes(value)) return false;
      } else if (data !== value) {
        return false;
      }
    }
    return true;
  }

  function groupKey(card, mode) {
    const rawValue = card.dataset[attr[mode]] || '';
    const raw = mode === 'maturity' ? rawValue : rawValue.split(' ').filter(Boolean)[0];
    if (mode === 'maturity') return raw || 'Not assessed';
    if (!raw) return 'Not recorded';
    if (mode === 'organization') return (labels.organizations || {})[raw] || raw;
    if (mode === 'language') return (labels.languages || {})[raw] || raw;
    if (mode === 'standard') return (labels.standards || {})[raw] || raw;
    if (mode === 'capability') return (labels.capabilities || {})[raw] || raw;
    return '';
  }

  function apply() {
    let shown = 0;
    for (const card of softwareCards) {
      const match = cardMatches(card);
      card.hidden = !match;
      if (match) shown += 1;
    }
    const archived = q('archived-software');
    if (archived) archived.hidden = !archived.querySelector('.software-card:not([hidden])');
    const mode = groupSelect.value;
    if (grid) {
      for (const heading of grid.querySelectorAll('.software-group-heading')) heading.remove();
      const ordered = [...mainCards].sort((a, b) => {
        if (mode) {
          const cmp = groupKey(a, mode).localeCompare(groupKey(b, mode), undefined, { sensitivity: 'base' });
          if (cmp) return cmp;
        }
        return originalOrder.get(a) - originalOrder.get(b);
      });
      let currentGroup = null;
      for (const card of ordered) {
        if (mode) {
          const key = groupKey(card, mode);
          if (key !== currentGroup) {
            currentGroup = key;
            const heading = document.createElement('h3');
            heading.className = 'software-group-heading';
            heading.textContent = key;
            grid.append(heading);
          }
        }
        grid.append(card);
      }
    }
    const technical = (controls.language && controls.language.value) || (controls.technology && controls.technology.value);
    count.textContent = `${shown} of ${softwareCards.length} software records shown.` +
      (shown === 0 ? ' No record matches all selected filters. Clear a filter or try fewer words; unknown values are available through the Not assessed, Unknown and Not scored options.' :
        ' Only records marked open-source are treated as verified open source.') +
      (technical ? ' Technical filters match only records with a measured profile.' : '') +
      (mode ? ' Grouping uses the first recorded value when a record has several.' : '');
  }

  function applyView() {
    if (grid) grid.dataset.view = viewSelect.value === 'compact' ? 'compact' : 'detailed';
  }

  function selectedCompare() {
    return compareBoxes.filter(box => box.checked).map(box => box.dataset.compareId);
  }

  function compareText(value, fallback = 'Not recorded') {
    if (Array.isArray(value)) return value.length ? value.join('; ') : fallback;
    if (value === null || value === undefined || value === '') return fallback;
    return String(value);
  }

  function renderCompare() {
    const ids = selectedCompare();
    if (compareRegion) compareRegion.hidden = ids.length < 2;
    if (compareStatus) {
      compareStatus.textContent = ids.length > 4 ? 'Select up to four records for comparison.' :
        (ids.length >= 2 ? `${ids.length} records selected for comparison.` : '');
    }
    if (!compareTable) return;
    compareTable.replaceChildren();
    if (ids.length < 2) return;
    const shownIds = ids.slice(0, 4);
    const rows = [
      ['Kind', r => r.kind],
      ['Organizations', r => r.organizations],
      ['Licence', r => r.licence],
      ['Maturity', r => `${r.maturity} (${r.maturity_status})`],
      ['Lifecycle', r => r.lifecycle],
      ['Programming languages', r => r.languages],
      ['Standards', r => r.standards],
      ['Building blocks', r => r.blocks],
      ['Community Health', r => (r.health[0] === null || r.health[0] === undefined) ? 'Not scored' : `${r.health[0]}/100 (${r.health[1]})`],
      ['Security policy', r => r.security],
      ['Accessibility file', r => r.accessibility],
      ['Deployment evidence', r => r.deployment],
      ['Limitations', r => r.limitations],
      ['Homepage', r => r.homepage],
    ];
    const table = document.createElement('table');
    table.className = 'compare-table';
    const caption = document.createElement('caption');
    caption.textContent = 'Comparison of selected software records';
    table.append(caption);
    const thead = document.createElement('thead');
    const headRow = document.createElement('tr');
    const corner = document.createElement('th');
    corner.scope = 'col';
    corner.textContent = 'Attribute';
    headRow.append(corner);
    for (const id of shownIds) {
      const th = document.createElement('th');
      th.scope = 'col';
      const record = compareById[id];
      if (record) {
        const a = document.createElement('a');
        a.href = `software.html#${id}`;
        a.textContent = record.name;
        th.append(a);
      } else {
        th.textContent = id;
      }
      headRow.append(th);
    }
    thead.append(headRow);
    table.append(thead);
    const tbody = document.createElement('tbody');
    for (const [label, getter] of rows) {
      const tr = document.createElement('tr');
      const th = document.createElement('th');
      th.scope = 'row';
      th.textContent = label;
      tr.append(th);
      for (const id of shownIds) {
        const td = document.createElement('td');
        const record = compareById[id];
        td.textContent = record ? compareText(getter(record)) : 'Not available';
        tr.append(td);
      }
      tbody.append(tr);
    }
    table.append(tbody);
    compareTable.append(table);
  }

  function syncUrl(push) {
    const url = new URL(window.location.href);
    for (const [key, control] of Object.entries(controls)) {
      if (!control) continue;
      if (control.value) url.searchParams.set(paramFor[key], control.value);
      else url.searchParams.delete(paramFor[key]);
    }
    const term = search.value.trim();
    if (term) url.searchParams.set('q', term); else url.searchParams.delete('q');
    if (groupSelect.value) url.searchParams.set('group', groupSelect.value); else url.searchParams.delete('group');
    if (viewSelect.value === 'compact') url.searchParams.set('view', 'compact'); else url.searchParams.delete('view');
    const ids = selectedCompare();
    if (ids.length >= 2) url.searchParams.set('compare', ids.join(',')); else url.searchParams.delete('compare');
    if (push) history.pushState(null, '', url); else history.replaceState(null, '', url);
  }

  function readUrl() {
    const params = new URLSearchParams(window.location.search);
    for (const [key, control] of Object.entries(controls)) {
      if (!control) continue;
      const value = params.get(paramFor[key]);
      control.value = value && Array.from(control.options).some(option => option.value === value) ? value : '';
    }
    search.value = params.get('q') || '';
    const group = params.get('group');
    groupSelect.value = group && Array.from(groupSelect.options).some(option => option.value === group) ? group : '';
    viewSelect.value = params.get('view') === 'compact' ? 'compact' : 'detailed';
    const compare = (params.get('compare') || '').split(',').filter(Boolean);
    for (const box of compareBoxes) box.checked = compare.includes(box.dataset.compareId);
  }

  function refresh() { apply(); applyView(); renderCompare(); }

  function changed(push = true) {
    syncUrl(push);
    refresh();
  }

  search.addEventListener('input', () => { syncUrl(false); apply(); });
  for (const control of Object.values(controls)) {
    if (control) control.addEventListener('change', () => changed(true));
  }
  groupSelect.addEventListener('change', () => changed(true));
  viewSelect.addEventListener('change', () => changed(true));
  for (const box of compareBoxes) {
    box.addEventListener('change', () => {
      if (selectedCompare().length > 4) {
        box.checked = false;
        if (compareStatus) compareStatus.textContent = 'Select up to four records for comparison.';
        return;
      }
      changed(true);
    });
  }
  if (clearButton) {
    clearButton.addEventListener('click', () => {
      for (const control of Object.values(controls)) if (control) control.value = '';
      search.value = '';
      for (const box of compareBoxes) box.checked = false;
      changed(true);
    });
  }
  if (compareClear) {
    compareClear.addEventListener('click', () => {
      for (const box of compareBoxes) box.checked = false;
      changed(true);
    });
  }
  document.querySelectorAll('.filter-tag').forEach(button => {
    if (!button.closest('.software-card')) return;
    button.disabled = false;
    button.addEventListener('click', () => {
      const control = controls[button.dataset.filterField];
      if (!control) return;
      control.value = button.dataset.filterValue;
      changed(true);
    });
  });
  window.addEventListener('popstate', () => { readUrl(); refresh(); });

  readUrl();
  softwareFilters.hidden = false;
  refresh();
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
