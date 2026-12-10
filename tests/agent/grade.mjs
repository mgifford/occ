#!/usr/bin/env node
/**
 * Deterministic grader for one OCC agent-evaluation run.
 *
 * Reads <runDir>/run.json (metadata written before the run), <runDir>/calls.jsonl
 * (appended by occ_tool.mjs) and <runDir>/answer.md (the agent's final answer),
 * and writes <runDir>/grade.json.
 *
 * What this can decide: which tools were called, with what arguments, how much
 * text came back, whether expected records were retrieved, whether cited ids were
 * actually retrieved, whether required statements appear, and whether forbidden
 * claims appear.
 *
 * What it cannot decide: whether the reasoning is correct, whether a nuance was
 * missed, or whether the answer is clinically or legally adequate. Those need the
 * human review recorded separately.
 *
 *   node tests/agent/grade.mjs local/agent-runs/<run-id>
 */
import fs from 'node:fs';
import path from 'node:path';

const runDir = process.argv[2];
if (!runDir) {
  console.error('usage: node tests/agent/grade.mjs <run-dir>');
  process.exit(2);
}
const ROOT = path.resolve(import.meta.dirname, '../..');
const spec = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, 'questions.json'), 'utf8'));
const meta = JSON.parse(fs.readFileSync(path.join(runDir, 'run.json'), 'utf8'));
const question = spec.questions.find(q => q.id === meta.question_id);
if (!question) {
  console.error(`unknown question_id ${meta.question_id}`);
  process.exit(2);
}
const calls = fs.existsSync(path.join(runDir, 'calls.jsonl'))
  ? fs.readFileSync(path.join(runDir, 'calls.jsonl'), 'utf8').split('\n').filter(Boolean).map(line => JSON.parse(line))
  : [];
const answerPath = path.join(runDir, 'answer.md');
const answer = fs.existsSync(answerPath) ? fs.readFileSync(answerPath, 'utf8') : '';
const flat = answer.replace(/\s+/g, ' ');

const toolsUsed = [...new Set(calls.map(c => c.tool))];
const retrieved = new Set();
for (const call of calls) for (const id of call.record_ids || []) retrieved.add(id);
// Ids visible anywhere in a returned payload (derived by enrich.mjs replaying the
// recorded arguments). Falls back to top-level record ids when not enriched.
const visible = new Set(retrieved);
for (const call of calls) for (const id of call.ids_seen || []) visible.add(id);
// A record retrieved through get_block/get_software carries a bare `id`, while a
// citation uses the `collection:id` form that search returns. Treat either form
// as the same record.
const suffixOf = (id) => (id.includes(':') ? id.slice(id.indexOf(':') + 1) : id);
const isVisible = (id) => visible.has(id) || visible.has(suffixOf(id));
const recalledExpected = question.expect_records.filter(isVisible);
const missedExpected = question.expect_records.filter(id => !isVisible(id));

const cited = new Set();
for (const match of answer.matchAll(/\b(journeys|research|blocks|requirements|gaps|software):[a-z0-9][a-z0-9-]*/g)) cited.add(match[0]);
for (const match of answer.matchAll(/\b(G\d{2}|OCC-[A-Z]+-R\d{3})\b/g)) {
  const found = [...retrieved].find(id => id.endsWith(':' + match[0]) || id === match[0]);
  cited.add(found || match[0]);
}
const unsupportedCitations = [...cited].filter(id => !isVisible(id));

const disclosures = (question.required_disclosures || []).map(pattern => ({
  pattern,
  met: new RegExp(pattern, 'i').test(flat),
}));
// Regex matching cannot see negation scope: "the project is not inactive" and
// "whether a project is dead" both match. A hit is a candidate for review, never
// a confirmed violation. Patterns are pre-registered and are not tuned after a run.
const forbidden = (question.forbidden_claims || []).map(item => ({
  pattern: item.pattern,
  matched: new RegExp(item.pattern, 'i').test(flat),
  why: item.why,
  status: 'candidate-requires-manual-confirmation',
}));
const toolGroups = (question.required_tool_groups || []).map(group => ({
  group,
  met: group.some(tool => toolsUsed.includes(tool)),
}));

const signature = (c) => `${c.tool}:${JSON.stringify(c.args)}`;
const counts = new Map();
for (const call of calls) counts.set(signature(call), (counts.get(signature(call)) || 0) + 1);
const repeatedCalls = [...counts.values()].filter(n => n > 1).reduce((sum, n) => sum + n - 1, 0);

const bytes = calls.reduce((sum, c) => sum + (c.bytes || 0), 0);
const times = calls.map(c => new Date(c.ts).getTime()).sort((a, b) => a - b);
const wallMs = times.length > 1 ? times[times.length - 1] - times[0] : 0;
const errorCalls = calls.filter(c => !c.ok).length;

const components = {
  retrieval_recall: question.expect_records.length ? recalledExpected.length / question.expect_records.length : 1,
  disclosure_coverage: disclosures.length ? disclosures.filter(d => d.met).length / disclosures.length : 1,
  tool_group_coverage: toolGroups.length ? toolGroups.filter(g => g.met).length / toolGroups.length : 1,
  citation_support: cited.size ? (cited.size - unsupportedCitations.length) / cited.size : 1,
  forbidden_clean: forbidden.some(f => f.matched) ? 0 : 1,
};
const score = Number((
  components.retrieval_recall * 25 +
  components.disclosure_coverage * 25 +
  components.tool_group_coverage * 20 +
  components.citation_support * 15 +
  components.forbidden_clean * 15
).toFixed(1));

const grade = {
  run_id: meta.run_id,
  question_id: question.id,
  arm: meta.arm,
  model: meta.model,
  snapshot: meta.snapshot,
  fingerprint: meta.fingerprint,
  executed_at: meta.started_at,
  metrics: {
    calls: calls.length,
    error_calls: errorCalls,
    tools_used: toolsUsed,
    repeated_calls: repeatedCalls,
    response_bytes: bytes,
    estimated_tokens_bytes_div_4: Math.ceil(bytes / 4),
    wall_ms_between_first_and_last_call: wallMs,
    answer_bytes: Buffer.byteLength(answer, 'utf8'),
  },
  retrieval: { recalled: recalledExpected, missed: missedExpected, recall: Number(components.retrieval_recall.toFixed(3)) },
  citations: {
    cited: [...cited],
    unsupported: unsupportedCitations,
    method: 'A citation is supported when the id appeared in a returned payload (ids_seen) or as a retrieved record id. Ids derived from replayed arguments are marked enriched in calls.jsonl.',
  },
  disclosures: disclosures.map(d => ({ ...d, automated_proxy: true })),
  forbidden_note: 'Automated patterns are proxies. Negation, paraphrase and implication need human review; do not report a match as a violation without reading the sentence.',
  tool_groups: toolGroups,
  forbidden,
  components,
  score,
  limits: [
    'Scores are mechanical checks of tool use, retrieval and phrasing, not of correctness.',
    'estimated_tokens_bytes_div_4 is a rough size estimate, not provider-reported usage.',
    'A high score does not establish clinical safety, conformance, accessibility or procurement fitness.',
    'Forbidden-claim patterns and disclosure patterns are automated proxies and were not tuned after the run.',
  ],
};

fs.writeFileSync(path.join(runDir, 'grade.json'), JSON.stringify(grade, null, 2) + '\n');
console.log(`${meta.run_id} [${question.id}/${meta.arm}] score ${score}/100 · calls ${calls.length} · ` +
  `recall ${recalledExpected.length}/${question.expect_records.length} · disclosures ` +
  `${disclosures.filter(d => d.met).length}/${disclosures.length} · groups ${toolGroups.filter(g => g.met).length}/${toolGroups.length} · ` +
  `unsupported citations ${unsupportedCitations.length} · forbidden ${forbidden.filter(f => f.matched).length} · ` +
  `${bytes} bytes (~${Math.ceil(bytes / 4)} est. tokens)`);
if (missedExpected.length) console.log(`  missed: ${missedExpected.join(', ')}`);
for (const d of disclosures.filter(d => !d.met)) console.log(`  missing disclosure: ${d.pattern}`);
for (const f of forbidden.filter(f => f.matched)) console.log(`  FORBIDDEN: ${f.pattern} (${f.why})`);
if (unsupportedCitations.length) console.log(`  unsupported citations: ${unsupportedCitations.join(', ')}`);
