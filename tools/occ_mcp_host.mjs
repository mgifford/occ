#!/usr/bin/env node
/**
 * Local stdio host for the OCC knowledge service.
 *
 * Same tool contract, resources and result shapes as the deployed Worker, because
 * both import `workers/occ-mcp/src/service.js`. Reads the repository's generated
 * JSON from disk: no network, no writes, no credentials.
 *
 *   node tools/occ_mcp_host.mjs
 *   python3 tools/occ_mcp.py        # documented entrypoint; execs this file
 *
 * MCP Inspector: npx -y @modelcontextprotocol/inspector python3 tools/occ_mcp.py
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  PROTOCOL, SERVER, TOOLS,
  createService, toolResult, toolError, resourceList,
} from '../workers/occ-mcp/src/service.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

async function readJson(relativePath) {
  const file = path.join(ROOT, relativePath);
  try {
    return JSON.parse(await fs.readFile(file, 'utf8'));
  } catch (e) {
    throw new Error(`data unavailable: ${relativePath} (${e.code || e.message})`);
  }
}

const service = createService({
  load: (name) => readJson(path.join('data', name)),
  loadPath: (relativePath) => readJson(relativePath),
  knowledge: () => readJson('api/knowledge.json'),
});

function write(payload) {
  process.stdout.write(JSON.stringify(payload) + '\n');
}

async function respond(msg) {
  const { id, method } = msg;
  const params = msg.params || {};
  if (method === 'initialize') {
    return { jsonrpc: '2.0', id, result: {
      protocolVersion: PROTOCOL,
      capabilities: { tools: { listChanged: false }, resources: { subscribe: false, listChanged: false } },
      serverInfo: SERVER,
    } };
  }
  if (method === 'notifications/initialized' || method === 'notifications/cancelled') return null;
  if (method === 'ping') return { jsonrpc: '2.0', id, result: {} };
  if (method === 'tools/list') return { jsonrpc: '2.0', id, result: { tools: TOOLS } };
  if (method === 'tools/call') {
    const args = params.arguments || {};
    try {
      return { jsonrpc: '2.0', id, result: toolResult(args, await service.call(params.name, args)) };
    } catch (e) {
      return { jsonrpc: '2.0', id, result: toolError(e) };
    }
  }
  if (method === 'resources/list') {
    return { jsonrpc: '2.0', id, result: { resources: resourceList() } };
  }
  if (method === 'resources/read') {
    try {
      return { jsonrpc: '2.0', id, result: { contents: [
        { uri: params.uri, mimeType: 'application/json', text: await service.resourceText(params.uri) }] } };
    } catch (e) {
      return { jsonrpc: '2.0', id, error: { code: -32602, message: String(e.message || e) } };
    }
  }
  if (id === undefined || id === null) return null;
  return { jsonrpc: '2.0', id, error: { code: -32601, message: `method not found: ${method}` } };
}

async function handleLine(line) {
  const text = line.trim();
  if (!text) return;
  let msg;
  try {
    msg = JSON.parse(text);
  } catch {
    write({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'parse error' } });
    return;
  }
  if (Array.isArray(msg)) {
    const replies = (await Promise.all(msg.map(respond))).filter(Boolean);
    if (replies.length) write(replies);
    return;
  }
  const reply = await respond(msg);
  if (reply) write(reply);
}

// One request at a time: stdio clients may pipeline, but serial handling keeps
// replayable recordings in a stable order and avoids interleaved writes.
let buffer = '';
let queue = Promise.resolve();
function enqueue(line) {
  queue = queue.then(() => handleLine(line)).catch((e) => {
    process.stderr.write(`occ-mcp local host error: ${e?.stack || e}\n`);
    process.exitCode = 1;
  });
}

process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  buffer += chunk;
  let index;
  while ((index = buffer.indexOf('\n')) >= 0) {
    const line = buffer.slice(0, index);
    buffer = buffer.slice(index + 1);
    enqueue(line);
  }
});
process.stdin.on('end', () => {
  if (buffer.trim()) enqueue(buffer);
  queue.then(() => { buffer = ''; });
});
