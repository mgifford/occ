#!/usr/bin/env node
/**
 * Evaluation-only tool shim for OCC agent experiments.
 *
 * Gives an agent exactly one way to reach OCC knowledge: a CLI that calls the
 * shared tool contract (workers/occ-mcp/src/service.js) over the repository's
 * generated JSON. Every call is appended to a JSONL log so tool use can be
 * audited instead of self-reported.
 *
 * This is NOT a second MCP server and not an evaluation platform. The MCP
 * protocol is tested by tests/mcp/parity_test.mjs; this shim exists only because
 * a controlled agent run needs a logged, model-callable interface, and because
 * MCP Dojo's agent loop requires an Anthropic key and a local environment.
 *
 *   node tests/agent/occ_tool.mjs --contract
 *   node tests/agent/occ_tool.mjs search '{"query":"caregiver delegation"}'
 *   OCC_AGENT_LOG=/abs/run/calls.jsonl node tests/agent/occ_tool.mjs ...
 *
 * Environment:
 *   OCC_ROOT        repository root (default: two levels above this file)
 *   OCC_AGENT_LOG   absolute path to the JSONL call log (default: none)
 *   OCC_AGENT_RUN   run id recorded with each call (default: unset)
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TOOLS, INSTRUCTIONS, createService } from '../../workers/occ-mcp/src/service.js';
import { idsInText } from './occ_tool_ids.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = process.env.OCC_ROOT ? path.resolve(process.env.OCC_ROOT) : path.resolve(HERE, '../..');

// Async on purpose: the shared service awaits its loaders and treats a missing
// optional file as a rejection. A synchronous loader silently broke get_software
// in the first experiment batch; tests/agent/shim_test.mjs now guards this.
async function readJson(relativePath) {
  try {
    return JSON.parse(await fs.promises.readFile(path.join(ROOT, relativePath), 'utf8'));
  } catch (e) {
    throw new Error(`data unavailable: ${relativePath} (${e.code || e.message})`);
  }
}

const service = createService({
  load: (name) => readJson(path.join('data', name)),
  loadPath: (relativePath) => readJson(relativePath),
  knowledge: () => readJson('api/knowledge.json'),
});

function log(entry) {
  const target = process.env.OCC_AGENT_LOG;
  if (!target) return;
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.appendFileSync(target, JSON.stringify({ run: process.env.OCC_AGENT_RUN || null, ...entry }) + '\n');
}

function collectIds(value, out = new Set()) {
  if (Array.isArray(value)) {
    for (const item of value) collectIds(item, out);
  } else if (value && typeof value === 'object') {
    for (const key of ['record_id', 'software_id', 'id']) {
      if (typeof value[key] === 'string') out.add(value[key]);
    }
    if (Array.isArray(value.results)) for (const r of value.results) if (r?.record_id) out.add(r.record_id);
    for (const key of ['documents', 'nodes', 'records', 'items']) {
      if (Array.isArray(value[key])) for (const r of value[key]) if (r?.id) out.add(r.id);
    }
  }
  return out;
}

const args = process.argv.slice(2);
if (args.length === 0 || args[0] === '--help') {
  process.stdout.write(`OCC evaluation tool shim

  node tests/agent/occ_tool.mjs --contract        Print the served tool contract
  node tests/agent/occ_tool.mjs --instructions    Print server instructions
  node tests/agent/occ_tool.mjs <tool> [json]     Call one tool; json defaults to {}

Tools: ${TOOLS.map(t => t.name).join(', ')}
`);
  process.exit(0);
}

if (args[0] === '--contract') {
  process.stdout.write(JSON.stringify(TOOLS, null, 2) + '\n');
  process.exit(0);
}
if (args[0] === '--instructions') {
  process.stdout.write(INSTRUCTIONS + '\n');
  process.exit(0);
}

const tool = args[0];
if (!TOOLS.some(t => t.name === tool)) {
  process.stderr.write(`unknown tool: ${tool}\n`);
  process.exit(2);
}
let toolArgs = {};
if (args[1]) {
  try {
    toolArgs = JSON.parse(args[1]);
  } catch (e) {
    process.stderr.write(`arguments must be a JSON object: ${e.message}\n`);
    process.exit(2);
  }
}

const started = Date.now();
try {
  const value = await service.call(tool, toolArgs);
  const text = JSON.stringify(value, null, 2);
  log({
    ts: new Date().toISOString(),
    tool,
    args: toolArgs,
    ok: true,
    ms: Date.now() - started,
    bytes: Buffer.byteLength(text, 'utf8'),
    record_ids: [...collectIds(value)].slice(0, 60),
    ids_seen: idsInText(text),
  });
  process.stdout.write(text + '\n');
} catch (e) {
  log({
    ts: new Date().toISOString(),
    tool,
    args: toolArgs,
    ok: false,
    ms: Date.now() - started,
    bytes: 0,
    error: String(e?.message || e),
  });
  process.stderr.write(`error: ${e?.message || e}\n`);
  process.exit(1);
}
