#!/usr/bin/env python3
"""Validate the GovStack source register without using the network.

The register records which exact GovStack preview or published revision OCC
examined. The rules here deliberately separate a draft preview from a release
and preserve missing, unknown and explicitly absent values instead of filling
them in.
"""
import datetime
import re

ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
DISPLAYED_REVISION = re.compile(r"^[0-9a-fA-F]{7,40}$")
FULL_COMMIT = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SNAPSHOT_ID = re.compile(r"^[0-9a-f]{12}$")
URL = re.compile(r"^https?://")


OBSERVATION_FIELDS = (
    "declared_version",
    "upstream_urn",
    "immutable_commit",
    "release_date",
    "maturity",
    "licence",
)
ITEM_REQUIRED = (
    "id",
    "specification",
    "title",
    "block_id",
    "channel",
    "publication_status",
    "declared_version",
    "upstream_urn",
    "canonical_url",
    "preview_url",
    "repository",
    "ref",
    "immutable_commit",
    "displayed_revision",
    "snapshot_id",
    "snapshot_sha256",
    "reviewed_bytes",
    "release_date",
    "maturity",
    "licence",
    "checked_at",
    "retrieval_method",
    "review_status",
    "limitations",
    "discrepancies",
)


def _state(observation):
    """Return (state, value) for an observation object."""
    if not isinstance(observation, dict):
        return None, None
    return observation.get("state"), observation.get("value")


def _observation_errors(label, field, observation):
    errors = []
    state = observation.get("state") if isinstance(observation, dict) else None
    if state == "present":
        if not isinstance(observation.get("value"), str) or not observation["value"].strip():
            errors.append(f"{label}: {field} is present but has no value")
    elif state in {"missing", "unknown", "explicitly-absent"}:
        if not isinstance(observation.get("note"), str) or not observation["note"].strip():
            errors.append(f"{label}: {field} must state why it is {state}")
    else:
        errors.append(f"{label}: {field} has an invalid observation state {state!r}")
    return errors


def validate_govstack_sources(document, blocks, catalogue=None):
    """Return a list of problems in a GovStack source register.

    ``blocks`` may be block dictionaries or block identifiers. ``catalogue`` is
    optional; when supplied it must carry the same ``govstack_sources`` value
    (the generated export is checked for staleness here).
    """
    errors = []
    if not isinstance(document, dict):
        return ["GovStack source register must be a JSON object"]
    for field in ("schema_version", "status", "checked_at", "note", "sources"):
        if not document.get(field):
            errors.append(f"GovStack source register is missing {field}")
    if document.get("status") not in {"draft", "reviewed", "superseded"}:
        errors.append(f"GovStack source register: invalid status {document.get('status')!r}")
    if not DATE.match(str(document.get("checked_at", ""))):
        errors.append("GovStack source register: checked_at must be YYYY-MM-DD")

    block_rows = blocks if isinstance(blocks, (list, tuple)) else list(blocks or [])
    if block_rows and isinstance(block_rows[0], dict):
        block_ids = {b.get("id") for b in block_rows}
        by_id = {b.get("id"): b for b in block_rows}
    else:
        block_ids = set(block_rows)
        by_id = {}

    sources = document.get("sources")
    if not isinstance(sources, list) or not sources:
        return errors + ["GovStack source register must contain at least one source"]

    seen_ids = set()
    seen_keys = set()
    for index, item in enumerate(sources):
        if not isinstance(item, dict):
            errors.append(f"GovStack source[{index}]: must be an object")
            continue
        label = item.get("id") or f"GovStack source[{index}]"
        for field in ITEM_REQUIRED:
            if field not in item:
                errors.append(f"{label}: missing required field {field}")
        if not ID.match(str(item.get("id", ""))):
            errors.append(f"{label}: id must be a lowercase local key")
        if item.get("id") in seen_ids:
            errors.append(f"{label}: duplicate local key")
        seen_ids.add(item.get("id"))
        for field in ("specification", "title", "channel", "ref", "retrieval_method"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{label}: missing {field}")
        if item.get("publication_status") not in {"draft-preview", "published"}:
            errors.append(f"{label}: invalid publication_status {item.get('publication_status')!r}")
        if item.get("review_status") not in {"unreviewed", "reviewed"}:
            errors.append(f"{label}: invalid review_status {item.get('review_status')!r}")

        block_id = item.get("block_id")
        if block_id is not None:
            if block_id not in block_ids:
                errors.append(f"{label}: block_id {block_id!r} is not a known block")
            elif by_id and by_id.get(block_id, {}).get("origin") != "govstack":
                errors.append(f"{label}: block_id {block_id!r} is not a GovStack block")

        # canonical_url is null when no published page was found.
        for field in ("canonical_url", "preview_url", "repository"):
            if field == "canonical_url" and field in item and item[field] is None:
                continue
            if not URL.match(str(item.get(field, ""))):
                errors.append(f"{label}: invalid {field}")
        for field in OBSERVATION_FIELDS:
            if field in item:
                errors += _observation_errors(label, field, item[field])

        revision = str(item.get("displayed_revision", ""))
        if not DISPLAYED_REVISION.match(revision):
            errors.append(f"{label}: malformed displayed_revision {revision!r}")
        commit_state, commit_value = _state(item.get("immutable_commit"))
        if commit_state == "present":
            if not FULL_COMMIT.match(commit_value or ""):
                errors.append(f"{label}: immutable_commit must be a full 40-character commit")
            elif not commit_value.lower().startswith(revision.lower()):
                errors.append(f"{label}: immutable_commit does not begin with displayed_revision")
        snapshot_id = str(item.get("snapshot_id", ""))
        snapshot_digest = str(item.get("snapshot_sha256", ""))
        if not SNAPSHOT_ID.match(snapshot_id):
            errors.append(f"{label}: malformed snapshot_id {snapshot_id!r}")
        if not SHA256.match(snapshot_digest):
            errors.append(f"{label}: malformed snapshot_sha256")
        elif not snapshot_digest.startswith(snapshot_id):
            errors.append(f"{label}: snapshot_id is not the prefix of snapshot_sha256")
        reviewed = item.get("reviewed_bytes")
        if not isinstance(reviewed, dict) or not SHA256.match(str(reviewed.get("sha256", ""))):
            errors.append(f"{label}: reviewed_bytes needs a sha256")
        elif not str(reviewed.get("method", "")).strip():
            errors.append(f"{label}: reviewed_bytes needs a retrieval method")

        if not DATE.match(str(item.get("checked_at", ""))):
            errors.append(f"{label}: checked_at must be YYYY-MM-DD")
        limitations = item.get("limitations")
        if not isinstance(limitations, list) or not limitations or not all(
            isinstance(x, str) and x.strip() for x in limitations
        ):
            errors.append(f"{label}: limitations must be a non-empty list of strings")
        discrepancies = item.get("discrepancies")
        if not isinstance(discrepancies, list) or not all(
            isinstance(x, str) and x.strip() for x in discrepancies
        ):
            errors.append(f"{label}: discrepancies must be a list of strings")

        version_state, version_value = _state(item.get("declared_version"))
        if item.get("publication_status") == "published":
            if item.get("channel") == "beta-preview":
                errors.append(f"{label}: a beta-preview channel cannot be marked published")
            if version_state == "present" and "draft" in (version_value or "").lower():
                errors.append(f"{label}: draft declared_version cannot masquerade as published")
        elif item.get("publication_status") == "draft-preview":
            if item.get("channel") == "published":
                errors.append(f"{label}: a published channel cannot be marked as a draft preview")

        revision_key = commit_value if commit_state == "present" else revision
        key = (item.get("specification"), item.get("channel"), revision_key)
        if key in seen_keys:
            errors.append(f"{label}: duplicate specification/channel/revision key {key!r}")
        seen_keys.add(key)
        try:
            if DATE.match(str(item.get("checked_at", ""))):
                datetime.date.fromisoformat(item["checked_at"])
        except ValueError:
            errors.append(f"{label}: checked_at is not a real date")

    if catalogue is not None and catalogue.get("govstack_sources") != document:
        errors.append("data/catalogue.json govstack_sources is stale; run tools/build.py")
    return errors
