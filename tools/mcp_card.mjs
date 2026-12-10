#!/usr/bin/env node
/**
 * Generate or verify the MCP discovery card (.well-known/mcp.json).
 *
 * The card is a derived representation of the tool contract in
 * workers/occ-mcp/src/service.js. Run with no argument to write it, or with
 * --check to fail when it is stale (CI uses --check).
 *
 *   node tools/mcp_card.mjs
 *   node tools/mcp_card.mjs --check
 */
import fs from 'node:fs';
import path from 'node:path';
import { PROTOCOL, SERVER, TOOLS, RESOURCES } from '../workers/occ-mcp/src/service.js';

const ROOT = path.resolve(import.meta.dirname, '..');
const CARD = path.join(ROOT, '.well-known', 'mcp.json');
const ENDPOINT = 'https://occ-mcp.mike-gifford.workers.dev/mcp';

export function renderCard() {
  const card = {
    name: 'OCC Knowledge',
    serverInfo: SERVER,
    description: 'A read-only server exposing the Open Care Commons draft’s journeys, research, requirements, gaps, building blocks, software and relationships.',
    url: ENDPOINT,
    transport: { type: 'streamable-http', url: ENDPOINT },
    protocolVersion: PROTOCOL,
    capabilities: {
      tools: true,
      resources: true,
      prompts: false,
    },
    tools: TOOLS.map(t => ({ name: t.name, title: t.title, description: t.description })),
    resources: Object.entries(RESOURCES).map(([uri, r]) => ({ uri, name: r.name, description: r.description })),
    authentication: { type: 'none', description: 'Public, unauthenticated read-only access.' },
  };
  return JSON.stringify(card, null, 2) + '\n';
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(import.meta.filename)) {
  const next = renderCard();
  const check = process.argv.includes('--check');
  const current = fs.existsSync(CARD) ? fs.readFileSync(CARD, 'utf8') : '';
  if (check) {
    if (current !== next) {
      console.error('Discovery card is stale: run node tools/mcp_card.mjs and commit .well-known/mcp.json');
      process.exit(1);
    }
    console.log('Discovery card matches the tool contract.');
  } else {
    fs.writeFileSync(CARD, next);
    console.log(`Wrote ${path.relative(ROOT, CARD)}: ${JSON.parse(next).tools.length} tools, ${JSON.parse(next).resources.length} resources.`);
  }
}
