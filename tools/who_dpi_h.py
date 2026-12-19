#!/usr/bin/env python3
"""Consistency checks for the OCC reading of the WHO/ITU DPI-H Draft V1.0.

The checks are intentionally about referential integrity, provenance and the
limits of a claim. They do not award a review status: only a named reviewer can
do that. Import this module from the catalogue validator and the unit tests.
"""
import re

DATE_RE = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
DRAFT_V1_0_COUNTS = {'goals': 7, 'components': 12, 'layers': 2}
DRAFT_V1_0_LABEL = 'WHO/ITU DPI-H Draft V1.0'
DRAFT_V1_0_FUNCTIONAL_REQUIREMENT_COUNTS = {
    'lifelong-health-record': 21, 'terminology-service': 25,
    'logical-information-model-repository': 17,
}
RELATIONSHIPS = {'direct', 'partial', 'specialization', 'extension', 'alternative',
                 'potential-conflict', 'unmapped', 'outside-scope'}
REVIEWER_STATUSES = {'not-reviewed', 'in-review', 'reviewed'}


def _date(value):
    return bool(value and DATE_RE.match(str(value)))


def validate_alignment(components, goals, review, sources, blocks, requirements,
                       journey_ids, research_ids, gap_ids, catalogue=None):
    """Return a list of errors for the WHO DPI-H alignment records.

    Plain dicts are accepted so the same checks can exercise deliberately
    broken fixtures in tests. No files are read here.
    """
    errors = []
    block_ids = {b.get('id') for b in blocks}
    requirement_by_id = {r.get('id'): r for r in requirements}
    component_ids = {c.get('id') for c in components}
    goal_ids = {g.get('id') for g in goals.get('goals', [])}

    # Draft V1.0 is a fixed, published scope. Later editions may legitimately
    # change counts: use the edition's stated expectation rather than hard-code
    # today's totals for every future edition.
    expected = goals.get('expected_counts') or {}
    label = str(goals.get('source_edition') or '')
    actual_counts = {
        'goals': len(goals.get('goals', [])),
        'components': len(components),
        'layers': len({c.get('layer') for c in components if c.get('layer')}),
    }
    for key, actual in actual_counts.items():
        if expected.get(key) != actual:
            errors.append(f'WHO alignment: expected {key} {expected.get(key)!r}, found {actual}')
    if 'Draft V1.0' in label:
        for key, must in DRAFT_V1_0_COUNTS.items():
            if actual_counts[key] != must:
                errors.append(f'WHO alignment: Draft V1.0 must have {must} {key}, found {actual_counts[key]}')
            if expected.get(key) != must:
                errors.append(f'WHO alignment: Draft V1.0 expected_counts.{key} must be {must}')
    if not label:
        errors.append('WHO alignment: missing source edition on the goals dataset')

    seen_components = set()
    for c in components:
        cid = c.get('id')
        if cid in seen_components:
            errors.append(f'WHO component duplicate id: {cid}')
        seen_components.add(cid)
        if not c.get('name') or not c.get('summary'):
            errors.append(f'WHO component {cid}: missing name or summary')
        for bid in c.get('block_ids', []):
            if bid not in block_ids:
                errors.append(f'WHO component {cid}: unknown block id {bid}')
        if not c.get('block_ids'):
            errors.append(f'WHO component {cid}: no block ids')
        if not (c.get('source') or {}).get('edition'):
            errors.append(f'WHO component {cid}: missing source edition')
        if not (c.get('source') or {}).get('section'):
            errors.append(f'WHO component {cid}: missing source section')
        if not c.get('section') or not c.get('layer'):
            errors.append(f'WHO component {cid}: missing section or layer')
        if (c.get('layer'), c.get('section')) not in {
            ('foundational-shared-data', '3.5.3.1'), ('business-services', '3.5.3.2')}:
            errors.append(f'WHO component {cid}: layer and section disagree')
        if c.get('mapping_status') not in {'candidate', 'reviewed', 'withdrawn'}:
            errors.append(f'WHO component {cid}: bad mapping_status')
        if not c.get('mapping_rationale'):
            errors.append(f'WHO component {cid}: missing mapping rationale')
        rev = c.get('review') or {}
        if rev.get('reviewer_status') not in REVIEWER_STATUSES:
            errors.append(f'WHO component {cid}: bad reviewer status')
        if not _date(rev.get('source_checked_on')):
            errors.append(f'WHO component {cid}: missing or invalid source check date')
        if not rev.get('limitations'):
            errors.append(f'WHO component {cid}: missing limitations')
        # A verified mapping must carry a named reviewer and actual evidence.
        if c.get('mapping_status') == 'reviewed' or rev.get('reviewer_status') == 'reviewed':
            if rev.get('reviewer_status') != 'reviewed' or not rev.get('reviewer'):
                errors.append(f'WHO component {cid}: reviewed claim needs a named reviewer')
            if not rev.get('evidence'):
                errors.append(f'WHO component {cid}: reviewed claim needs evidence')
            if not _date(rev.get('reviewed_on')):
                errors.append(f'WHO component {cid}: reviewed claim needs a review date')

    seen_goals = set()
    for g in goals.get('goals', []):
        gid = g.get('id')
        if gid in seen_goals:
            errors.append(f'WHO goal duplicate id: {gid}')
        seen_goals.add(gid)
        if g.get('assessment') not in {'Strong', 'Partial', 'Limited'}:
            errors.append(f'WHO goal {gid}: bad editorial assessment')
        for cid in g.get('components', []):
            if cid not in component_ids:
                errors.append(f'WHO goal {gid}: unknown component {cid}')
        for jid in g.get('journey_ids', []):
            if jid not in journey_ids:
                errors.append(f'WHO goal {gid}: unknown journey {jid}')
        for rid in g.get('research_question_ids', []):
            if rid not in research_ids:
                errors.append(f'WHO goal {gid}: unknown research question {rid}')
        for gap_id in g.get('gap_ids', []):
            if gap_id not in gap_ids:
                errors.append(f'WHO goal {gid}: unknown gap {gap_id}')
        if not g.get('indicator'):
            errors.append(f'WHO goal {gid}: missing proposed indicator')

    seen_items = set()
    seen_pairs = set()
    for item in review.get('items', []):
        iid = item.get('id')
        if iid in seen_items:
            errors.append(f'Appendix C review duplicate id: {iid}')
        seen_items.add(iid)
        if item.get('component_id') not in component_ids:
            errors.append(f'Appendix C review {iid}: unknown component {item.get("component_id")}')
        if not item.get('source_edition'):
            errors.append(f'Appendix C review {iid}: missing source edition')
        if item.get('reviewer_status') not in REVIEWER_STATUSES:
            errors.append(f'Appendix C review {iid}: bad reviewer status')
        if item.get('reviewer_status') == 'reviewed':
            if not item.get('reviewer') or not _date(item.get('reviewed_on')):
                errors.append(f'Appendix C review {iid}: reviewed entry needs a named reviewer and date')
        for rel in item.get('relationships', []):
            rtype = rel.get('relationship')
            if rtype not in RELATIONSHIPS:
                errors.append(f'Appendix C review {iid}: unknown relationship {rtype!r}')
            bid = rel.get('block_id')
            if bid not in block_ids:
                errors.append(f'Appendix C review {iid}: unknown block id {bid}')
            if not rel.get('rationale'):
                errors.append(f'Appendix C review {iid}: missing rationale')
            if not rel.get('uncovered_parts'):
                errors.append(f'Appendix C review {iid}: missing uncovered parts')
            pair = (item.get('component_id'), bid, rtype)
            if pair in seen_pairs:
                errors.append(f'Appendix C review duplicate relationship: {pair}')
            seen_pairs.add(pair)
            for rid in rel.get('requirement_ids', []):
                if rid not in requirement_by_id:
                    errors.append(f'Appendix C review {iid}: unknown requirement {rid}')
                elif requirement_by_id[rid].get('block_id') != bid:
                    errors.append(f'Appendix C review {iid}: requirement {rid} does not belong to block {bid}')
            if rtype == 'outside-scope' and rel.get('relationship') in RELATIONSHIPS:
                pass
    reviewed_component_ids = {i.get('component_id') for i in review.get('items', [])}
    unreviewed = set(review.get('unreviewed_components', []))
    if unreviewed & reviewed_component_ids:
        errors.append('Appendix C review: a component is both listed as unreviewed and has a review item')
    if unreviewed | reviewed_component_ids != component_ids:
        errors.append('Appendix C review: every component must be reviewed or explicitly unreviewed')
    if not review.get('unreviewed_sections'):
        errors.append('Appendix C review: missing explicit unreviewed sections')
    if set(review.get('relationship_types', [])) != RELATIONSHIPS:
        errors.append('Appendix C review: relationship_types do not cover the supported vocabulary')

    fr_rows = review.get('functional_requirement_reviews', [])
    fr_ids = set()
    fr_by_component = {}
    for row in fr_rows:
        fid = row.get('id')
        if fid in fr_ids:
            errors.append(f'Appendix C functional review duplicate id: {fid}')
        fr_ids.add(fid)
        cid = row.get('component_id')
        if cid not in component_ids:
            errors.append(f'Appendix C functional review {fid}: unknown component {cid}')
        fr_by_component.setdefault(cid, []).append(row)
        if not row.get('source_edition'):
            errors.append(f'Appendix C functional review {fid}: missing source edition')
        if row.get('source_edition') != review.get('source_edition'):
            errors.append(f'Appendix C functional review {fid}: source edition differs from the register')
        if row.get('relationship') not in RELATIONSHIPS:
            errors.append(f'Appendix C functional review {fid}: unknown relationship {row.get("relationship")!r}')
        if row.get('reviewer_status') not in REVIEWER_STATUSES:
            errors.append(f'Appendix C functional review {fid}: bad reviewer status')
        if row.get('reviewer_status') == 'reviewed':
            if not row.get('reviewer') or not _date(row.get('reviewed_on')) or not row.get('evidence'):
                errors.append(f'Appendix C functional review {fid}: reviewed row needs reviewer, date and evidence')
        reqs = row.get('occ_requirement_ids', [])
        if row.get('relationship') == 'unmapped' and reqs:
            errors.append(f'Appendix C functional review {fid}: unmapped row must not claim requirements')
        if row.get('relationship') in ('partial', 'specialization', 'direct') and not reqs:
            errors.append(f'Appendix C functional review {fid}: {row.get("relationship")} row needs an OCC requirement candidate')
        if len(reqs) != len(set(reqs)):
            errors.append(f'Appendix C functional review {fid}: duplicate OCC requirement ids')
        for rid in reqs:
            if rid not in requirement_by_id:
                errors.append(f'Appendix C functional review {fid}: unknown requirement {rid}')
        if not row.get('uncovered_parts'):
            errors.append(f'Appendix C functional review {fid}: missing uncovered parts')
        if not row.get('paraphrase') or not row.get('rationale'):
            errors.append(f'Appendix C functional review {fid}: missing paraphrase or rationale')
    for requirement in requirements:
        rid = requirement.get('id')
        trace = requirement.get('derived_from', [])
        if not isinstance(trace, list):
            errors.append(f'requirement {rid}: derived_from must be a list')
            continue
        if any(not isinstance(fid, str) for fid in trace):
            errors.append(f'requirement {rid}: derived_from entries must be strings')
            continue
        if len(trace) != len(set(trace)):
            errors.append(f'requirement {rid}: duplicate derived_from ids')
        for fid in trace:
            if fid not in fr_ids:
                errors.append(f'requirement {rid}: unknown derived_from WHO review row {fid}')
    for cid, rows in fr_by_component.items():
        nums = sorted(r.get('source_number') for r in rows)
        if nums != list(range(1, len(rows) + 1)):
            errors.append(f'Appendix C functional review {cid}: source numbers are not contiguous from 1')
        if len({r.get('source_number') for r in rows}) != len(rows):
            errors.append(f'Appendix C functional review {cid}: duplicate source number')
    if 'Draft V1.0' in str(review.get('source_edition') or ''):
        for cid, expected in DRAFT_V1_0_FUNCTIONAL_REQUIREMENT_COUNTS.items():
            if len(fr_by_component.get(cid, [])) != expected:
                errors.append(f'Appendix C functional review: Draft V1.0 {cid} must have {expected} rows, found {len(fr_by_component.get(cid, []))}')
        unknown = sorted(set(fr_by_component) - set(DRAFT_V1_0_FUNCTIONAL_REQUIREMENT_COUNTS))
        if unknown:
            errors.append(f'Appendix C functional review: unexpected Draft V1.0 component rows {unknown}')

    source_ids = set()
    for s in sources.get('sources', []):
        sid = s.get('id')
        if sid in source_ids:
            errors.append(f'WHO source duplicate id: {sid}')
        source_ids.add(sid)
        for key in ('publisher', 'title', 'url', 'retrieved_at', 'verified_on', 'verification_scope'):
            if not s.get(key):
                errors.append(f'WHO source {sid}: missing {key}')
        if s.get('id') == 'who-itu-dpi-h-draft-v1' and s.get('edition') != 'Draft V1.0':
            errors.append('WHO source who-itu-dpi-h-draft-v1: expected edition Draft V1.0')
        if s.get('id') == 'who-itu-dpi-h-draft-v1' and not (s.get('digest') or {}).get('value'):
            errors.append('WHO source who-itu-dpi-h-draft-v1: missing digest')

    if catalogue is not None:
        exp = catalogue
        if [w.get('id') for w in exp.get('who_components', [])] != [c.get('id') for c in components]:
            errors.append('data/catalogue.json who_components is stale; run tools/build.py')
        if [g.get('id') for g in exp.get('who_goals', [])] != [g.get('id') for g in goals.get('goals', [])]:
            errors.append('data/catalogue.json who_goals is stale; run tools/build.py')
        if [i.get('id') for i in exp.get('who_review', {}).get('items', [])] != [i.get('id') for i in review.get('items', [])]:
            errors.append('data/catalogue.json who_review is stale; run tools/build.py')
        if [i.get('id') for i in exp.get('who_review', {}).get('functional_requirement_reviews', [])] != [i.get('id') for i in review.get('functional_requirement_reviews', [])]:
            errors.append('data/catalogue.json who_review functional requirement rows are stale; run tools/build.py')
    return errors


def validate_adjudication(adjudication, review, requirements, components, catalogue=None):
    """Validate the proposed coverage-decision register and its two-way links."""
    errors = []
    rows = {r.get('id'): r for r in review.get('functional_requirement_reviews', [])}
    reqs = {r.get('id'): r for r in requirements}
    comp_by_id = {c.get('id'): c for c in components}
    if adjudication.get('source_edition') != review.get('source_edition'):
        errors.append('WHO adjudication: source edition differs from review register')
    allowed_states = set(adjudication.get('decision_states', []))
    allowed_outcomes = set(adjudication.get('outcome_types', []))
    if 'proposed' not in allowed_states or 'accepted' not in allowed_states:
        errors.append('WHO adjudication: decision_states must include proposed and accepted')
    if 'add-requirement' not in allowed_outcomes:
        errors.append('WHO adjudication: outcome_types must include add-requirement')
    seen_ids = set()
    seen_rows = set()
    for d in adjudication.get('decisions', []):
        did = d.get('id')
        if did in seen_ids:
            errors.append(f'WHO adjudication duplicate id: {did}')
        seen_ids.add(did)
        if d.get('state') not in allowed_states:
            errors.append(f'WHO adjudication {did}: bad state {d.get("state")!r}')
        if d.get('outcome') not in allowed_outcomes:
            errors.append(f'WHO adjudication {did}: bad outcome {d.get("outcome")!r}')
        if d.get('priority') not in {'high', 'medium', 'low'}:
            errors.append(f'WHO adjudication {did}: bad priority')
        if not d.get('rationale') or not d.get('theme'):
            errors.append(f'WHO adjudication {did}: missing theme or rationale')
        tp = d.get('test_proposal') or {}
        if not tp.get('method') or not tp.get('acceptance_criteria') or not tp.get('negative_cases'):
            errors.append(f'WHO adjudication {did}: incomplete test proposal')
        if d.get('state') == 'proposed':
            if d.get('reviewer') or d.get('decided_on') or d.get('evidence'):
                errors.append(f'WHO adjudication {did}: proposed decision must not claim reviewer or evidence')
        elif d.get('state') in {'accepted', 'rejected', 'corrected', 'deferred'}:
            if not d.get('reviewer') or not _date(d.get('decided_on')):
                errors.append(f'WHO adjudication {did}: decided state needs reviewer and date')
        rids = d.get('requirement_review_ids', [])
        if not rids:
            errors.append(f'WHO adjudication {did}: no linked requirement review rows')
        if len(rids) != len(set(rids)):
            errors.append(f'WHO adjudication {did}: duplicate requirement review ids')
        for rid in rids:
            row = rows.get(rid)
            if not row:
                errors.append(f'WHO adjudication {did}: unknown requirement review id {rid}')
                continue
            if rid in seen_rows:
                errors.append(f'WHO adjudication {did}: requirement review row reused across decisions: {rid}')
            seen_rows.add(rid)
            if row.get('adjudication_id') != did:
                errors.append(f'WHO adjudication {did}: {rid} does not link back')
            if row.get('relationship') != 'unmapped':
                errors.append(f'WHO adjudication {did}: {rid} is not an unmapped requirement')
        pid = d.get('proposed_requirement_id')
        if d.get('outcome') == 'add-requirement':
            if not pid:
                errors.append(f'WHO adjudication {did}: add-requirement needs a proposed requirement id')
            elif pid not in reqs:
                errors.append(f'WHO adjudication {did}: unknown proposed requirement id {pid}')
            elif reqs[pid].get('status') != 'proposed':
                errors.append(f'WHO adjudication {did}: proposed requirement {pid} must have status proposed')
            else:
                row_bits = rows.get(rids[0], {}) if rids else {}
                comp = comp_by_id.get(row_bits.get('component_id'), {})
                if comp and reqs[pid].get('block_id') not in comp.get('block_ids', []):
                    errors.append(f'WHO adjudication {did}: proposed requirement {pid} is not in a mapped block')
                derived = reqs[pid].get('derived_from')
                trace = set(derived) if isinstance(derived, list) else set()
                for rid in rids:
                    if rid not in trace:
                        errors.append(f'WHO adjudication {did}: proposed requirement {pid} derived_from is missing {rid}')
                for rid in sorted(trace - set(rids)):
                    errors.append(f'WHO adjudication {did}: proposed requirement {pid} derived_from {rid} is not linked to this decision')
    for rid, row in rows.items():
        aid = row.get('adjudication_id')
        if aid and aid not in seen_ids:
            errors.append(f'WHO review row {rid}: unknown adjudication id {aid}')
    if catalogue is not None:
        exp = catalogue.get('who_adjudication', {})
        if [d.get('id') for d in exp.get('decisions', [])] != [d.get('id') for d in adjudication.get('decisions', [])]:
            errors.append('data/catalogue.json who_adjudication is stale; run tools/build.py')
    return errors
