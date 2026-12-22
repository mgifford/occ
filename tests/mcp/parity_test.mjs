/**
 * Local/remote parity test for the OCC MCP server.
 *
 * The local stdio server (tools/occ_mcp.py -> tools/occ_mcp_host.mjs) and the
 * Cloudflare Worker (workers/occ-mcp/src/index.js) share one service module, so
 * their responses must be identical, not merely similar. This test drives both
 * in the same process tree over the same on-disk data and deep-compares:
 *
 *   - initialize (protocol, server identity, capabilities, instructions)
 *   - tools/list (names, titles, descriptions, input schemas, annotations)
 *   - resources/list and every resources/read
 *   - a battery of tool calls, including error paths
 *
 * It also checks the discovery card (.well-known/mcp.json) against the contract,
 * so a published card cannot drift from a shipped tool.
 *
 * Run: node tests/mcp/parity_test.mjs
 */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../..');
const CARD_PATH = path.join(ROOT, '.well-known/mcp.json');

// --- Worker under test: stub fetch so the Worker reads the repository's JSON ---
const realFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = typeof input === 'string' ? input : input.url;
  const prefix = 'https://mgifford.github.io/occ/';
  if (url.startsWith(prefix)) {
    const file = path.join(ROOT, decodeURIComponent(url.slice(prefix.length).split('?')[0]));
    if (!fs.existsSync(file)) return new Response('not found', { status: 404 });
    return new Response(fs.readFileSync(file), { status: 200, headers: { 'Content-Type': 'application/json' } });
  }
  return realFetch(input, init);
};
const { default: worker } = await import(path.join(ROOT, 'workers/occ-mcp/src/index.js'));

async function workerRpc(payload, session) {
  const res = await worker.fetch(new Request('https://example.com/mcp', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...(session ? { 'Mcp-Session-Id': session } : {}) },
    body: JSON.stringify(payload),
  }), {}, {});
  return { json: await res.json(), session: res.headers.get('Mcp-Session-Id') };
}

// --- Local server under test: real child process over stdio -------------------
function startLocal() {
  const child = spawn('python3', ['tools/occ_mcp.py'], { cwd: ROOT, stdio: ['pipe', 'pipe', 'pipe'] });
  let buffer = '';
  const waiters = new Map();
  let stderr = '';
  child.stderr.on('data', (chunk) => { stderr += chunk; });
  child.stdout.setEncoding('utf8');
  child.stdout.on('data', (chunk) => {
    buffer += chunk;
    let index;
    while ((index = buffer.indexOf('\n')) >= 0) {
      const line = buffer.slice(0, index).trim();
      buffer = buffer.slice(index + 1);
      if (!line) continue;
      const msg = JSON.parse(line);
      const key = Array.isArray(msg) ? undefined : msg.id;
      const waiter = waiters.get(key);
      if (waiter) { waiters.delete(key); waiter(msg); }
    }
  });
  const exited = new Promise((resolve) => child.on('exit', (code) => resolve({ code, stderr })));
  const request = (payload) => new Promise((resolve, reject) => {
    const key = Array.isArray(payload) ? undefined : payload.id;
    const timer = setTimeout(() => reject(new Error(`local server timed out on ${JSON.stringify(payload).slice(0, 120)}`)), 20_000);
    waiters.set(key, (msg) => { clearTimeout(timer); resolve(msg); });
    child.stdin.write(JSON.stringify(payload) + '\n');
  });
  return { request, exited, child };
}

const local = startLocal();
const failures = [];
const checks = [];

function record(name, fn) {
  checks.push({ name, fn });
}

async function sameValue(name, localValue, workerValue) {
  try {
    assert.deepEqual(localValue, workerValue);
  } catch (e) {
    failures.push(`${name}: local and remote differ\n${String(e.message).slice(0, 1400)}`);
  }
}

// --- Discovery / handshake ---------------------------------------------------
const localInit = await local.request({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {
  protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'parity', version: '1' } } });
const remoteInit = await workerRpc({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {
  protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'parity', version: '1' } } });

record('initialize', async () => {
  await sameValue('initialize.result', localInit.result, remoteInit.json.result);
  assert.equal(localInit.result.serverInfo.name, 'occ-knowledge');
  assert.equal(localInit.result.protocolVersion, '2025-06-18');
});

const localTools = await local.request({ jsonrpc: '2.0', id: 2, method: 'tools/list' });
const remoteTools = await workerRpc({ jsonrpc: '2.0', id: 2, method: 'tools/list' });

record('tools/list', async () => {
  await sameValue('tools/list', localTools.result, remoteTools.json.result);
  assert.equal(localTools.result.tools.length, 23, 'expected 23 tools');
  const names = localTools.result.tools.map(t => t.name);
  assert.equal(new Set(names).size, names.length, 'tool names must be unique');
  for (const tool of localTools.result.tools) {
    assert.ok(tool.title, `${tool.name}: missing title`);
    assert.equal(tool.annotations?.readOnlyHint, true, `${tool.name}: must be advertised read-only`);
    assert.equal(tool.annotations?.openWorldHint, false, `${tool.name}: must not be advertised open-world`);
    assert.ok(tool.description && tool.description.length > 20, `${tool.name}: description too thin`);
    assert.ok(tool.inputSchema?.type === 'object', `${tool.name}: input schema must be an object`);
  }
});

const localResources = await local.request({ jsonrpc: '2.0', id: 3, method: 'resources/list' });
const remoteResources = await workerRpc({ jsonrpc: '2.0', id: 3, method: 'resources/list' });

record('resources/list', async () => {
  await sameValue('resources/list', localResources.result, remoteResources.json.result);
  assert.equal(localResources.result.resources.length, 20, 'expected 20 resources');
});

record('resources/read', async () => {
  for (const { uri } of localResources.result.resources) {
    const l = await local.request({ jsonrpc: '2.0', id: `r:${uri}`, method: 'resources/read', params: { uri } });
    const r = await workerRpc({ jsonrpc: '2.0', id: `r:${uri}`, method: 'resources/read', params: { uri } });
    await sameValue(`resources/read ${uri}`, l.result, r.json.result);
    assert.ok(l.result.contents[0].text.length > 2, `${uri}: empty resource body`);
  }
});

// --- Tool behaviour, including failure paths --------------------------------
const CALLS = [
  ['search-decision', 'search', { query: 'policy-based authorization', kind: 'software', limit: 3 }],
  ['search-journeys', 'search', { query: 'referral not acknowledged', kind: 'journeys', limit: 3 }],
  ['search-quoted', 'search', { query: 'caregiver & consent', limit: 3 }],
  ['search-empty', 'search', { query: '   ', limit: 3 }],
  ['search-limit-50', 'search', { query: 'patient', limit: 50 }],
  ['get-block', 'get_block', { id: 'terminology' }],
  ['get-software', 'get_software', { id: 'ohs-player' }],
  ['get-software-no-ohs', 'get_software', { id: 'apache-kafka' }],
  ['get-journey', 'get_journey', { id: 'managing-a-referral' }],
  ['list-journeys', 'list_journeys', {}],
  ['get-gap', 'get_gap', { id: 'G02' }],
  ['get-requirement', 'get_requirement', { id: 'OCC-LHR-R001' }],
  ['get-governance-index', 'get_governance', {}],
  ['get-governance-principle', 'get_governance', { id: 'principle-continuity-is-not-authorization' }],
  ['get-governance-standard', 'get_governance', { id: 'standard-fhir-consent' }],
  ['get-governance-question', 'get_governance', { id: 'authorization-propagation' }],
  ['get-governance-requirement', 'get_governance', { id: 'OCC-EXCHANGE-R003' }],
  ['search-governance', 'search', { query: 'former provider access care relationship', kind: 'governance', limit: 5 }],
  ['get-related', 'get_related', { id: 'research:caregiver-delegation', depth: 1, limit: 10 }],
  ['get-related-alias', 'get_related', { id: 'caregiver-delegation', depth: 2, limit: 15 }],
  ['get-evidence-id', 'get_evidence', { id: 'research:caregiver-delegation' }],
  ['get-evidence-linked', 'get_evidence', { id: 'journeys:managing-a-referral' }],
  ['get-evidence-all', 'get_evidence', {}],
  ['list-requirements', 'list_requirements', { block_id: 'terminology' }],
  ['list-requirements-all', 'list_requirements', {}],
  ['list-gaps', 'list_gaps', { priority: 'high' }],
  ['get-research', 'get_research', { id: 'treatment-burden' }],
  ['get-research-agenda', 'get_research', { id: 'OCC-RQ-P01' }],
  ['get-research-publication', 'get_research', { id: 'OCC-WP-03' }],
  ['get-research-reference', 'get_research', { id: 'OCC-REF-029' }],
  ['get-research-overview', 'get_research', { id: 'overview' }],
  ['get-research-pending', 'get_research', { id: 'pending-from-source' }],
  ['search-research-agenda', 'search', { query: 'former provider denied new records', kind: 'research-agenda', limit: 5 }],
  ['get-health', 'get_health', { software_id: 'apache-kafka' }],
  ['list-dpg', 'list_dpg', { status: 'registered' }],
  ['technical-profile', 'get_technical_profile', { software_id: 'apache-kafka' }],
  ['list-technologies', 'list_technologies', { category: 'language' }],
  ['find-by-technology', 'find_software_by_technology', { technology: 'java' }],
  ['compare', 'compare_software', { ids: ['apache-kafka', 'hapi-fhir'] }],
  ['collection-status', 'get_collection_status', {}],
  ['get-who-index', 'get_who_dpi_h', {}],
  ['get-who-goal', 'get_who_dpi_h', { id: 'G1' }],
  ['get-who-component', 'get_who_dpi_h', { id: 'lifelong-health-record' }],
  ['get-who-review', 'get_who_dpi_h', { id: 'OCC-WHO-AC-LHR-01' }],
  ['get-who-fr', 'get_who_dpi_h', { id: 'OCC-WHO-AC-LHR-FR01' }],
  ['err-who-unknown', 'get_who_dpi_h', { id: 'no-such-who-id' }],
  ['get-govstack-occ', 'get_govstack_mapping', { occ_requirement_id: 'OCC-GOVSTACK-WALLET-R001' }],
  ['get-govstack-mapping', 'get_govstack_mapping', { mapping_id: 'GVM-DOC-001' }],
  ['get-govstack-source', 'get_govstack_mapping', { source_key: 'govstack-document-management-beta-preview-3785bbd1' }],
  ['get-govstack-working-label', 'get_govstack_mapping', { upstream_working_label: 'DOC-4' }],
  ['get-govstack-index', 'get_govstack_mapping', {}],
  ['get-govstack-unknown', 'get_govstack_mapping', { occ_requirement_id: 'OCC-NO-SUCH-R999' }],
  ['get-govstack-compare', 'get_govstack_mapping', { source_key: 'govstack-wallet-beta-preview-180a420b', compare_source_key: 'govstack-wallet-beta-preview-180a420b' }],
  ['err-govstack-argument', 'get_govstack_mapping', { url: 'https://example.invalid/x' }],
  ['err-govstack-url', 'get_govstack_mapping', { occ_requirement_id: 'https://example.invalid/x' }],
  ['err-unknown-tool', 'get_journey', { id: 'no-such-journey' }],
  ['err-unknown-block', 'get_block', { id: 'no-such-block' }],
  ['err-missing-id', 'get_requirement', {}],
  ['err-technical-missing', 'get_technical_profile', { software_id: 'no-such-software' }],
  ['err-health-unknown', 'get_health', { software_id: 'no-such-software' }],
  ['err-research-unknown', 'get_research', { id: 'no-such-research' }],
  ['err-compare-too-few', 'compare_software', { ids: ['apache-kafka'] }],
  ['err-compare-unknown', 'compare_software', { ids: ['apache-kafka', 'no-such-software'] }],
  ['err-governance-unknown', 'get_governance', { id: 'no-such-governance' }],
  ['err-unknown-method', '__not_a_tool__', {}],
];

record('tool calls', async () => {
  let id = 100;
  for (const [name, tool, args] of CALLS) {
    const payload = { jsonrpc: '2.0', id: id++, method: 'tools/call', params: { name: tool, arguments: args } };
    const l = await local.request(payload);
    const r = await workerRpc(payload);
    await sameValue(`tools/call ${name}`, l.result, r.json.result);
    const result = l.result;
    assert.ok(result, `${name}: no result`);
    if (name.startsWith('err-')) {
      assert.equal(result.isError, true, `${name}: expected an in-band error`);
    } else {
      assert.equal(result.isError, false, `${name}: unexpected error ${result.content?.[0]?.text?.slice(0, 200)}`);
      // MCP CallToolResult.structuredContent is an object; SDK clients reject null.
      const structured = result.structuredContent;
      assert.ok(structured && typeof structured === 'object' && !Array.isArray(structured),
        `${name}: structuredContent must be an object, got ${JSON.stringify(structured)?.slice(0, 60)}`);
    }
  }
});

// --- Semantic guarantees (not just equality) --------------------------------
record('semantics', async () => {
  const search = await local.request({ jsonrpc: '2.0', id: 500, method: 'tools/call',
    params: { name: 'search', arguments: { query: 'policy-based authorization', kind: 'software', limit: 3 } } });
  const hits = search.result.structuredContent.results;
  assert.ok(['software:open-policy-agent', 'software:openfga'].includes(hits[0].record_id), 'ranked search must find a policy candidate');

  const software = await local.request({ jsonrpc: '2.0', id: 501, method: 'tools/call',
    params: { name: 'get_software', arguments: { id: 'apache-kafka' } } });
  assert.ok(software.result.structuredContent.health, 'get_software must return the health record when one exists');
  assert.ok(software.result.structuredContent.related?.nodes?.length, 'get_software must include related records');

  const compare = await local.request({ jsonrpc: '2.0', id: 502, method: 'tools/call',
    params: { name: 'compare_software', arguments: { ids: ['apache-kafka', 'hapi-fhir'] } } });
  for (const record of compare.result.structuredContent.records) {
    assert.ok(record.licence !== undefined, 'compare_software must report licence classification');
    assert.ok(Array.isArray(record.capabilities), 'compare_software must report capabilities');
    assert.ok('technical' in record, 'compare_software must report technical coverage');
  }

  const empty = await local.request({ jsonrpc: '2.0', id: 503, method: 'tools/call',
    params: { name: 'search', arguments: { query: '   ', limit: 3 } } });
  assert.equal(empty.result.structuredContent.count, 0);

  const governance = await local.request({ jsonrpc: '2.0', id: 504, method: 'tools/call',
    params: { name: 'get_governance', arguments: {} } });
  assert.ok(governance.result.structuredContent.principles.length >= 12, 'governance index must list principles');
  assert.ok(governance.result.structuredContent.standards.some(s => s.id === 'standard-fhir-consent'), 'governance index must list standards');
  assert.equal(governance.result.structuredContent.note.includes('Not a normative consent standard'), true, 'governance note must state limits');
});

// --- Discovery card must match the contract --------------------------------
record('discovery card', async () => {
  const card = JSON.parse(fs.readFileSync(CARD_PATH, 'utf8'));
  assert.equal(card.serverInfo.name, localInit.result.serverInfo.name);
  assert.equal(card.serverInfo.version, localInit.result.serverInfo.version);
  assert.equal(card.url, 'https://occ-mcp.mike-gifford.workers.dev/mcp');
  assert.equal(card.transport?.url, card.url);
  assert.equal(card.protocolVersion, localInit.result.protocolVersion);
  const cardNames = card.tools.map(t => t.name).sort();
  const liveNames = localTools.result.tools.map(t => t.name).sort();
  assert.deepEqual(cardNames, liveNames, 'card tools must match the served tools');
  const cardUris = (card.resources || []).map(r => r.uri).sort();
  const liveUris = localResources.result.resources.map(r => r.uri).sort();
  assert.deepEqual(cardUris, liveUris, 'card resources must match the served resources (run node tools/mcp_card.mjs)');
});

// --- Batch equivalence ------------------------------------------------------
record('batch', async () => {
  const batch = [
    { jsonrpc: '2.0', id: 900, method: 'ping' },
    { jsonrpc: '2.0', id: 901, method: 'tools/list' },
  ];
  const l = await local.request(batch);
  const r = await workerRpc(batch);
  await sameValue('batch', l, r.json);
});

// --- Run everything ---------------------------------------------------------
for (const { name, fn } of checks) {
  try {
    await fn();
  } catch (e) {
    failures.push(`${name}: ${e.message}`);
  }
}

local.child.stdin.end();
const { code, stderr } = await local.exited;
if (code !== 0) failures.push(`local server exited ${code}\n${stderr.slice(-800)}`);

if (failures.length) {
  console.error(`MCP parity FAILED (${failures.length}):`);
  for (const failure of failures) console.error(' -', failure);
  process.exit(1);
}
console.log(`MCP parity passed: ${localTools.result.tools.length} tools, ${localResources.result.resources.length} resources, ` +
  `${CALLS.length} tool calls, ${checks.length} check groups; local stdio and Worker responses are identical.`);
