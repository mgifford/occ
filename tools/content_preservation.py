#!/usr/bin/env python3
"""Observe, compare and approve the preservation baseline.

This module deliberately separates three artefacts:

* ``preservation-baseline.json`` is the reviewed Phase 0 snapshot. Normal
  commands never write it.
* ``preservation-observation.json`` is the current derived observation.
* ``preservation-comparison.json`` and ``.md`` report what changed.

The observation is intentionally a set of content fingerprints and short
excerpts, not a second content source. The HTML, JSON data and source files
remain canonical. Only an explicit, documented approval can promote a new
observation to the baseline.
"""
from __future__ import annotations

import argparse
import copy
import difflib
import hashlib
import html
import json
import posixpath
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    from content_inventory import (
        ROOT,
        SKIP_TEXT_TAGS,
        VOID_TAGS,
        WORD_RE,
        PageParser,
        _resolve_link,
    )
except ImportError:  # pragma: no cover - package-style import from a test
    from tools.content_inventory import (  # type: ignore
        ROOT,
        SKIP_TEXT_TAGS,
        VOID_TAGS,
        WORD_RE,
        PageParser,
        _resolve_link,
    )


OUT = ROOT / "docs" / "content-design"
BASELINE_PATH = OUT / "preservation-baseline.json"
OBSERVATION_PATH = OUT / "preservation-observation.json"
COMPARISON_PATH = OUT / "preservation-comparison.json"
COMPARISON_MD_PATH = OUT / "preservation-comparison.md"
DECISIONS_PATH = OUT / "preservation-review-decisions.json"
BASELINE_HISTORY_DIR = OUT / "preservation-baselines"

SKIP_CONTENT_TAGS = SKIP_TEXT_TAGS | {
    "select", "option", "optgroup", "input", "textarea", "button",
}
BLOCK_TAGS = {
    "h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "summary",
    "figcaption", "dt", "dd", "blockquote", "pre", "label", "legend",
}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
VOLATILE_JSON_FILES = {
    "data/software-health.json",
    "data/software-health-diagnostics.json",
    "data/software-technical.json",
    "data/software-repositories.json",
    "data/dpg-status.json",
    "data/ohs-status.json",
    "api/software-technical.json",
    "api/community-health-v2-preview.json",
    "api/collection-status.json",
}

QUALIFICATION_WORDS = (
    "limitation", "counterevidence", "evidence", "review", "scope", "retrieval",
    "verified", "verify", "assessment", "assess", "result", "acceptance",
    "independen", "assessor", "status", "risk", "assumption", "boundary",
    "gap", "unresolved", "not-demonstrated", "not_demonstrated", "safety",
    "accessib", "licens", "licence", "license", "source", "reference",
    "citation", "provenance", "checked", "authority", "maturity", "lifecycle",
    "readiness", "requirement", "condition", "constraint", "caution", "warning",
    "fallback", "failure", "depend", "outage", "offline", "synthetic", "claim",
)


def _canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_text(value: str) -> str:
    return _sha256_bytes(value.encode("utf-8"))


def _sha256_object(value) -> str:
    return _sha256_text(_canonical(value))


def normalize_text(value: str) -> str:
    """Canonical text for comparison; markup and whitespace changes disappear."""
    return " ".join(
        unicodedata.normalize("NFC", html.unescape(value).replace("\u00a0", " ")).split()
    )


def _word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def _descriptor(value) -> dict:
    """Return a deterministic content descriptor without duplicating the text."""
    if isinstance(value, str):
        text = normalize_text(value)
        return {
            "sha256": _sha256_text(text),
            "words": _word_count(text),
            "excerpt": text[:180],
        }
    text = _canonical(value)
    return {
        "sha256": _sha256_text(text),
        "excerpt": text[:180],
    }


def _is_qualification_path(path: str) -> bool:
    lowered = path.lower()
    return any(word in lowered for word in QUALIFICATION_WORDS)


def _flatten(value, prefix: str):
    """Yield stable dotted/indexed paths and scalar leaves."""
    if isinstance(value, dict):
        if not value:
            yield prefix, value
            return
        for key in sorted(value):
            yield from _flatten(value[key], f"{prefix}.{key}" if prefix else key)
    elif isinstance(value, list):
        if not value:
            yield prefix, value
            return
        for index, item in enumerate(value):
            yield from _flatten(item, f"{prefix}[{index}]")
    else:
        yield prefix, value


def _field_descriptors(value, prefix: str) -> dict:
    return {
        path: _descriptor(leaf)
        for path, leaf in _flatten(value, prefix)
        if path
    }


def _without_excerpt(descriptors: dict) -> dict:
    """Keep structured-field hashes compact; qualifications retain excerpts."""
    return {
        path: {key: value for key, value in descriptor.items() if key != "excerpt"}
        for path, descriptor in descriptors.items()
    }


def _read_text(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def _read_json(root: Path, rel: str, default=None):
    path = root / rel
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


class Element:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag: str, attrs: dict[str, str]):
        self.tag = tag
        self.attrs = attrs
        self.children: list[str | "Element"] = []


class DOMParser(HTMLParser):
    """Small, deterministic element tree for the generated HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Element("#document", {})
        self._stack = [self.root]

    def handle_starttag(self, tag, attrs) -> None:
        tag = tag.lower()
        element = Element(tag, {key: value or "" for key, value in attrs})
        self._stack[-1].children.append(element)
        if tag not in VOID_TAGS:
            self._stack.append(element)

    def handle_startendtag(self, tag, attrs) -> None:
        self.handle_starttag(tag, attrs)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag) -> None:
        tag = tag.lower()
        for index in range(len(self._stack) - 1, 0, -1):
            if self._stack[index].tag == tag:
                del self._stack[index:]
                return

    def handle_data(self, data) -> None:
        if data:
            self._stack[-1].children.append(data)


def parse_dom(markup: str) -> Element:
    parser = DOMParser()
    parser.feed(markup)
    return parser.root


def _classes(element: Element) -> set[str]:
    return set(element.attrs.get("class", "").split())


def _is_skipped(element: Element) -> bool:
    tag = element.tag
    if tag in SKIP_CONTENT_TAGS:
        return True
    if "hidden" in element.attrs:
        return True
    if element.attrs.get("aria-hidden", "").lower() == "true":
        return True
    classes = _classes(element)
    return bool(classes & {"sr-only", "heading-permalink", "skip"})


def _text_content(node) -> str:
    parts: list[str] = []

    def visit(child) -> None:
        if isinstance(child, str):
            parts.append(child)
            return
        if _is_skipped(child):
            return
        if child.tag == "br":
            parts.append(" ")
            return
        for grandchild in child.children:
            visit(grandchild)

    visit(node)
    return normalize_text("".join(parts))


def _first_main(root: Element) -> Element | None:
    if root.tag == "main":
        return root
    for child in root.children:
        if isinstance(child, Element):
            found = _first_main(child)
            if found is not None:
                return found
    return None


def _first_heading_text(element: Element) -> str | None:
    for child in element.children:
        if isinstance(child, Element):
            if child.tag in HEADING_TAGS:
                text = _text_content(child)
                if text:
                    return text
            found = _first_heading_text(child)
            if found:
                return found
    return None


def _descendant_elements(element: Element, tag: str):
    for child in element.children:
        if isinstance(child, Element):
            if child.tag == tag:
                yield child
            yield from _descendant_elements(child, tag)


def _block_record(tag: str, text: str, attrs: dict[str, str] | None = None) -> dict:
    record = {"kind": tag, **_descriptor(text)}
    if attrs and attrs.get("id"):
        record["id"] = attrs["id"]
    return record


def _observe_table(table: Element, page: str, section: dict, ordinal: int) -> dict:
    captions = list(_descendant_elements(table, "caption"))
    caption = _text_content(captions[0]) if captions else ""
    rows = []
    for row in _descendant_elements(table, "tr"):
        cells = []
        for cell in row.children:
            if isinstance(cell, Element) and cell.tag in ("th", "td"):
                cells.append(_text_content(cell))
        if cells:
            digest = _sha256_object(cells)
            rows.append({
                "sha256": digest,
                "cells": cells,
                "words": sum(_word_count(cell) for cell in cells),
                "excerpt": " | ".join(cells)[:180],
            })
    key = table.attrs.get("id") or f"table-{ordinal}"
    return {
        "key": f"{page}#{section['anchor']}::{key}",
        "page": page,
        "section": section["anchor"],
        "caption": caption,
        "caption_sha256": _sha256_text(caption),
        "rows": rows,
    }


def _observe_content(page: str, root: Element):
    """Extract ordered prose blocks, tables, images and links under <main>."""
    main = _first_main(root)
    if main is None:
        return [], [], [], []

    sections: list[dict] = []
    tables: list[dict] = []
    images: list[dict] = []
    links: list[dict] = []
    section_ordinals = {"n": 0}
    page_context = {
        "key": f"{page}#__document",
        "page": page,
        "anchor": "__document",
        "heading": None,
        "blocks": [],
    }
    sections.append(page_context)
    current_page_context = page_context

    def add_section(anchor: str) -> dict:
        section = {
            "key": f"{page}#{anchor}",
            "page": page,
            "anchor": anchor,
            "heading": None,
            "blocks": [],
        }
        sections.append(section)
        return section

    def record_block(context: dict, tag: str, text: str, attrs=None) -> None:
        if not text:
            return
        record = _block_record(tag, text, attrs)
        context["blocks"].append(record)
        if tag in HEADING_TAGS and context.get("heading") is None:
            context["heading"] = text

    def visit(node, context: dict | None, capture_blocks: bool) -> None:
        if isinstance(node, str):
            text = normalize_text(node)
            if text and capture_blocks:
                record_block(context or current_page_context, "text", text)
            return
        if _is_skipped(node):
            return

        tag = node.tag
        if tag == "section":
            anchor = node.attrs.get("id")
            if not anchor:
                section_ordinals["n"] += 1
                anchor = f"__section-{section_ordinals['n']}"
            child_context = add_section(anchor)
            for child in node.children:
                visit(child, child_context, True)
            if child_context["heading"] is None:
                child_context["heading"] = _first_heading_text(node)
            return

        if "pagehead" in _classes(node) and (context is None or context is page_context):
            child_context = add_section("__pagehead")
            for child in node.children:
                visit(child, child_context, True)
            if child_context["heading"] is None:
                child_context["heading"] = _first_heading_text(node)
            return

        if tag == "table":
            if capture_blocks:
                ordinal = 1 + sum(
                    1 for item in tables
                    if item["page"] == page and item["section"] == (context or current_page_context)["anchor"]
                )
                tables.append(_observe_table(node, page, context or current_page_context, ordinal))
            return

        if tag == "img":
            images.append({
                "page": page,
                "section": (context or current_page_context)["anchor"],
                "src": node.attrs.get("src", ""),
                "alt": node.attrs.get("alt"),
            })
            return

        if tag == "a" and node.attrs.get("href"):
            links.append({
                "page": page,
                "section": (context or current_page_context)["anchor"],
                "href": html.unescape(node.attrs["href"]),
                "text": _text_content(node),
            })

        if tag in BLOCK_TAGS and capture_blocks:
            text = _text_content(node)
            record_block(context or current_page_context, tag, text, node.attrs)
            for child in node.children:
                visit(child, context, False)
            return

        for child in node.children:
            visit(child, context, capture_blocks)

    for child in main.children:
        visit(child, None, True)

    # Remove an empty fallback context; pagehead/sections hold the actual content.
    sections = [section for section in sections if section["blocks"] or section is not page_context]
    # Stable image/link identifiers let later comparisons name a changed item.
    image_counts: Counter = Counter()
    for image in images:
        image_counts[(image["page"], image["src"])] += 1
        image["key"] = f"{image['page']}::{image['src']}::{image_counts[(image['page'], image['src'])]}"
    return sections, tables, images, links


def _read_svg_alternatives(root: Path) -> dict:
    result = {}
    for folder in ("assets/illustrations", "assets/diagrams", "assets/journeys"):
        base = root / folder
        if not base.exists():
            continue
        for path in sorted(base.glob("*.svg")):
            rel = path.relative_to(root).as_posix()
            try:
                svg = ET.fromstring(path.read_text(encoding="utf-8"))
            except (ET.ParseError, OSError):
                continue
            ns = "{http://www.w3.org/2000/svg}"

            def local_text(tag: str) -> str:
                values = []
                for child in svg:
                    if child.tag == ns + tag:
                        values.append(normalize_text("".join(child.itertext())))
                return " | ".join(value for value in values if value)

            result[rel] = {
                "title": local_text("title"),
                "desc": local_text("desc"),
                "aria_label": normalize_text(svg.attrib.get("aria-label", "")),
                "role": svg.attrib.get("role", ""),
            }
    return result


def _normalise_resource(page: str, href: str) -> str | None:
    parts = urlsplit(href)
    if parts.scheme or parts.netloc or href.startswith("//") or not parts.path:
        return None
    resolved = _resolve_link(page, href)
    return resolved[0] if resolved else None


def _public_json_paths(root: Path) -> list[str]:
    paths = []
    for pattern in ("api/*.json", "data/*.json", ".well-known/mcp.json"):
        paths.extend(
            path.relative_to(root).as_posix()
            for path in root.glob(pattern)
            if path.is_file()
        )
    return sorted(set(paths))


def _mcp_declarations(root: Path):
    path = root / "workers" / "occ-mcp" / "src" / "service.js"
    if not path.exists():
        return [], {}, {}
    text = path.read_text(encoding="utf-8")
    matches = re.findall(
        r"^\s*'(occ://[^']+)':\s*\{.*?path:\s*(?:'([^']*)'|null)",
        text,
        flags=re.MULTILINE,
    )
    ids = sorted(uri for uri, _ in matches)
    paths = {uri: path for uri, path in matches if path}
    targets = {}
    for uri, rel_path in matches:
        if not rel_path:
            targets[uri] = {"path": None, "sha256": None}
            continue
        target = root / rel_path
        targets[uri] = {
            "path": rel_path,
            "sha256": _sha256_bytes(target.read_bytes()) if target.exists() else None,
        }
    return ids, paths, targets


def _record_source_references(document: dict) -> list[str]:
    values: set[str] = set()
    fields = document.get("fields") or {}

    def visit(value, path: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                visit(child, f"{path}.{key}" if path else key)
        elif isinstance(value, list):
            for child in value:
                visit(child, path)
        elif isinstance(value, str):
            lowered = path.lower()
            if any(word in lowered for word in ("source", "reference", "citation", "doi", "pmid", "pmcid")):
                if value.strip():
                    values.add(normalize_text(value))
            for url in re.findall(r"https?://[^\s<>\"')]+", value):
                values.add(url.rstrip(".,;"))

    visit({key: value for key, value in document.items() if key not in ("fields", "url", "health")})
    visit(fields, "fields")
    return sorted(values)


def _extra_structured_records(root: Path):
    """Canonical records that are not represented in api/knowledge.json."""
    additions: list[tuple[str, dict]] = []

    def add(prefix: str, file_name: str, array_key: str | None, id_key=None):
        data = _read_json(root, file_name)
        if data is None:
            return
        items = data if array_key is None else (data.get(array_key) or [])
        if isinstance(items, dict):
            items = list(items.values())
        for item in items:
            if not isinstance(item, dict):
                continue
            if id_key:
                identifier = item.get(id_key)
            elif "id" in item:
                identifier = item["id"]
            else:
                identifier = None
            if identifier is not None:
                additions.append((f"{prefix}:{identifier}", item))

    add("assessment", "data/assessments.json", "items")
    add("glossary", "data/glossary.json", "entries")
    add("illustration", "data/illustrations.json", None, "file")
    add("journey-illustration", "data/journey-illustrations.json", "items")
    add("who-component", "data/who-dpi-h.json", None)
    add("who-goal", "data/who-dpi-h-goals.json", "goals")
    add("who-review", "data/who-dpi-h-review.json", "items")
    add("who-functional-review", "data/who-dpi-h-review.json", "functional_requirement_reviews")
    add("who-adjudication", "data/who-dpi-h-adjudication.json", "decisions")
    add("who-source", "data/who-dpi-h-sources.json", "sources")
    return additions


def collect_observation(root: Path = ROOT) -> dict:
    """Read the generated site and return the current preservation observation."""
    root = Path(root)
    pages = sorted(
        path.relative_to(root).as_posix()
        for path in list(root.glob("*.html")) + list((root / "journeys").glob("*.html"))
    )
    parsed = {}
    doms = {}
    for page in pages:
        markup = _read_text(root, page)
        parser = PageParser()
        parser.feed(markup)
        parsed[page] = parser
        doms[page] = parse_dom(markup)

    knowledge = _read_json(root, "api/knowledge.json", {}) or {}
    search = _read_json(root, "api/search-index.json", {}) or {}
    openapi = _read_json(root, "api/openapi.json", {}) or {}
    tools = _read_json(root, "api/tools.json", {}) or {}
    documents = knowledge.get("documents") or []
    edges = knowledge.get("edges") or []

    # Actual HTML IDs and the references that point at them are distinct sets.
    fragment_targets = {}
    all_ids = {}
    for page, dom in doms.items():
        ids = []
        for element in (node for node in _iter_elements(dom)):
            if element.attrs.get("id"):
                ids.append(element.attrs["id"])
        all_ids[page] = set(ids)
        fragment_targets[page] = sorted(set(ids))

    fragment_references = []
    fragments_by_page = {page: set() for page in pages}
    for page, parser in parsed.items():
        for href in parser.links:
            resolved = _resolve_link(page, href)
            if resolved:
                target, fragment = resolved
                if target in fragments_by_page and fragment:
                    fragments_by_page[target].add(fragment)
                    fragment_references.append({"source": page, "target": target, "fragment": fragment})
    for document in documents:
        resolved = _resolve_link("index.html", document.get("url", ""))
        if resolved:
            target, fragment = resolved
            if target in fragments_by_page and fragment:
                fragments_by_page[target].add(fragment)
                fragment_references.append({"source": "api/knowledge.json", "target": target, "fragment": fragment})
    broken_fragment_references = sorted({
        f"{reference['source']} -> {reference['target']}#{reference['fragment']}"
        for reference in fragment_references
        if reference["target"] in all_ids
        and reference["fragment"] not in all_ids[reference["target"]]
    })
    # Compatibility name: this is now only the observed actual targets.
    # References live separately above and are never promoted into this mapping.
    exact_fragment_map = {page: sorted(ids) for page, ids in all_ids.items()}

    record_urls = {document["id"]: document.get("url") for document in documents}
    edge_signatures = sorted({
        f"{edge.get('from')}|{edge.get('type')}|{edge.get('to')}"
        for edge in edges
    })
    degree: Counter = Counter()
    for edge in edges:
        degree[edge.get("from")] += 1
        degree[edge.get("to")] += 1

    structured_fields = {}
    qualifications = {}
    source_references = {}
    for document in documents:
        record_id = document["id"]
        record_value = {
            key: value for key, value in document.items()
            if key not in ("fields", "health")
        }
        flattened = _field_descriptors(record_value, "")
        flattened.update(_field_descriptors(document.get("fields") or {}, "fields"))
        structured_fields[record_id] = _without_excerpt(flattened)
        source_references[record_id] = _record_source_references(document)

        q = {}
        for path, value in flattened.items():
            if _is_qualification_path(path) and value.get("sha256"):
                q[path] = value
        if q:
            qualifications[record_id] = q

    for record_id, item in _extra_structured_records(root):
        flattened = _field_descriptors(item, "")
        structured_fields[record_id] = _without_excerpt(flattened)
        source_references[record_id] = _record_source_references(item)
        q = {
            path: value for path, value in flattened.items()
            if _is_qualification_path(path) and value.get("sha256")
        }
        if q:
            qualifications[record_id] = q

    content_sections = []
    tables = []
    images = []
    links = []
    for page in pages:
        sections, page_tables, page_images, page_links = _observe_content(page, doms[page])
        content_sections.extend(sections)
        tables.extend(page_tables)
        images.extend(page_images)
        links.extend(page_links)

    # Files linked from public pages, with their exact byte digests.
    linked_resources = {}
    missing_resources = set()
    for page, parser in parsed.items():
        for href in parser.links:
            target = _normalise_resource(page, href)
            if not target or target in pages:
                continue
            path = root / target
            if path.is_file():
                linked_resources[target] = _sha256_bytes(path.read_bytes())
            elif not path.exists() and "." in Path(target).name:
                missing_resources.add(target)

    public_json_paths = _public_json_paths(root)
    public_json_hashes = {}
    for rel in public_json_paths:
        if rel in VOLATILE_JSON_FILES:
            continue
        path = root / rel
        if path.exists():
            public_json_hashes[rel] = _sha256_bytes(path.read_bytes())

    api_operation_contracts = {}
    for endpoint, methods in sorted((openapi.get("paths") or {}).items()):
        for method, contract in sorted(methods.items()):
            api_operation_contracts[f"{method.upper()} {endpoint}"] = _sha256_object(contract)
    mcp_ids, mcp_paths, mcp_targets = _mcp_declarations(root)

    licensing = {}
    software = _read_json(root, "data/software.json", []) or []
    for item in software:
        license_data = item.get("licensing") or {}
        licensing[item.get("id")] = {
            key: license_data.get(key)
            for key in (
                "classification", "spdx_expression", "licence_url", "applies_to",
                "verified_at", "limitations",
            )
        }

    assessment_results = {}
    assessment_data = _read_json(root, "data/assessments.json", {}) or {}
    for item in assessment_data.get("items") or []:
        assessment_results[item.get("id")] = {
            key: item.get(key)
            for key in (
                "assessment_type", "result", "evidence_type", "assessor",
                "assessment_date", "specifier", "specification",
                "requirement_ids", "limitations", "acceptance_criteria",
                "assessor_independence", "source_report_url",
            )
        }

    contract_files = [
        "workers/occ-mcp/src/service.js",
        ".well-known/mcp.json",
        "api/openapi.json",
        "api/tools.json",
        "assets/knowledge-search.js",
        "assets/search-ui.js",
    ]
    contracts = {
        "files": {
            rel: _sha256_bytes((root / rel).read_bytes())
            for rel in contract_files
            if (root / rel).is_file()
        },
        "search_index": {
            "schema_version": search.get("schema_version"),
            "snapshot": search.get("snapshot"),
            "counts": search.get("counts"),
            "document_count": len(search.get("documents") or []),
        },
    }

    observation = {
        "schema_version": "2.0",
        "artifact": "observation",
        "generated_by": "tools/content_preservation.py",
        "date": (knowledge.get("manifest") or {}).get("snapshot"),
        "knowledge_snapshot": (knowledge.get("manifest") or {}).get("snapshot"),
        "data_fingerprint": (knowledge.get("manifest") or {}).get("data_fingerprint"),
        "html_files": pages,
        "indexable_html_files": (
            sorted(
                path.relative_to(root).as_posix()
                for path in list(root.glob("*.html")) + list((root / "journeys").glob("*.html"))
            )
            if not (root / "sitemap.xml").exists() else None
        ),
        "canonical_urls": {
            page: parsed[page].canonical
            for page in pages if parsed[page].canonical
        },
        "fragments_by_page": exact_fragment_map,
        "fragment_targets_by_page": fragment_targets,
        "fragment_references": sorted(
            fragment_references, key=lambda item: (item["source"], item["target"], item["fragment"])
        ),
        "broken_fragment_references": broken_fragment_references,
        "record_ids": sorted(record_urls),
        "record_urls": dict(sorted(record_urls.items())),
        "search_document_ids": sorted(document.get("id") for document in (search.get("documents") or [])),
        "relationship_edges": edge_signatures,
        "linked_record_ids": sorted(record for record in record_urls if degree.get(record, 0)),
        "qualifications": dict(sorted(qualifications.items())),
        "structured_fields": dict(sorted(structured_fields.items())),
        "licensing": dict(sorted(licensing.items())),
        "assessment_results": dict(sorted(assessment_results.items())),
        "source_references": dict(sorted(source_references.items())),
        "content_sections": content_sections,
        "tables": tables,
        "image_alternatives": images,
        "svg_text_alternatives": _read_svg_alternatives(root),
        "page_links": sorted(
            links, key=lambda item: (item["page"], item["section"], item["href"], item["text"])
        ),
        "linked_resources": dict(sorted(linked_resources.items())),
        "missing_linked_resources": sorted(missing_resources),
        "api_files": public_json_paths,
        "linked_json_files": sorted(
            path for path in linked_resources if path.endswith(".json")
        ),
        "public_json_hashes": dict(sorted(public_json_hashes.items())),
        "openapi_operations": sorted(api_operation_contracts),
        "api_operation_contracts": dict(sorted(api_operation_contracts.items())),
        "mcp_resources": mcp_ids,
        "mcp_resource_paths": mcp_paths,
        "mcp_resource_targets": mcp_targets,
        "mcp_tools": sorted(tool.get("name") for tool in (tools.get("tools") or [])),
        "mcp_tool_contracts": {
            tool.get("name"): _sha256_object(tool)
            for tool in (tools.get("tools") or [])
        },
        "contracts": contracts,
    }
    if (root / "sitemap.xml").exists():
        observation["indexable_html_files"] = sorted(
            match.group(1) or "index.html"
            for match in re.finditer(
                r"<loc>https://mgifford\.github\.io/occ/([^<]*)</loc>",
                _read_text(root, "sitemap.xml"),
            )
        )
    else:
        observation["indexable_html_files"] = [
            page for page in pages if page != "404.html"
        ]
    return observation


def _iter_elements(element: Element):
    for child in element.children:
        if isinstance(child, Element):
            yield child
            yield from _iter_elements(child)


def observation_digest(observation: dict) -> str:
    """Digest of the content payload; artefact identity and commit do not affect it."""
    ignored = {
        "artifact", "baseline_id", "approved_on", "approval_basis",
        "supersedes", "observation_sha256", "approved_by", "review_basis",
    }
    return _sha256_object({key: value for key, value in observation.items() if key not in ignored})


def finalise_observation(observation: dict) -> dict:
    observation = copy.deepcopy(observation)
    observation["artifact"] = "observation"
    observation["observation_sha256"] = observation_digest(observation)
    return observation


def write_json(path: Path, value, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if compact:
        text = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    else:
        text = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    path.write_text(
        text + "\n",
        encoding="utf-8",
    )


def write_observation(root: Path = ROOT, output_dir: Path | None = None):
    """Write the current observation and comparison; never write the baseline."""
    output_dir = Path(output_dir or (Path(root) / "docs" / "content-design"))
    observation = finalise_observation(collect_observation(root))
    write_json(output_dir / "preservation-observation.json", observation, compact=True)
    baseline = load_json(output_dir / "preservation-baseline.json")
    if baseline is not None:
        errors = validate_base_identity(baseline)
        if errors:
            raise ValueError(
                "The approved baseline failed its identity checks: " + "; ".join(errors)
            )
        comparison = compare_observations(baseline, observation)
        write_json(output_dir / "preservation-comparison.json", comparison)
        (output_dir / "preservation-comparison.md").write_text(
            render_comparison_markdown(comparison), encoding="utf-8"
        )
    return observation


def load_json(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _change(change: str, category: str, key: str, **details) -> dict:
    requires_review = details.pop("requires_review", change in {"removed", "modified", "relocated"})
    return {
        "change": change,
        "category": category,
        "key": key,
        "requires_review": requires_review,
        **details,
    }


def _sorted_limit(values, limit=30):
    return sorted(values)[:limit]


def compare_observations(baseline: dict, observation: dict) -> dict:
    """Compare the approved baseline with a current observation.

    The result is a report, not a claim that every change is approved. Use
    ``review_gate`` with an explicit decision record to decide whether a set of
    changes is covered by a reviewed, documented decision.
    """
    changes = []
    base = baseline
    cur = observation

    def add_set(category: str, key: str, baseline_values, current_values, **extra):
        base_values = set(baseline_values or [])
        cur_values = set(current_values or [])
        for value in sorted(base_values - cur_values):
            changes.append(_change("removed", category, f"{key}:{value}", **extra))
        for value in sorted(cur_values - base_values):
            changes.append(_change("added", category, f"{key}:{value}", **extra))

    add_set("page", "html", base.get("html_files"), cur.get("html_files"))
    add_set("indexable-page", "sitemap", base.get("indexable_html_files"), cur.get("indexable_html_files"))
    add_set("record-id", "record", base.get("record_ids"), cur.get("record_ids"))
    add_set("search-record", "search", base.get("search_document_ids"), cur.get("search_document_ids"))
    add_set("relationship", "edge", base.get("relationship_edges"), cur.get("relationship_edges"))
    add_set("linked-record", "degree", base.get("linked_record_ids"), cur.get("linked_record_ids"))
    add_set("api-file", "public-json", base.get("api_files"), cur.get("api_files"))
    add_set("linked-json", "json-link", base.get("linked_json_files"), cur.get("linked_json_files"))
    add_set("openapi-operation", "operation", base.get("openapi_operations"), cur.get("openapi_operations"))
    add_set("mcp-resource", "resource", base.get("mcp_resources"), cur.get("mcp_resources"))
    add_set("mcp-tool", "tool", base.get("mcp_tools"), cur.get("mcp_tools"))
    add_set(
        "fragment-reference", "reference",
        [f"{x['source']} -> {x['target']}#{x['fragment']}" for x in base.get("fragment_references") or []],
        [f"{x['source']} -> {x['target']}#{x['fragment']}" for x in cur.get("fragment_references") or []],
    )
    broken_before = set(_broken_fragment_sources(base))
    broken_after = set(_broken_fragment_sources(cur))
    for reference in sorted(broken_after - broken_before):
        changes.append(_change(
            "added", "broken-fragment-reference", reference,
            requires_review=True,
        ))

    # Actual targets, not references. A reference alone never makes a target.
    for page in sorted(set(base.get("fragment_targets_by_page") or {}) | set(cur.get("fragment_targets_by_page") or {})):
        add_set(
            "anchor", page,
            (base.get("fragment_targets_by_page") or {}).get(page, []),
            (cur.get("fragment_targets_by_page") or {}).get(page, []),
        )
    for page in sorted(set(base.get("canonical_urls") or {}) | set(cur.get("canonical_urls") or {})):
        before = (base.get("canonical_urls") or {}).get(page)
        after = (cur.get("canonical_urls") or {}).get(page)
        if before != after:
            changes.append(_change(
                "modified", "canonical-url", page,
                before=before, after=after,
            ))

    # Record locations and their structured fields.
    for record in sorted(set(base.get("record_urls") or {}) | set(cur.get("record_urls") or {})):
        before = (base.get("record_urls") or {}).get(record)
        after = (cur.get("record_urls") or {}).get(record)
        if before != after:
            changes.append(_change("modified", "record-url", record, before=before, after=after))

    def compare_field_maps(kind: str, baseline_map: dict, current_map: dict, qualification=False):
        for record in sorted(set(baseline_map) | set(current_map)):
            bfields = baseline_map.get(record) or {}
            cfields = current_map.get(record) or {}
            removed = []
            for path in sorted(set(bfields) - set(cfields)):
                if qualification:
                    if not _is_qualification_path(path):
                        continue
                removed.append((path, bfields[path]))
            for path, before in removed:
                changes.append(_change(
                    "removed", kind, f"{record}:{path}", record=record,
                    before=before.get("excerpt"), before_sha256=before.get("sha256"),
                    before_words=before.get("words"),
                ))
            for path in sorted(set(cfields) - set(bfields)):
                if qualification and not _is_qualification_path(path):
                    continue
                after = cfields[path]
                changes.append(_change(
                    "added", kind, f"{record}:{path}", record=record,
                    after=after.get("excerpt"), after_sha256=after.get("sha256"),
                    after_words=after.get("words"),
                ))
            for path in sorted(set(bfields) & set(cfields)):
                if qualification and not _is_qualification_path(path):
                    continue
                before, after = bfields[path], cfields[path]
                if before.get("sha256") != after.get("sha256"):
                    changes.append(_change(
                        "modified", kind, f"{record}:{path}", record=record,
                        before=before.get("excerpt"), after=after.get("excerpt"),
                        before_sha256=before.get("sha256"), after_sha256=after.get("sha256"),
                        before_words=before.get("words"), after_words=after.get("words"),
                    ))

    compare_field_maps("structured-field", base.get("structured_fields") or {}, cur.get("structured_fields") or {})
    compare_field_maps("qualification", base.get("qualifications") or {}, cur.get("qualifications") or {})

    # Licensing is also compared directly because its evidence is substantive.
    for record in sorted(set(base.get("licensing") or {}) | set(cur.get("licensing") or {})):
        before = (base.get("licensing") or {}).get(record)
        after = (cur.get("licensing") or {}).get(record)
        if before != after:
            changes.append(_change(
                "modified", "licensing", record,
                before=before, after=after,
            ))

    for record in sorted(set(base.get("assessment_results") or {}) | set(cur.get("assessment_results") or {})):
        before = (base.get("assessment_results") or {}).get(record)
        after = (cur.get("assessment_results") or {}).get(record)
        if before != after:
            changes.append(_change(
                "modified", "assessment-result", record,
                before=before, after=after,
            ))

    # Source references: removed references are visible and reviewable.
    for record in sorted(set(base.get("source_references") or {}) | set(cur.get("source_references") or {})):
        add_set(
            "source-reference", record,
            (base.get("source_references") or {}).get(record, []),
            (cur.get("source_references") or {}).get(record, []),
            record=record,
        )

    # Prose and section content. Sequence comparison separates edits from moves.
    _compare_content(
        base.get("content_sections") or [],
        cur.get("content_sections") or [],
        changes,
    )
    _compare_tables(base.get("tables") or [], cur.get("tables") or [], changes)
    _compare_visuals(base, cur, changes)
    _compare_resources(base, cur, changes)
    _compare_api_contracts(base, cur, changes)
    _compare_page_links(base, cur, changes)

    # Summaries by category and change class.
    summary = Counter()
    by_category = defaultdict(Counter)
    review = []
    for item in changes:
        summary[item["change"]] += 1
        by_category[item["category"]][item["change"]] += 1
        if item["requires_review"]:
            review.append(item)
    return {
        "schema_version": "2.0",
        "kind": "content-preservation-comparison",
        "generated_by": "tools/content_preservation.py",
        "baseline_id": base.get("baseline_id"),
        "baseline_observation_sha256": observation_digest(base),
        "observation_sha256": observation_digest(cur),
        "summary": {
            "added": summary["added"],
            "removed": summary["removed"],
            "modified": summary["modified"],
            "relocated": summary["relocated"],
            "requires_review": len(review),
            "by_category": {
                category: dict(sorted(counts.items()))
                for category, counts in sorted(by_category.items())
            },
        },
        "changes": changes,
        "requires_review": review,
    }


def _broken_fragment_sources(observation: dict) -> list[str]:
    """Derive broken references from actual targets and current link records."""
    targets = observation.get("fragment_targets_by_page") or {}
    broken = set()
    for reference in observation.get("fragment_references") or []:
        target = reference.get("target")
        fragment = reference.get("fragment")
        if target not in targets or fragment not in set(targets.get(target) or []):
            broken.add(f"{reference.get('source')} -> {target}#{fragment}")
    return sorted(broken)


def _compare_content(baseline_sections, current_sections, changes):
    bmap = {section["key"]: section for section in baseline_sections}
    cmap = {section["key"]: section for section in current_sections}
    removed_units = []
    added_units = []

    for section in baseline_sections:
        key = section["key"]
        if key not in cmap:
            for block in section["blocks"]:
                removed_units.append((section, block))
            changes.append(_change(
                "removed", "section", key,
                before=section.get("heading") or section.get("anchor"),
            ))
        else:
            before_blocks = section["blocks"]
            after_blocks = cmap[key]["blocks"]
            matcher = difflib.SequenceMatcher(
                a=[f"{block['kind']}:{block['sha256']}" for block in before_blocks],
                b=[f"{block['kind']}:{block['sha256']}" for block in after_blocks],
                autojunk=False,
            )
            for tag, i1, i2, j1, j2 in matcher.get_opcodes():
                if tag == "equal":
                    continue
                if tag == "delete":
                    for block in before_blocks[i1:i2]:
                        removed_units.append((section, block))
                elif tag == "insert":
                    for block in after_blocks[j1:j2]:
                        added_units.append((cmap[key], block))
                elif tag == "replace":
                    overlap = min(i2 - i1, j2 - j1)
                    for offset in range(overlap):
                        before = before_blocks[i1 + offset]
                        after = after_blocks[j1 + offset]
                        changes.append(_change(
                            "modified", "prose", f"{key}::{before['kind']}#{i1 + offset}",
                            section=key, kind=before["kind"],
                            before=before.get("excerpt"), after=after.get("excerpt"),
                            before_sha256=before["sha256"], after_sha256=after["sha256"],
                            before_words=before.get("words"), after_words=after.get("words"),
                        ))
                    for block in before_blocks[i1 + overlap:i2]:
                        removed_units.append((section, block))
                    for block in after_blocks[j1 + overlap:j2]:
                        added_units.append((cmap[key], block))
    for section in current_sections:
        if section["key"] not in bmap:
            for block in section["blocks"]:
                added_units.append((section, block))
            changes.append(_change(
                "added", "section", section["key"],
                after=section.get("heading") or section.get("anchor"),
            ))

    # Match exact units that reoccur in a new place as relocations. Duplicates
    # must be matched one-for-one so a repeated sentence is not over-counted.
    available: dict[tuple[str, str], list] = defaultdict(list)
    for section, block in added_units:
        available[(block["kind"], block["sha256"])].append((section, block))
    for section, block in removed_units:
        candidates = available.get((block["kind"], block["sha256"]))
        if candidates:
            dest_section, _ = candidates.pop()
            changes.append(_change(
                "relocated", "prose", f"{section['key']}::{block['kind']}::{block['sha256'][:12]}",
                from_section=section["key"], to_section=dest_section["key"],
                kind=block["kind"], before=block.get("excerpt"),
                sha256=block["sha256"], words=block.get("words"),
            ))
        else:
            changes.append(_change(
                "removed", "prose", f"{section['key']}::{block['kind']}::{block['sha256'][:12]}",
                section=section["key"], kind=block["kind"],
                before=block.get("excerpt"), sha256=block["sha256"],
                words=block.get("words"),
            ))
    for candidates in available.values():
        for section, block in candidates:
            changes.append(_change(
                "added", "prose", f"{section['key']}::{block['kind']}::{block['sha256'][:12]}",
                section=section["key"], kind=block["kind"],
                after=block.get("excerpt"), sha256=block["sha256"],
                words=block.get("words"),
            ))


def _compare_tables(baseline_tables, current_tables, changes):
    bmap = {table["key"]: table for table in baseline_tables}
    cmap = {table["key"]: table for table in current_tables}
    for key in sorted(set(bmap) - set(cmap)):
        changes.append(_change("removed", "table", key, before=bmap[key].get("caption")))
    for key in sorted(set(cmap) - set(bmap)):
        changes.append(_change("added", "table", key, after=cmap[key].get("caption")))
    for key in sorted(set(bmap) & set(cmap)):
        before, after = bmap[key], cmap[key]
        if before.get("caption") != after.get("caption"):
            changes.append(_change(
                "modified", "table-caption", key,
                before=before.get("caption"), after=after.get("caption"),
            ))
        bro = before.get("rows") or []
        cro = after.get("rows") or []
        removed_rows = Counter(row["sha256"] for row in bro) - Counter(row["sha256"] for row in cro)
        added_rows = Counter(row["sha256"] for row in cro) - Counter(row["sha256"] for row in bro)
        for row in bro:
            if removed_rows[row["sha256"]] > 0:
                removed_rows[row["sha256"]] -= 1
                changes.append(_change(
                    "removed", "table-row", f"{key}::{row['sha256'][:12]}",
                    table=key, before=row.get("excerpt"),
                ))
        for row in cro:
            if added_rows[row["sha256"]] > 0:
                added_rows[row["sha256"]] -= 1
                changes.append(_change(
                    "added", "table-row", f"{key}::{row['sha256'][:12]}",
                    table=key, after=row.get("excerpt"),
                ))


def _compare_visuals(baseline, current, changes):
    bimg = {image.get("key"): image for image in baseline.get("image_alternatives") or []}
    cimg = {image.get("key"): image for image in current.get("image_alternatives") or []}
    for key in sorted(set(bimg) - set(cimg)):
        changes.append(_change("removed", "image-alternative", key, before=bimg[key].get("alt")))
    for key in sorted(set(cimg) - set(bimg)):
        changes.append(_change("added", "image-alternative", key, after=cimg[key].get("alt")))
    for key in sorted(set(bimg) & set(cimg)):
        if bimg[key].get("alt") != cimg[key].get("alt"):
            changes.append(_change(
                "modified", "image-alternative", key,
                before=bimg[key].get("alt"), after=cimg[key].get("alt"),
            ))
    bsvg = baseline.get("svg_text_alternatives") or {}
    csvg = current.get("svg_text_alternatives") or {}
    for path in sorted(set(bsvg) | set(csvg)):
        before = bsvg.get(path)
        after = csvg.get(path)
        if before is None:
            changes.append(_change("added", "svg-text-alternative", path))
        elif after is None:
            changes.append(_change(
                "removed", "svg-text-alternative", path,
                before=before.get("title"), before_desc=before.get("desc"),
            ))
        elif before != after:
            changes.append(_change(
                "modified", "svg-text-alternative", path,
                before=before, after=after,
            ))


def _compare_resources(baseline, current, changes):
    bres = baseline.get("linked_resources") or {}
    cres = current.get("linked_resources") or {}
    for path in sorted(set(bres) - set(cres)):
        changes.append(_change("removed", "linked-resource", path))
    for path in sorted(set(cres) - set(bres)):
        changes.append(_change("added", "linked-resource", path))
    for path in sorted(set(bres) & set(cres)):
        if bres[path] != cres[path]:
            changes.append(_change(
                "modified", "linked-resource", path,
                before_sha256=bres[path], after_sha256=cres[path],
            ))
    for path in sorted(set(current.get("missing_linked_resources") or [])):
        changes.append(_change("removed", "missing-linked-resource", path))
    # The byte digests of the public JSON surface cover API resources not
    # necessarily linked from a page as well as licensing/evidence data.
    bjson = baseline.get("public_json_hashes") or {}
    cjson = current.get("public_json_hashes") or {}
    for path in sorted(set(bjson) - set(cjson)):
        changes.append(_change("removed", "public-json-hash", path))
    for path in sorted(set(cjson) - set(bjson)):
        changes.append(_change("added", "public-json-hash", path))
    for path in sorted(set(bjson) & set(cjson)):
        if bjson[path] != cjson[path]:
            changes.append(_change(
                "modified", "public-json-hash", path,
                before_sha256=bjson[path], after_sha256=cjson[path],
            ))


def _compare_api_contracts(baseline, current, changes):
    bops = baseline.get("api_operation_contracts") or {}
    cops = current.get("api_operation_contracts") or {}
    for op in sorted(set(bops) | set(cops)):
        if op not in cops:
            changes.append(_change("removed", "api-contract", op))
        elif op not in bops:
            changes.append(_change("added", "api-contract", op))
        elif bops[op] != cops[op]:
            changes.append(_change("modified", "api-contract", op))
    for uri in sorted(set(baseline.get("mcp_resource_paths") or {}) | set(current.get("mcp_resource_paths") or {})):
        before = (baseline.get("mcp_resource_paths") or {}).get(uri)
        after = (current.get("mcp_resource_paths") or {}).get(uri)
        if before != after:
            changes.append(_change(
                "modified", "mcp-resource-destination", uri,
                before=before, after=after,
            ))
    btools = baseline.get("mcp_tool_contracts") or {}
    ctools = current.get("mcp_tool_contracts") or {}
    for name in sorted(set(btools) | set(ctools)):
        if name not in ctools:
            changes.append(_change("removed", "mcp-tool-contract", name))
        elif name not in btools:
            changes.append(_change("added", "mcp-tool-contract", name))
        elif btools[name] != ctools[name]:
            changes.append(_change("modified", "mcp-tool-contract", name))
    bcontracts = baseline.get("contracts") or {}
    ccontracts = current.get("contracts") or {}
    for path in sorted(set(bcontracts.get("files") or {}) | set(ccontracts.get("files") or {})):
        before = (bcontracts.get("files") or {}).get(path)
        after = (ccontracts.get("files") or {}).get(path)
        if before is None and after is not None:
            changes.append(_change("added", "contract", path))
        elif after is None and before is not None:
            changes.append(_change("removed", "contract", path))
        elif before != after:
            changes.append(_change(
                "modified", "contract", path,
                before_sha256=before, after_sha256=after,
            ))
    if (bcontracts.get("search_index") or {}) != (ccontracts.get("search_index") or {}):
        changes.append(_change(
            "modified", "search-contract", "search-index-metadata",
            before=bcontracts.get("search_index"), after=ccontracts.get("search_index"),
        ))


def _compare_page_links(baseline, current, changes):
    def keyed(links):
        counts = Counter()
        result = {}
        for link in links or []:
            base = (link.get("page"), link.get("section"), link.get("href"), link.get("text"))
            counts[base] += 1
            result[f"{base[0]}::{base[1]}::{counts[base]}: {base[3]} -> {base[2]}"] = link
        return result

    bl = keyed(baseline.get("page_links") or [])
    cl = keyed(current.get("page_links") or [])
    for key in sorted(set(bl) - set(cl)):
        changes.append(_change("removed", "page-link", key, before=bl[key].get("href")))
    for key in sorted(set(cl) - set(bl)):
        changes.append(_change("added", "page-link", key, after=cl[key].get("href")))


def render_comparison_markdown(comparison: dict) -> str:
    summary = comparison.get("summary") or {}
    lines = [
        "# Preservation comparison",
        "",
        f"- Baseline: `{comparison.get('baseline_id')}`",
        f"- Observation: `{comparison.get('observation_sha256')}`",
        f"- Baseline observation digest: `{comparison.get('baseline_observation_sha256')}`",
        "",
        "This is a change report for review, not an automatic statement that the",
        "change was approved. Removals, modifications and relocations need a",
        "review decision; additions do not.",
        "",
        "| Change | Count |",
        "| --- | ---: |",
        f"| Added | {summary.get('added', 0)} |",
        f"| Removed | {summary.get('removed', 0)} |",
        f"| Modified | {summary.get('modified', 0)} |",
        f"| Relocated | {summary.get('relocated', 0)} |",
        f"| Needs review | {summary.get('requires_review', 0)} |",
        "",
        "## By category",
        "",
        "| Category | Added | Removed | Modified | Relocated |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for category, counts in sorted((summary.get("by_category") or {}).items()):
        lines.append(
            f"| {category} | {counts.get('added', 0)} | {counts.get('removed', 0)} | "
            f"{counts.get('modified', 0)} | {counts.get('relocated', 0)} |"
        )
    lines.append("")
    if not comparison.get("changes"):
        lines += ["No content changes detected.", ""]
    else:
        lines += ["## Changes", ""]
        for item in comparison["changes"]:
            extra = ""
            if item.get("before") is not None:
                extra += f" Before: {str(item['before'])[:160]}"
            if item.get("after") is not None:
                extra += f" After: {str(item['after'])[:160]}"
            if item.get("before_words") is not None or item.get("after_words") is not None:
                extra += (
                    f" Words: {item.get('before_words')} → {item.get('after_words')}."
                )
            if item.get("from_section"):
                extra += f" Relocated: {item['from_section']} → {item['to_section']}."
            lines.append(
                f"- **{item['change']} / {item['category']}** — `{item['key']}`.{extra}"
            )
        lines.append("")
    return "\n".join(line.rstrip() for line in lines) + "\n"


def review_gate(comparison: dict, decisions: list[dict] | None) -> dict:
    """Return unreviewed findings after applying explicit decision records."""
    accepted = []
    for decision in decisions or []:
        if decision.get("decision") != "accepted":
            continue
        if (not decision.get("approved_by") or not decision.get("justification")
                or not decision.get("approved_on")):
            continue
        if decision.get("baseline_id") != comparison.get("baseline_id"):
            continue
        if decision.get("observation_sha256") != comparison.get("observation_sha256"):
            continue
        if decision.get("comparison_sha256") and decision["comparison_sha256"] != _sha256_object(comparison):
            continue
        accepted.append(decision)
    covered = bool(accepted)
    unresolved = [] if covered else [
        item for item in comparison.get("requires_review") or []
    ]
    return {
        "accepted_decisions": [decision.get("id") for decision in accepted],
        "unreviewed": unresolved,
        "review_required": bool(unresolved),
    }


def mcp_destination_errors(baseline: dict, current: dict) -> list[str]:
    """Protect MCP destinations without freezing volatile snapshot contents.

    The resource identifier and destination path are contractual. A content
    hash is protected for ordinary content files, but not for declared volatile
    snapshot files (for example software-health data refreshed monthly).
    """
    errors = []
    before_ids = set(baseline.get("mcp_resources") or [])
    after_ids = set(current.get("mcp_resources") or [])
    for uri in sorted(before_ids - after_ids):
        errors.append(f"{uri}: resource identifier removed")
    before_paths = baseline.get("mcp_resource_paths") or {}
    after_paths = current.get("mcp_resource_paths") or {}
    for uri in sorted(set(before_paths) | set(after_paths)):
        if before_paths.get(uri) != after_paths.get(uri):
            errors.append(
                f"{uri}: destination changed from {before_paths.get(uri)!r} "
                f"to {after_paths.get(uri)!r}"
            )
    before_targets = baseline.get("mcp_resource_targets") or {}
    after_targets = current.get("mcp_resource_targets") or {}
    for uri in sorted(set(before_targets) & set(after_targets)):
        path = before_targets[uri].get("path")
        before_hash = before_targets[uri].get("sha256")
        after_hash = after_targets[uri].get("sha256")
        if path not in VOLATILE_JSON_FILES and before_hash != after_hash:
            errors.append(f"{uri}: destination content changed for {path}")
    return errors


def validate_no_unreviewed_changes(comparison: dict, decisions: list[dict] | None = None) -> bool:
    return not review_gate(comparison, decisions)["review_required"]


def validate_base_identity(baseline: dict) -> list[str]:
    errors = []
    if baseline.get("artifact") != "baseline":
        errors.append("artifact is not 'baseline'")
    if not baseline.get("baseline_id"):
        errors.append("baseline_id is missing")
    if not baseline.get("approved_on"):
        errors.append("approved_on is missing")
    if baseline.get("observation_sha256") != observation_digest(baseline):
        errors.append("baseline content digest does not match")
    return errors


def _approved_baseline_snapshot(observation: dict, *, baseline_id: str, previous_id=None,
                                approved_on: str, approved_by: str,
                                justification: str) -> dict:
    snapshot = copy.deepcopy(observation)
    snapshot["schema_version"] = "2.0"
    snapshot["artifact"] = "baseline"
    snapshot["baseline_id"] = baseline_id
    snapshot["approved_on"] = approved_on
    snapshot["approved_by"] = approved_by
    snapshot["approval_basis"] = justification
    snapshot["supersedes"] = previous_id
    snapshot["observation_sha256"] = observation_digest(snapshot)
    return snapshot


def approve_baseline(root: Path = ROOT, approval_path: Path | None = None,
                     output_dir: Path | None = None) -> dict:
    """Promote the current observation only with a complete explicit approval.

    The command is intentionally separate from ``write_observation``. It keeps
    the prior baseline as an archived snapshot and refuses an approval that
    names a different observation.
    """
    root = Path(root)
    output_dir = Path(output_dir or (root / "docs" / "content-design"))
    if approval_path is None or not Path(approval_path).exists():
        raise ValueError("An explicit approval JSON file is required.")
    approval = json.loads(Path(approval_path).read_text(encoding="utf-8"))
    for field in ("baseline_id", "approved_by", "approved_on", "justification"):
        if not str(approval.get(field, "")).strip():
            raise ValueError(f"Approval is missing {field}.")
    if approval.get("decision") not in (None, "approved"):
        raise ValueError("Approval decision must be 'approved'.")
    observation = load_json(output_dir / "preservation-observation.json")
    if observation is None:
        observation = finalise_observation(collect_observation(root))
    current_digest = observation_digest(observation)
    if approval.get("observation_sha256") != current_digest:
        raise ValueError(
            "Approval names a different observation. Regenerate and review again."
        )
    previous = load_json(output_dir / "preservation-baseline.json")
    if previous is not None:
        if approval.get("previous_baseline_id") != previous.get("baseline_id"):
            raise ValueError("Approval does not name the current baseline.")
        errors = validate_base_identity(previous)
        if errors:
            raise ValueError("Current baseline failed identity checks: " + "; ".join(errors))
        history = output_dir / "preservation-baselines"
        history.mkdir(parents=True, exist_ok=True)
        write_json(history / f"{previous['baseline_id']}.json", previous, compact=True)
    new_baseline = _approved_baseline_snapshot(
        observation,
        baseline_id=approval["baseline_id"],
        previous_id=previous.get("baseline_id") if previous else None,
        approved_on=str(approval["approved_on"]),
        approved_by=str(approval["approved_by"]),
        justification=str(approval["justification"]),
    )
    write_json(output_dir / "preservation-baseline.json", new_baseline, compact=True)
    return new_baseline


def validate_redirects(root: Path, redirects: dict[str, str]) -> list[str]:
    """Every declared redirect must be a real, working public HTML redirect."""
    root = Path(root)
    errors = []
    for old, new in sorted(redirects.items()):
        old_path = root / old
        if not old_path.exists():
            errors.append(f"{old}: redirect HTML file does not exist")
            continue
        target = root / new.lstrip("/")
        if not target.is_file():
            errors.append(f"{old}: redirect target {new} does not exist")
            continue
        dom = parse_dom(old_path.read_text(encoding="utf-8"))
        refresh_target = None
        for element in _iter_elements(dom):
            if (element.tag == "meta"
                    and element.attrs.get("http-equiv", "").lower() == "refresh"):
                match = re.search(
                    r"url\s*=\s*[\"']?([^\"';\s>]+)",
                    element.attrs.get("content", ""),
                    re.I,
                )
                if match:
                    refresh_target = match.group(1)
        canonical = None
        for element in _iter_elements(dom):
            if (element.tag == "link"
                    and "canonical" in element.attrs.get("rel", "").lower().split()):
                canonical = element.attrs.get("href")
                break
        new_path = posixpath.normpath(new.lstrip("/"))
        if not refresh_target or not _same_site_target(old, refresh_target, new_path):
            errors.append(f"{old}: no working meta-refresh redirect to {new}")
        if not canonical:
            errors.append(f"{old}: no canonical target for the redirect")
        elif not _same_site_target(old, canonical, new_path):
            errors.append(f"{old}: canonical URL does not point to {new}")
    return errors


def _same_site_target(source_page: str, href: str, expected_path: str) -> bool:
    parts = urlsplit(href)
    if parts.scheme or parts.netloc:
        if not parts.netloc.endswith("mgifford.github.io"):
            return False
        path = unquote(parts.path).lstrip("/")
        if path.startswith("occ/"):
            path = path[len("occ/"):]
    else:
        path = unquote(parts.path).lstrip("/")
        if path.startswith("occ/"):
            path = path[len("occ/"):]
    resolved = posixpath.normpath(
        posixpath.join(posixpath.dirname(source_page), path)
    ) if path else source_page
    return resolved.lstrip("/") == expected_path


def load_decisions(path: Path | None = None) -> list[dict]:
    path = Path(path or DECISIONS_PATH)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return list(data)
    return list(data.get("decisions") or [])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approve-baseline", metavar="APPROVAL_JSON")
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.approve_baseline:
        approve_baseline(root, Path(args.approve_baseline))
        print("Approved baseline updated; prior baseline archived in preservation-baselines/.")
        return 0
    observation = write_observation(root)
    comparison = load_json(root / "docs" / "content-design" / "preservation-comparison.json") or {}
    summary = comparison.get("summary") or {}
    print(
        "Wrote preservation-observation.json and preservation-comparison.*: "
        f"{summary.get('added', 0)} added, {summary.get('removed', 0)} removed, "
        f"{summary.get('modified', 0)} modified, {summary.get('relocated', 0)} relocated."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
