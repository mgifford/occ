#!/usr/bin/env node
/**
 * Guard the evaluation shim against the defect that invalidated the first run batch.
 *
 * The shim loads OCC data and passes the loader to the shared service. When the
 * loader was synchronous, `get_software` and `compare_software` failed with
 * "load(...).catch is not a function" while every other tool worked, so ten
 * recorded runs silently exercised a server with two tools missing. This test
 * calls the shim exactly as an agent would and fails if any representative tool
 * breaks.
 *
 *   node tests/agent/shim_test.mjs
 */
import { spawnSync } from 'node:child_process';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../..');
const SHIM = path.join(ROOT, 'tests/agent/occ_tool.mjs');
const failures = [];

function call(tool, args) {
  const result = spawnSync('node', [SHIM, tool, JSON.stringify(args)], {
    cwd: ROOT, encoding: 'utf8', env: { ...process.env, OCC_AGENT_LOG: '' },
  });
  if (result.status !== 0) return { ok: false, error: (result.stderr || '').trim().split('\n').pop() };
  try {
    return { ok: true, value: JSON.parse(result.stdout) };
  } catch (e) {
    return { ok: false, error: `unparseable output: ${result.stdout.slice(0, 120)}` };
  }
}

const mustWork = [
  ['search', { query: 'policy-based authorization', kind: 'software', limit: 3 }, (v) => ['software:open-policy-agent', 'software:openfga'].includes(v[0]?.record_id)],
  ['get_software', { id: 'snowstorm' }, (v) => v.software?.id === 'snowstorm' && v.health?.software_id === 'snowstorm'],
  ['compare_software', { ids: ['snowstorm', 'open-concept-lab'] }, (v) => v.records?.length === 2 && v.records[0].licence],
  ['get_journey', { id: 'managing-a-referral' }, (v) => v.id === 'journeys:managing-a-referral'],
  ['get_evidence', { id: 'journeys:managing-a-referral' }, (v) => Array.isArray(v.records)],
  ['get_related', { id: 'research:caregiver-delegation', depth: 1, limit: 5 }, (v) => v.nodes?.length > 1],
  ['get_health', { software_id: 'cabolabs-ehrserver' }, (v) => v.software_id === 'cabolabs-ehrserver'],
  ['get_collection_status', {}, (v) => Boolean(v.datasets)],
];
for (const [tool, args, check] of mustWork) {
  const result = call(tool, args);
  if (!result.ok) { failures.push(`${tool}: ${result.error}`); continue; }
  if (!check(result.value)) failures.push(`${tool}: returned an unexpected shape`);
}

const mustFail = [
  ['get_software', { id: 'software:snowstorm' }],
  ['get_journey', { id: 'journeys:managing-a-referral' }],
  ['get_block', {}],
];
for (const [tool, args] of mustFail) {
  const result = call(tool, args);
  if (result.ok) failures.push(`${tool} ${JSON.stringify(args)} unexpectedly succeeded`);
}

if (failures.length) {
  console.error('Evaluation shim FAILED:');
  for (const failure of failures) console.error(' -', failure);
  process.exit(1);
}
console.log(`Evaluation shim: ${mustWork.length} tools work, ${mustFail.length} known-bad arguments fail as documented.`);
