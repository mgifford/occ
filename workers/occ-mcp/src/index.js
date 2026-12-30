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
  'Access-Control-Expose-Headers': 'Mcp-Session-Id, Retry-After',
};

// Limits. The request rate limit is the RATE_LIMITER binding in wrangler.jsonc.
const MAX_BODY_BYTES = 64 * 1024;
const MAX_BATCH = 10;
const UPSTREAM_TIMEOUT_MS = 8000;
const RETRY_AFTER_SECONDS = 60;

/** The published data could not be read. Its message is safe to show to callers. */
class DataUnavailable extends Error {}

const CACHE_TTL_MS = 5 * 60 * 1000;
const cache = new Map();
async function loadPath(path) {
  const key = BASE + path;
  const hit = cache.get(key);
  if (hit && hit.expires > Date.now()) return hit.value;
  let json;
  try {
    // The timeout also covers reading the body.
    const res = await fetch(key, { cf: { cacheTtl: 300, cacheEverything: true },
      signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS) });
    if (!res.ok) throw new Error(`status ${res.status}`);
    json = await res.json();
  } catch {
    throw new DataUnavailable(`data unavailable: ${path}`);
  }
  cache.set(key, { value: json, expires: Date.now() + CACHE_TTL_MS });
  return json;
}

const load = name => loadPath('data/' + name);

async function knowledge() {
  return loadPath('api/knowledge.json');
}

const service = createService({ load, loadPath, knowledge });

function apiResponse(value, status = 200, extra = {}) {
  return new Response(JSON.stringify(value), { status,
    headers: { ...CORS, 'Content-Type': 'application/json',
      'Cache-Control': status === 200 ? 'public, max-age=300' : 'no-store', ...extra } });
}

/** Read the body as text, but stop at the cap. Content-Length can be missing or wrong. */
async function readBody(request) {
  if (!request.body) return '';
  const reader = request.body.getReader();
  const decoder = new TextDecoder();
  let size = 0;
  let text = '';
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return text + decoder.decode();
    size += value.byteLength;
    if (size > MAX_BODY_BYTES) {
      await reader.cancel();
      return null;
    }
    text += decoder.decode(value, { stream: true });
  }
}

/** True when the caller is within the rate limit. A missing or failing limiter never blocks a request. */
async function withinRateLimit(request, env) {
  if (!env?.RATE_LIMITER) return true;
  try {
    // There are no accounts, so the address is the only caller key. This code does not store or log it.
    const key = request.headers.get('CF-Connecting-IP') || 'unknown';
    return (await env.RATE_LIMITER.limit({ key })).success;
  } catch {
    return true;
  }
}

async function health() {
  const manifest = (await service.summary().catch(() => null))?.manifest;
  // Without a fingerprint the answer is a partial fallback, not the published manifest.
  const ok = Boolean(manifest?.data_fingerprint);
  return new Response(JSON.stringify({ status: ok ? 'ok' : 'degraded', service: SERVER, protocol: PROTOCOL,
    knowledge: ok ? { snapshot: manifest.snapshot, data_fingerprint: manifest.data_fingerprint,
      source_commit: manifest.source_commit || null, counts: manifest.counts } : null }), {
    status: ok ? 200 : 503,
    headers: { ...CORS, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });
}

/** The read-only JSON routes. Returns null when the path is not one of them. */
async function api(url) {
  const param = name => url.searchParams.get(name);
  if (url.pathname === '/api/search') {
    const q = param('q') || '';
    if (!q.trim()) return apiResponse({ error: 'q is required' }, 400);
    const results = await service.search({ query: q, kind: param('kind') || undefined, limit: param('limit') || undefined });
    return apiResponse({ query: q, count: results.length, results });
  }
  if (url.pathname === '/api/summary') return apiResponse(await service.summary());
  if (url.pathname === '/api/knowledge') return apiResponse(await knowledge());
  if (url.pathname === '/api/related') {
    const id = param('id');
    if (!id) return apiResponse({ error: 'id is required' }, 400);
    const result = relatedGraph(await knowledge(), id, { depth: param('depth') || 1, limit: param('limit') || 20 });
    return apiResponse(result || { error: 'unknown id' }, result ? 200 : 404);
  }
  return null;
}

function rpcResult(id, result, session, accept) {
  const payload = { jsonrpc: '2.0', id, result };
  return respond(payload, session, accept);
}
function rpcError(id, code, message, session, accept) {
  return respond({ jsonrpc: '2.0', id, error: { code, message } }, session, accept);
}
/** A request refused before any method runs: always JSON, with a real HTTP error status. */
function rpcRefused(status, code, message, extra = {}) {
  return apiResponse({ jsonrpc: '2.0', id: null, error: { code, message } }, status, extra);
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
      const code = e instanceof DataUnavailable ? -32603 : -32602;
      return rpcError(id, code, String(e.message || e), session, accept);
    }
  }
  if (id === undefined || id === null) return new Response(null, { status: 202, headers: CORS });
  return rpcError(id, -32601, `method not found: ${method}`, session, accept);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (url.pathname === '/health') return health();
    const isMcp = url.pathname.startsWith('/mcp');
    if (!await withinRateLimit(request, env)) {
      const extra = { 'Retry-After': String(RETRY_AFTER_SECONDS) };
      return isMcp ? rpcRefused(429, -32000, 'rate limit exceeded', extra)
        : apiResponse({ error: 'rate limit exceeded' }, 429, extra);
    }
    if (request.method === 'GET') {
      try {
        const response = await api(url);
        if (response) return response;
      } catch (e) {
        return e instanceof DataUnavailable ? apiResponse({ error: e.message }, 503)
          : apiResponse({ error: 'internal error' }, 500);
      }
    }
    if (!isMcp) return new Response('Not found', { status: 404, headers: CORS });
    if (request.method === 'GET') return new Response('Use POST /mcp for Streamable HTTP', { status: 405, headers: { ...CORS, Allow: 'POST' } });
    if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { ...CORS, Allow: 'POST' } });

    const session = request.headers.get('Mcp-Session-Id') || crypto.randomUUID();
    const text = await readBody(request);
    if (text === null) return rpcRefused(413, -32600, `request body is larger than ${MAX_BODY_BYTES} bytes`);
    let body;
    try { body = JSON.parse(text); } catch { return rpcError(null, -32700, 'parse error', session, request.headers.get('Accept') || ''); }

    if (Array.isArray(body)) {
      if (body.length > MAX_BATCH) return rpcRefused(400, -32600, `batch has more than ${MAX_BATCH} messages`);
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
