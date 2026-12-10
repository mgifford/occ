#!/usr/bin/env node
/**
 * Enrich recorded evaluation calls with the OCC ids that were visible in the
 * output, without re-running any model.
 *
 * Tool calls are deterministic over a fixed snapshot, so re-executing the logged
 * arguments reproduces the exact text the agent received. This derives `ids_seen`
 * (every id mentioned anywhere in the payload) so a citation can be checked
 * against what was actually in front of the agent, not only against top-level
 * record ids.
 *
 * It does not change record_ids, bytes, timing or answers, and it marks each line
 * with `enriched: true` so a reader can tell derived from observed data.
 *
 *   node tests/agent/enrich.mjs local/agent-runs/<run-id> [...]
 */
import fs from 'node:fs';
import path from 'node:path';
import { idsInText } from './occ_tool_ids.mjs';
import { createService } from '../../workers/occ-mcp/src/service.js';

const ROOT = path.resolve(import.meta.dirname, '../..');
const readJson = (relativePath) => JSON.parse(fs.readFileSync(path.join(ROOT, relativePath), 'utf8'));
const service = createService({
  load: (name) => readJson(path.join('data', name)),
  loadPath: (relativePath) => readJson(relativePath),
  knowledge: () => readJson('api/knowledge.json'),
});

const dirs = process.argv.slice(2);
if (!dirs.length) {
  console.error('usage: node tests/agent/enrich.mjs <run-dir> [...]');
  process.exit(2);
}

for (const dir of dirs) {
  const file = path.join(dir, 'calls.jsonl');
  if (!fs.existsSync(file)) {
    console.error(`no calls.jsonl in ${dir}`);
    process.exitCode = 1;
    continue;
  }
  const lines = fs.readFileSync(file, 'utf8').split('\n').filter(Boolean);
  const out = [];
  for (const line of lines) {
    const call = JSON.parse(line);
    if (!call.ok) {
      out.push(JSON.stringify({ ...call, ids_seen: [], enriched: true }));
      continue;
    }
    try {
      const value = await service.call(call.tool, call.args || {});
      const text = JSON.stringify(value, null, 2);
      out.push(JSON.stringify({ ...call, ids_seen: idsInText(text), enriched: true }));
    } catch (e) {
      out.push(JSON.stringify({ ...call, ids_seen: null, enriched: true, enrich_error: String(e?.message || e) }));
    }
  }
  fs.writeFileSync(file, out.join('\n') + '\n');
  console.log(`${dir}: enriched ${out.length} calls`);
}
