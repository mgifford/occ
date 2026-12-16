/*
 * Shared deterministic lexical search for OCC.
 * Used by the MCP Worker and (optionally) browser search.
 * No network, embeddings or external services.
 */
const SPELLING = {
  centred: 'centered', centre: 'center', organisation: 'organization', organisations: 'organizations',
  organise: 'organize', organised: 'organized', licence: 'license', licences: 'licenses',
  colour: 'color', colours: 'colors', behaviour: 'behavior', behaviours: 'behaviors',
  analyse: 'analyze', analysed: 'analyzed', prioritise: 'prioritize', recognised: 'recognized',
  programme: 'program', programmes: 'programs', modelling: 'modeling', labelled: 'labeled',
  cancelled: 'canceled', defence: 'defense', judgement: 'judgment', enrol: 'enroll', fulfil: 'fulfill',
};
const IRREGULAR = { people: 'person', children: 'child', data: 'datum', criteria: 'criterion' };
const FIELD_WEIGHTS = {
  title: 5, name: 5, findings: 3, counterevidence: 3, limitations: 2.5, methodology: 2,
  population: 2, summary: 2, purpose: 1.8, statement: 2, rationale: 1.8, why: 1.8, scenario: 1.8,
  matters: 1.8, person: 1.6, barriers: 1.6, current: 1.4, future: 1.4, fallback: 1.4, safety: 1.4,
  evaluation: 1.4, access: 1.4, failure: 1.4, information: 1.2, people: 1.2, standards: 1.2,
  deliverable: 1.5, proof: 1.5, verification: 1.5, why_occ_specific: 1.5, contract: 1.5,
  quantitative: 1.5, occ_relevance: 1.8, geography: 1.2, authors: 1, organization: 1, capabilities: 2.5, external_registries: 1.3,
  id: 1.5, block_id: 1.5, priority: 1, status: 1, review_status: 1,
  aliases: 3, organizations: 2, languages: 1.8, frameworks: 1.5, maturity: 1.5, lifecycle: 1,
  blocks: 1.5, migration_patterns: 1.2, governance_principles: 2, healthcare_application: 1.5,
  intended_purpose: 2, specification_status: 1.5, policy_representation: 1.5, policy_enforcement: 1.5,
  revocation: 1.5, acceptance_evidence: 1.5, negative_case: 1.5, proposed_maximum_delay: 1.5,
};
const NOISE = new Set(['the','a','an','and','or','of','to','in','on','for','with','by','is','are','be','from','as','at','that','this','it','its','can','how','why','what','when','which','who','do','does','not','no','into','about','across','after','before','between','than','then','their','they','we','you','your','our']);

export function normalize(value) {
  return String(value ?? '')
    .normalize('NFKD').replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/[’']/g, '')
    .replace(/[-_/]+/g, ' ')
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .split(' ').map(t => SPELLING[t] || t).join(' ');
}

export function stem(token) {
  if (IRREGULAR[token]) return IRREGULAR[token];
  if (SPELLING[token]) return SPELLING[token];
  if (token.length > 3 && token.endsWith('ies')) return token.slice(0, -3) + 'y';
  if (token.length > 3 && token.endsWith('es') && /(ches|shes|sses|xes)$/.test(token)) return token.slice(0, -2);
  if (token.length > 3 && token.endsWith('s') && !token.endsWith('ss')) return token.slice(0, -1);
  return token;
}

export function tokenize(value) {
  return normalize(value).split(' ').filter(Boolean).map(stem);
}

function phrasesFor(value) {
  return normalize(value);
}

function makeConceptIndex(vocabulary) {
  const concepts = vocabulary?.concepts || [];
  const byTerm = new Map();
  for (const c of concepts) {
    for (const t of [c.label, ...(c.terms || [])]) {
      const n = normalize(t);
      if (n) byTerm.set(n, c);
    }
  }
  return byTerm;
}

function expandQuery(query, vocabulary, acronyms) {
  const normalized = normalize(query);
  const qTokens = tokenize(normalized);
  const weighted = new Map();
  const add = (tok, weight, reason) => {
    if (!tok || NOISE.has(tok)) return;
    const prev = weighted.get(tok);
    if (!prev || weight > prev.weight) weighted.set(tok, { weight, reasons: new Set([reason]) });
    else prev.reasons.add(reason);
  };
  for (const t of qTokens) add(t, 1, 'query');
  const conceptByTerm = makeConceptIndex(vocabulary);
  const matchedConcepts = new Set();
  const expandedPhrases = new Map();
  for (const [term, concept] of conceptByTerm) {
    if (normalized === term || normalized.includes(' ' + term + ' ') || normalized.startsWith(term + ' ') || normalized.endsWith(' ' + term)) {
      for (const value of [concept.label, ...(concept.terms || [])]) {
        const n = normalize(value);
        if (!n) continue;
        if (n.includes(' ')) {
          expandedPhrases.set(n, { weight: 0.8, concept: concept.id });
        } else {
          add(stem(n), 0.7, 'concept:' + concept.id);
        }
      }
      matchedConcepts.add(concept.id);
    }
  }
  for (const t of qTokens) {
    const expansion = acronyms?.[t.toUpperCase()];
    if (expansion) {
      const n = normalize(expansion);
      if (n.includes(' ')) expandedPhrases.set(n, { weight: 0.7, concept: 'acronym:' + t });
      else add(stem(n), 0.7, 'acronym:' + t);
    }
  }
  return { normalized, qTokens, weighted, expandedPhrases, concepts: [...matchedConcepts] };
}

function fieldTokens(doc) {
  const fields = {};
  for (const [key, value] of Object.entries(doc.fields || {})) {
    const n = normalize(value);
    if (!n) continue;
    fields[key] = { text: n, tokens: n.split(' ').map(stem), weight: FIELD_WEIGHTS[key] || 1 };
  }
  const title = normalize(doc.title || '');
  if (title) fields.title = { text: title, tokens: title.split(' ').map(stem), weight: FIELD_WEIGHTS.title };
  return fields;
}

export function createSearchEngine(bundle) {
  const docs = (bundle.documents || []).map(d => ({ ...d, _fields: fieldTokens(d) }));
  const vocabulary = bundle.vocabulary || {};
  const acronyms = vocabulary.acronyms || {};
  const df = new Map();
  let totalLength = 0;
  for (const d of docs) {
    const seen = new Set();
    let length = 0;
    for (const f of Object.values(d._fields)) {
      length += f.tokens.length;
      for (const t of f.tokens) seen.add(t);
    }
    d._length = length || 1;
    totalLength += d._length;
    for (const t of seen) df.set(t, (df.get(t) || 0) + 1);
  }
  const avgLength = docs.length ? totalLength / docs.length : 1;
  const N = docs.length || 1;

  const FILTER_FIELDS = { organization: 'organizations', language: 'languages', standard: 'standards',
    block: 'blocks', maturity: 'maturity', lifecycle: 'lifecycle', capability: 'capabilities' };

  function matchesFilters(doc, filters) {
    if (!filters) return true;
    for (const [key, value] of Object.entries(filters)) {
      if (!value) continue;
      const field = doc._fields[FILTER_FIELDS[key] || key];
      if (!field) return false;
      const wanted = normalize(value).split(' ').filter(Boolean).map(stem);
      if (!wanted.length) continue;
      if (!wanted.every(t => field.tokens.includes(t))) return false;
    }
    return true;
  }

  function rankedSearch(query, options = {}) {
    const q = expandQuery(query, vocabulary, acronyms);
    if (!q.normalized) return [];
    const kinds = options.kind ? (Array.isArray(options.kind) ? options.kind : [options.kind]) : null;
    const limit = Math.max(1, Math.min(Number(options.limit) || 8, 50));
    const results = [];
    for (const d of docs) {
      if (kinds && !kinds.includes(d.collection)) continue;
      if (!matchesFilters(d, options.filters)) continue;
      let score = 0;
      const matchedTerms = new Set();
      const matchedFields = new Set();
      let phrase = false;
      let anyMatch = false;
      let synonymPhrase = false;
      let specificMatch = false;
      for (const [field, f] of Object.entries(d._fields)) {
        for (const [p, meta] of q.expandedPhrases) {
          if (f.text.includes(p)) { score += meta.weight * 2.5 * f.weight; matchedFields.add(field); anyMatch = true; synonymPhrase = true; }
        }
        if (q.normalized.length > 1 && f.text.includes(q.normalized)) {
          const bonus = field === 'title' ? 12 : 8;
          score += bonus; phrase = true; matchedFields.add(field); anyMatch = true;
        }
        for (const [term, meta] of q.weighted) {
          let tf = 0;
          for (const t of f.tokens) if (t === term) tf++;
          if (!tf && term.length >= 4) {
            for (const t of f.tokens) if (t.startsWith(term) && Math.abs(t.length - term.length) <= 3) { tf += 0.5; break; }
          }
          if (!tf) continue;
          anyMatch = true;
          const idf = Math.log(1 + (N - (df.get(term) || 0) + 0.5) / ((df.get(term) || 0) + 0.5));
          if (idf >= 1.0) specificMatch = true;
          const tfPart = (tf * (1.2 + 1)) / (tf + 1.2 * (1 - 0.75 + 0.75 * d._length / avgLength));
          score += meta.weight * idf * f.weight * tfPart;
          matchedTerms.add(term); matchedFields.add(field);
        }
      }
      if ((!anyMatch && !synonymPhrase) || score <= 0) continue;
      const meaningful = q.qTokens.filter(t => !NOISE.has(t));
      if (meaningful.length > 1 && !phrase && !specificMatch && !synonymPhrase) continue;
      const coverage = meaningful.filter(t => matchedTerms.has(t)).length / Math.max(meaningful.length, 1);
      score += coverage * 2;
      if (phrase) score += 3;
      let snippet = '';
      const wanted = [...matchedTerms];
      for (const [field, f] of Object.entries(d._fields)) {
        if (!matchedFields.has(field)) continue;
        const needle = q.normalized.includes(' ') ? q.normalized : wanted.find(t => f.tokens.includes(t));
        const idx = needle ? f.text.indexOf(needle) : -1;
        if (idx >= 0) {
          const start = Math.max(0, idx - 80);
          snippet = (start ? '…' : '') + f.text.slice(start, idx + needle.length + 160).trim() + '…';
          break;
        }
      }
      if (!snippet) snippet = String(d.fields?.summary || d.fields?.statement || Object.values(d.fields || {})[0] || '').slice(0, 220);
      results.push({
        collection: d.collection, id: d.key, record_id: d.id, title: d.title, url: d.url,
        score: Number(score.toFixed(4)), snippet,
        explanation: {
          phrase_match: phrase,
          matched_terms: [...matchedTerms].sort(),
          matched_fields: [...matchedFields].sort(),
          expanded_concepts: q.concepts,
          filters: options.filters || {},
        },
      });
    }
    results.sort((a, b) => b.score - a.score || a.title.localeCompare(b.title) || a.record_id.localeCompare(b.record_id));
    return results.slice(0, limit);
  }

  // Optional explicit Boolean syntax. Plain natural-language queries remain unchanged.
  // Supports: "exact phrase", & (AND), | (OR), -term (exclude).
  function parseBoolean(raw) {
    const text = String(raw || '');
    if (!/[&|"]|(^|\s)-[\p{L}\p{N}]/u.test(text)) return null;
    const groups = [];
    for (const part of text.split('|')) {
      const positives = [], negatives = [], phrases = [];
      const re = /"([^"]+)"|(\S+)/g;
      let m;
      while ((m = re.exec(part))) {
        if (m[1]) { phrases.push(normalize(m[1])); continue; }
        const token = m[2];
        if (token === '&') continue;
        const neg = token.startsWith('-') && token.length > 1;
        const value = neg ? token.slice(1).replace(/^["']|["']$/g, '') : token;
        if (!value) continue;
        if (value.includes('"')) continue;
        const normalized = normalize(value);
        if (!normalized) continue;
        if (neg) negatives.push(...tokenize(normalized));
        else positives.push(...tokenize(normalized));
      }
      if (positives.length || negatives.length || phrases.length) groups.push({ positives, negatives, phrases });
    }
    return groups.length ? groups : null;
  }

  function booleanSearch(query, options = {}) {
    const groups = parseBoolean(query);
    if (!groups) return null;
    const limit = Math.max(1, Math.min(Number(options.limit) || 8, 50));
    const byId = new Map();
    const byDoc = new Map(docs.map(d => [d.id, d]));
    const hasTerm = (doc, term) => {
      if (!doc) return false;
      return Object.values(doc._fields).some(f => f.text.includes(term) || f.tokens.includes(term));
    };
    for (const group of groups) {
      const terms = [...group.phrases, ...group.positives];
      if (!terms.length) continue;
      const candidateOptions = { ...options, limit: 50 };
      const candidates = rankedSearch(terms.join(' '), candidateOptions);
      for (const r of candidates) {
        const matched = new Set(r.explanation.matched_terms || []);
        const phraseOk = group.phrases.every(p => r.explanation.phrase_match && r.explanation.matched_fields.length > 0);
        const positiveOk = group.positives.every(t => matched.has(t));
        const doc = byDoc.get(r.record_id);
        const negative = group.negatives.some(t => hasTerm(doc, t));
        if (phraseOk && positiveOk && !negative) {
          const copy = { ...r, explanation: { ...r.explanation, boolean: {
            groups: groups.length, operator: groups.length > 1 ? 'OR' : 'AND' } } };
          const prev = byId.get(copy.record_id);
          if (!prev || copy.score > prev.score) byId.set(copy.record_id, copy);
        }
      }
    }
    return [...byId.values()]
      .sort((a, b) => b.score - a.score || a.title.localeCompare(b.title) || a.record_id.localeCompare(b.record_id))
      .slice(0, limit);
  }

  function search(query, options = {}) {
    return booleanSearch(query, options) ?? rankedSearch(query, options);
  }
  return { search, documents: docs };
}

export function related(bundle, id, options = {}) {
  const nodes = bundle.nodes || [];
  const edges = bundle.edges || [];
  const byId = new Map(nodes.map(n => [n.id, n]));
  let start = byId.has(id) ? id : null;
  if (!start) {
    const hit = nodes.find(n => n.key === id || n.id.endsWith(':' + id));
    if (hit) start = hit.id;
  }
  if (!start) return null;
  const depth = Math.max(1, Math.min(Number(options.depth) || 1, 3));
  const limit = Math.max(1, Math.min(Number(options.limit) || 20, 100));
  const seen = new Set([start]);
  let frontier = [start];
  const usedEdges = [];
  for (let d = 0; d < depth; d++) {
    const next = [];
    for (const current of frontier) {
      for (const e of edges) {
        if (e.from !== current && e.to !== current) continue;
        const other = e.from === current ? e.to : e.from;
        if (!byId.has(other)) continue;
        usedEdges.push(e);
        if (!seen.has(other) && seen.size < limit) { seen.add(other); next.push(other); }
      }
    }
    frontier = next;
    if (!frontier.length) break;
  }
  return {
    root: byId.get(start),
    nodes: [...seen].map(x => byId.get(x)),
    edges: usedEdges.filter((e, i, a) => a.findIndex(x => x.from === e.from && x.to === e.to && x.type === e.type) === i),
    truncated: seen.size >= limit,
  };
}
