#!/usr/bin/env node
/**
 * Prepare one controlled agent-evaluation run.
 *
 * Creates a workspace that contains the tool interface but no OCC data, so the
 * agent can only reach knowledge through the logged shim. Writes run metadata to
 * the (gitignored) local run directory before the model is asked anything.
 *
 *   node tests/agent/prepare_run.mjs <question-id> <arm> <run-id>
 *     arm: tools | tools-instructions | tools-experimental-get-software
 *
 * Arms differ only in what the agent is shown, never in the data or the tools:
 *   tools                          tool names, descriptions and schemas
 *   tools-instructions             the above plus the served MCP initialize instructions
 *   tools-experimental-get-software  the above, with the experimental get_software description
 */
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { TOOLS, INSTRUCTIONS, SERVER } from '../../workers/occ-mcp/src/service.js';

const [questionId, arm, runId] = process.argv.slice(2);
const ARMS = ['tools', 'tools-instructions', 'tools-experimental-get-software'];
if (!questionId || !arm || !runId || !ARMS.includes(arm)) {
  console.error('usage: node tests/agent/prepare_run.mjs <question-id> <arm> <run-id>');
  console.error(`arms: ${ARMS.join(', ')}`);
  process.exit(2);
}

const ROOT = path.resolve(import.meta.dirname, '../..');
const spec = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, 'questions.json'), 'utf8'));
const question = spec.questions.find(q => q.id === questionId);
if (!question) {
  console.error(`unknown question id: ${questionId}`);
  process.exit(2);
}

const EXPERIMENTAL_GET_SOFTWARE =
  'Retrieve the documented evidence about a candidate software implementation, including licensing, ' +
  'supported capabilities, standards, limitations and available repository observations. Catalogue ' +
  'inclusion does not establish clinical readiness, accessibility, security or standards conformance. ' +
  'Use get_requirement to identify acceptance criteria and get_collection_status when evidence may be ' +
  'incomplete or stale.';

const tools = TOOLS.map(t => (arm === 'tools-experimental-get-software' && t.name === 'get_software')
  ? { ...t, description: EXPERIMENTAL_GET_SOFTWARE }
  : t);

const lines = [
  `# OCC MCP tool interface (${arm})`,
  '',
  `Server: ${SERVER.name} ${SERVER.version}. Read-only. 19 tools, no write capability.`,
  '',
  'Call one tool at a time with:',
  '',
  '```',
  `OCC_AGENT_LOG="${path.join(ROOT, 'local', 'agent-runs', runId, 'calls.jsonl')}" OCC_AGENT_RUN="${runId}" \\`,
  `  node ${path.join(ROOT, 'tests/agent/occ_tool.mjs')} <tool> '<json arguments>'`,
  '```',
  '',
  'The command prints the tool result as JSON on stdout. A non-zero exit code and a message on stderr mean the call failed.',
  '',
];
if (arm !== 'tools') {
  lines.push('## Server instructions (returned by MCP initialize; hosts may put these in your context)', '',
    INSTRUCTIONS, '');
}
lines.push('## Tools', '');
for (const tool of tools) {
  lines.push(`### ${tool.name} — ${tool.title}`, '', tool.description, '');
  const properties = tool.inputSchema?.properties || {};
  const required = new Set(tool.inputSchema?.required || []);
  if (Object.keys(properties).length === 0) {
    lines.push('Arguments: none.', '');
  } else {
    lines.push('Arguments:', '');
    for (const [name, schema] of Object.entries(properties)) {
      const bits = [schema.type || 'any'];
      if (schema.enum) bits.push(`one of: ${schema.enum.join(', ')}`);
      if (schema.minimum !== undefined) bits.push(`min ${schema.minimum}`);
      if (schema.maximum !== undefined) bits.push(`max ${schema.maximum}`);
      if (schema.items) bits.push(`items: ${schema.items.type || 'any'}`);
      lines.push(`- \`${name}\` (${bits.join('; ')})${required.has(name) ? ' — required' : ''}${schema.description ? `: ${schema.description}` : ''}`);
    }
    lines.push('');
  }
  lines.push(`Read-only hint: ${tool.annotations?.readOnlyHint === true ? 'yes' : 'no'}.`, '');
}
lines.push('## OCC identifiers', '',
  'Records are addressed as `collection:id`, for example `journeys:managing-a-referral`, ',
  '`research:closed-loop-clinical-care`, `blocks:terminology`, `requirements:OCC-TERMINOLOGY-R001`, ',
  '`gaps:G14`, `software:open-concept-lab`. `search` returns `record_id` values in that form.', '');

const workdir = path.join(os.tmpdir(), 'occ-agent-runs', runId);
fs.mkdirSync(workdir, { recursive: true });
fs.writeFileSync(path.join(workdir, 'TOOLS.md'), lines.join('\n'));

const descriptions = tools.map(t => `${t.name}\n${t.description}`).join('\n\n');
const fingerprintFile = JSON.parse(fs.readFileSync(path.join(ROOT, 'api/summary.json'), 'utf8'));
const runDir = path.join(ROOT, 'local', 'agent-runs', runId);
fs.mkdirSync(runDir, { recursive: true });
const run = {
  run_id: runId,
  arm,
  question_id: questionId,
  question: question.question,
  layer: question.layer,
  model: process.env.OCC_AGENT_MODEL || 'deepseek-account/deepseek-flash (DeepSeek-V4.1-Flash)',
  client: process.env.OCC_AGENT_CLIENT || 'DeepSeek Harness subagent + bash tool shim (not MCP Dojo, not an MCP client)',
  protocol_note: 'Tool calls are made through tests/agent/occ_tool.mjs over the shared service module, not over MCP. Protocol correctness is covered by tests/mcp/parity_test.mjs.',
  server: { name: SERVER.name, version: SERVER.version },
  snapshot: fingerprintFile.manifest?.snapshot || null,
  fingerprint: fingerprintFile.manifest?.data_fingerprint || null,
  instructions_included: arm !== 'tools',
  experimental_description: arm === 'tools-experimental-get-software',
  tool_descriptions_sha256: crypto.createHash('sha256').update(descriptions).digest('hex'),
  tools_shown: tools.map(t => t.name),
  started_at: new Date().toISOString(),
  workdir,
  status: 'prepared',
  ...(process.env.OCC_AGENT_META ? JSON.parse(process.env.OCC_AGENT_META) : {}),
};
fs.writeFileSync(path.join(runDir, 'run.json'), JSON.stringify(run, null, 2) + '\n');
console.log(JSON.stringify({ run_id: runId, run_dir: runDir, workdir }, null, 2));
