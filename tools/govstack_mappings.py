#!/usr/bin/env python3
"""Validate the candidate OCC to GovStack mapping register, offline.

The register is an edge list: one OCC requirement may have many mapping rows and
one upstream requirement may later map to more than one OCC requirement. The
Wallet vocabulary below was read from the pinned preview at
`180a420b565cb785eb07bff69355031f704dc878`; it is a validation aid, not evidence
of coverage or implementation.
"""
import datetime
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"^GVM-[A-Z0-9-]+-[0-9]{3}$")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
RELATIONSHIPS = {"candidate-match", "partial-coverage", "occ-addition", "unresolved"}
MAPPING_STATUSES = {"proposed", "accepted", "rejected", "superseded"}
REVIEWER_STATUSES = {"not-reviewed", "reviewed"}
TEST_OUTCOMES = {"not-tested", "pass", "fail", "partial", "inconclusive"}
UPSTREAM_LEVELS = {"REQUIRED", "RECOMMENDED", "OPTION"}
UPSTREAM_STATUSES = {"DRAFT", "PUBLISHED", "DEPRECATED"}

# From Wallet 2.0-draft, source revision 180a420b. Only the fields needed to
# reject a mapping that names the wrong module, functionality or capability.
WALLET_MODULE_REQUIRES = {
    "core": [],
    "verifiable-credentials": [],
    "remote-presentation": ["verifiable-credentials"],
    "proximity-presentation": ["verifiable-credentials"],
}
WALLET_FUNCTIONALITIES = {
    "credential-acquisition": ("core", {"credential-collection"}),
    "holder-authentication": ("core", {"secure-custody", "holder-control"}),
    "identifying-expired-credentials": ("core", {"credential-currency"}),
    "identifying-revoked-credentials": ("core", {"credential-currency"}),
    "portability": ("core", {"holder-control"}),
    "presenting-a-credential": ("core", {"credential-presentation", "holder-control"}),
    "removing-a-credential": ("core", {"holder-control"}),
    "secure-storage": ("core", {"secure-custody"}),
    "signing-with-the-wallet": ("core", {"document-signing"}),
    "transaction-logs": ("core", {"holder-control"}),
    "updating-credentials": ("core", {"credential-currency"}),
    "wallet-as-authenticator": ("core", {"online-authentication"}),
    "wallet-integrity": ("core", {"secure-custody"}),
    "proximity-presentation": ("proximity-presentation", {"credential-presentation"}),
    "remote-presentation": ("remote-presentation", {"credential-presentation"}),
    "answering-a-verifier-request": ("verifiable-credentials", {"credential-presentation"}),
    "complaint-submission": ("verifiable-credentials", {"holder-rights"}),
    "data-deletion-request": ("verifiable-credentials", {"holder-rights"}),
    "holder-binding": ("verifiable-credentials", {"secure-custody", "credential-presentation"}),
    "privacy-preserving-presentation": ("verifiable-credentials", {"privacy"}),
    "vc-acquisition": ("verifiable-credentials", {"credential-collection"}),
    "vc-lifecycle": ("verifiable-credentials", {"credential-currency", "holder-control"}),
}
WALLET_CAPABILITIES = {
    "secure-custody", "credential-collection", "credential-currency", "credential-presentation",
    "holder-control", "privacy", "holder-rights", "online-authentication", "document-signing",
}

# From Document Management 0.6-draft, source revision 3785bbd1. The extension
# dependencies are stated in the conformance-module text; metadata.yml has no
# requires field.
DOCUMENT_MODULE_REQUIRES = {
    "file-management": [],
    "working-document-collaboration": ["file-management"],
    "records-management": ["file-management"],
}
DOCUMENT_FUNCTIONALITIES = {
    "access-control": ("file-management", {"protection"}),
    "archival-preservation": ("records-management", {"preservation"}),
    "classification-and-retention": ("records-management", {"retention", "protection"}),
    "collaboration-history": ("working-document-collaboration", {"accountability", "co-authoring"}),
    "collaborative-editing": ("working-document-collaboration", {"co-authoring", "exchange"}),
    "document-exchange": ("records-management", {"exchange"}),
    "file-sharing": ("file-management", {"exchange", "protection"}),
    "file-storage": ("file-management", {"capture"}),
    "integration-and-events": ("file-management", {"integration"}),
    "issued-documents": ("records-management", {"exchange"}),
    "metadata-and-search": ("file-management", {"capture", "findability", "protection"}),
    "records-audit-trail": ("records-management", {"accountability"}),
    "records-capture": ("records-management", {"capture", "controlled-processing", "preservation"}),
    "records-processes": ("records-management", {"controlled-processing"}),
    "usage-reporting": ("file-management", {"accountability"}),
}
DOCUMENT_CAPABILITIES = {
    "capture", "co-authoring", "controlled-processing", "exchange", "retention",
    "preservation", "findability", "protection", "accountability", "integration",
}


def _vocabulary(source):
    if source.get("specification") == "wallet":
        return ("Wallet", WALLET_MODULE_REQUIRES, WALLET_FUNCTIONALITIES, WALLET_CAPABILITIES)
    if source.get("specification") == "document-management":
        return ("Document Management", DOCUMENT_MODULE_REQUIRES, DOCUMENT_FUNCTIONALITIES,
                DOCUMENT_CAPABILITIES)
    return None


def _items(value):
    return value.get("items", value) if isinstance(value, dict) else value


def _is_date(value):
    if not isinstance(value, str) or not DATE.match(value):
        return False
    try:
        datetime.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def _valid_locator(locator):
    return (isinstance(locator, dict)
            and isinstance(locator.get("file"), str) and locator["file"].strip()
            and isinstance(locator.get("detail"), str) and locator["detail"].strip()
            and (locator.get("line") is None
                 or isinstance(locator.get("line"), int) and locator["line"] > 0))


def _evidence_errors(label, refs, root):
    errors = []
    if not isinstance(refs, list) or not all(isinstance(r, str) and r.strip() for r in refs):
        return [f"{label}: evidence_refs must be a list of non-empty paths"]
    root = Path(root or ROOT).resolve()
    for ref in refs:
        path = (root / ref).resolve()
        try:
            inside = path.is_relative_to(root)
        except AttributeError:  # Python < 3.9
            inside = root == path or root in path.parents
        if not inside or not path.exists():
            errors.append(f"{label}: evidence reference does not exist: {ref}")
    return errors


def validate_govstack_mappings(document, sources_document, requirements, journeys, blocks,
                               root=None, catalogue=None):
    """Return a list of problems in a GovStack mapping register."""
    errors = []
    if not isinstance(document, dict):
        return ["GovStack mapping register must be a JSON object"]
    for field in ("schema_version", "status", "checked_at", "source_register", "note",
                  "relationship_definitions", "limitations", "provisional_working_labels",
                  "items"):
        if field not in document:
            errors.append(f"GovStack mapping register is missing {field}")
    if document.get("status") not in {"draft", "reviewed", "superseded"}:
        errors.append(f"GovStack mapping register: invalid status {document.get('status')!r}")
    if not _is_date(document.get("checked_at")):
        errors.append("GovStack mapping register: checked_at must be a real YYYY-MM-DD date")
    definitions = document.get("relationship_definitions") or {}
    for name in RELATIONSHIPS:
        if not isinstance(definitions.get(name), str) or not definitions[name].strip():
            errors.append(f"GovStack mapping register: missing definition for {name}")
    limitations = document.get("limitations")
    if not isinstance(limitations, list) or not limitations or not all(
        isinstance(x, str) and x.strip() for x in limitations
    ):
        errors.append("GovStack mapping register: limitations must be a non-empty list")
    if document.get("source_register") != "data/govstack-sources.json":
        errors.append("GovStack mapping register: source_register must name data/govstack-sources.json")

    sources = {s["id"]: s for s in (sources_document.get("sources") or [])}
    reqs = {r["id"]: r for r in (_items(requirements) or [])}
    journey_stages = {}
    for j in _items(journeys) or []:
        journey_stages[j["id"]] = {s.get("stage") for s in j.get("stages", [])}
    provisional_labels = document.get("provisional_working_labels")
    label_rows = {}
    if not isinstance(provisional_labels, list) or not provisional_labels:
        errors.append("GovStack mapping register needs provisional_working_labels")
    else:
        for row in provisional_labels:
            if not isinstance(row, dict):
                errors.append("provisional_working_labels entries must be objects")
                continue
            label = row.get("label")
            if not isinstance(label, str) or not re.match(r"^DOC-[1-9]$", label):
                errors.append(f"provisional working label invalid: {label!r}")
            if label in label_rows:
                errors.append(f"duplicate provisional working label: {label}")
            label_rows[label] = row
            if not isinstance(row.get("title"), str) or not row["title"].strip():
                errors.append(f"{label}: missing title")
            if row.get("source_key") not in sources:
                errors.append(f"{label}: source_key not in the source register")
            if row.get("upstream_level") not in UPSTREAM_LEVELS:
                errors.append(f"{label}: invalid upstream_level")
            if row.get("upstream_status") not in UPSTREAM_STATUSES:
                errors.append(f"{label}: invalid upstream_status")
            if not _valid_locator(row.get("locator")):
                errors.append(f"{label}: locator needs file, positive line and detail")
            if not isinstance(row.get("mapping_ids"), list):
                errors.append(f"{label}: mapping_ids must be a list")
    for label, row in label_rows.items():
        for mapping_id in row.get("mapping_ids") or []:
            if mapping_id not in {item.get("id") for item in (document.get("items") or [])
                                  if isinstance(item, dict)}:
                errors.append(f"{label}: mapping_ids references unknown mapping {mapping_id!r}")
    for item in document.get("items") or []:
        if not isinstance(item, dict):
            continue
        label = item.get("upstream_working_label")
        if label and re.match(r"^DOC-[1-9]$", label):
            row = label_rows.get(label)
            if row is None:
                errors.append(f"{item.get('id')}: working label {label} is not in provisional_working_labels")
            elif item.get("id") not in (row.get("mapping_ids") or []):
                errors.append(f"{item.get('id')}: working label {label} does not list this mapping")

    items = document.get("items")
    if not isinstance(items, list) or not items:
        return errors + ["GovStack mapping register must contain at least one item"]

    ids = {item.get("id") for item in items if isinstance(item, dict)}
    source_of = {item.get("id"): item.get("source_key") for item in items if isinstance(item, dict)}
    changed = set()
    for change in document.get("upstream_changes") or []:
        key = change.get("source_key")
        if key not in sources:
            errors.append(f"upstream change: unknown source_key {key!r}")
        for row in change.get("mappings") or []:
            mapping_id = row.get("mapping_id")
            if source_of.get(mapping_id) != key:
                errors.append(f"upstream change: {mapping_id!r} is not a mapping of {key}")
            if mapping_id in changed:
                errors.append(f"upstream change: {mapping_id} is listed twice")
            changed.add(mapping_id)
    seen_ids = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"mapping[{index}]: must be an object")
            continue
        label = item.get("id") or f"mapping[{index}]"
        if not isinstance(item.get("id"), str) or not ID.match(item["id"]):
            errors.append(f"{label}: id must match GVM-<spec>-<three digits>")
        if item.get("id") in seen_ids:
            errors.append(f"{label}: duplicate mapping ID")
        seen_ids.add(item.get("id"))
        for key in ("check_key", "check_label", "occ_requirement_id", "rationale",
                    "verification_method", "source_key"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                errors.append(f"{label}: missing {key}")
        if item.get("occ_obligation") not in {"normative", "informative"}:
            errors.append(f"{label}: invalid occ_obligation {item.get('occ_obligation')!r}")
        if item.get("relationship") not in RELATIONSHIPS:
            errors.append(f"{label}: invalid relationship {item.get('relationship')!r}")
        if item.get("status") not in MAPPING_STATUSES:
            errors.append(f"{label}: invalid mapping status {item.get('status')!r}")
        if item.get("reviewer_status") not in REVIEWER_STATUSES:
            errors.append(f"{label}: invalid reviewer_status {item.get('reviewer_status')!r}")
        if item.get("test_outcome") not in TEST_OUTCOMES:
            errors.append(f"{label}: invalid test_outcome {item.get('test_outcome')!r}")
        if not isinstance(item.get("provisional"), bool):
            errors.append(f"{label}: provisional must be true or false")

        req = reqs.get(item.get("occ_requirement_id"))
        if req is None:
            errors.append(f"{label}: OCC requirement {item.get('occ_requirement_id')!r} does not exist")
        else:
            if item.get("occ_obligation") != req.get("type"):
                errors.append(f"{label}: occ_obligation does not match the OCC requirement type")
            if req.get("status") in {"withdrawn", "superseded"}:
                errors.append(f"{label}: parent OCC requirement is not active")

        source = sources.get(item.get("source_key"))
        if source is None:
            errors.append(f"{label}: source_key {item.get('source_key')!r} is not in the source register")
        else:
            if item.get("status") == "accepted" or item.get("reviewer_status") == "reviewed":
                if source.get("publication_status") != "published":
                    errors.append(f"{label}: a draft preview cannot support an accepted or reviewed claim")
            vocabulary = _vocabulary(source)
            if vocabulary:
                vocabulary_name, module_requires, functionalities, capabilities = vocabulary
                if item.get("module") not in module_requires:
                    errors.append(f"{label}: unknown {vocabulary_name} module {item.get('module')!r}")
                else:
                    expected_deps = module_requires[item["module"]]
                    if sorted(item.get("module_dependencies") or []) != sorted(expected_deps):
                        errors.append(
                            f"{label}: wrong module dependency for {item['module']}: "
                            f"expected {expected_deps}")
                function = functionalities.get(item.get("functionality"))
                if function is None:
                    errors.append(f"{label}: unknown {vocabulary_name} functionality {item.get('functionality')!r}")
                else:
                    function_module, realises = function
                    if item.get("module") != function_module:
                        errors.append(
                            f"{label}: functionality {item.get('functionality')!r} belongs to "
                            f"{function_module}, not {item.get('module')!r}")
                    if item.get("capability") not in realises:
                        errors.append(
                            f"{label}: capability {item.get('capability')!r} is not realised by "
                            f"{item.get('functionality')!r}")
                if item.get("capability") not in capabilities:
                    errors.append(f"{label}: unknown {vocabulary_name} capability {item.get('capability')!r}")

        stages = item.get("journey_stages")
        if not isinstance(stages, list) or not stages:
            errors.append(f"{label}: journey_stages must be a non-empty list")
        else:
            for pair in stages:
                if not isinstance(pair, dict):
                    errors.append(f"{label}: journey stage must be an object")
                    continue
                jid = pair.get("journey_id")
                if jid not in journey_stages:
                    errors.append(f"{label}: unknown journey {jid!r}")
                elif pair.get("stage") not in journey_stages[jid]:
                    errors.append(f"{label}: unknown stage {pair.get('stage')!r} for journey {jid!r}")

        lic = item.get("upstream_locator")
        if lic is not None and not _valid_locator(lic):
            errors.append(f"{label}: upstream_locator needs file, positive line and detail")
        if item.get("upstream_level") is not None and item.get("upstream_level") not in UPSTREAM_LEVELS:
            errors.append(f"{label}: invalid upstream_level {item.get('upstream_level')!r}")
        if item.get("upstream_status") is not None and item.get("upstream_status") not in UPSTREAM_STATUSES:
            errors.append(f"{label}: invalid upstream_status {item.get('upstream_status')!r}")
        if not isinstance(item.get("conditions"), list) or not all(
            isinstance(x, str) and x.strip() for x in item["conditions"]
        ):
            errors.append(f"{label}: conditions must be a list of non-empty strings")

        upstream_id = item.get("upstream_requirement_id")
        working_label = item.get("upstream_working_label")
        if upstream_id is not None and not isinstance(upstream_id, str):
            errors.append(f"{label}: upstream_requirement_id must be a string or null")
        if working_label is not None and not isinstance(working_label, str):
            errors.append(f"{label}: upstream_working_label must be a string or null")
        if item.get("provisional") and upstream_id is not None:
            errors.append(f"{label}: provisional label cannot also carry an upstream requirement id")
        if upstream_id is None and item.get("relationship") in {"candidate-match", "partial-coverage"}:
            if not item.get("provisional") or not working_label or not lic:
                errors.append(f"{label}: a requirement with a blank upstream id needs a provisional working label and locator")
        if upstream_id is not None and not item.get("upstream_level"):
            errors.append(f"{label}: mapped upstream requirement needs a level")
        if item.get("relationship") in {"occ-addition", "unresolved"} and upstream_id is not None:
            errors.append(f"{label}: {item.get('relationship')} cannot name an upstream requirement id")
        if item.get("relationship") == "occ-addition" and upstream_id is not None:
            errors.append(f"{label}: OCC addition must not be attributed to an upstream requirement")

        if item.get("reviewer_status") == "reviewed":
            if not item.get("reviewer") or not _is_date(item.get("reviewed_on")):
                errors.append(f"{label}: reviewed mapping needs a named reviewer and reviewed_on date")
            if item.get("upstream_status") == "DRAFT":
                errors.append(f"{label}: reviewed mapping cannot rest on a DRAFT upstream requirement")
        if item.get("status") == "accepted" and item.get("reviewer_status") != "reviewed":
            errors.append(f"{label}: accepted mapping needs a reviewed decision")

        refs = item.get("evidence_refs")
        errors += _evidence_errors(label, refs, root)
        if item.get("test_outcome") != "not-tested" and not (isinstance(refs, list) and refs):
            errors.append(f"{label}: a recorded test outcome needs evidence_refs")

        supersedes = item.get("supersedes")
        if supersedes is not None and (not isinstance(supersedes, list)
                                       or not all(isinstance(x, str) for x in supersedes)):
            errors.append(f"{label}: supersedes must be a list of mapping IDs")
        superseded_by = item.get("superseded_by")
        if superseded_by is not None and not isinstance(superseded_by, str):
            errors.append(f"{label}: superseded_by must be a mapping ID or null")

    # Supersession is explicit and two-way. No ID is renamed in place.
    by_id = {item.get("id"): item for item in items if isinstance(item, dict)}
    for item in items:
        if not isinstance(item, dict):
            continue
        label = item.get("id") or "mapping"
        for old in item.get("supersedes") or []:
            if old not in ids:
                errors.append(f"{label}: supersedes unknown mapping {old!r}")
            elif by_id[old].get("superseded_by") != item.get("id"):
                errors.append(f"{label}: supersession is not two-way with {old!r}")
        successor = item.get("superseded_by")
        if successor is not None:
            if successor not in ids:
                errors.append(f"{label}: superseded_by unknown mapping {successor!r}")
            elif item.get("id") not in (by_id[successor].get("supersedes") or []):
                errors.append(f"{label}: supersession is not two-way with {successor!r}")
            if item.get("status") != "superseded":
                errors.append(f"{label}: superseded_by needs status superseded")
        if item.get("status") == "superseded" and successor is None:
            errors.append(f"{label}: a superseded mapping needs superseded_by")

    if catalogue is not None and catalogue.get("govstack_mappings") != document:
        errors.append("data/catalogue.json govstack_mappings is stale; run tools/build.py")
    return errors


def upstream_changes_by_mapping(document):
    """Map each affected mapping ID to its (change, row) observation."""
    return {row["mapping_id"]: (change, row)
            for change in document.get("upstream_changes") or []
            for row in change["mappings"]}


def mapping_ids_for_requirement(document, requirement_id):
    """Sorted mapping IDs for an OCC requirement, independent of input order."""
    return sorted(item["id"] for item in document.get("items", [])
                  if item.get("occ_requirement_id") == requirement_id)


def mapping_ids_for_upstream(document, source_key, *, requirement_id=None, working_label=None):
    """Sorted mapping IDs for an upstream ID or provisional working label."""
    if (requirement_id is None) == (working_label is None):
        raise ValueError("give exactly one of requirement_id and working_label")
    return sorted(item["id"] for item in document.get("items", [])
                  if item.get("source_key") == source_key
                  and (item.get("upstream_requirement_id") == requirement_id if requirement_id is not None
                       else item.get("upstream_working_label") == working_label))
