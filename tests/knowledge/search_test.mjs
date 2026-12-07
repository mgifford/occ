import { createSearchEngine } from '../../assets/knowledge-search.js';
import fs from 'fs';
import path from 'path';

const root = path.resolve(import.meta.dirname, '../..');
const bundle = JSON.parse(fs.readFileSync(path.join(root, 'api/knowledge.json'), 'utf8'));
const evalSet = JSON.parse(fs.readFileSync(path.join(root, 'tests/knowledge/eval.json'), 'utf8'));
const engine = createSearchEngine(bundle);
const failures = [];

for (const q of evalSet.baseline_queries) {
  const results = engine.search(q.query, { kind: q.kind, limit: 10 });
  if (results.length < q.min_results) failures.push(`${q.query}: expected >=${q.min_results}, got ${results.length}`);
}
for (const c of evalSet.cases) {
  const results = engine.search(c.query, { kind: c.kind, limit: 10 });
  const ids = results.map(r => r.record_id);
  if (!c.expect_any.some(id => ids.includes(id))) failures.push(`${c.id}: none of ${c.expect_any.join(', ')} in ${ids.join(', ')}`);
  const rank = Math.min(...c.expect_any.map(id => ids.indexOf(id)).filter(i => i >= 0));
  if (rank + 1 > c.max_rank) failures.push(`${c.id}: expected within top ${c.max_rank}, got ${rank + 1}`);
}
for (const q of evalSet.negative) {
  const results = engine.search(q, { limit: 10 });
  if (results.length) failures.push(`${q}: expected no results, got ${results.map(r => r.record_id).join(', ')}`);
}
for (const c of evalSet.boolean_cases || []) {
  const results = engine.search(c.query, { limit: 10 });
  if (c.expect_zero) {
    if (results.length) failures.push(`${c.query}: expected zero, got ${results.map(r => r.record_id).join(', ')}`);
    continue;
  }
  if (c.min_results && results.length < c.min_results) failures.push(`${c.query}: expected >=${c.min_results}, got ${results.length}`);
  if (c.forbid_any) {
    const ids = results.map(r => r.record_id);
    for (const id of c.forbid_any) if (ids.includes(id)) failures.push(`${c.query}: forbidden ${id} returned`);
  }
  if (c.expect_any) {
    const ids = results.map(r => r.record_id);
    if (!c.expect_any.some(id => ids.includes(id))) failures.push(`${c.query}: none of ${c.expect_any.join(', ')} in ${ids.join(', ')}`);
    const rank = Math.min(...c.expect_any.map(id => ids.indexOf(id)).filter(i => i >= 0));
    if (rank + 1 > c.max_rank) failures.push(`${c.query}: expected within top ${c.max_rank}, got ${rank + 1}`);
  }
}
for (const p of evalSet.prohibited) {
  const ids = engine.search(p.query, { limit: 3 }).map(r => r.record_id);
  for (const id of p.not_top) if (ids.includes(id)) failures.push(`${p.query}: unrelated ${id} in top 3`);
}
// Research explanations must retain limitations and counterevidence in the source record.
for (const d of bundle.documents.filter(d => d.collection === 'research')) {
  const raw = bundle.documents.find(x => x.id === d.id);
  if (!raw.fields.limitations || !raw.fields.counterevidence) failures.push(`${d.id}: missing evidence limits`);
}
// Relationship retrieval must return typed edges from a research record.
const research = bundle.nodes.find(n => n.id === 'research:caregiver-delegation');
const edges = bundle.edges.filter(e => e.from === research.id || e.to === research.id);
if (!edges.some(e => e.type === 'research.supports_journey')) failures.push('caregiver research has no journey edge');
if (!edges.some(e => e.type === 'research.addresses_gap')) failures.push('caregiver research has no gap edge');
if (failures.length) {
  console.error('Knowledge search regression failures:');
  for (const f of failures) console.error(' -', f);
  process.exit(1);
}
console.log(`Knowledge search: ${evalSet.cases.length} cases, ${evalSet.baseline_queries.length} baselines, ${evalSet.boolean_cases?.length || 0} boolean, ${evalSet.negative.length} negative queries passed.`);
