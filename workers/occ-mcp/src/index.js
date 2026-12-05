/**
 * Read-only OCC MCP server for Cloudflare Workers.
 * Streamable HTTP at POST /mcp; health at GET /health. No writes, no secrets.
 */
const PROTOCOL = '2025-06-18';
const BASE = 'https://mgifford.github.io/occ/';
const DATA = BASE + 'data/';
const SERVER = { name: 'occ-knowledge', version: '0.1.0' };
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version',
  'Access-Control-Expose-Headers': 'Mcp-Session-Id',
};

const cache = new Map();
async function load(name) {
  const key = DATA + name;
  if (cache.has(key)) return cache.get(key);
  const res = await fetch(key, { cf: { cacheTtl: 300, cacheEverything: true } });
  if (!res.ok) throw new Error(`data unavailable: ${name}`);
  const json = await res.json();
  cache.set(key, json);
  return json;
}

const TOOLS = [
  { name: 'search', description: 'Search OCC blocks, software, requirements, gaps and research. Use for discovery, then call a get_* tool for detail.',
    inputSchema: { type: 'object', properties: { query: { type: 'string' }, kind: { type: 'string', enum: ['blocks', 'software', 'requirements', 'gaps', 'research'] }, limit: { type: 'integer', minimum: 1, maximum: 25 } }, required: ['query'] } },
  { name: 'get_block', description: 'Get one OCC building block by id, with purpose, contract, requirements and software.',
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_software', description: 'Get one software record by id, with licence, repositories, limitations, DPG and health status.',
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'list_requirements', description: 'List requirements, optionally filtered by block id.',
    inputSchema: { type: 'object', properties: { block_id: { type: 'string' } } } },
  { name: 'list_gaps', description: 'List open gaps, optionally filtered by priority.',
    inputSchema: { type: 'object', properties: { priority: { type: 'string' } } } },
  { name: 'get_research', description: 'Get one or all patient-experience research records, including limits and review status.',
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'get_health', description: 'Get the open-source health snapshot, optionally for one software id. Heuristic, not certification.',
    inputSchema: { type: 'object', properties: { software_id: { type: 'string' } } } },
  { name: 'list_dpg', description: 'List DPG registry matches, optionally filtered by status. Not found does not prove non-registration.',
    inputSchema: { type: 'object', properties: { status: { type: 'string', enum: ['registered', 'not-found', 'unknown'] } } } },
];

const RESOURCES = {
  'occ://catalogue': ['catalogue.json', 'OCC catalogue'],
  'occ://software': ['software.json', 'Software records'],
  'occ://requirements': ['requirements.json', 'Requirements'],
  'occ://gaps': ['gaps.json', 'Gap register'],
  'occ://research': ['research.json', 'Patient-experience research'],
  'occ://software-health': ['software-health.json', 'Health snapshot'],
  'occ://dpg-status': ['dpg-status.json', 'DPG registry status'],
  'occ://summary': [null, 'OCC summary'],
};

async function summary() {
  const catalogue = await load('catalogue.json');
  return {
    name: 'Open Care Commons',
    url: BASE,
    counts: { blocks: catalogue.blocks?.length || 0, software: catalogue.software?.length || 0, requirements: catalogue.requirements?.length || 0 },
    foundation: 'openEHR clinical record; FHIR exchange; SNOMED CT terminology',
    note: 'Independent discussion draft. No conformance, clinical or deployment claim.',
  };
}

async function flatten() {
  const [catalogue, gaps, research] = await Promise.all([load('catalogue.json'), load('gaps.json'), load('research.json')]);
  const out = [];
  for (const b of catalogue.blocks || []) out.push(['blocks', b.id, b.name, b.purpose || '']);
  for (const s of catalogue.software || []) out.push(['software', s.id, s.name, s.summary || '']);
  for (const r of catalogue.requirements || []) out.push(['requirements', r.id, r.id, r.statement || '']);
  for (const g of gaps.items || []) out.push(['gaps', g.id, g.name, g.why || '']);
  for (const r of research.items || []) out.push(['research', r.id, r.title, (r.findings || []).join(' ')]);
  return out;
}

async function search(args) {
  const q = String(args.query || '').trim().toLowerCase();
  if (!q) return [];
  const limit = Math.min(Number(args.limit) || 8, 25);
  const rows = await flatten();
  return rows
    .filter(([kind, id, title, text]) => (!args.kind || kind === args.kind) && `${id} ${title} ${text}`.toLowerCase().includes(q))
    .map(([kind, id, title, text]) => ({ collection: kind, id, title, snippet: String(text).slice(0, 220) }))
    .slice(0, limit);
}

async function call(name, args = {}) {
  if (name === 'search') return search(args);
  if (name === 'get_block') {
    const c = await load('catalogue.json');
    const item = (c.blocks || []).find(x => x.id === args.id);
    if (!item) throw new Error('unknown block id');
    return item;
  }
  if (name === 'get_software') {
    const c = await load('catalogue.json');
    const item = (c.software || []).find(x => x.id === args.id);
    if (!item) throw new Error('unknown software id');
    const [health, dpg] = await Promise.all([load('software-health.json'), load('dpg-status.json')]);
    return { software: item,
      health: (health.items || []).find(x => x.software_id === item.id) || null,
      dpg: (dpg.items || []).find(x => x.software_id === item.id) || null };
  }
  if (name === 'list_requirements') {
    const c = await load('catalogue.json');
    return (c.requirements || []).filter(r => !args.block_id || r.block_id === args.block_id);
  }
  if (name === 'list_gaps') {
    const g = await load('gaps.json');
    return (g.items || []).filter(x => !args.priority || x.priority === args.priority);
  }
  if (name === 'get_research') {
    const r = await load('research.json');
    return args.id ? (r.items || []).find(x => x.id === args.id) || null : r.items || [];
  }
  if (name === 'get_health') {
    const h = await load('software-health.json');
    return args.software_id ? (h.items || []).find(x => x.software_id === args.software_id) || null : h.items || [];
  }
  if (name === 'list_dpg') {
    const d = await load('dpg-status.json');
    return (d.items || []).filter(x => !args.status || x.status === args.status);
  }
  throw new Error(`unknown tool ${name}`);
}

async function resourceText(uri) {
  if (uri === 'occ://summary') return JSON.stringify(await summary(), null, 2);
  const entry = RESOURCES[uri];
  if (!entry || !entry[0]) throw new Error('unknown resource');
  return JSON.stringify(await load(entry[0]), null, 2);
}

function rpcResult(id, result, session, accept) {
  const payload = { jsonrpc: '2.0', id, result };
  return respond(payload, session, accept);
}
function rpcError(id, code, message, session, accept) {
  return respond({ jsonrpc: '2.0', id, error: { code, message } }, session, accept);
}
function respond(payload, session, accept) {
  const headers = { ...CORS, 'Content-Type': 'application/json', 'Mcp-Session-Id': session };
  if ((accept || '').includes('text/event-stream')) {
    return new Response(`event: message\ndata: ${JSON.stringify(payload)}\n\n`, {
      headers: { ...CORS, 'Content-Type': 'text/event-stream', 'Mcp-Session-Id': session, 'Cache-Control': 'no-store' },
    });
  }
  return new Response(JSON.stringify(payload), { headers });
}

async function handleRpc(msg, session) {
  const accept = msg.__accept || '';
  const { id, method } = msg;
  if (method === 'initialize') {
    return rpcResult(id, {
      protocolVersion: PROTOCOL,
      capabilities: { tools: { listChanged: false }, resources: { subscribe: false, listChanged: false } },
      serverInfo: SERVER,
    }, session, accept);
  }
  if (method === 'notifications/initialized') return new Response(null, { status: 202, headers: { ...CORS, 'Mcp-Session-Id': session } });
  if (method === 'ping') return rpcResult(id, {}, session, accept);
  if (method === 'tools/list') return rpcResult(id, { tools: TOOLS }, session, accept);
  if (method === 'tools/call') {
    try {
      const value = await call(msg.params?.name, msg.params?.arguments || {});
      return rpcResult(id, { content: [{ type: 'text', text: JSON.stringify(value, null, 2) }], isError: false }, session, accept);
    } catch (e) {
      return rpcResult(id, { content: [{ type: 'text', text: String(e.message || e) }], isError: true }, session, accept);
    }
  }
  if (method === 'resources/list') {
    return rpcResult(id, { resources: Object.entries(RESOURCES).map(([uri, [, name]]) => ({ uri, name, mimeType: 'application/json' })) }, session, accept);
  }
  if (method === 'resources/read') {
    try {
      return rpcResult(id, { contents: [{ uri: msg.params?.uri, mimeType: 'application/json', text: await resourceText(msg.params?.uri) }] }, session, accept);
    } catch (e) {
      return rpcError(id, -32602, String(e.message || e), session, accept);
    }
  }
  if (id === undefined || id === null) return new Response(null, { status: 202, headers: CORS });
  return rpcError(id, -32601, `method not found: ${method}`, session, accept);
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (url.pathname === '/health') {
      return new Response(JSON.stringify({ status: 'ok', service: SERVER, protocol: PROTOCOL }), {
        headers: { ...CORS, 'Content-Type': 'application/json' },
      });
    }
    if (!url.pathname.startsWith('/mcp')) return new Response('Not found', { status: 404, headers: CORS });
    if (request.method === 'GET') return new Response('Use POST /mcp for Streamable HTTP', { status: 405, headers: { ...CORS, Allow: 'POST' } });
    if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { ...CORS, Allow: 'POST' } });

    const session = request.headers.get('Mcp-Session-Id') || crypto.randomUUID();
    let body;
    try { body = await request.json(); } catch { return rpcError(null, -32700, 'parse error', session, request.headers.get('Accept') || ''); }

    if (Array.isArray(body)) {
      const replies = [];
      for (const item of body) {
        const res = await handleRpc({ ...item, __accept: request.headers.get('Accept') || '' }, session);
        if (res.status !== 202) replies.push(await res.json());
      }
      if (!replies.length) return new Response(null, { status: 202, headers: { ...CORS, 'Mcp-Session-Id': session } });
      return respond(replies, session, request.headers.get('Accept') || '');
    }
    return handleRpc({ ...body, __accept: request.headers.get('Accept') || '' }, session);
  },
};
