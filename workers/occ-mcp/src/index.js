/**
 * Read-only OCC MCP server for Cloudflare Workers.
 * Streamable HTTP at POST /mcp; health at GET /health. No writes, no secrets.
 */
import { createSearchEngine, related as relatedGraph } from '../../../assets/knowledge-search.js';

const PROTOCOL = '2025-06-18';
const BASE = 'https://mgifford.github.io/occ/';
const DATA = BASE + 'data/';
const API = BASE + 'api/';
const SERVER = { name: 'occ-knowledge', version: '0.3.0' };
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version',
  'Access-Control-Expose-Headers': 'Mcp-Session-Id',
};

const CACHE_TTL_MS = 5 * 60 * 1000;
const cache = new Map();
async function load(name) {
  const key = DATA + name;
  const hit = cache.get(key);
  if (hit && hit.expires > Date.now()) return hit.value;
  const res = await fetch(key, { cf: { cacheTtl: 300, cacheEverything: true } });
  if (!res.ok) throw new Error(`data unavailable: ${name}`);
  const json = await res.json();
  cache.set(key, { value: json, expires: Date.now() + CACHE_TTL_MS });
  return json;
}

const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
const TOOLS = [
  { name: 'search', title: 'Search OCC knowledge',
    description: 'Search all OCC knowledge collections (journeys, research, blocks, requirements, gaps and software) with ranked lexical matching, synonyms, spelling variants and phrase boosts. Use this first; then use get_* or get_related for detail.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      query: { type: 'string', description: 'Natural-language words or a phrase.' },
      kind: { type: 'string', enum: ['journeys', 'research', 'blocks', 'requirements', 'gaps', 'software'], description: 'Optional collection filter.' },
      limit: { type: 'integer', minimum: 1, maximum: 50, description: 'Maximum results (default 8).' } }, required: ['query'] },
    outputSchema: { type: 'object', properties: { query: { type: 'string' }, count: { type: 'integer' }, results: { type: 'array' } } } },
  { name: 'get_block', title: 'Get building block',
    description: 'Get one OCC building block by id, with purpose, contract, requirements, software and related records.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_software', title: 'Get software record',
    description: 'Get one software record by id, with licence, repositories, limitations, standards, DPG status, Open Health Stack status (OHS, AIC) and health status.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_journey', title: 'Get patient or care journey',
    description: 'Get one design-scenario journey by id, including people, barriers, proposed future, failure handling, accessibility and evidence status.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'list_journeys', title: 'List journeys',
    description: 'List OCC design-scenario journeys. Use get_journey for a full record.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {} } },
  { name: 'get_gap', title: 'Get gap',
    description: 'Get one gap register entry by id, including why it matters, deliverable, proof and affected blocks.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_requirement', title: 'Get requirement',
    description: 'Get one OCC requirement by id, including statement, rationale, verification and block.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_related', title: 'Follow relationships',
    description: 'Traverse typed relationships from a record (journey, research, block, requirement, gap or software) with bounded depth and limit. Explicit and inferred edges are labelled.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      id: { type: 'string', description: 'Record key or global id, e.g. caregiver-delegation or research:caregiver-delegation.' },
      depth: { type: 'integer', minimum: 1, maximum: 3, description: 'Traversal depth (default 1).' },
      limit: { type: 'integer', minimum: 1, maximum: 100, description: 'Maximum nodes (default 20).' } }, required: ['id'] } },
  { name: 'get_evidence', title: 'Get evidence records',
    description: 'Get research evidence for a record or id, preserving findings, limitations, counterevidence, review status and source identifiers.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'list_requirements', title: 'List requirements',
    description: 'List OCC requirements, optionally filtered by block id.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { block_id: { type: 'string' } } } },
  { name: 'list_gaps', title: 'List gaps',
    description: 'List open OCC gaps, optionally filtered by priority.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { priority: { type: 'string' } } } },
  { name: 'get_research', title: 'Get research record',
    description: 'Get one or all patient-experience research records, including limits and review status. Prefer get_evidence when following relationships.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'get_health', title: 'Get software health',
    description: 'Get the GitHub health snapshot for one or all software records. Heuristic, not certification.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { software_id: { type: 'string' } } } },
  { name: 'list_dpg', title: 'List DPG matches',
    description: 'List Digital Public Good registry matches, optionally filtered by status. Not found does not prove non-registration.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { status: { type: 'string', enum: ['registered', 'not-found', 'unknown'] } } } },
  { name: 'get_technical_profile', title: 'Get Technical Profile',
    description: 'Get bounded language, manifest, build and deployment observations for one software record. Not a runtime, security or conformance assessment.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { software_id: { type: 'string' } }, required: ['software_id'] } },
  { name: 'list_technologies', title: 'List detected technologies',
    description: 'List technology identifiers detected in measured Technical Profiles, optionally filtered by category.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { category: { type: 'string' } } } },
  { name: 'find_software_by_technology', title: 'Find software by technology',
    description: 'Find software records whose measured Technical Profile includes a technology id. Absence is not proof of non-use.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      technology: { type: 'string' },
      category: { type: 'string' } }, required: ['technology'] } },
  { name: 'compare_software', title: 'Compare software',
    description: 'Compare two to five software records across licence, health, DPG/OHS status, capabilities and Technical Profile coverage. Does not rank clinical suitability.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      ids: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 5 } }, required: ['ids'] } },
  { name: 'get_collection_status', title: 'Get collection status',
    description: 'Get coverage, snapshot dates and last collection attempt for the health, technical and repository datasets.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {} } },
];
const RESOURCES = {
  'occ://catalogue': { path: 'data/catalogue.json', name: 'OCC catalogue', description: 'Blocks, software, requirements and foundation metadata.', url: BASE + 'data/catalogue.json' },
  'occ://software': { path: 'data/software.json', name: 'Software records', description: 'Software records with licensing, limits and implementations.', url: BASE + 'data/software.json' },
  'occ://requirements': { path: 'data/requirements.json', name: 'Requirements', description: 'OCC requirements and verification expectations.', url: BASE + 'data/requirements.json' },
  'occ://gaps': { path: 'data/gaps.json', name: 'Gap register', description: 'Open OCC gaps and proposed deliverables.', url: BASE + 'data/gaps.json' },
  'occ://research': { path: 'data/research.json', name: 'Patient-experience research', description: 'Research records with findings, limitations and counterevidence.', url: BASE + 'data/research.json' },
  'occ://journeys': { path: 'api/journeys.json', name: 'Journeys', description: 'Design-scenario journeys and their explicit relationships.', url: BASE + 'api/journeys.json' },
  'occ://relationships': { path: 'api/related.json', name: 'Knowledge relationships', description: 'Typed graph nodes and edges, explicit and inferred.', url: BASE + 'api/related.json' },
  'occ://manifest': { path: 'api/summary.json', name: 'Knowledge manifest', description: 'Snapshot, counts, review status and known limitations.', url: BASE + 'api/summary.json' },
  'occ://software-health': { path: 'data/software-health.json', name: 'Health snapshot', description: 'GitHub health signals for software records.', url: BASE + 'data/software-health.json' },
  'occ://ohs-status': { path: 'data/ohs-status.json', name: 'Open Health Stack status', description: 'Software from the Open Health Stack Foundation (OHS) and its AI Commons pillar (AIC), with the foundation tools not in the catalogue.', url: BASE + 'data/ohs-status.json' },
  'occ://dpg-status': { path: 'data/dpg-status.json', name: 'DPG registry status', description: 'Third-party Digital Public Good match status.', url: BASE + 'data/dpg-status.json' },
  'occ://software-technical': { path: 'data/software-technical.json', name: 'Technical Profiles', description: 'Bounded language, manifest, build and deployment observations with provenance.', url: BASE + 'data/software-technical.json' },
  'occ://technologies': { path: 'api/technologies.json', name: 'Technology index', description: 'Detected technology identifiers and the software records that use them.', url: BASE + 'api/technologies.json' },
  'occ://collection-status': { path: 'api/collection-status.json', name: 'Collection status', description: 'Coverage, snapshot dates and last collection attempt for health, technical and repository datasets.', url: BASE + 'api/collection-status.json' },
  'occ://summary': { path: null, name: 'OCC summary', description: 'Counts and foundation summary.', url: BASE + 'api/summary.json' },
};

let engineCache = null;

async function loadPath(path) {
  const key = BASE + path;
  const hit = cache.get(key);
  if (hit && hit.expires > Date.now()) return hit.value;
  const res = await fetch(key, { cf: { cacheTtl: 300, cacheEverything: true } });
  if (!res.ok) throw new Error(`data unavailable: ${path}`);
  const json = await res.json();
  cache.set(key, { value: json, expires: Date.now() + CACHE_TTL_MS });
  return json;
}

async function knowledge() {
  return loadPath('api/knowledge.json');
}

async function engine() {
  const bundle = await knowledge();
  const fingerprint = bundle.manifest?.data_fingerprint || null;
  if (!engineCache || engineCache.fingerprint !== fingerprint) {
    engineCache = { fingerprint, engine: createSearchEngine(bundle) };
  }
  return engineCache.engine;
}

function apiResponse(value, status = 200) {
  return new Response(JSON.stringify(value), { status,
    headers: { ...CORS, 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=300' } });
}

async function summary() {
  try { return await loadPath('api/summary.json'); }
  catch {
    const catalogue = await load('catalogue.json');
    return { name: 'Open Care Commons', url: BASE, manifest: { counts: {
      blocks: catalogue.blocks?.length || 0, software: catalogue.software?.length || 0,
      requirements: catalogue.requirements?.length || 0 } },
      note: 'Independent discussion draft. No conformance, clinical or deployment claim.' };
  }
}

async function search(args) {
  const query = String(args.query || '').trim();
  if (!query) return [];
  return (await engine()).search(query, { kind: args.kind, limit: args.limit });
}

function findDoc(bundle, collection, id) {
  return (bundle.documents || []).find(d => d.collection === collection && d.key === id) || null;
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
    const [health, dpg, ohs, graph] = await Promise.all([load('software-health.json'), load('dpg-status.json'),
      load('ohs-status.json').catch(() => ({ items: [] })), knowledge()]);
    return { software: item,
      health: (health.items || []).find(x => x.software_id === item.id) || null,
      dpg: (dpg.items || []).find(x => x.software_id === item.id) || null,
      ohs: (ohs.items || []).find(x => x.software_id === item.id) || null,
      related: relatedGraph(graph, `software:${item.id}`, { depth: 1, limit: 20 }) };
  }
  if (name === 'get_journey') {
    const item = findDoc(await knowledge(), 'journeys', args.id);
    if (!item) throw new Error('unknown journey id');
    return item;
  }
  if (name === 'list_journeys') {
    return (await knowledge()).documents.filter(d => d.collection === 'journeys');
  }
  if (name === 'get_gap') {
    const item = findDoc(await knowledge(), 'gaps', args.id);
    if (!item) throw new Error('unknown gap id');
    return item;
  }
  if (name === 'get_requirement') {
    const item = findDoc(await knowledge(), 'requirements', args.id);
    if (!item) throw new Error('unknown requirement id');
    return item;
  }
  if (name === 'get_related') {
    const graph = await knowledge();
    const result = relatedGraph(graph, args.id, { depth: args.depth, limit: args.limit });
    if (!result) throw new Error('unknown record id');
    return result;
  }
  if (name === 'get_evidence') {
    const bundle = await knowledge();
    const research = bundle.documents.filter(d => d.collection === 'research');
    if (!args.id) return { records: research, note: 'Research status is not verification of every claim.' };
    if (research.some(d => d.key === args.id || d.id === args.id)) {
      return { records: research.filter(d => d.key === args.id || d.id === args.id), note: 'Review status and limitations travel with the record.' };
    }
    const graph = relatedGraph(bundle, args.id, { depth: 2, limit: 100 });
    if (!graph) throw new Error('unknown record id');
    const ids = new Set(graph.nodes.filter(n => n.collection === 'research').map(n => n.id));
    return { records: research.filter(d => ids.has(d.id)), edges: graph.edges, note: 'Research linked to the requested record; review status and limitations travel with each record.' };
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
  if (name === 'get_technical_profile') {
    const technical = await load('software-technical.json');
    const item = (technical.items || []).find(x => x.software_id === args.software_id);
    if (!item) throw new Error('unknown software id');
    return item;
  }
  if (name === 'list_technologies') {
    const index = await loadPath('api/technologies.json');
    return { technologies: (index.technologies || []).filter(x => !args.category || x.category === args.category) };
  }
  if (name === 'find_software_by_technology') {
    const technology = String(args.technology || '').trim();
    if (!technology) throw new Error('technology is required');
    const [technical, catalogue] = await Promise.all([load('software-technical.json'), load('catalogue.json')]);
    const names = new Map((catalogue.software || []).map(x => [x.id, x.name]));
    const results = (technical.items || []).filter(item => (item.technologies || [])
      .some(t => t.id === technology && (!args.category || t.category === args.category)))
      .map(item => ({ software_id: item.software_id, name: names.get(item.software_id) || item.software_id,
        coverage: item.coverage?.state, matching: (item.technologies || [])
          .filter(t => t.id === technology && (!args.category || t.category === args.category))
          .map(t => ({ category: t.category, technical_role: t.technical_role, evidence: t.evidence })) }));
    return { technology, category: args.category || null, results,
      note: 'Only measured Technical Profiles are searchable; absence is not proof of non-use.' };
  }
  if (name === 'compare_software') {
    const ids = Array.isArray(args.ids) ? [...new Set(args.ids)] : [];
    if (ids.length < 2 || ids.length > 5) throw new Error('ids must contain 2 to 5 software ids');
    const [catalogue, health, technical, dpg, ohs] = await Promise.all([
      load('catalogue.json'), load('software-health.json'), load('software-technical.json'),
      load('dpg-status.json'), load('ohs-status.json').catch(() => ({ items: [] }))]);
    const records = ids.map(id => {
      const software = (catalogue.software || []).find(x => x.id === id);
      if (!software) throw new Error(`unknown software id: ${id}`);
      const h = (health.items || []).find(x => x.software_id === id) || null;
      const profile = (technical.items || []).find(x => x.software_id === id) || null;
      return {
        software_id: id, name: software.name, licence: software.licensing?.classification,
        health: h ? { score: h.score, band: h.band, coverage: h.quality?.coverage,
          freshness: h.freshness, last_attempt: h.last_attempt } : null,
        dpg: (dpg.items || []).find(x => x.software_id === id) || null,
        ohs: (ohs.items || []).find(x => x.software_id === id) || null,
        capabilities: software.capabilities || [],
        technical: profile ? { coverage: profile.coverage,
          languages: (profile.technologies || []).filter(t => t.category === 'language'),
          technologies: (profile.technologies || []).filter(t => t.category !== 'language') } : null,
      };
    });
    return { ids, records, note: 'Comparison only; not a ranking of clinical suitability, security or conformance.' };
  }
  if (name === 'get_collection_status') {
    return loadPath('api/collection-status.json');
  }
  throw new Error(`unknown tool ${name}`);
}

async function resourceText(uri) {
  const entry = RESOURCES[uri];
  if (!entry) throw new Error('unknown resource');
  if (!entry.path) return JSON.stringify(await summary(), null, 2);
  return JSON.stringify(await loadPath(entry.path), null, 2);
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
      const structured = Array.isArray(value)
        ? { query: msg.params?.arguments?.query || null, count: value.length, results: value }
        : value;
      return rpcResult(id, { content: [{ type: 'text', text: JSON.stringify(value, null, 2) }],
        structuredContent: structured, isError: false }, session, accept);
    } catch (e) {
      return rpcResult(id, { content: [{ type: 'text', text: String(e.message || e) }], isError: true }, session, accept);
    }
  }
  if (method === 'resources/list') {
    return rpcResult(id, { resources: Object.entries(RESOURCES).map(([uri, r]) => ({
      uri, name: r.name, description: r.description, mimeType: 'application/json' })) }, session, accept);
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
      const manifest = await summary().catch(() => null);
      return new Response(JSON.stringify({ status: 'ok', service: SERVER, protocol: PROTOCOL,
        knowledge: manifest?.manifest ? { snapshot: manifest.manifest.snapshot,
          data_fingerprint: manifest.manifest.data_fingerprint,
          source_commit: manifest.manifest.source_commit || null,
          counts: manifest.manifest.counts } : null }), {
        headers: { ...CORS, 'Content-Type': 'application/json' },
      });
    }
    if (url.pathname === '/api/search' && request.method === 'GET') {
      const q = url.searchParams.get('q') || '';
      if (!q.trim()) return apiResponse({ error: 'q is required' }, 400);
      const results = await search({ query: q, kind: url.searchParams.get('kind') || undefined,
        limit: url.searchParams.get('limit') || undefined });
      return apiResponse({ query: q, count: results.length, results });
    }
    if (url.pathname === '/api/summary' && request.method === 'GET') {
      return apiResponse(await summary());
    }
    if (url.pathname === '/api/knowledge' && request.method === 'GET') {
      return apiResponse(await knowledge());
    }
    if (url.pathname === '/api/related' && request.method === 'GET') {
      const id = url.searchParams.get('id');
      if (!id) return apiResponse({ error: 'id is required' }, 400);
      const result = relatedGraph(await knowledge(), id, {
        depth: url.searchParams.get('depth') || 1, limit: url.searchParams.get('limit') || 20 });
      return apiResponse(result || { error: 'unknown id' }, result ? 200 : 404);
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
        // Force JSON for batch members: the session-level Accept header may include
        // text/event-stream, and SSE batches cannot be parsed as a JSON array.
        const res = await handleRpc({ ...item, __accept: 'application/json' }, session);
        if (res.status !== 202) replies.push(await res.json());
      }
      if (!replies.length) return new Response(null, { status: 202, headers: { ...CORS, 'Mcp-Session-Id': session } });
      return respond(replies, session, 'application/json');
    }
    return handleRpc({ ...body, __accept: request.headers.get('Accept') || '' }, session);
  },
};
