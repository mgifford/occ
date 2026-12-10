/**
 * Read-only OCC MCP server for Cloudflare Workers.
 * Streamable HTTP at POST /mcp; health at GET /health. No writes, no secrets.
 *
 * The tool contract, resources and result shapes live in `service.js`, which the
 * local stdio host (tools/occ_mcp_host.mjs) imports too. This file is the HTTP
 * transport and cache only. See docs/mcp/contract.md.
 */
import { related as relatedGraph } from '../../../assets/knowledge-search.js';
import {
  BASE, PROTOCOL, SERVER, TOOLS,
  createService, toolResult, toolError, resourceList,
} from './service.js';

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version',
  'Access-Control-Expose-Headers': 'Mcp-Session-Id',
};

const CACHE_TTL_MS = 5 * 60 * 1000;
const cache = new Map();
async function load(name) {
  const key = BASE + 'data/' + name;
  const hit = cache.get(key);
  if (hit && hit.expires > Date.now()) return hit.value;
  const res = await fetch(key, { cf: { cacheTtl: 300, cacheEverything: true } });
  if (!res.ok) throw new Error(`data unavailable: ${name}`);
  const json = await res.json();
  cache.set(key, { value: json, expires: Date.now() + CACHE_TTL_MS });
  return json;
}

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

const service = createService({ load, loadPath, knowledge });

function apiResponse(value, status = 200) {
  return new Response(JSON.stringify(value), { status,
    headers: { ...CORS, 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=300' } });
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
      const args = msg.params?.arguments || {};
      const value = await service.call(msg.params?.name, args);
      return rpcResult(id, toolResult(args, value), session, accept);
    } catch (e) {
      return rpcResult(id, toolError(e), session, accept);
    }
  }
  if (method === 'resources/list') {
    return rpcResult(id, { resources: resourceList() }, session, accept);
  }
  if (method === 'resources/read') {
    try {
      return rpcResult(id, { contents: [{ uri: msg.params?.uri, mimeType: 'application/json', text: await service.resourceText(msg.params?.uri) }] }, session, accept);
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
      const manifest = await service.summary().catch(() => null);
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
      const results = await service.search({ query: q, kind: url.searchParams.get('kind') || undefined,
        limit: url.searchParams.get('limit') || undefined });
      return apiResponse({ query: q, count: results.length, results });
    }
    if (url.pathname === '/api/summary' && request.method === 'GET') {
      return apiResponse(await service.summary());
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
