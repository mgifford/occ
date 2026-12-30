"""The Worker deploys only when its code changes, so the path filter must list every file it imports."""
import re
import unittest
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = (ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
IMPORT = re.compile(r"""(?:\bfrom\s*|\bimport\s*\(?\s*)['"](\.[^'"]+)['"]""")


def worker_files():
    """index.js and every local file it imports, directly or not."""
    found, queue = set(), [ROOT / "workers/occ-mcp/src/index.js"]
    while queue:
        path = queue.pop().resolve()
        if path not in found:
            found.add(path)
            queue += [path.parent / name for name in IMPORT.findall(path.read_text(encoding="utf-8"))]
    return {str(path.relative_to(ROOT)) for path in found}


class WorkerDeployPaths(unittest.TestCase):
    def test_push_and_pull_request_filters_cover_every_worker_file(self):
        filters = [re.findall(r"- '([^']+)'", block)
                   for block in re.findall(r"^    paths:\n((?:      - .*\n)+)", WORKFLOW, re.M)]
        self.assertEqual(len(filters), 2)
        self.assertEqual(filters[0], filters[1])
        files = worker_files() | {"workers/occ-mcp/wrangler.jsonc", "workers/occ-mcp/package.json"}
        self.assertIn("assets/knowledge-search.js", files)
        wanted = [p for p in filters[0] if not p.startswith("!")]
        excluded = [p[1:] for p in filters[0] if p.startswith("!")]
        for name in sorted(files):
            with self.subTest(file=name):
                self.assertTrue(any(fnmatch(name, p) for p in wanted), "not covered by the deploy path filter")
                self.assertFalse(any(fnmatch(name, p) for p in excluded))
