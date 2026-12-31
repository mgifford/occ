/**
 * Shared read-only OCC knowledge service: the single authoritative tool contract.
 *
 * Imported by the Cloudflare Worker transport (`index.js`, Streamable HTTP) and by
 * the local stdio host (`tools/occ_mcp_host.mjs`, via `tools/occ_mcp.py`). Keeping
 * one implementation means a local and remote server cannot drift in tool names,
 * schemas, descriptions, resources or result shapes without the parity test
 * (`tests/mcp/parity_test.mjs`) failing.
 *
 * This module performs no network or file access. Callers inject `load(name)`
 * (a file under `data/`), `loadPath(path)` (a path such as `api/summary.json`)
 * and `knowledge()` (the generated `api/knowledge.json` bundle). No writes.
 */
import { createSearchEngine, related as relatedGraph } from '../../../assets/knowledge-search.js';

export const BASE = 'https://mgifford.github.io/occ/';
export const PROTOCOL = '2025-06-18';
export const SERVER = { name: 'occ-knowledge', version: '0.6.0' };

/**
 * PROPOSED server-level guidance, not served yet.
 *
 * MCP `initialize` can return `instructions`, and MCP Dojo is one host that folds
 * them into the model's system context. OCC does not return this string today:
 * the deployed Worker does not, and publishing a discovery card that claims a
 * capability the deployment does not serve would break the rule that discovery
 * metadata describes observed capability. The text is kept here as the single
 * authoritative draft so a controlled experiment (`tests/agent/`) can test it and
 * a later change can serve it from both transports together, after a redeploy.
 * See docs/mcp/server-instructions.md.
 */
export const INSTRUCTIONS =
  'Read-only OCC knowledge service. OCC is an independent discussion draft, not a clinical service, ' +
  'not clinical decision support and not an official initiative of any organization it references. ' +
  'Search first, then retrieve a record. Distinguish a retrieved record from evidence about the world: ' +
  'catalogue inclusion is not endorsement, certification, accessibility or conformance; a software ' +
  'licence is not clinical fitness; a Community Health score is a heuristic; a DPG, OHS or GovStack ' +
  'listing is not a compliance assessment; research review status does not verify every claim. ' +
  'Call get_collection_status before concluding anything about incomplete, stale or missing software ' +
  'evidence. Retrieve limitations, counterevidence and revision dates before drawing a conclusion. ' +
  'Never invent OCC ids, requirements, versions or dates. No patient data; do not use this service for ' +
  'diagnosis, medication or treatment decisions.';

const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
export const TOOLS = [
  { name: 'search', title: 'Search OCC knowledge',
    description: 'Search all OCC knowledge collections (journeys, research, blocks, requirements, gaps, software and the WHO DPI-H alignment) with ranked lexical matching, synonyms, spelling variants and phrase boosts. Use this first; then use get_* or get_related for detail.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      query: { type: 'string', description: 'Natural-language words or a phrase.' },
      kind: { type: 'string', enum: ['journeys', 'research', 'research-agenda', 'research-publications', 'research-references', 'research-methods', 'blocks', 'requirements', 'gaps', 'software', 'transitions', 'migration-questions', 'governance', 'governance-questions', 'organizations', 'who-alignment'], description: 'Optional collection filter.' },
      filters: { type: 'object', description: 'Optional field filters combined with AND. Supported keys: organization, language, standard, block, maturity, lifecycle, capability.',
        properties: { organization: { type: 'string' }, language: { type: 'string' }, standard: { type: 'string' },
          block: { type: 'string' }, maturity: { type: 'string' }, lifecycle: { type: 'string' },
          capability: { type: 'string' } } },
      limit: { type: 'integer', minimum: 1, maximum: 50, description: 'Maximum results (default 8).' } }, required: ['query'] },
    outputSchema: { type: 'object', properties: { query: { type: 'string' }, count: { type: 'integer' }, results: { type: 'array' } } } },
  { name: 'get_block', title: 'Get building block',
    description: 'Get one OCC building block by id, with purpose, contract, requirements, software and related records.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_software', title: 'Get software record',
    description: 'Get one software record by id, with licence, repositories, limitations, standards, DPG status, Open Health Stack status (OHS, AIC) and health status.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_journey', title: 'Get patient or care journey',
    description: 'Get one design-scenario journey by id, including people, barriers, proposed future, failure handling, accessibility and evidence status.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'list_journeys', title: 'List journeys',
    description: 'List OCC design-scenario journeys. Use get_journey for a full record.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {} } },
  { name: 'get_gap', title: 'Get gap',
    description: 'Get one gap register entry by id, including why it matters, deliverable, proof and affected blocks.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_requirement', title: 'Get requirement',
    description: 'Get one OCC requirement by id, including statement, rationale, verification and block.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] } },
  { name: 'get_related', title: 'Follow relationships',
    description: 'Traverse typed relationships from a record (journey, research, block, requirement, gap or software) with bounded depth and limit. Explicit and inferred edges are labelled.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      id: { type: 'string', description: 'Record key or global id, e.g. caregiver-delegation or research:caregiver-delegation.' },
      depth: { type: 'integer', minimum: 1, maximum: 3, description: 'Traversal depth (default 1).' },
      limit: { type: 'integer', minimum: 1, maximum: 100, description: 'Maximum nodes (default 20).' } }, required: ['id'] } },
  { name: 'get_evidence', title: 'Get evidence records',
    description: 'Get research evidence for a record or id, preserving findings, limitations, counterevidence, source access, verification date, review status, review notes and source identifiers.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'list_requirements', title: 'List requirements',
    description: 'List OCC requirements, optionally filtered by block id.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { block_id: { type: 'string' } } } },
  { name: 'list_gaps', title: 'List gaps',
    description: 'List open OCC gaps, optionally filtered by priority.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { priority: { type: 'string' } } } },
  { name: 'get_research', title: 'Get research record',
    description: 'Get one or all patient-experience research records, including limits, source access, verification dates and review status. When an id matches, also returns a proposed research agenda question (OCC-RQ-*), working-paper metadata (OCC-WP-*), cited reference (OCC-REF-*), research method, or the research programme overview. Preferred for records; use get_evidence for relationships.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'get_health', title: 'Get software health',
    description: 'Get the GitHub health snapshot for one or all software records. Heuristic, not certification.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { software_id: { type: 'string' } } } },
  { name: 'list_dpg', title: 'List DPG matches',
    description: 'List Digital Public Good registry matches, optionally filtered by status. Not found does not prove non-registration.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { status: { type: 'string', enum: ['registered', 'not-found', 'unknown'] } } } },
  { name: 'get_technical_profile', title: 'Get Technical Profile',
    description: 'Get bounded language, manifest, build and deployment observations for one software record. Not a runtime, security or conformance assessment.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { software_id: { type: 'string' } }, required: ['software_id'] } },
  { name: 'list_technologies', title: 'List detected technologies',
    description: 'List technology identifiers detected in measured Technical Profiles, optionally filtered by category.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { category: { type: 'string' } } } },
  { name: 'find_software_by_technology', title: 'Find software by technology',
    description: 'Find software records whose measured Technical Profile includes a technology id. Absence is not proof of non-use.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      technology: { type: 'string' },
      category: { type: 'string' } }, required: ['technology'] } },
  { name: 'compare_software', title: 'Compare software',
    description: 'Compare two to five software records across licence, health, DPG/OHS status, capabilities and Technical Profile coverage. Does not rank clinical suitability.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {
      ids: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 5 } }, required: ['ids'] } },
  { name: 'get_transition', title: 'Get transition pattern',
    description: 'Get one migration transition pattern by id, or list all patterns when no id is given. Includes definition, starting conditions, risks, accessibility and governance implications, rollback, evidence, building blocks, candidate software and references. Proposed guidance, not clinical approval.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string' } } } },
  { name: 'get_governance', title: 'Get patient-centred governance',
    description: 'Get OCC patient-centred information-governance principles, standards assessments, authorization model, lifecycle events, revocation classes, evidence model, procurement acceptance evidence, readiness dimensions and research questions. Proposed architectural interpretation, not a consent standard, legal advice or clinical validation. Call without an id for an index; call with principle-<id>, standard-<id>, event-<id>, category-<id>, a governance research question id, or an OCC requirement id for detail.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string', description: 'Optional governance record id, research question id, or OCC requirement id.' } } } },
  { name: 'get_who_dpi_h', title: 'Get WHO/ITU DPI-H alignment',
    description: 'Get OCC’s provisional alignment with WHO/ITU DPI-H Draft V1.0. With no id, return seven goal summaries, twelve component summaries, review status and sources. With id, return one local goal (G1-G7), component id, Appendix C review id, functional-requirement review id, coverage-decision id or source id. Includes dates, limitations and stable ids; no WHO endorsement or conformance claim.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: { id: { type: 'string', description: 'Optional local goal id (G1-G7), WHO/ITU component id, local Appendix C review id or source id.' } } } },
  { name: 'get_govstack_mapping', title: 'Get reviewed GovStack mapping',
    description: 'Get the reviewed OCC-to-GovStack Wallet or Document Management mapping and its exact source: source URL, edition, revision, module, mapping status, evidence scope, affected journeys and unresolved limitations. Look up by OCC requirement id, mapping id, source key, or upstream requirement id/working label. Never accepts a URL and never reads unreviewed monitor candidates. A successful vaccination-credential check is not authority to read the whole history; document access needs its own exact-version grant.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', additionalProperties: false, properties: {
      mapping_id: { type: 'string', description: 'Reviewed mapping id, for example GVM-WALLET-001.' },
      occ_requirement_id: { type: 'string', description: 'OCC requirement id, for example OCC-GOVSTACK-WALLET-R001.' },
      source_key: { type: 'string', description: 'Reviewed source register id, for example govstack-wallet-beta-preview-180a420b.' },
      upstream_requirement_id: { type: 'string', description: 'Upstream requirement id within the selected source.' },
      upstream_working_label: { type: 'string', description: 'Upstream provisional working label, for example DOC-4.' },
      compare_source_key: { type: 'string', description: 'Optional second reviewed source key. Compares both reviewed snapshots only when both exist; no candidate or fetched revision is used.' } } } },
  { name: 'get_collection_status', title: 'Get collection status',
    description: 'Get coverage, snapshot dates and last collection attempt for the health, technical and repository datasets.',
    annotations: READ_ONLY,
    inputSchema: { type: 'object', properties: {} } },
];

export const RESOURCES = {
  'occ://catalogue': { path: 'data/catalogue.json', name: 'OCC catalogue', description: 'Blocks, software, requirements and foundation metadata.', url: BASE + 'data/catalogue.json' },
  'occ://software': { path: 'data/software.json', name: 'Software records', description: 'Software records with licensing, limits and implementations.', url: BASE + 'data/software.json' },
  'occ://requirements': { path: 'data/requirements.json', name: 'Requirements', description: 'OCC requirements and verification expectations.', url: BASE + 'data/requirements.json' },
  'occ://gaps': { path: 'data/gaps.json', name: 'Gap register', description: 'Open OCC gaps and proposed deliverables.', url: BASE + 'data/gaps.json' },
  'occ://transitions': { path: 'data/transitions.json', name: 'Transition guidance', description: 'Transition principles, pattern library, planner rules, migration assurance dimensions, procurement packages, readiness dimensions and research questions.', url: BASE + 'data/transitions.json' },
  'occ://governance': { path: 'data/governance.json', name: 'Patient-centred governance', description: 'Principles, information categories, authorization model, lifecycle events, revocation classes, standards assessments, evidence model, procurement acceptance evidence, readiness dimensions and research questions.', url: BASE + 'data/governance.json' },
  'occ://organizations': { path: 'data/organizations.json', name: 'Organizations', description: 'Organizations associated with software records, with roles, evidence and limits.', url: BASE + 'data/organizations.json' },
  'occ://research': { path: 'data/research.json', name: 'Patient-experience research', description: 'Research records with findings, limitations and counterevidence.', url: BASE + 'data/research.json' },
  'occ://research-programme': { path: 'data/research-programme.json', name: 'Research programme', description: 'Proposed research agenda questions, working-paper metadata, cited contextual references and research methods.', url: BASE + 'data/research-programme.json' },
  'occ://who-dpi-h': { path: 'api/who-dpi-h.json', name: 'WHO DPI-H alignment', description: 'WHO/ITU DPI-H Draft V1.0 alignment: local goals, candidate component mappings, proposed Appendix C review entries and source observations. Provisional; no endorsement or conformance claim.', url: BASE + 'api/who-dpi-h.json' },
  'occ://journeys': { path: 'api/journeys.json', name: 'Journeys', description: 'Design-scenario journeys and their explicit relationships.', url: BASE + 'api/journeys.json' },
  'occ://relationships': { path: 'api/related.json', name: 'Knowledge relationships', description: 'Typed graph nodes and edges, explicit and inferred.', url: BASE + 'api/related.json' },
  'occ://manifest': { path: 'api/summary.json', name: 'Knowledge manifest', description: 'Snapshot, counts, review status and known limitations.', url: BASE + 'api/summary.json' },
  'occ://software-health': { path: 'data/software-health.json', name: 'Health snapshot', description: 'GitHub health signals for software records.', url: BASE + 'data/software-health.json' },
  'occ://ohs-status': { path: 'data/ohs-status.json', name: 'Open Health Stack status', description: 'Software from the Open Health Stack Foundation (OHS) and its AI Commons pillar (AIC), with the foundation tools not in the catalogue.', url: BASE + 'data/ohs-status.json' },
  'occ://dpg-status': { path: 'data/dpg-status.json', name: 'DPG registry status', description: 'Third-party Digital Public Good match status.', url: BASE + 'data/dpg-status.json' },
  'occ://software-technical': { path: 'data/software-technical.json', name: 'Technical Profiles', description: 'Bounded language, manifest, build and deployment observations with provenance.', url: BASE + 'data/software-technical.json' },
  'occ://technologies': { path: 'api/technologies.json', name: 'Technology index', description: 'Detected technology identifiers and the software records that use them.', url: BASE + 'api/technologies.json' },
  'occ://collection-status': { path: 'api/collection-status.json', name: 'Collection status', description: 'Coverage, snapshot dates and last collection attempt for health, technical and repository datasets.', url: BASE + 'api/collection-status.json' },
  'occ://summary': { path: null, name: 'OCC summary', description: 'Counts and foundation summary.', url: BASE + 'api/summary.json' },
};

/**
 * Build the service over injected data access. All three accessors are async so
 * the Worker can fetch over HTTP with a cache and the local host can read files.
 *
 * @param {object} io
 * @param {(name: string) => Promise<any>} io.load      read `data/<name>`
 * @param {(path: string) => Promise<any>} io.loadPath  read a repo-relative path such as `api/summary.json`
 * @param {() => Promise<any>} io.knowledge              read the generated knowledge bundle
 */
export function createService({ load, loadPath, knowledge }) {
  let engineCache = null;

  /** Optional load that tolerates a missing file for either kind of loader.
   *  A loader may return a value or a promise, and may throw or reject; callers
   *  must not assume it is a promise (an evaluation shim learned this the hard way). */
  async function loadOptional(name, fallback) {
    try {
      const value = await load(name);
      return value ?? fallback;
    } catch {
      return fallback;
    }
  }

  async function engine() {
    const bundle = await knowledge();
    const fingerprint = bundle.manifest?.data_fingerprint || null;
    if (!engineCache || engineCache.fingerprint !== fingerprint) {
      engineCache = { fingerprint, engine: createSearchEngine(bundle) };
    }
    return engineCache.engine;
  }

  async function summary() {
    try { return await loadPath('api/summary.json'); }
    catch {
      const catalogue = await load('catalogue.json');
      return { name: 'Open Care Commons', url: BASE, manifest: { counts: {
        blocks: catalogue.blocks?.length || 0, software: catalogue.software?.length || 0,
        requirements: catalogue.requirements?.length || 0 } },
        note: 'Independent discussion draft. No conformance, clinical or deployment claim.' };
    }
  }

  async function search(args) {
    const query = String(args.query || '').trim();
    if (!query) return [];
    return (await engine()).search(query, { kind: args.kind, limit: args.limit, filters: args.filters });
  }

  function findDoc(bundle, collection, id) {
    return (bundle.documents || []).find(d => d.collection === collection && d.key === id) || null;
  }

  function govstackSourceView(source) {
    if (!source) return null;
    return {
      source_key: source.id,
      title: source.title,
      specification: source.specification,
      channel: source.channel,
      publication_status: source.publication_status,
      edition: source.declared_version?.value ?? null,
      edition_state: source.declared_version?.state ?? 'unknown',
      revision: source.immutable_commit?.value ?? null,
      displayed_revision: source.displayed_revision ?? null,
      source_url: source.canonical_url,
      preview_url: source.preview_url,
      repository: source.repository,
      ref: source.ref,
      snapshot_id: source.snapshot_id,
      snapshot_sha256: source.snapshot_sha256,
      checked_at: source.checked_at,
      review_status: source.review_status,
      maturity: source.maturity,
      release_date: source.release_date,
      licence: source.licence,
      limitations: source.limitations || [],
      discrepancies: source.discrepancies || [],
    };
  }

  async function call(name, args = {}) {
    if (name === 'search') return search(args);
    if (name === 'get_block') {
      const c = await load('catalogue.json');
      const item = (c.blocks || []).find(x => x.id === args.id);
      if (!item) throw new Error('unknown block id');
      return item;
    }
    if (name === 'get_software') {
      const c = await load('catalogue.json');
      const item = (c.software || []).find(x => x.id === args.id);
      if (!item) throw new Error('unknown software id');
      const [health, dpg, ohs, graph] = await Promise.all([load('software-health.json'), load('dpg-status.json'),
        loadOptional('ohs-status.json', { items: [] }), knowledge()]);
      return { software: item,
        health: (health.items || []).find(x => x.software_id === item.id) || null,
        dpg: (dpg.items || []).find(x => x.software_id === item.id) || null,
        ohs: (ohs.items || []).find(x => x.software_id === item.id) || null,
        related: relatedGraph(graph, `software:${item.id}`, { depth: 1, limit: 20 }) };
    }
    if (name === 'get_journey') {
      const item = findDoc(await knowledge(), 'journeys', args.id);
      if (!item) throw new Error('unknown journey id');
      return item;
    }
    if (name === 'list_journeys') {
      return (await knowledge()).documents.filter(d => d.collection === 'journeys');
    }
    if (name === 'get_gap') {
      const item = findDoc(await knowledge(), 'gaps', args.id);
      if (!item) throw new Error('unknown gap id');
      return item;
    }
    if (name === 'get_requirement') {
      const item = findDoc(await knowledge(), 'requirements', args.id);
      if (!item) throw new Error('unknown requirement id');
      return item;
    }
    if (name === 'get_related') {
      const graph = await knowledge();
      const result = relatedGraph(graph, args.id, { depth: args.depth, limit: args.limit });
      if (!result) throw new Error('unknown record id');
      return result;
    }
    if (name === 'get_evidence') {
      const bundle = await knowledge();
      const research = bundle.documents.filter(d => d.collection === 'research');
      if (!args.id) return { records: research, note: 'Research status is not verification of every claim.' };
      if (research.some(d => d.key === args.id || d.id === args.id)) {
        return { records: research.filter(d => d.key === args.id || d.id === args.id), note: 'Review status and limitations travel with the record.' };
      }
      const graph = relatedGraph(bundle, args.id, { depth: 2, limit: 100 });
      if (!graph) throw new Error('unknown record id');
      const ids = new Set(graph.nodes.filter(n => n.collection === 'research').map(n => n.id));
      return { records: research.filter(d => ids.has(d.id)), edges: graph.edges, note: 'Research linked to the requested record; review status and limitations travel with each record.' };
    }
    if (name === 'list_requirements') {
      const c = await load('catalogue.json');
      return (c.requirements || []).filter(r => !args.block_id || r.block_id === args.block_id);
    }
    if (name === 'list_gaps') {
      const g = await load('gaps.json');
      return (g.items || []).filter(x => !args.priority || x.priority === args.priority);
    }
    if (name === 'get_research') {
      const r = await load('research.json');
      if (!args.id) return r.items || [];
      const item = (r.items || []).find(x => x.id === args.id);
      if (item) return item;
      const p = await load('research-programme.json');
      if (args.id === 'overview') return { ...p.overview, record_type: 'research-overview', status: p.status };
      if (args.id === 'pending-from-source') return { record_type: 'research-pending-elements', status: 'pending', pending_elements: p.pending_elements || [] };
      const question = (p.questions || []).find(x => x.id === args.id);
      if (question) return { ...question, record_type: 'research-agenda' };
      const publication = (p.publications || []).find(x => x.id === args.id);
      if (publication) return { ...publication, record_type: 'research-publication' };
      const reference = (p.references || []).find(x => x.id === args.id);
      if (reference) return { ...reference, record_type: 'research-reference' };
      const method = (p.methods || []).find(x => x.id === args.id);
      if (method) return { ...method, record_type: 'research-method' };
      throw new Error('unknown research, research programme or publication id');
    }
    if (name === 'get_health') {
      const h = await load('software-health.json');
      if (!args.software_id) return h.items || [];
      const item = (h.items || []).find(x => x.software_id === args.software_id);
      if (!item) throw new Error('no health record for software id');
      return item;
    }
    if (name === 'list_dpg') {
      const d = await load('dpg-status.json');
      return (d.items || []).filter(x => !args.status || x.status === args.status);
    }
    if (name === 'get_technical_profile') {
      const technical = await load('software-technical.json');
      const item = (technical.items || []).find(x => x.software_id === args.software_id);
      if (!item) throw new Error('unknown software id');
      return item;
    }
    if (name === 'list_technologies') {
      const index = await loadPath('api/technologies.json');
      return { technologies: (index.technologies || []).filter(x => !args.category || x.category === args.category) };
    }
    if (name === 'find_software_by_technology') {
      const technology = String(args.technology || '').trim();
      if (!technology) throw new Error('technology is required');
      const [technical, catalogue] = await Promise.all([load('software-technical.json'), load('catalogue.json')]);
      const names = new Map((catalogue.software || []).map(x => [x.id, x.name]));
      const results = (technical.items || []).filter(item => (item.technologies || [])
        .some(t => t.id === technology && (!args.category || t.category === args.category)))
        .map(item => ({ software_id: item.software_id, name: names.get(item.software_id) || item.software_id,
          coverage: item.coverage?.state, matching: (item.technologies || [])
            .filter(t => t.id === technology && (!args.category || t.category === args.category))
            .map(t => ({ category: t.category, technical_role: t.technical_role, evidence: t.evidence })) }));
      return { technology, category: args.category || null, results,
        note: 'Only measured Technical Profiles are searchable; absence is not proof of non-use.' };
    }
    if (name === 'compare_software') {
      const ids = Array.isArray(args.ids) ? [...new Set(args.ids)] : [];
      if (ids.length < 2 || ids.length > 5) throw new Error('ids must contain 2 to 5 software ids');
      const [catalogue, health, technical, dpg, ohs] = await Promise.all([
        load('catalogue.json'), load('software-health.json'), load('software-technical.json'),
        load('dpg-status.json'), loadOptional('ohs-status.json', { items: [] })]);
      const records = ids.map(id => {
        const software = (catalogue.software || []).find(x => x.id === id);
        if (!software) throw new Error(`unknown software id: ${id}`);
        const h = (health.items || []).find(x => x.software_id === id) || null;
        const profile = (technical.items || []).find(x => x.software_id === id) || null;
        return {
          software_id: id, name: software.name, licence: software.licensing?.classification,
          health: h ? { score: h.score, band: h.band, coverage: h.quality?.coverage,
            freshness: h.freshness, last_attempt: h.last_attempt } : null,
          dpg: (dpg.items || []).find(x => x.software_id === id) || null,
          ohs: (ohs.items || []).find(x => x.software_id === id) || null,
          capabilities: software.capabilities || [],
          technical: profile ? { coverage: profile.coverage,
            languages: (profile.technologies || []).filter(t => t.category === 'language'),
            technologies: (profile.technologies || []).filter(t => t.category !== 'language') } : null,
        };
      });
      return { ids, records, note: 'Comparison only; not a ranking of clinical suitability, security or conformance.' };
    }
    if (name === 'get_transition') {
      const transitions = await load('transitions.json');
      const patterns = transitions.patterns || [];
      if (!args.id) {
        return { patterns: patterns.map(p => ({ id: p.id, name: p.name, definition: p.definition,
            maturity_note: 'proposed guidance, not validated', source_checked_at: p.source_checked_at })),
          note: 'Proposed transition patterns. Use an id for full conditions, risks, evidence and references.' };
      }
      const pattern = patterns.find(p => p.id === args.id);
      if (!pattern) throw new Error('unknown transition pattern id');
      const ids = new Set(pattern.research_question_ids || []);
      const pkgIds = new Set(pattern.procurement_packages || []);
      return { pattern,
        research_questions: (transitions.research_questions || []).filter(r => ids.has(r.id)),
        procurement_packages: (transitions.procurement_packages || []).filter(p => pkgIds.has(p.id)),
        note: 'Proposed guidance. Structural validation and documentary evidence do not establish clinical correctness.' };
    }
    if (name === 'get_governance') {
      const g = await load('governance.json');
      const note = 'Proposed patient-centred information governance. Not a normative consent standard, legal advice or clinical validation.';
      if (!args.id) {
        return {
          note, checked_at: g.checked_at, status: g.status,
          counts: { principles: g.principles.length, information_categories: g.information_categories.length,
            decision_inputs: g.authorization_model.decision_inputs.length, representation_options: g.authorization_model.representation_options.length,
            lifecycle_events: g.lifecycle_events.length, revocation_classes: g.revocation_classes.length,
            standards: g.standards.length, evidence_levels: g.evidence_model.levels.length,
            procurement_acceptance: g.procurement_acceptance.length, readiness_dimensions: g.readiness_dimensions.length,
            research_questions: g.research_questions.length, related_oln: g.related_oln.length },
          principles: g.principles.map(p => ({ id: 'principle-' + p.id, statement: p.statement, implementation_status: p.implementation_status })),
          standards: g.standards.map(s => ({ id: 'standard-' + s.id, name: s.name, category: s.category, specification_status: s.specification_status })),
          lifecycle_events: g.lifecycle_events.map(e => ({ id: 'event-' + e.id, event: e.event })),
          information_categories: g.information_categories.map(c => ({ id: 'category-' + c.id, name: c.name })),
          research_questions: g.research_questions.map(r => ({ id: r.id, question: r.question, category: r.category, gap_ids: r.gap_ids })),
          related_oln: g.related_oln.map(o => ({ id: o.id, url: o.url, title: o.title, verification: o.verification })),
          boundaries: {
            international_standards: 'Specifications and profiles as published; status and limits are dated readings, not conformance tests.',
            public_research_findings: 'Public research records with their own method, limits and review status.',
            oln_synthesis: 'Referenced OLN records retain their own verification status and are not OCC endorsements.',
            occ_architectural_proposals: 'OCC principles, requirements and journeys are proposals, not established clinical practice.',
            experimental_implementations: 'The synthetic authorization experiment and candidate software are labelled experimental or not assessed.',
            verified_test_evidence: 'Only OCC self-tests and the synthetic experiment exist; no independent clinical or conformance verification is claimed.',
            unresolved_questions: 'Open research questions and gaps remain open; absence of evidence is stated rather than filled.',
          },
          hint: 'Call again with an id for full detail. Building blocks, requirements, journeys and software are available through their existing tools.' };
      }
      const id = String(args.id);
      if (id.startsWith('principle-')) {
        const item = g.principles.find(p => p.id === id.slice('principle-'.length));
        if (!item) throw new Error('unknown governance principle id');
        return { type: 'principle', record: item, note };
      }
      if (id.startsWith('standard-')) {
        const item = g.standards.find(s => s.id === id.slice('standard-'.length));
        if (!item) throw new Error('unknown governance standard id');
        return { type: 'standard', record: item, note };
      }
      if (id.startsWith('event-')) {
        const item = g.lifecycle_events.find(e => e.id === id.slice('event-'.length));
        if (!item) throw new Error('unknown lifecycle event id');
        return { type: 'lifecycle-event', record: item, note };
      }
      if (id.startsWith('category-')) {
        const item = g.information_categories.find(c => c.id === id.slice('category-'.length));
        if (!item) throw new Error('unknown information category id');
        return { type: 'information-category', record: item, note };
      }
      const question = g.research_questions.find(r => r.id === id);
      if (question) {
        const gaps = await load('gaps.json');
        return { type: 'research-question', record: question,
          related_gaps: (gaps.items || []).filter(x => (question.gap_ids || []).includes(x.id)), note };
      }
      if (/^OCC-[A-Z0-9-]+-R[0-9]{3}$/.test(id)) {
        const acceptance = g.procurement_acceptance.find(a => a.requirement_id === id);
        const catalogue = await load('catalogue.json');
        const requirement = (catalogue.requirements || []).find(r => r.id === id);
        if (!requirement && !acceptance) throw new Error('unknown requirement id');
        return { type: 'requirement', requirement: requirement || null, acceptance_evidence: acceptance || null, note };
      }
      throw new Error('unknown governance id');
    }
    if (name === 'get_who_dpi_h') {
      const who = await loadPath('api/who-dpi-h.json');
      const note = 'Provisional OCC interpretation of WHO/ITU DPI-H Draft V1.0. Candidate mappings only; Appendix C is not reviewed. No WHO or ITU endorsement, conformance or certification claim.';
      const id = args.id ? String(args.id) : '';
      if (!id) {
        return {
          source_edition: who.source_edition,
          counts: { goals: who.goals.goals.length, components: who.components.length,
            layers: new Set(who.components.map(c => c.layer)).size,
            appendix_c_entries: who.appendix_c_review.items.length,
            functional_requirement_reviews: (who.appendix_c_review.functional_requirement_reviews || []).length,
            coverage_decisions: ((who.adjudication || {}).decisions || []).length },
          goals: who.goals.goals.map(g => ({ id: g.id, title: g.title, assessment: g.assessment })),
          components: who.components.map(c => ({ id: c.id, name: c.name, section: c.section,
            layer: c.layer, reviewer_status: c.review.reviewer_status, block_ids: c.block_ids })),
          appendix_c_review: { items: who.appendix_c_review.items.map(i => ({ id: i.id,
            component_id: i.component_id, reviewer_status: i.reviewer_status })),
            unreviewed_components: who.appendix_c_review.unreviewed_components,
            unreviewed_sections: who.appendix_c_review.unreviewed_sections },
          sources: (who.sources.sources || []).map(s => ({ id: s.id, title: s.title,
            publisher: s.publisher, edition: s.edition || null, url: s.url,
            retrieved_at: s.retrieved_at, verified_on: s.verified_on })),
          coverage_decisions: ((who.adjudication || {}).decisions || []).map(d => ({ id: d.id,
            theme: d.theme, state: d.state, outcome: d.outcome,
            proposed_requirement_id: d.proposed_requirement_id || null })),
          note
        };
      }
      const goal = who.goals.goals.find(g => g.id === id);
      if (goal) return { type: 'goal', record: goal, note };
      const component = who.components.find(c => c.id === id);
      if (component) return { type: 'component', record: component,
        appendix_c_review: who.appendix_c_review.items.filter(i => i.component_id === id),
        functional_requirement_reviews: (who.appendix_c_review.functional_requirement_reviews || []).filter(r => r.component_id === id),
        note };
      const review = who.appendix_c_review.items.find(i => i.id === id);
      if (review) return { type: 'appendix-c-review', record: review, note };
      const fr = (who.appendix_c_review.functional_requirement_reviews || []).find(r => r.id === id);
      if (fr) return { type: 'appendix-c-functional-requirement-review', record: fr, note };
      const decision = ((who.adjudication || {}).decisions || []).find(d => d.id === id);
      if (decision) return { type: 'coverage-decision', record: decision, note };
      const source = (who.sources.sources || []).find(s => s.id === id);
      if (source) return { type: 'source', record: source, note };
      throw new Error('unknown WHO DPI-H id');
    }
    if (name === 'get_govstack_mapping') {
      const allowed = new Set(['mapping_id', 'occ_requirement_id', 'source_key',
        'upstream_requirement_id', 'upstream_working_label', 'compare_source_key']);
      const keys = Object.keys(args || {});
      const unknownKeys = keys.filter(key => !allowed.has(key));
      if (unknownKeys.length) throw new Error(`unknown argument(s): ${unknownKeys.join(', ')}`);
      for (const key of keys) {
        if (typeof args[key] !== 'string') throw new Error(`${key} must be a string`);
        if (/^[a-z][a-z0-9+.-]*:\/\//i.test(args[key].trim())) {
          throw new Error('URL values are not accepted; pass a reviewed OCC mapping id, source key, requirement id or working label');
        }
      }
      if (args.compare_source_key && !args.source_key) {
        throw new Error('compare_source_key requires source_key');
      }
      const catalogue = await load('catalogue.json');
      const sourceDoc = catalogue.govstack_sources || { sources: [] };
      const mappingDoc = catalogue.govstack_mappings || { items: [] };
      const procurement = catalogue.govstack_procurement?.items || [];
      const journeys = (await load('journeys.json')).items || [];
      const sources = sourceDoc.sources || [];
      const sourceById = Object.fromEntries(sources.map(s => [s.id, s]));
      const journeyById = Object.fromEntries(journeys.map(j => [j.id, j]));
      const mappings = mappingDoc.items || [];
      const lookupKeys = ['mapping_id', 'occ_requirement_id', 'source_key',
        'upstream_requirement_id', 'upstream_working_label'];
      const hasLookup = lookupKeys.some(key => args[key] !== undefined && args[key].trim() !== '');
      if (!hasLookup) {
        return {
          state: 'reviewed-index',
          checked_at: mappingDoc.checked_at,
          mapping_status: mappingDoc.status,
          source_register: mappingDoc.source_register,
          counts: { sources: sources.length, mappings: mappings.length,
            occ_requirement_ids: new Set(mappings.map(m => m.occ_requirement_id)).size },
          sources: sources.map(govstackSourceView),
          usage: 'Pass one or more of mapping_id, occ_requirement_id, source_key, upstream_requirement_id or upstream_working_label. compare_source_key is optional with source_key.',
          limitations: mappingDoc.limitations || [],
          note: mappingDoc.note,
        };
      }
      let rows = mappings.slice();
      if (args.mapping_id !== undefined) rows = rows.filter(m => m.id === args.mapping_id);
      if (args.occ_requirement_id !== undefined) rows = rows.filter(m => m.occ_requirement_id === args.occ_requirement_id);
      if (args.source_key !== undefined) rows = rows.filter(m => m.source_key === args.source_key);
      if (args.upstream_requirement_id !== undefined) rows = rows.filter(m => m.upstream_requirement_id === args.upstream_requirement_id);
      if (args.upstream_working_label !== undefined) {
        const label = args.upstream_working_label.trim().toLowerCase();
        rows = rows.filter(m => String(m.upstream_working_label || '').toLowerCase() === label);
      }
      const sourceViews = [...new Set(rows.map(m => m.source_key))]
        .map(key => govstackSourceView(sourceById[key])).filter(Boolean);
      if (!rows.length) {
        return {
          state: 'unknown',
          message: 'No reviewed mapping matches these filters. Nothing was inferred from an unreviewed candidate or an external URL.',
          source_key: args.source_key ?? null,
          sources: sourceViews,
          mappings: [],
          reviewed_checked_at: mappingDoc.checked_at,
        };
      }
      const changeFor = id => {
        for (const change of mappingDoc.upstream_changes || []) {
          const row = change.mappings.find(x => x.mapping_id === id);
          if (row) {
            const { mappings: _, ...observation } = change;
            return { ...observation, ...row };
          }
        }
        return null;
      };
      const mappingViews = rows.map(m => {
        const upstreamChange = changeFor(m.id);
        const source = sourceById[m.source_key] || null;
        const procRows = procurement.filter(p => (p.mapping_ids || []).includes(m.id));
        const affectedJourneys = (m.journey_stages || []).map(stage => ({
          ...stage, title: journeyById[stage.journey_id]?.title || null,
        }));
        const unresolvedLimitations = [...new Set([
          ...(source?.limitations || []),
          ...procRows.flatMap(p => p.evidence?.limitations || []),
          ...(upstreamChange ? [upstreamChange.summary] : []),
          `Mapping is ${m.status}; reviewer_status is ${m.reviewer_status}; test_outcome is ${m.test_outcome}.`,
        ])];
        return {
          mapping_id: m.id,
          check_key: m.check_key,
          check_label: m.check_label,
          occ_requirement_id: m.occ_requirement_id,
          occ_obligation: m.occ_obligation,
          relationship: m.relationship,
          mapping_status: m.status,
          reviewer_status: m.reviewer_status,
          module: m.module,
          module_dependencies: m.module_dependencies,
          capability: m.capability,
          functionality: m.functionality,
          conditions: m.conditions,
          rationale: m.rationale,
          upstream: {
            requirement_id: m.upstream_requirement_id,
            working_label: m.upstream_working_label,
            provisional: m.provisional,
            level: m.upstream_level,
            status: m.upstream_status,
            locator: m.upstream_locator,
          },
          source_key: m.source_key,
          source: govstackSourceView(source),
          affected_journeys: affectedJourneys,
          evidence_scope: {
            mapping_test_outcome: m.test_outcome,
            verification_method: m.verification_method,
            evidence_refs: m.evidence_refs,
            procurement_rows: procRows.map(p => ({
              row_id: p.id, title: p.title, method: p.evidence?.method,
              outcome: p.evidence?.outcome, independence: p.evidence?.independence,
              evidence_reference: p.evidence?.evidence_reference,
              limitations: p.evidence?.limitations || [],
              next_review: p.evidence?.next_review,
            })),
            note: 'Synthetic evidence is labelled synthetic and is not a supplier pass or independent reproduction. No product is qualified here.',
          },
          upstream_change: upstreamChange,
          unresolved_limitations: unresolvedLimitations,
        };
      });
      let comparison = null;
      if (args.compare_source_key !== undefined) {
        const left = sourceById[args.source_key];
        const right = sourceById[args.compare_source_key];
        if (!left || !right) {
          comparison = { state: 'unknown', reason: 'one or both reviewed source snapshots do not exist' };
        } else if (left.id === right.id) {
          comparison = { state: 'same-reviewed-snapshot', from: govstackSourceView(left),
            to: govstackSourceView(right), candidate_used: false };
        } else if (left.specification !== right.specification || left.channel !== right.channel) {
          comparison = { state: 'not-comparable', reason: 'different specification or channel',
            from: govstackSourceView(left), to: govstackSourceView(right), candidate_used: false };
        } else {
          comparison = {
            state: left.immutable_commit?.value === right.immutable_commit?.value
              ? 'same-reviewed-revision' : 'different-reviewed-revisions',
            from: govstackSourceView(left), to: govstackSourceView(right), candidate_used: false,
            both_reviewed_snapshots_exist: true,
          };
        }
      }
      return {
        state: 'reviewed',
        checked_at: mappingDoc.checked_at,
        mapping_status: mappingDoc.status,
        query: Object.fromEntries(lookupKeys.filter(key => args[key] !== undefined).map(key => [key, args[key]])),
        sources: sourceViews,
        mappings: mappingViews,
        affected_journeys: [...new Map(mappingViews.flatMap(m => m.affected_journeys)
          .map(j => [`${j.journey_id}#${j.stage}`, j])).values()],
        scoped_answer: 'No. A successful vaccination-credential check shows only the presented claims and is not authority to read the whole history. Access to one issued document needs its own exact-version grant; clinical-record access is separately authorized. No product is qualified by this mapping.',
        evidence_scope_note: 'Reviewed mapping and source snapshot only. Candidate monitor snapshots and unreviewed drafts are excluded; synthetic, supplier and independently reproduced evidence are distinct states.',
        comparison,
      };
    }
    if (name === 'get_collection_status') {
      return loadPath('api/collection-status.json');
    }
    throw new Error(`unknown tool ${name}`);
  }

  async function resourceText(uri) {
    const entry = RESOURCES[uri];
    if (!entry) throw new Error('unknown resource');
    if (!entry.path) return JSON.stringify(await summary(), null, 2);
    return JSON.stringify(await loadPath(entry.path), null, 2);
  }

  return { call, resourceText, summary, search };
}

/**
 * MCP tools/call success envelope. Array results (academic list tools) are wrapped
 * so `structuredContent` matches the declared output schema of `search`.
 */
export function toolResult(args = {}, value) {
  const structured = Array.isArray(value)
    ? { query: args.query || null, count: value.length, results: value }
    : value;
  return { content: [{ type: 'text', text: JSON.stringify(value, null, 2) }],
    structuredContent: structured, isError: false };
}

/** MCP tools/call error result: in-band, because the model must see the failure. */
export function toolError(e) {
  return { content: [{ type: 'text', text: String(e?.message || e) }], isError: true };
}

/** resources/list payload shared by both transports. */
export function resourceList() {
  return Object.entries(RESOURCES).map(([uri, r]) => ({
    uri, name: r.name, description: r.description, mimeType: 'application/json' }));
}
