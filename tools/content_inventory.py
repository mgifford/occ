#!/usr/bin/env python3
"""Build the Phase 0 content inventory and preservation manifest.

The inventory is a derived snapshot, not a content database. Edit the canonical
sources under ``data/``, ``tools/build.py`` and the templates, then rebuild.
This command only reads the generated site and public interfaces.

Run from the repository root:

    python3 tools/content_inventory.py

The output files are:

* docs/content-design/content-inventory.json
* docs/content-design/preservation-manifest.json

The preservation manifest is a deliberate freeze of the public content at a
point in time. When a reviewed change intentionally removes or renames
something, update the manifest in the same pull request and explain why in the
handover. The regression tests intentionally fail on unapproved removals.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "content-design"
SITE = "https://mgifford.github.io/occ/"

WORD_RE = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*", re.UNICODE)
SKIP_TEXT_TAGS = {"script", "style", "noscript", "template", "svg", "math"}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}
NON_CONTENT_ANCHOR_TAGS = {
    "script", "style", "select", "option", "optgroup", "input", "button",
    "form", "textarea", "label",
}


def _reading(rel_path: str) -> str:
    return (ROOT / rel_path).read_text(encoding="utf-8")


def _json(rel_path: str):
    return json.loads(_reading(rel_path))


def _git_commit() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


class PageParser(HTMLParser):
    """Read the generated static HTML without a browser or a third-party parser."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.canonical = None
        self.h1: list[str] = []
        self.h2: list[str] = []
        self.heading = None
        self._heading_parts: list[str] = []
        self.links: list[str] = []
        self.ids: list[tuple[str, str]] = []
        self._stack: list[tuple[str, bool, bool, bool, bool]] = []
        self._main_depth = 0
        self._skip_depth = 0
        self._hidden_depth = 0
        self._details_depth = 0
        self.words = 0
        self.details_words = 0

    @staticmethod
    def _attr_map(attrs) -> dict[str, str]:
        return {key: (value or "") for key, value in attrs}

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        data = self._attr_map(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "link" and "canonical" in data.get("rel", "").split():
            self.canonical = data.get("href")
        if "href" in data:
            self.links.append(data["href"])
        in_main = self._main_depth > 0
        if tag == "main":
            self._main_depth += 1
            in_main = True
        if in_main and data.get("id"):
            self.ids.append((tag, data["id"]))
        if in_main and tag in ("h1", "h2"):
            self.heading = tag
            self._heading_parts = []
        if in_main and tag == "br" and self.heading:
            self._heading_parts.append(" ")
        skip = tag in SKIP_TEXT_TAGS
        hidden = "hidden" in data or data.get("aria-hidden", "").lower() == "true"
        details = tag == "details"
        if in_main:
            self._skip_depth += int(skip)
            self._hidden_depth += int(hidden)
            self._details_depth += int(details)
        if tag not in VOID_TAGS:
            self._stack.append((tag, skip, hidden, details, tag == "main"))

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        if self.heading == tag:
            text = " ".join("".join(self._heading_parts).split())
            (self.h1 if tag == "h1" else self.h2).append(text)
            self.heading = None
            self._heading_parts = []
        for index in range(len(self._stack) - 1, -1, -1):
            if self._stack[index][0] == tag:
                for _, skip, hidden, details, main in self._stack[index:]:
                    if skip:
                        self._skip_depth = max(0, self._skip_depth - 1)
                    if hidden:
                        self._hidden_depth = max(0, self._hidden_depth - 1)
                    if details:
                        self._details_depth = max(0, self._details_depth - 1)
                    if main:
                        self._main_depth = max(0, self._main_depth - 1)
                del self._stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self.heading:
            self._heading_parts.append(data)
        if self._main_depth and not self._skip_depth and not self._hidden_depth:
            count = len(WORD_RE.findall(data))
            self.words += count
            if self._details_depth:
                self.details_words += count


def _resolve_link(page: str, href: str) -> tuple[str, str] | None:
    """Return a repository-relative page path and fragment for an internal link."""
    parts = urlsplit(href)
    if parts.scheme or parts.netloc or href.startswith("//"):
        return None
    path = unquote(parts.path)
    if not path:
        target = page
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
        if path.endswith("/"):
            target = posixpath.join(target, "index.html")
    return target, unquote(parts.fragment)


def _all_html_pages() -> list[str]:
    return sorted(
        path.relative_to(ROOT).as_posix()
        for path in list(ROOT.glob("*.html")) + list((ROOT / "journeys").glob("*.html"))
    )


def _sitemap_pages() -> list[str]:
    return sorted(
        match.group(1) or "index.html"
        for match in re.finditer(
            r"<loc>https://mgifford\.github\.io/occ/([^<]*)</loc>",
            _reading("sitemap.xml"),
        )
    )


JOURNEY_AUDIENCES = [
    "patients-and-caregivers",
    "healthcare-professionals",
    "clinic-and-hospital-leaders",
]

ALL_AUDIENCES = [
    "patients-and-caregivers",
    "healthcare-professionals",
    "clinic-and-hospital-leaders",
    "technical-architects",
    "procurement-professionals",
    "researchers-and-maintainers",
]

PAGE_METADATA: dict[str, dict] = {
    "index.html": {
        "content_type": "overview",
        "audiences": ALL_AUDIENCES,
        "primary_purpose": "Introduce the care problem, the OCC proposition and the main ways to explore it.",
        "canonical_sources": ["tools/build.py", "data/glossary.json", "data/illustrations.json"],
        "navigation_location": "Primary navigation: Vision",
        "related_pages": ["journeys.html", "adoption.html", "architecture.html", "assurance.html", "search.html"],
        "evidence_qualifications": [
            "Independent discussion draft v0.3; no endorsement, certification or live clinical service is claimed.",
            "Standards and reference implementations are documented; OCC has executed only limited synthetic checks.",
        ],
    },
    "journeys.html": {
        "content_type": "overview",
        "audiences": [
            "patients-and-caregivers", "healthcare-professionals",
            "clinic-and-hospital-leaders", "researchers-and-maintainers",
        ],
        "primary_purpose": "Show how care becomes fragmented and how OCC's proposed model could improve specific journeys.",
        "canonical_sources": [
            "tools/build.py", "data/journeys.json", "data/journey-illustrations.json",
            "data/glossary.json",
        ],
        "navigation_location": "Primary navigation: Journeys",
        "related_pages": ["journeys/community-clinic.html", "architecture.html", "adoption.html", "assurance.html"],
        "evidence_qualifications": [
            "Design scenarios and illustrations, not validated clinical workflows or completed user research.",
            "Each journey carries its own evidence status and limits.",
        ],
    },
    "adoption.html": {
        "content_type": "implementation-guide",
        "audiences": [
            "clinic-and-hospital-leaders", "technical-architects",
            "procurement-professionals", "healthcare-professionals",
        ],
        "primary_purpose": "Help institutions choose a bounded, incremental adoption entry point and plan transition alongside existing systems.",
        "canonical_sources": [
            "tools/build.py", "data/transitions.json", "data/governance.json",
            "data/glossary.json",
        ],
        "navigation_location": "Primary navigation: Adoption",
        "related_pages": ["architecture.html", "sandbox.html", "assurance.html", "gaps.html", "journeys.html"],
        "evidence_qualifications": [
            "Transition guidance is a proposed adaptation, not a clinically validated strategy.",
            "Examples, costs and procurement packages require local clinical, legal and technical review.",
        ],
    },
    "architecture.html": {
        "content_type": "reference",
        "audiences": [
            "technical-architects", "healthcare-professionals",
            "clinic-and-hospital-leaders", "researchers-and-maintainers",
        ],
        "primary_purpose": "Explain the openEHR clinical foundation, FHIR and terminology roles, federation, authorization, modeling and AI boundaries.",
        "canonical_sources": [
            "tools/build.py", "data/governance.json", "data/glossary.json",
            "data/illustrations.json",
        ],
        "navigation_location": "Primary navigation: Architecture",
        "related_pages": ["adoption.html", "who-dpi-h.html", "building-blocks.html", "assurance.html"],
        "evidence_qualifications": [
            "The architecture is an independent proposal; openEHR is required and is not presented as a selectable alternative.",
            "Standards summaries and proposed mappings are not conformance evidence.",
        ],
    },
    "who-dpi-h.html": {
        "content_type": "reference",
        "audiences": [
            "clinic-and-hospital-leaders", "technical-architects",
            "researchers-and-maintainers",
        ],
        "primary_purpose": "Explain OCC's independent alignment with the WHO/ITU DPI-H Draft V1.0 goals and components.",
        "canonical_sources": [
            "tools/build.py", "data/who-dpi-h.json", "data/who-dpi-h-goals.json",
            "data/who-dpi-h-review.json", "data/who-dpi-h-sources.json",
            "data/who-dpi-h-adjudication.json",
        ],
        "navigation_location": "Primary navigation: WHO DPI-H alignment",
        "related_pages": ["architecture.html", "building-blocks.html", "gaps.html", "research.html"],
        "evidence_qualifications": [
            "Independent interpretation of WHO/ITU DPI-H Draft V1.0; no WHO endorsement, adoption or conformance is claimed.",
            "Component mappings are candidate interpretations; Appendix C remains substantially unreviewed.",
        ],
    },
    "research.html": {
        "content_type": "reference",
        "audiences": ["researchers-and-maintainers", "clinic-and-hospital-leaders"],
        "primary_purpose": "Expose the proposed research agenda, working papers, methods, references and correction routes.",
        "canonical_sources": [
            "tools/build.py", "data/research.json", "data/research-programme.json",
            "data/governance.json",
        ],
        "navigation_location": "Primary navigation: Research",
        "related_pages": ["gaps.html", "assurance.html", "software.html", "architecture.html"],
        "evidence_qualifications": [
            "A proposed research agenda and reference register, not a results register, systematic review or peer-reviewed venue.",
            "Source access, interpretation review, evidence limits and any recorded assistance remain separate.",
        ],
    },
    "building-blocks.html": {
        "content_type": "directory",
        "audiences": [
            "technical-architects", "procurement-professionals",
            "researchers-and-maintainers",
        ],
        "primary_purpose": "Map capabilities, requirements, standards, WHO DPI-H components and candidate software.",
        "canonical_sources": [
            "tools/build.py", "data/blocks.json", "data/requirements.json",
            "data/software.json", "data/who-dpi-h.json",
        ],
        "navigation_location": "Primary navigation: Building blocks",
        "related_pages": ["requirements.html", "software.html", "who-dpi-h.html", "architecture.html"],
        "evidence_qualifications": [
            "Mappings and coverage are proposed or documented, not verified equivalence or conformance.",
            "Candidate software is not a procurement recommendation or clinical assurance.",
        ],
    },
    "software.html": {
        "content_type": "directory",
        "audiences": [
            "technical-architects", "procurement-professionals",
            "researchers-and-maintainers", "clinic-and-hospital-leaders",
        ],
        "primary_purpose": "Search, compare and classify candidate software, its licensing, capabilities, limits and evidence status.",
        "canonical_sources": [
            "tools/build.py", "data/software.json", "data/software-health.json",
            "data/software-technical.json", "data/software-repositories.json",
            "data/dpg-status.json", "data/ohs-status.json", "data/organizations.json",
        ],
        "navigation_location": "Primary navigation: Software",
        "related_pages": ["organizations.html", "building-blocks.html", "assurance.html", "gaps.html"],
        "evidence_qualifications": [
            "Licensing classification is not clinical fitness; Community Health labels are heuristics.",
            "Most records remain review-pending and no formal OCC assessment has been executed.",
        ],
    },
    "organizations.html": {
        "content_type": "directory",
        "audiences": ["procurement-professionals", "researchers-and-maintainers", "technical-architects"],
        "primary_purpose": "Show who maintains the catalogued software and where recorded ecosystem concentration exists.",
        "canonical_sources": [
            "tools/build.py", "data/organizations.json", "data/software.json",
            "data/software-repositories.json",
        ],
        "navigation_location": "Primary navigation: Organizations",
        "related_pages": ["software.html", "building-blocks.html", "gaps.html"],
        "evidence_qualifications": [
            "Organization and concentration findings describe the current records; they are not procurement recommendations.",
        ],
    },
    "sandbox.html": {
        "content_type": "experiment",
        "audiences": [
            "technical-architects", "clinic-and-hospital-leaders",
            "researchers-and-maintainers",
        ],
        "primary_purpose": "Illustrate proposed substitutions, test planning and bounded synthetic experiments without connecting clinical systems.",
        "canonical_sources": [
            "tools/build.py", "data/scenarios.json", "data/transitions.json",
            "data/governance.json", "data/ohs-status.json",
            "assets/transition-planner.js",
        ],
        "navigation_location": "Primary navigation: Sandbox",
        "related_pages": ["adoption.html", "architecture.html", "assurance.html", "journeys.html"],
        "evidence_qualifications": [
            "A design sandbox with synthetic checks only; not a deployed clinical system or conformance evidence.",
            "Planner output is a proposed test plan, not a certification or clinical recommendation.",
        ],
    },
    "assurance.html": {
        "content_type": "reference",
        "audiences": [
            "researchers-and-maintainers", "procurement-professionals",
            "technical-architects", "clinic-and-hospital-leaders",
        ],
        "primary_purpose": "Explain the evidence model, assessment lifecycle and separation between proposals, tests and verification.",
        "canonical_sources": [
            "tools/build.py", "data/assessments.json", "data/research.json",
            "data/governance.json",
        ],
        "navigation_location": "Primary navigation: Assurance",
        "related_pages": ["research.html", "gaps.html", "software.html", "sandbox.html"],
        "evidence_qualifications": [
            "Five proposed assessment plans exist and none is an executed OCC assessment.",
            "Synthetic experiments and standards assessments are evidence activities, not formal conformance results.",
        ],
    },
    "gaps.html": {
        "content_type": "directory",
        "audiences": [
            "researchers-and-maintainers", "clinic-and-hospital-leaders",
            "procurement-professionals", "technical-architects",
        ],
        "primary_purpose": "Register prioritized gaps, proposed deliverables, evidence requirements and linked research questions.",
        "canonical_sources": [
            "tools/build.py", "data/gaps.json", "data/governance.json",
            "data/transitions.json",
        ],
        "navigation_location": "Primary navigation: Gaps",
        "related_pages": ["research.html", "architecture.html", "requirements.html", "software.html"],
        "evidence_qualifications": [
            "Gaps are provisional priorities and proposed investigations, not measured prevalence or endorsed investment plans.",
        ],
    },
    "community.html": {
        "content_type": "policy",
        "audiences": [
            "patients-and-caregivers", "healthcare-professionals",
            "researchers-and-maintainers", "clinic-and-hospital-leaders",
        ],
        "primary_purpose": "Explain ownership, contribution routes, references, publication status and the limits of OCC's relationships.",
        "canonical_sources": ["tools/build.py"],
        "navigation_location": "Primary navigation: Community",
        "related_pages": ["glossary.html", "research.html", "adoption.html", "gaps.html"],
        "evidence_qualifications": [
            "OCC is independent; referenced organizations and projects do not endorse it.",
            "Public links and synthetic examples are welcome; no patient records or restricted knowledge should be submitted.",
        ],
    },
    "glossary.html": {
        "content_type": "reference",
        "audiences": ALL_AUDIENCES,
        "primary_purpose": "Define OCC's acronyms and specialist terms, including alternative senses and first-use expansion behavior.",
        "canonical_sources": ["tools/build.py", "data/glossary.json", "tools/glossary.py"],
        "navigation_location": "Primary navigation: Glossary",
        "related_pages": ["architecture.html", "journeys.html", "search.html"],
        "evidence_qualifications": [
            "Definitions describe OCC usage and do not certify a product, standard or organization.",
        ],
    },
    "compare.html": {
        "content_type": "reference",
        "audiences": ["technical-architects", "healthcare-professionals"],
        "primary_purpose": "Compare two diagrammatic views of the same clinical concept and explain why both are retained.",
        "canonical_sources": ["tools/build.py", "data/illustrations.json"],
        "navigation_location": "Linked from diagram disclosures; not in primary navigation",
        "related_pages": ["architecture.html", "journeys.html", "index.html"],
        "evidence_qualifications": [
            "A comparison of design illustrations, not evidence of an implementation or clinical outcome.",
        ],
    },
    "requirements.html": {
        "content_type": "directory",
        "audiences": [
            "technical-architects", "procurement-professionals",
            "researchers-and-maintainers",
        ],
        "primary_purpose": "Provide stable requirement identifiers, sources, verification expectations and block links.",
        "canonical_sources": [
            "tools/build.py", "data/requirements.json", "data/blocks.json",
            "data/who-dpi-h-review.json",
        ],
        "navigation_location": "Linked from Building blocks, adoption and gaps; not in primary navigation",
        "related_pages": ["building-blocks.html", "gaps.html", "assurance.html", "who-dpi-h.html"],
        "evidence_qualifications": [
            "OCC requirements are proposals; an OCC identifier is not adoption by an upstream standards body or a test result.",
        ],
    },
    "search.html": {
        "content_type": "directory",
        "audiences": ALL_AUDIENCES,
        "primary_purpose": "Let visitors search the public knowledge index by terms, IDs and collection filters.",
        "canonical_sources": [
            "tools/build.py", "assets/search-ui.js", "assets/knowledge-search.js",
            "api/search-index.json",
        ],
        "navigation_location": "Footer: Search knowledge; linked from home and section calls to action; not in primary navigation",
        "related_pages": ["glossary.html", "research.html", "software.html", "community.html"],
        "evidence_qualifications": [
            "Lexical search over the public knowledge index; it is not clinical validation or semantic inference.",
        ],
    },
    "404.html": {
        "content_type": "utility",
        "audiences": ALL_AUDIENCES,
        "primary_purpose": "Help a visitor recover from a missing URL without changing the site's URL structure.",
        "canonical_sources": ["tools/build.py"],
        "navigation_location": "Error page; not in navigation",
        "related_pages": ["index.html", "search.html"],
        "evidence_qualifications": ["A utility page excluded from the sitemap; it is not public content."],
    },
}


COLLECTION_META = {
    "blocks": {
        "label": "Building blocks",
        "record_type": "block",
        "canonical_sources": ["data/blocks.json"],
    },
    "journeys": {
        "label": "Patient journeys",
        "record_type": "journey",
        "canonical_sources": ["data/journeys.json", "data/journey-illustrations.json"],
    },
    "research": {
        "label": "Research records",
        "record_type": "research-record",
        "canonical_sources": ["data/research.json"],
    },
    "requirements": {
        "label": "Requirements",
        "record_type": "requirement",
        "canonical_sources": ["data/requirements.json"],
    },
    "gaps": {
        "label": "Gaps",
        "record_type": "gap",
        "canonical_sources": ["data/gaps.json"],
    },
    "software": {
        "label": "Software",
        "record_type": "software-record",
        "canonical_sources": ["data/software.json"],
    },
    "organizations": {
        "label": "Organizations",
        "record_type": "organization",
        "canonical_sources": ["data/organizations.json"],
    },
    "assessments": {
        "label": "Assessment plans",
        "record_type": "assessment",
        "canonical_sources": ["data/assessments.json"],
    },
    "transitions": {
        "label": "Transition patterns",
        "record_type": "transition-pattern",
        "canonical_sources": ["data/transitions.json"],
    },
    "migration-questions": {
        "label": "Migration research questions",
        "record_type": "migration-research-question",
        "canonical_sources": ["data/transitions.json"],
    },
    "governance": {
        "label": "Patient-centred governance records",
        "record_type": "governance-record",
        "canonical_sources": ["data/governance.json"],
    },
    "governance-questions": {
        "label": "Governance research questions",
        "record_type": "governance-research-question",
        "canonical_sources": ["data/governance.json"],
    },
    "research-agenda": {
        "label": "Research agenda and synthesis records",
        "record_type": "research-programme-record",
        "canonical_sources": ["data/research-programme.json"],
    },
    "research-publications": {
        "label": "Working papers and publications",
        "record_type": "research-publication",
        "canonical_sources": ["data/research-programme.json"],
    },
    "research-references": {
        "label": "Research references",
        "record_type": "research-reference",
        "canonical_sources": ["data/research-programme.json"],
    },
    "research-methods": {
        "label": "Research methods",
        "record_type": "research-method",
        "canonical_sources": ["data/research-programme.json"],
    },
    "who-alignment": {
        "label": "WHO DPI-H alignment",
        "record_type": "who-dpi-h-alignment",
        "canonical_sources": [
            "data/who-dpi-h.json", "data/who-dpi-h-goals.json",
            "data/who-dpi-h-review.json", "data/who-dpi-h-sources.json",
            "data/who-dpi-h-adjudication.json",
        ],
    },
}


EXPERIMENTS = [
    {
        "id": "ehrbase-dhis2-demonstrator",
        "title": "EHRbase and DHIS2 public-health reporting demonstrator",
        "type": "bounded-technical-demonstration",
        "status": "partially-executed",
        "date": "2026-12-04",
        "scope": "A synthetic openEHR composition flow in EHRbase and a proposed aggregate-to-DHIS2 path.",
        "result": "EHRbase half executed, including template upload, EHR and composition creation, AQL count and a correction/version check. DHIS2 half was not executed.",
        "evidence": [
            "demo/ehrbase-dhis2/README.md",
            "demo/ehrbase-dhis2/evidence/run.json",
        ],
        "unresolved": [
            "DHIS2 metadata, submission, validation and correction remain unexecuted.",
            "No formal openEHR or DHIS2 conformance assessment was performed.",
        ],
    },
    {
        "id": "synthetic-legacy-migration",
        "title": "Synthetic legacy SQL to openEHR/FHIR migration experiment",
        "type": "synthetic-experiment",
        "status": "executed-synthetic",
        "date": "2026-12-15",
        "scope": "A hand-authored synthetic legacy schema, deterministic extraction, mapping, validation and reconciliation.",
        "result": "17 source records: 6 accepted, 3 transformed, 3 rejected, 4 quarantined and 1 unsupported; expected outcomes met and no record was silently discarded.",
        "evidence": [
            "demo/migration/README.md",
            "demo/migration/evidence/reconciliation-report.json",
            "demo/migration/evidence/reconciliation-report.md",
        ],
        "unresolved": [
            "Clinical fidelity, institutional scale, real legacy schemas and operational cost are not tested.",
            "This is not a deployment, full openEHR data migration or clinical validation.",
        ],
    },
    {
        "id": "its-sql-upstream-execution",
        "title": "Bounded upstream openEHR-on-SQL (ITS-SQL) execution",
        "type": "bounded-upstream-experiment",
        "status": "executed-bounded",
        "date": "2026-12-15",
        "scope": "Pinned upstream ehrsql 0.1.0 on the upstream Blood Pressure quickstart with DuckDB.",
        "result": "Compiled a 3-table ODCS contract, passed 88/88 DuckDB checks, rejected an invalid position value with 87/88 and exported one composition in dry-run mode.",
        "evidence": [
            "demo/its-sql-experiment/README.md",
            "docs/research/openehr-on-sql.md",
        ],
        "unresolved": [
            "PostgreSQL, live CDR commit, other templates and clinical fidelity were not tested.",
            "The specification is a vendor-maintained DEVELOPMENT draft, not an adopted openEHR standard.",
        ],
    },
    {
        "id": "authorization-continuity",
        "title": "Synthetic authorization-continuity experiment",
        "type": "synthetic-policy-experiment",
        "status": "executed-synthetic-experiment",
        "date": "2026-12-16",
        "scope": "One fictional patient and local deterministic policy evaluation across fictional care relationships, including revocation and denial cases.",
        "result": "20 sequence requests: 3 allowed and 17 denied; 15/15 negative cases passed.",
        "evidence": [
            "demo/authorization/README.md",
            "demo/authorization/evidence/authorization-report.json",
            "demo/authorization/evidence/authorization-report.md",
            "sandbox.html#authorization-experiment",
        ],
        "unresolved": [
            "No identity provider, openEHR repository, FHIR server, network or clinical workflow was exercised.",
            "Legal authority, guardianship, capacity, cross-border rules and patient or clinician co-design are outstanding.",
        ],
    },
    {
        "id": "anc-blood-pressure-synthetic-check",
        "title": "ANC blood-pressure candidate mapping and synthetic check",
        "type": "synthetic-mapping-check",
        "status": "synthetic-check-only",
        "date": "2026-12-19",
        "scope": "A candidate WHO ANC blood-pressure mapping, six fictional women, eight contacts and an illustrative AQL numerator query.",
        "result": "The deterministic mapping check produced 5 valid-measurement contacts across 3 women and a 2/5 synthetic fixture proportion that is not an ANC.IND.7 estimate.",
        "evidence": [
            "demo/anc-pilot/README.md",
            "demo/anc-pilot/evidence/report.json",
            "demo/anc-pilot/mapping.json",
        ],
        "unresolved": [
            "The ANC-specific template, cohort closure and several model decisions need clinical review.",
            "The synthetic proportion is not a population estimate or clinical validation.",
        ],
    },
    {
        "id": "anc-ehrbase-preflight",
        "title": "ANC blood-pressure EHRbase preflight",
        "type": "plumbing-preflight",
        "status": "executed-preflight-passed",
        "date": "2026-12-19",
        "scope": "EHRbase 2.39.0 with a derived vital-signs OPT and synthetic ANC blood-pressure fixtures.",
        "result": "6 EHRs, 5 flat compositions, a row query returning 5 rows over 3 distinct EHRs and a draft AQL count of 3; the preflight passed.",
        "evidence": [
            "demo/anc-pilot/ehrbase/README.md",
            "demo/anc-pilot/evidence/ehrbase-run.json",
        ],
        "unresolved": [
            "The derived vital-signs OPT is not the final ANC template or the candidate template contract.",
            "The query counts EHRs with a composition, not the cohort-restricted ANC.IND.7 numerator.",
        ],
    },
    {
        "id": "terminology-fixtures",
        "title": "Terminology capability protocol cases",
        "type": "synthetic-protocol-fixtures",
        "status": "fixtures-defined-not-executed",
        "date": "2026-12-04",
        "scope": "13 protocol cases and synthetic terminology fixtures for future Open Concept Lab or Snowstorm exercises.",
        "result": "Fixtures are defined; no terminology server was called and no case was executed.",
        "evidence": [
            "demo/terminology/README.md",
            "demo/terminology/fixtures/cases.json",
            "tools/check_terminology_fixtures.py",
        ],
        "unresolved": [
            "Clinical terminology review, licensed content and a real server exercise remain outstanding.",
        ],
    },
    {
        "id": "handover-scenarios",
        "title": "Handover and data-quality test scenarios",
        "type": "synthetic-protocol-fixtures",
        "status": "fixtures-defined-not-executed",
        "date": "2026-12-05",
        "scope": "Four synthetic scenarios for testing whether handover information remains usable, complete and correctly understood.",
        "result": "Fixture structure is validated; no scenario has been executed with clinicians or patients.",
        "evidence": [
            "demo/handover/scenarios.json",
            "tools/check_handover_fixtures.py",
        ],
        "unresolved": [
            "Clinical, patient and accessibility review has not been completed.",
        ],
    },
]


def _qualification_snapshot(document: dict) -> dict:
    """Capture the explicit evidence qualifications that must not disappear."""
    fields = document.get("fields") or {}
    result = {}
    for key in (
        "status", "review_status", "retrieval", "verified_at", "published",
        "synthetic_only", "claim_scope", "limitation", "limitations",
        "counterevidence", "review_note",
    ):
        if document.get(key) not in (None, "", []):
            result[key] = document[key]
        elif fields.get(key) not in (None, "", []):
            result[key] = fields[key]
    return result


def _source_urls(document: dict) -> list[str]:
    """Return source URLs explicitly carried by common provenance fields."""
    fields = document.get("fields") or {}
    values = []
    keys = (
        "source_url", "sources", "source", "references", "reference_ids",
        "evidence", "homepage", "url",
    )

    def visit(value):
        if isinstance(value, str):
            values.extend(re.findall(r"https?://[^\s<>\"')]+", value))
        elif isinstance(value, dict):
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for container in (document, fields):
        for key in keys:
            if key in container:
                visit(container[key])
    return sorted({value.rstrip(".,;") for value in values if value.startswith("http")})


def _source_notes(document: dict) -> list[str]:
    """Keep a short readable source note alongside extracted source URLs."""
    fields = document.get("fields") or {}
    notes = []
    for container in (document, fields):
        for key in ("source_url", "sources", "source", "references"):
            value = container.get(key)
            if not value:
                continue
            if isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False)
            text = " ".join(str(value).split())
            if text and text not in notes:
                notes.append(text[:800])
    return notes


def _read_site():
    pages = _all_html_pages()
    parsed = {}
    for page in pages:
        parser = PageParser()
        parser.feed(_reading(page))
        parsed[page] = parser
    return pages, parsed


def _fragment_map(pages, parsed, knowledge):
    fragments: dict[str, set[str]] = {page: set() for page in pages}
    for page, parser in parsed.items():
        for href in parser.links:
            resolved = _resolve_link(page, href)
            if not resolved:
                continue
            target, fragment = resolved
            if target in fragments and fragment:
                fragments[target].add(fragment)
    for document in knowledge["documents"]:
        target, fragment = _resolve_link("index.html", document["url"])
        if target in fragments and fragment:
            fragments[target].add(fragment)
    for page, parser in parsed.items():
        for tag, ident in parser.ids:
            if tag not in NON_CONTENT_ANCHOR_TAGS:
                fragments[page].add(ident)
    return {page: sorted(ids) for page, ids in fragments.items()}


def _mcp_resources():
    text = _reading("workers/occ-mcp/src/service.js")
    matches = re.findall(
        r"^\s*'(occ://[^']+)':\s*\{.*?path:\s*(?:'([^']*)'|null)",
        text,
        flags=re.MULTILINE,
    )
    return sorted(uri for uri, _ in matches), {
        uri: path for uri, path in matches if path
    }


def _canonical_url(path: str) -> str:
    return SITE if path == "index.html" else SITE + path


def build_inventory() -> dict:
    pages, parsed = _read_site()
    knowledge = _json("api/knowledge.json")
    sitemap = set(_sitemap_pages())
    fragments = _fragment_map(pages, parsed, knowledge)
    documents = knowledge["documents"]
    page_records = []

    for page in pages:
        parser = parsed[page]
        meta = PAGE_METADATA.get(page)
        if meta is None and page.startswith("journeys/"):
            journey = next(
                (document for document in documents
                 if document["collection"] == "journeys" and document["url"].split("#")[0] == page),
                None,
            )
            if journey is None:
                raise SystemExit(f"{page}: no journey metadata in the knowledge index")
            meta = {
                "content_type": "scenario",
                "audiences": JOURNEY_AUDIENCES,
                "primary_purpose": f"Illustrate ‘{journey['title']}’ as a design scenario and show what better could look like and what can go wrong.",
                "canonical_sources": [
                    "tools/build.py", "data/journeys.json",
                    "data/journey-illustrations.json", "data/glossary.json",
                ],
                "navigation_location": "Linked from journeys.html; previous/next links; not in primary navigation",
                "related_pages": ["journeys.html", "architecture.html", "adoption.html", "assurance.html"],
                "evidence_qualifications": [
                    "Illustrated design scenario; not a validated clinical workflow, patient outcome or accessibility-tested interface.",
                ],
            }
        if meta is None:
            raise SystemExit(f"{page}: add editorial metadata to PAGE_METADATA")
        for source in meta["canonical_sources"]:
            if not (ROOT / source).exists():
                raise SystemExit(f"{page}: canonical source missing: {source}")
        page_records.append({
            "path": page,
            "url": _canonical_url(page),
            "canonical_url": parser.canonical,
            "is_indexable": page in sitemap,
            "title": " ".join(parser.title.split()),
            "h1": " ".join(parser.h1[0].split()) if parser.h1 else None,
            "major_section_headings": parser.h2,
            "headings_h2_count": len(parser.h2),
            "main_content_words": parser.words,
            "main_content_words_excluding_details": parser.words - parser.details_words,
            "details_content_words": parser.details_words,
            "content_type": meta["content_type"],
            "audiences": meta["audiences"],
            "primary_purpose": meta["primary_purpose"],
            "canonical_sources": meta["canonical_sources"],
            "navigation_location": meta["navigation_location"],
            "related_pages": meta["related_pages"],
            "anchors": fragments.get(page, []),
            "evidence_qualifications": meta["evidence_qualifications"],
            "review_status": "pending",
        })

    by_collection: dict[str, list[dict]] = {}
    for document in documents:
        by_collection.setdefault(document["collection"], []).append(document)

    collections = []
    for collection in sorted(by_collection):
        items = sorted(by_collection[collection], key=lambda item: item["id"])
        meta = COLLECTION_META.get(collection, {
            "label": collection.replace("-", " ").title(),
            "record_type": collection,
            "canonical_sources": [],
        })
        records = []
        for item in items:
            fields = item.get("fields") or {}
            status = item.get("status")
            if status is None:
                status = fields.get("status") or item.get("review_status") or fields.get("review_status")
            records.append({
                "id": item["id"],
                "public_id": item["key"],
                "title": item["title"],
                "type": meta["record_type"],
                "subtype": (
                    item.get("governance_type")
                    or item.get("research_type")
                    or item.get("requirement_type")
                ),
                "status": status,
                "published_location": item["url"],
                "canonical_sources": meta["canonical_sources"],
                "source_urls": _source_urls(item),
                "source_notes": _source_notes(item),
            })
        collections.append({
            "id": collection,
            "label": meta["label"],
            "record_type": meta["record_type"],
            "canonical_sources": meta["canonical_sources"],
            "count": len(items),
            "status_counts": _counts(record["status"] for record in records),
            "records": records,
        })

    return {
        "schema_version": "1.0",
        "kind": "generated-content-inventory",
        "authoritative": False,
        "note": (
            "Derived snapshot of the generated public site, knowledge index and canonical records. "
            "It is not a content database; edit the canonical sources and rebuild."
        ),
        "generated_by": "tools/content_inventory.py",
        "date": knowledge["manifest"]["snapshot"],
        "git_commit": _git_commit(),
        "site": SITE,
        "knowledge_snapshot": knowledge["manifest"]["snapshot"],
        "data_fingerprint": knowledge["manifest"]["data_fingerprint"],
        "counts": {
            "html_pages": len(pages),
            "indexable_html_pages": len(sitemap),
            "top_level_html_pages": len([page for page in pages if "/" not in page]),
            "top_level_indexable_html_pages": len([page for page in pages if "/" not in page and page in sitemap]),
            "journey_detail_pages": len([page for page in pages if page.startswith("journeys/")]),
            "top_level_main_content_words": sum(
                record["main_content_words"] for record in page_records
                if "/" not in record["path"] and record["path"] != "404.html"
            ),
            "all_sitemap_main_content_words": sum(
                record["main_content_words"] for record in page_records if record["is_indexable"]
            ),
            "software_main_content_words": next(
                record["main_content_words"] for record in page_records
                if record["path"] == "software.html"
            ),
            "knowledge_documents": len(documents),
            "knowledge_relationships": len(knowledge["edges"]),
            "collections": len(collections),
        },
        "counting_method": {
            "source": "Generated static HTML before browser layout or JavaScript execution.",
            "scope": "Text nodes inside <main>; header, footer and navigation outside <main> are excluded.",
            "included": [
                "Headings, paragraphs, lists, table captions and cells, figure captions and labels.",
                "Content inside disclosure elements, counted whether they are open or closed.",
                "Visually-hidden text that is intentionally exposed to assistive technology.",
            ],
            "excluded": [
                "Content inside script, style, noscript, template, source-formatted SVG and MathML subtrees.",
                "Elements with the hidden attribute or aria-hidden=\"true\".",
                "Image alt text, title attributes and SVG <title>/<desc> text alternatives, because the readable figure captions are already counted.",
                "Text inserted by runtime JavaScript and temporary browser state.",
            ],
            "tokenization": "Unicode alphanumeric words, with internal apostrophes and hyphens counted inside one word. Numbers count.",
            "details": "details_content_words is a subset of main_content_words; no content is double-counted.",
            "not_a_statement": "Word counts are an approximate size signal, not a measure of quality, reading level or completeness.",
        },
        "pages": page_records,
        "collections": collections,
        "assessment_records": {
            "count": len(by_collection.get("assessments", [])),
            "status": "all proposed-test / not-tested",
            "note": "These are formal assessment plans. Synthetic experiments are recorded separately and are not conformance assessments.",
        },
        "experiments": EXPERIMENTS,
    }


def _counts(values) -> dict:
    result = {}
    for value in values:
        key = "none" if value is None else str(value)
        result[key] = result.get(key, 0) + 1
    return dict(sorted(result.items()))


def build_preservation_manifest() -> dict:
    pages, parsed = _read_site()
    knowledge = _json("api/knowledge.json")
    documents = knowledge["documents"]
    search = _json("api/search-index.json")
    openapi = _json("api/openapi.json")
    tools = _json("api/tools.json")
    fragments = _fragment_map(pages, parsed, knowledge)
    sitemap = set(_sitemap_pages())
    mcp_uris, mcp_paths = _mcp_resources()

    record_urls = {document["id"]: document["url"] for document in documents}
    edge_signatures = sorted({
        f"{edge['from']}|{edge['type']}|{edge['to']}"
        for edge in knowledge["edges"]
    })
    degree: dict[str, int] = {}
    for edge in knowledge["edges"]:
        degree[edge["from"]] = degree.get(edge["from"], 0) + 1
        degree[edge["to"]] = degree.get(edge["to"], 0) + 1

    public_json_files = sorted({
        path.relative_to(ROOT).as_posix()
        for pattern in ("api/*.json", "data/*.json", ".well-known/mcp.json")
        for path in ROOT.glob(pattern)
        if path.is_file()
    })
    linked_json = set()
    for page, parser in parsed.items():
        for href in parser.links:
            resolved = _resolve_link(page, href)
            if not resolved:
                continue
            target, _ = resolved
            candidate = ROOT / target
            if candidate.is_file() and candidate.suffix == ".json":
                linked_json.add(target)
    api_operations = sorted(
        f"{method.upper()} {path}"
        for path, methods in openapi.get("paths", {}).items()
        for method in methods
    )
    qualifications = {
        document["id"]: _qualification_snapshot(document)
        for document in documents
        if _qualification_snapshot(document)
    }
    return {
        "schema_version": "1.0",
        "kind": "content-preservation-manifest",
        "note": (
            "Generated baseline of public content and interfaces. The regression tests allow additions "
            "and changes to existing values only when this manifest is deliberately updated or an "
            "explicit removal is recorded."
        ),
        "generated_by": "tools/content_inventory.py",
        "date": knowledge["manifest"]["snapshot"],
        "git_commit": _git_commit(),
        "site": SITE,
        "knowledge_snapshot": knowledge["manifest"]["snapshot"],
        "data_fingerprint": knowledge["manifest"]["data_fingerprint"],
        "html_files": pages,
        "indexable_html_files": sorted(sitemap),
        "canonical_urls": {
            page: parsed[page].canonical for page in pages if parsed[page].canonical
        },
        "fragments_by_page": fragments,
        "record_ids": sorted(record_urls),
        "record_urls": dict(sorted(record_urls.items())),
        "search_document_ids": sorted(document["id"] for document in search["documents"]),
        "relationship_edges": edge_signatures,
        "linked_record_ids": sorted(record for record in record_urls if degree.get(record, 0)),
        "qualifications": qualifications,
        "api_files": public_json_files,
        "linked_json_files": sorted(linked_json),
        "openapi_operations": api_operations,
        "mcp_resources": mcp_uris,
        "mcp_resource_paths": mcp_paths,
        "mcp_tools": sorted(tool["name"] for tool in tools["tools"]),
        "approved_removals": {
            "html_files": [],
            "fragments": [],
            "record_ids": [],
            "search_document_ids": [],
            "relationship_edges": [],
            "linked_record_ids": [],
            "api_files": [],
            "linked_json_files": [],
            "openapi_operations": [],
            "mcp_resources": [],
            "mcp_tools": [],
        },
        "redirects": {},
    }


def write_outputs() -> tuple[Path, Path]:
    OUT.mkdir(parents=True, exist_ok=True)
    inventory_path = OUT / "content-inventory.json"
    manifest_path = OUT / "preservation-manifest.json"
    inventory_path.write_text(
        json.dumps(build_inventory(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    manifest_path.write_text(
        json.dumps(build_preservation_manifest(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return inventory_path, manifest_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    inventory_path, manifest_path = write_outputs()
    print(f"Wrote {inventory_path.relative_to(ROOT)} and {manifest_path.relative_to(ROOT)}")
