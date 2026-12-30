// Limits and upstream-failure behaviour of the Worker's HTTP transport.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../..');
const PREFIX = 'https://mgifford.github.io/occ/';
let upstream;       // how the published site behaves in the current test
let signals = [];
let instance = 0;

globalThis.fetch = async (url, init) => {
  signals.push(init?.signal);
  return upstream(String(url).slice(PREFIX.length), init);
};
const published = async file => new Response(fs.readFileSync(path.join(ROOT, file)));
const failing = async () => new Response('unavailable', { status: 503 });

/** A new copy of the Worker, so no data is left in its cache. */
const fresh = async () => (await import(`./src/index.js?copy=${instance += 1}`)).default;
const get = (worker, route, env = {}) => worker.fetch(new Request(`https://example.com${route}`), env);
const post = (worker, body, env = {}) => worker.fetch(new Request('https://example.com/mcp', {
  method: 'POST', body: typeof body === 'string' ? body : JSON.stringify(body) }), env);
const ping = { jsonrpc: '2.0', id: 1, method: 'ping' };
const ROUTES = ['/api/search?q=openEHR', '/api/summary', '/api/knowledge', '/api/related?id=software:ehrbase'];

const tests = {
  async 'health is ok only with published data'() {
    upstream = published;
    const res = await get(await fresh(), '/health');
    assert.equal(res.status, 200);
    const body = await res.json();
    assert.equal(body.status, 'ok');
    assert.ok(body.knowledge.data_fingerprint);
  },
  async 'health is degraded when all data, or only the manifest, is missing'() {
    for (const source of [failing, async file => (file === 'api/summary.json' ? failing() : published(file))]) {
      upstream = source;
      const res = await get(await fresh(), '/health');
      assert.equal(res.status, 503);
      const body = await res.json();
      assert.equal(body.status, 'degraded');
      assert.equal(body.knowledge, null);
    }
  },
  async 'API routes answer an outage with JSON and CORS, and recover'() {
    for (const source of [failing, async () => { throw new TypeError('network'); }, async () => new Response('<html>')]) {
      const worker = await fresh();
      for (const route of ROUTES) {
        upstream = source;
        const res = await get(worker, route);
        assert.equal(res.status, 503, route);
        assert.equal(res.headers.get('Access-Control-Allow-Origin'), '*');
        assert.equal(res.headers.get('Cache-Control'), 'no-store');
        assert.match((await res.json()).error, /^data unavailable: /);
      }
      upstream = published;
      for (const route of ROUTES) assert.equal((await get(worker, route)).status, 200, route);
    }
  },
  async 'MCP reports an outage in band'() {
    upstream = failing;
    const worker = await fresh();
    const call = await (await post(worker, { ...ping, method: 'tools/call', params: { name: 'list_gaps', arguments: {} } })).json();
    assert.equal(call.result.isError, true);
    const read = await (await post(worker, { ...ping, method: 'resources/read', params: { uri: 'occ://gaps' } })).json();
    assert.equal(read.error.code, -32603);
  },
  async 'a slow upstream is stopped after eight seconds'() {
    const real = AbortSignal.timeout;
    let asked;
    AbortSignal.timeout = ms => { asked = ms; return real.call(AbortSignal, 20); };
    // Keeps Node running while the only pending work is an unreferenced timer.
    const keepAlive = setInterval(() => {}, 1000);
    try {
      upstream = (file, init) => new Promise((_, reject) => {
        init.signal.addEventListener('abort', () => reject(init.signal.reason));
      });
      assert.equal((await get(await fresh(), '/api/summary')).status, 503);
      assert.equal(asked, 8000);
    } finally {
      AbortSignal.timeout = real;
      clearInterval(keepAlive);
    }
  },
  async 'a body over 64 KB is refused, with or without Content-Length'() {
    const worker = await fresh();
    const sized = n => JSON.stringify(ping).padEnd(n, ' ');
    assert.equal((await post(worker, sized(64 * 1024))).status, 200);
    const res = await post(worker, sized(64 * 1024 + 1));
    assert.equal(res.status, 413);
    assert.equal((await res.json()).error.code, -32600);
    const stream = new ReadableStream({ start(c) {
      for (let i = 0; i < 9; i += 1) c.enqueue(new Uint8Array(8 * 1024).fill(32));
      c.close();
    } });
    const chunked = new Request('https://example.com/mcp', { method: 'POST', body: stream, duplex: 'half' });
    assert.equal((await worker.fetch(chunked, {})).status, 413);
  },
  async 'a character split between chunks is read correctly'() {
    const bytes = new TextEncoder().encode(JSON.stringify({ ...ping, id: 'é' }));
    const cut = bytes.indexOf(0xc3) + 1;
    const stream = new ReadableStream({ start(c) { c.enqueue(bytes.slice(0, cut)); c.enqueue(bytes.slice(cut)); c.close(); } });
    const res = await (await fresh()).fetch(new Request('https://example.com/mcp', { method: 'POST', body: stream, duplex: 'half' }), {});
    assert.equal((await res.json()).id, 'é');
  },
  async 'a batch over ten messages is refused'() {
    const worker = await fresh();
    assert.equal((await (await post(worker, Array(10).fill(ping))).json()).length, 10);
    assert.equal((await post(worker, Array(11).fill(ping))).status, 400);
  },
  async 'invalid or empty JSON is still a parse error'() {
    for (const body of ['', '{']) assert.equal((await (await post(await fresh(), body)).json()).error.code, -32700);
  },
  async 'the rate limit refuses MCP and API requests, but not health'() {
    upstream = published;
    const worker = await fresh();
    const keys = [];
    const env = { RATE_LIMITER: { limit: async ({ key }) => { keys.push(key); return { success: false }; } } };
    signals = [];
    for (const res of [await post(worker, ping, env), await get(worker, '/api/knowledge', env)]) {
      assert.equal(res.status, 429);
      assert.equal(res.headers.get('Retry-After'), '60');
      assert.equal(res.headers.get('Access-Control-Allow-Origin'), '*');
      assert.ok((await res.json()).error);
    }
    assert.equal(signals.length, 0, 'a refused request must not fetch data');
    assert.equal((await get(worker, '/health', env)).status, 200);
    assert.deepEqual(keys, ['unknown', 'unknown']);
  },
  async 'a missing or failing rate limiter does not block requests'() {
    const worker = await fresh();
    assert.equal((await post(worker, ping, undefined)).status, 200);
    const broken = { RATE_LIMITER: { limit: async () => { throw new Error('down'); } } };
    assert.equal((await post(worker, ping, broken)).status, 200);
  },
};

for (const [name, run] of Object.entries(tests)) {
  try { await run(); } catch (e) { console.error(`FAIL: ${name}`); throw e; }
}
console.log(`Worker limits passed: ${Object.keys(tests).length} tests`);
