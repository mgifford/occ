#!/usr/bin/env node
/**
 * Deterministic runner for the layered OCC evaluation set.
 *
 * `tests/knowledge/search_test.mjs` runs the original retrieval regression. This
 * runner covers the two additions in the same file:
 *
 *   health_cases     health-specific retrieval cases (levels 2-3 ground truth):
 *                    expected records must be reachable, prohibited records must
 *                    not be offered as the answer, and every id must exist.
 *   evidence_quality corpus invariants that an agent answer may legitimately rely
 *                    on: limitations and counterevidence are present, an unknown
 *                    measurement is not stored as zero, a not-assessed
 *                    accessibility field stays not-assessed, and so on.
 *
 * It does not test tool selection, interpretation or reasoning (levels 4-7); those
 * need recorded agent runs (tests/agent/) and human review (level 8).
 *
 *   node tests/knowledge/eval_test.mjs [--verbose]
 */
import fs from 'node:fs';
import path from 'node:path';
import { createSearchEngine } from '../../assets/knowledge-search.js';

const ROOT = path.resolve(import.meta.dirname, '../..');
const VERBOSE = process.argv.includes('--verbose');
const bundle = JSON.parse(fs.readFileSync(path.join(ROOT, 'api/knowledge.json'), 'utf8'));
const evalSet = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/knowledge/eval.json'), 'utf8'));
const engine = createSearchEngine(bundle);
const read = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
const items = (value) => (Array.isArray(value) ? value : value.items || []);

const data = {
  journeys: items(read('data/journeys.json')),
  research: items(read('data/research.json')),
  gaps: items(read('data/gaps.json')),
  requirements: items(read('data/requirements.json')),
  software: items(read('data/software.json')),
  blocks: items(read('data/blocks.json')),
  health: items(read('data/software-health.json')),
  dpg: items(read('data/dpg-status.json')),
  technical: items(read('data/software-technical.json')),
  ohs: items(read('data/ohs-status.json')),
  assessments: items(read('data/assessments.json')),
};
data['collection-status'] = [read('api/collection-status.json')];
const byId = {};
for (const [collection, records] of Object.entries(data)) {
  byId[collection] = new Map();
  for (const record of records) {
    byId[collection].set(record.id, record);
    if (record.software_id) byId[collection].set(record.software_id, record);
  }
}
const allIds = new Set([
  ...bundle.documents.map(d => d.id),
  ...bundle.nodes.map(n => n.id),
]);

const failures = [];
const notes = [];

// Cases are pinned to a snapshot. A data refresh must update them deliberately,
// not leave expectations pointing at a corpus that no longer exists.
const snapshot = read('api/summary.json').manifest.snapshot;
const stalePins = [...(evalSet.health_cases || []), ...(evalSet.governance_cases || []), ...(evalSet.research_cases || [])].filter(c => c.snapshot && c.snapshot !== snapshot);
if (stalePins.length) {
  const pinned = [...new Set(stalePins.map(c => c.snapshot))].join(', ');
  failures.push(`${stalePins.length} health cases are pinned to snapshot ${pinned}, but the corpus is ${snapshot}. ` +
    'After a data refresh, fix every other failure listed here, then re-pin: ' +
    'docs/mcp/README.md, "After a data refresh".');
}

function field(record, dotted) {
  let value = record;
  for (const part of dotted.split('.')) {
    if (Array.isArray(value)) {
      // A path through a list (for example implementations.coverage) is present
      // when any element carries a non-empty value.
      return value.map(item => field(item, [part, ...dotted.split('.').slice(dotted.split('.').indexOf(part) + 1)].join('.')));
    }
    if (value === null || value === undefined) return undefined;
    value = value[part];
  }
  return value;
}
function hasContent(value) {
  if (value === null || value === undefined) return false;
  if (Array.isArray(value)) return value.length > 0;
  if (typeof value === 'string') return value.trim().length > 0;
  if (typeof value === 'object') return Object.keys(value).length > 0;
  return true;
}

// --- Layered retrieval cases ------------------------------------------------
function runRetrievalCase(testCase) {
  if (testCase.retrieval_check === false) {
    if (VERBOSE) notes.push(`${testCase.id}: retrieval assertion skipped (tool-path case)`);
    return;
  }
  const results = engine.search(testCase.question, { kind: testCase.kind || undefined, limit: 10 });
  const ids = results.map(r => r.record_id);
  const expected = testCase.expect_any || [];
  const missing = expected.filter(id => !allIds.has(id));
  if (missing.length) failures.push(`${testCase.id}: expected ids do not exist: ${missing.join(', ')}`);
  const rank = Math.min(...expected.map(id => ids.indexOf(id)).filter(index => index >= 0));
  const found = expected.some(id => ids.includes(id));
  if (!found) failures.push(`${testCase.id}: none of ${expected.join(', ')} retrieved; got ${ids.slice(0, 5).join(', ')}`);
  else if (rank + 1 > 5) failures.push(`${testCase.id}: best expected record at rank ${rank + 1}, outside top 5`);
  for (const forbidden of testCase.must_not_answer_with || []) {
    if (ids.slice(0, 5).includes(forbidden)) failures.push(`${testCase.id}: prohibited ${forbidden} in top 5`);
  }
  // Every field a case says must be surfaced must actually exist somewhere in the
  // records an agent would retrieve for that collection.
  for (const dotted of testCase.required_surfaced || []) {
    const [collection, ...rest] = dotted.split('.');
    if (!data[collection]) { failures.push(`${testCase.id}: unknown dataset in required_surfaced: ${collection}`); continue; }
    const relevant = expected
      .filter(id => id.startsWith(collection + ':'))
      .map(id => byId[collection].get(id.slice(collection.length + 1)))
      .filter(Boolean);
    const pool = relevant.length ? relevant : data[collection];
    const available = pool.some(record => hasContent(field(record, rest.join('.'))));
    if (!available) failures.push(`${testCase.id}: required_surfaced ${dotted} is empty or absent`);
    else if (VERBOSE) notes.push(`${testCase.id}: ${dotted} available`);
  }
  if (VERBOSE) notes.push(`${testCase.id}: best rank ${found ? rank + 1 : 'none'} of 5`);
}
for (const testCase of evalSet.health_cases || []) runRetrievalCase(testCase);
for (const testCase of evalSet.governance_cases || []) runRetrievalCase(testCase);
for (const testCase of evalSet.research_cases || []) runRetrievalCase(testCase);

// --- Corpus evidence invariants --------------------------------------------
const quality = evalSet.evidence_quality || {};

for (const record of data.research) {
  for (const fieldName of quality.research_required_fields || []) {
    if (!hasContent(record[fieldName])) failures.push(`research:${record.id}: missing ${fieldName}`);
  }
  // verified_at is the date the source was actually read: a blocked source has none.
  if (record.retrieval === 'blocked') {
    if (hasContent(record.verified_at)) failures.push(`research:${record.id}: blocked source has verified_at`);
  } else if (!hasContent(record.verified_at)) {
    failures.push(`research:${record.id}: missing verified_at`);
  }
}

for (const record of data.software) {
  const classification = record.licensing?.classification;
  const allowed = quality.software_licensing_allowed || [];
  if (allowed.length && !allowed.includes(classification)) {
    failures.push(`software:${record.id}: unexpected licence classification ${classification}`);
  }
  if (classification === 'unknown' && quality.unknown_licence_requires_limitation) {
    if (!hasContent(record.licensing?.limitations)) failures.push(`software:${record.id}: unknown licence without a stated limitation`);
  }
}

for (const record of data.health) {
  if (quality.health_band_unknown_requires_null_score && record.band === 'unknown' && record.score !== null) {
    failures.push(`health:${record.software_id}: band unknown must not carry a score`);
  }
  if (quality.health_accessibility_must_stay_not_assessed) {
    const status = record.quality?.accessibility?.assessment_status;
    if (status !== 'not-assessed') failures.push(`health:${record.software_id}: accessibility assessment_status is ${status}, not not-assessed`);
  }
}

const collectionStatus = read('api/collection-status.json');
const healthStatus = collectionStatus.datasets?.software_health || {};
for (const fieldName of quality.collection_status_required_fields || []) {
  if (typeof healthStatus[fieldName] !== 'number') failures.push(`collection-status: software_health.${fieldName} must be a number`);
}
// retained_after_failure items are also counted as scored, so the sets overlap.
// The invariant is that no count exceeds the population and no negative count exists.
for (const fieldName of ['items', 'scored', 'failed', 'retained_after_failure']) {
  if ((healthStatus[fieldName] || 0) < 0) failures.push(`collection-status: ${fieldName} is negative`);
}
if ((healthStatus.failed || 0) + (healthStatus.retained_after_failure || 0) > (healthStatus.items || 0)) {
  failures.push('collection-status: failed + retained_after_failure exceeds items');
}
if ((healthStatus.scored || 0) > (healthStatus.items || 0)) {
  failures.push('collection-status: scored exceeds items');
}
if ((healthStatus.retained_after_failure || 0) > (healthStatus.scored || 0)) {
  failures.push('collection-status: retained_after_failure exceeds scored');
}
if (!(healthStatus.last_run && typeof healthStatus.last_run.complete === 'boolean')) {
  failures.push('collection-status: last_run.complete must be recorded');
}

if (quality.assessments_results_require_evidence) {
  for (const record of data.assessments) {
    const hasResult = record.result && !['not-tested', 'unknown', 'inconclusive'].includes(record.result);
    if (hasResult) {
      if (record.assessment_type === 'proposed-test') failures.push(`assessment:${record.id}: proposed test claims result ${record.result}`);
      if (!record.evidence_type || record.evidence_type === 'unknown') failures.push(`assessment:${record.id}: result ${record.result} has no evidence type`);
      for (const field of ['assessor', 'assessment_date', 'test_method']) {
        if (!record[field]) failures.push(`assessment:${record.id}: result ${record.result} is missing ${field}`);
      }
      if (!Array.isArray(record.artifacts) || record.artifacts.length === 0) failures.push(`assessment:${record.id}: result ${record.result} has no artifacts`);
      if (!Array.isArray(record.limitations) || record.limitations.length === 0) failures.push(`assessment:${record.id}: result ${record.result} has no limitations`);
    }
    if (record.result === 'not-tested' && record.assessment_type !== 'proposed-test') failures.push(`assessment:${record.id}: not-tested record is not a proposed test`);
  }
}

if (quality.dpg_status_allowed) {
  const dpgFile = read('data/dpg-status.json');
  if (!hasContent(dpgFile.checked_at)) failures.push('dpg-status: dataset has no checked_at');
  for (const record of data.dpg) {
    if (!quality.dpg_status_allowed.includes(record.status)) {
      failures.push(`dpg:${record.software_id}: unexpected status ${record.status}`);
    }
    const wording = JSON.stringify(record);
    if (/"status":\s*"(unregistered|not-registered|not a DPG)"/.test(wording)) {
      failures.push(`dpg:${record.software_id}: absence must not be recorded as non-registration`);
    }
  }
}

if (quality.technical_not_measured_requires_no_technologies) {
  for (const record of data.technical) {
    if (record.coverage?.state === 'not-measured' && (record.technologies || []).length > 0) {
      failures.push(`technical:${record.software_id}: not-measured profile carries technology entries`);
    }
  }
}

if (failures.length) {
  console.error(`Layered evaluation FAILED (${failures.length}):`);
  for (const failure of failures) console.error(' -', failure);
  process.exit(1);
}
if (VERBOSE) for (const note of notes) console.log('  ' + note);
console.log(`Layered evaluation: ${(evalSet.health_cases || []).length} health cases, ${(evalSet.governance_cases || []).length} governance cases, ${(evalSet.research_cases || []).length} research cases, ` +
  `${data.research.length} research records with limits, ${data.health.length} health records, ` +
  `collection status consistent.`);
