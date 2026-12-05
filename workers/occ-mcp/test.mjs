import worker from './src/index.js';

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
if (tools.json.result.tools.length < 6) throw new Error('tools/list failed');
const search = await rpc({ jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'search', arguments: { query: 'openEHR', limit: 3 } } }, session);
const hits = JSON.parse(search.json.result.content[0].text);
if (!hits.length) throw new Error('search returned no results');
const read = await rpc({ jsonrpc: '2.0', id: 4, method: 'resources/read', params: { uri: 'occ://summary' } }, session);
if (!read.json.result.contents[0].text.includes('Open Care Commons')) throw new Error('resource read failed');
console.log(`MCP smoke test passed: ${tools.json.result.tools.length} tools, ${hits.length} search hits, session ${session.slice(0, 8)}.`);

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

console.log('MCP SSE and health checks passed.');
