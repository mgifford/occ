#!/usr/bin/env node
/**
 * Deterministic browser-planner parity test.
 *
 * The browser module (assets/transition-planner.js) and the Python planner
 * (tools/transition_planner.py) must agree with the published example plan.
 * No DOM, network or external service is used.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { buildPlan, matchingRules } from '../../assets/transition-planner.js';

const ROOT = path.resolve(import.meta.dirname, '../..');
const transitions = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/transitions.json'), 'utf8'));
const software = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(ROOT, 'data/software.json'), 'utf8')).map(s => [s.id, s]));
const example = JSON.parse(fs.readFileSync(path.join(ROOT, 'demo/scenarios/example-transition-plan.json'), 'utf8'));

const plan = buildPlan(transitions, example.scenario, software);
assert.deepEqual(plan, example, 'browser planner output differs from the published example plan');
assert.equal(plan.production_readiness, 'not_assessed');
assert.equal(plan.clinical_approval_claimed, false);
assert.equal(plan.clinical_authority.transfer_requires_approval, true);
assert.ok(plan.candidate_patterns.length > 0);

const matched = matchingRules(transitions.planner_rules, {
  source_type: 'proprietary_ehr', clinical_disruption_tolerance: 'minimal',
});
const suggested = new Set(matched.flatMap(rule => rule.suggest));
assert.ok(suggested.has('parallel_run'));
assert.ok(suggested.has('strangler_fig'));

const restricted = buildPlan(transitions, {
  source_type: 'restricted_or_undocumented_access', data_access: 'limited_or_unknown',
}, software);
assert.ok(restricted.candidate_patterns.includes('data_first_modernization'));
assert.ok(restricted.known_limitations.some(x => /remains unknown|complete conversion/i.test(x)));

// The planner embedded in sandbox.html must carry enough software metadata for
// the browser to reach the same plan as the Python planner and the example file.
const sandbox = fs.readFileSync(path.join(ROOT, 'sandbox.html'), 'utf8');
const embeddedMatch = sandbox.match(/<script type="application\/json" id="transition-data">([\s\S]*?)<\/script>/);
assert.ok(embeddedMatch, 'sandbox.html must embed transition-data');
const embedded = JSON.parse(embeddedMatch[1]);
const referenced = new Set(embedded.patterns.flatMap(p => (p.candidate_software || []).map(cs => cs.software_id)));
for (const id of referenced) {
  assert.ok(embedded.software && embedded.software[id], `transition-data lacks software metadata for ${id}`);
}
assert.deepEqual(buildPlan(embedded, example.scenario, embedded.software || {}), example,
  'browser planner with the embedded software metadata differs from the published example plan');

const allPatternIds = new Set(transitions.patterns.map(p => p.id));
for (const rule of transitions.planner_rules) {
  for (const id of rule.suggest) assert.ok(allPatternIds.has(id), `unknown pattern in rule ${rule.id}: ${id}`);
}
console.log(`Transition planner passed: ${plan.candidate_patterns.length} example patterns, ${transitions.planner_rules.length} rules, browser output matches the published plan.`);
