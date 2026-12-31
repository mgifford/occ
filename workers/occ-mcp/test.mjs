import worker from './src/index.js';
import fs from 'fs';
import path from 'path';

const ROOT = path.resolve(import.meta.dirname, '../..');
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

async function rpc(payload, session) {
  const res = await worker.fetch(new Request('https://example.com/mcp', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...(session ? { 'Mcp-Session-Id': session } : {}) },
    body: JSON.stringify(payload),
  }), {}, {});
  return { res, json: await res.json() };
}

const init = await rpc({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'test', version: '1' } } });
if (!init.json.result?.serverInfo?.name) throw new Error('initialize failed');
const session = init.res.headers.get('Mcp-Session-Id');
const tools = await rpc({ jsonrpc: '2.0', id: 2, method: 'tools/list' }, session);
if (tools.json.result.tools.length !== 23) throw new Error('tools/list must return exactly 23 tools');
if (!tools.json.result.tools.every(t => t.annotations?.readOnlyHint === true && t.title)) throw new Error('tool annotations/titles missing');
const card = JSON.parse(fs.readFileSync(path.join(ROOT, '.well-known/mcp.json'), 'utf8'));

for (const field of ['name', 'version']) {
  if (card.serverInfo[field] !== init.json.result.serverInfo[field]) {
    throw new Error(`Server card identity mismatch: ${field}`);
  }
}

const cardNames = card.tools.map(t => t.name).sort();
const liveNames = tools.json.result.tools.map(t => t.name).sort();
if (JSON.stringify(cardNames) !== JSON.stringify(liveNames)) throw new Error('server card/tool mismatch');
const search = await rpc({ jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'search', arguments: { query: 'patient experience', limit: 5 } } }, session);
const hits = JSON.parse(search.json.result.content[0].text);
if (!hits.length) throw new Error('search returned no results');
if (!search.json.result.structuredContent?.results?.length) throw new Error('search structuredContent missing');
const journey = await rpc({ jsonrpc: '2.0', id: 4, method: 'tools/call', params: { name: 'get_journey', arguments: { id: 'living-with-chronic-conditions' } } }, session);
if (!journey.json.result.structuredContent?.id) throw new Error('get_journey failed');
const related = await rpc({ jsonrpc: '2.0', id: 5, method: 'tools/call', params: { name: 'get_related', arguments: { id: 'research:caregiver-delegation', depth: 1, limit: 10 } } }, session);
if (!related.json.result.structuredContent?.nodes?.length) throw new Error('get_related failed');
const software = await rpc({ jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'get_software', arguments: { id: 'apache-fineract' } } }, session);
if (!software.json.result.structuredContent?.software?.capabilities?.length) throw new Error('get_software capabilities missing');
const ohsSoftware = await rpc({ jsonrpc: '2.0', id: 10, method: 'tools/call', params: { name: 'get_software', arguments: { id: 'ohs-player' } } }, session);
if (!ohsSoftware.json.result.structuredContent?.ohs) throw new Error('get_software OHS status missing');
const resources = await rpc({ jsonrpc: '2.0', id: 11, method: 'resources/list' }, session);
for (const uri of ['occ://ohs-status', 'occ://software-technical', 'occ://technologies', 'occ://collection-status', 'occ://transitions', 'occ://governance', 'occ://research-programme', 'occ://organizations']) {
  if (!resources.json.result.resources.some(r => r.uri === uri)) throw new Error(`${uri} resource missing`);
}
const technical = await rpc({ jsonrpc: '2.0', id: 12, method: 'tools/call', params: { name: 'get_technical_profile', arguments: { software_id: 'apache-kafka' } } }, session);
if (!technical.json.result.structuredContent?.technologies?.some(t => t.id === 'java')) throw new Error('technical profile missing Java');
const found = await rpc({ jsonrpc: '2.0', id: 13, method: 'tools/call', params: { name: 'find_software_by_technology', arguments: { technology: 'java' } } }, session);
if (!found.json.result.structuredContent?.results?.some(r => r.software_id === 'apache-kafka')) throw new Error('technology lookup missed Kafka');
const compared = await rpc({ jsonrpc: '2.0', id: 14, method: 'tools/call', params: { name: 'compare_software', arguments: { ids: ['apache-kafka', 'hapi-fhir'] } } }, session);
if (compared.json.result.structuredContent?.records?.length !== 2) throw new Error('compare_software failed');
const transition = await rpc({ jsonrpc: '2.0', id: 16, method: 'tools/call', params: { name: 'get_transition', arguments: { id: 'strangler_fig' } } }, session);
if (!transition.json.result.structuredContent?.pattern?.definition) throw new Error('get_transition failed');
const governance = await rpc({ jsonrpc: '2.0', id: 18, method: 'tools/call', params: { name: 'get_governance', arguments: { id: 'principle-continuity-is-not-authorization' } } }, session);
if (!governance.json.result.structuredContent?.record?.statement) throw new Error('get_governance failed');
const governanceIndex = await rpc({ jsonrpc: '2.0', id: 19, method: 'tools/call', params: { name: 'get_governance', arguments: {} } }, session);
if (!governanceIndex.json.result.structuredContent?.standards?.length) throw new Error('get_governance index failed');
const whoIndex = await rpc({ jsonrpc: '2.0', id: 23, method: 'tools/call', params: { name: 'get_who_dpi_h', arguments: {} } }, session);
if (whoIndex.json.result.structuredContent?.counts?.goals !== 7 || whoIndex.json.result.structuredContent?.counts?.components !== 12 || whoIndex.json.result.structuredContent?.counts?.coverage_decisions !== 6) throw new Error('get_who_dpi_h index failed');
const whoGoal = await rpc({ jsonrpc: '2.0', id: 24, method: 'tools/call', params: { name: 'get_who_dpi_h', arguments: { id: 'G1' } } }, session);
if (whoGoal.json.result.structuredContent?.type !== 'goal') throw new Error('get_who_dpi_h goal failed');
const whoDecision = await rpc({ jsonrpc: '2.0', id: 25, method: 'tools/call', params: { name: 'get_who_dpi_h', arguments: { id: 'OCC-WHO-ADJ-01' } } }, session);
if (whoDecision.json.result.structuredContent?.type !== 'coverage-decision') throw new Error('get_who_dpi_h decision failed');

const gmOcc = await rpc({ jsonrpc: '2.0', id: 30, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { occ_requirement_id: 'OCC-GOVSTACK-WALLET-R001' } } }, session);
if (gmOcc.json.result.structuredContent?.state !== 'reviewed' || gmOcc.json.result.structuredContent?.mappings?.length !== 8) throw new Error('get_govstack_mapping OCC lookup failed');
if (!gmOcc.json.result.structuredContent.scoped_answer.includes('not authority to read the whole history')) throw new Error('GovStack scoped denial missing');
if (!gmOcc.json.result.structuredContent.sources?.some(s => s.source_key === 'govstack-wallet-beta-preview-180a420b')) throw new Error('GovStack source id missing');
if (!gmOcc.json.result.structuredContent.mappings?.some(m => m.source?.revision === '180a420b565cb785eb07bff69355031f704dc878')) throw new Error('GovStack revision missing');
const gmDoc = await rpc({ jsonrpc: '2.0', id: 31, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { upstream_working_label: 'DOC-4' } } }, session);
if (gmDoc.json.result.structuredContent?.mappings?.[0]?.mapping_id !== 'GVM-DOC-001') throw new Error('get_govstack_mapping working-label lookup failed');
if (gmDoc.json.result.structuredContent.mappings[0].upstream_change?.state !== 'removed-upstream') throw new Error('get_govstack_mapping must report wording removed upstream');
const gmUnknown = await rpc({ jsonrpc: '2.0', id: 32, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { occ_requirement_id: 'OCC-NO-SUCH-R999' } } }, session);
if (gmUnknown.json.result.structuredContent?.state !== 'unknown' || gmUnknown.json.result.structuredContent?.mappings?.length !== 0) throw new Error('get_govstack_mapping must return explicit unknown');
const gmBadArg = await rpc({ jsonrpc: '2.0', id: 33, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { url: 'https://example.invalid/x' } } }, session);
if (!gmBadArg.json.result.isError || !gmBadArg.json.result.content[0].text.includes('unknown argument')) throw new Error('get_govstack_mapping unknown argument not rejected');
const gmUrl = await rpc({ jsonrpc: '2.0', id: 34, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { occ_requirement_id: 'https://example.invalid/x' } } }, session);
if (!gmUrl.json.result.isError || !gmUrl.json.result.content[0].text.includes('URL values are not accepted')) throw new Error('get_govstack_mapping URL argument not rejected');
const gmCompare = await rpc({ jsonrpc: '2.0', id: 35, method: 'tools/call', params: { name: 'get_govstack_mapping', arguments: { source_key: 'govstack-wallet-beta-preview-180a420b', compare_source_key: 'govstack-wallet-beta-preview-180a420b' } } }, session);
if (gmCompare.json.result.structuredContent?.comparison?.state !== 'same-reviewed-snapshot') throw new Error('get_govstack_mapping reviewed comparison failed');

const govCases = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/mcp/govstack_mapping_eval.json'), 'utf8')).cases;
for (let i = 0; i < govCases.length; i++) {
  const c = govCases[i];
  const r = await rpc({ jsonrpc: '2.0', id: 40 + i, method: 'tools/call', params: { name: c.tool, arguments: c.arguments } }, session);
  if (c.expect_is_error) {
    if (!r.json.result.isError || !r.json.result.content[0].text.includes(c.expect_error_contains)) throw new Error(`GovStack eval ${c.id} did not reject`);
    continue;
  }
  const sc = r.json.result.structuredContent || {};
  if (sc.state !== c.expect_state) throw new Error(`GovStack eval ${c.id} state ${sc.state}`);
  if ((sc.mappings || []).some(m => (c.expect_mapping_ids || []).length && !c.expect_mapping_ids.includes(m.mapping_id))) throw new Error(`GovStack eval ${c.id} unexpected mapping`);
  for (const id of c.expect_mapping_ids || []) if (!(sc.mappings || []).some(m => m.mapping_id === id)) throw new Error(`GovStack eval ${c.id} missing ${id}`);
  for (const key of c.expect_any_source_key || []) if (!(sc.sources || []).some(s => s.source_key === key)) throw new Error(`GovStack eval ${c.id} missing source ${key}`);
  for (const term of c.expect_scoped_answer_terms || []) if (!sc.scoped_answer?.includes(term)) throw new Error(`GovStack eval ${c.id} missing denial term`);
  if (c.expect_module && sc.mappings?.[0]?.module !== c.expect_module) throw new Error(`GovStack eval ${c.id} wrong module`);
  for (const term of c.must_not_contain || []) if (JSON.stringify(sc).toLowerCase().includes(term.toLowerCase())) throw new Error(`GovStack eval ${c.id} made a product claim`);
}
if (!JSON.stringify(gmOcc.json.result.structuredContent.evidence_scope_note).includes('Candidate monitor snapshots')) throw new Error('GovStack eval must not read unreviewed candidates');
const agenda = await rpc({ jsonrpc: '2.0', id: 20, method: 'tools/call', params: { name: 'get_research', arguments: { id: 'OCC-RQ-P01' } } }, session);
if (!agenda.json.result.structuredContent?.question) throw new Error('get_research agenda failed');
const publication = await rpc({ jsonrpc: '2.0', id: 21, method: 'tools/call', params: { name: 'get_research', arguments: { id: 'OCC-WP-03' } } }, session);
if (publication.json.result.structuredContent?.id !== 'OCC-WP-03') throw new Error('get_research publication failed');
const pending = await rpc({ jsonrpc: '2.0', id: 22, method: 'tools/call', params: { name: 'get_research', arguments: { id: 'pending-from-source' } } }, session);
if (!pending.json.result.structuredContent?.pending_elements?.length) throw new Error('get_research pending elements failed');
const collection = await rpc({ jsonrpc: '2.0', id: 15, method: 'tools/call', params: { name: 'get_collection_status', arguments: {} } }, session);
if (!collection.json.result.structuredContent?.datasets) throw new Error('collection status missing');
const capabilitySearch = await rpc({ jsonrpc: '2.0', id: 8, method: 'tools/call', params: { name: 'search', arguments: { query: 'policy-based authorization', kind: 'software', limit: 3 } } }, session);
const capabilityHits = JSON.parse(capabilitySearch.json.result.content[0].text);
if (!capabilityHits.some(x => x.record_id === 'software:open-policy-agent')) throw new Error('capability search failed');
const filteredSearch = await rpc({ jsonrpc: '2.0', id: 17, method: 'tools/call', params: { name: 'search', arguments: { query: 'openEHR', kind: 'software', filters: { organization: 'CRS4' }, limit: 10 } } }, session);
const filteredHits = JSON.parse(filteredSearch.json.result.content[0].text);
if (!filteredHits.length || filteredHits.some(x => !['software:openehrtool-v2', 'software:flatehr', 'software:hl7apy'].includes(x.record_id))) throw new Error('search filters failed');
const read = await rpc({ jsonrpc: '2.0', id: 6, method: 'resources/read', params: { uri: 'occ://summary' } }, session);
if (!read.json.result.contents[0].text.includes('Open Care Commons')) throw new Error('resource read failed');
const api = await worker.fetch(new Request('https://example.com/api/search?q=patient%20experience&limit=3'), {}, {});
if (api.status !== 200) throw new Error('api search failed');
const apiJson = await api.json();
if (!apiJson.results?.length) throw new Error('api search returned no results');

const health = await worker.fetch(new Request('https://example.com/health'), {}, {});
if (health.status !== 200) throw new Error('health failed');
const healthJson = await health.json();
if (healthJson.status !== 'ok') throw new Error('health payload failed');

const sseReq = new Request('https://example.com/mcp', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' },
  body: JSON.stringify({ jsonrpc: '2.0', id: 9, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'sse-test', version: '1' } } }),
});
const sseRes = await worker.fetch(sseReq, {}, {});
if (!(sseRes.headers.get('Content-Type') || '').includes('text/event-stream')) throw new Error('SSE response missing');
const sseText = await sseRes.text();
if (!sseText.includes('event: message') || !sseText.includes('occ-knowledge')) throw new Error('SSE payload failed');

const batchRes = await worker.fetch(new Request('https://example.com/mcp', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' },
  body: JSON.stringify([
    { jsonrpc: '2.0', id: 20, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'batch-test', version: '1' } } },
    { jsonrpc: '2.0', id: 21, method: 'tools/list' },
  ]),
}), {}, {});
if ((batchRes.headers.get('Content-Type') || '').includes('text/event-stream')) throw new Error('batch must return JSON');
const batchJson = await batchRes.json();
if (!Array.isArray(batchJson) || batchJson.length !== 2 || !batchJson[1].result?.tools?.length) throw new Error('batch response invalid');

console.log(`MCP smoke test passed: ${tools.json.result.tools.length} tools, technical ${technical.json.result.structuredContent.technologies.length} assertions, ${hits.length} search hits, related ${related.json.result.structuredContent.nodes.length} nodes, API search ${apiJson.results.length}, batch ${batchJson.length} replies.`);
