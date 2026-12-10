#!/usr/bin/env python3
"""Local stdio entrypoint for the OCC MCP server.

This used to be an independent Python implementation of the tools. It drifted away
from the deployed server (13 tools instead of 19, substring search instead of the
shared ranked engine, a broken software-health lookup, and a different
`compare_software` shape). It is now a launcher for the single shared service in
`workers/occ-mcp/src/service.js`, so the local and remote servers cannot disagree
about tools, schemas, resources or semantics.

Requirements: Python 3.9+ and Node.js 20+ on PATH. Nothing is downloaded, written
or sent over the network; the host reads the repository's generated JSON.

Run: python3 tools/occ_mcp.py
Inspector: npx -y @modelcontextprotocol/inspector python3 tools/occ_mcp.py

Contract and parity evidence: docs/mcp/contract.md, tests/mcp/parity_test.mjs.
"""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = ROOT / 'tools' / 'occ_mcp_host.mjs'

def fail(message):
    print(f'occ-mcp local server: {message}', file=sys.stderr, flush=True)
    return 1


def main():
    node = shutil.which('node')
    if node is None:
        return fail('Node.js 20+ is required for the local OCC MCP server '
                    '(the shared tool implementation is JavaScript). '
                    'Use the deployed server for Streamable HTTP, or install Node.js.')
    if not HOST.exists():
        return fail(f'missing {HOST.relative_to(ROOT)}')
    try:
        os.execv(node, [node, str(HOST)])
    except OSError as exc:  # pragma: no cover - exec failure is environmental
        return fail(f'could not start Node.js host: {exc}')


if __name__ == '__main__':
    sys.exit(main())
