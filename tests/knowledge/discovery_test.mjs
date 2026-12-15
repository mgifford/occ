#!/usr/bin/env node
/**
 * Static checks for the software discovery extension.
 * Verifies the generated markup carries the data the filters, grouping,
 * comparison and organization views rely on, and that the generated pages
 * still respect canonical identities. No browser or network is used here;
 * interaction and accessibility are covered by the Playwright suite.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../..');
const read = rel => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const json = rel => JSON.parse(read(rel));

const software = json('data/software.json');
const organizations = json('data/organizations.json');
const softwareHtml = read('software.html');
const organizationsHtml = read('organizations.html');
const searchIndex = json('api/search-index.json');

const controls = [
  'search-software', 'maturity-filter', 'organization-filter', 'licence-filter', 'kind-filter',
  'language-filter', 'group-software', 'software-view', 'clear-software-filters', 'lifecycle-filter',
  'health-band-filter', 'role-filter', 'dpg-filter', 'ohs-filter', 'standard-filter', 'block-filter',
  'capability-filter', 'technology-filter',
];
for (const id of controls) assert.ok(softwareHtml.includes(`id="${id}"`), `missing control ${id}`);
for (const id of ['software-compare', 'software-compare-data', 'software-group-labels']) {
  assert.ok(softwareHtml.includes(`id="${id}"`), `missing ${id}`);
}

const cards = softwareHtml.match(/class="card block-card software-card"/g) || [];
assert.equal(cards.length, software.length, 'expected one card per software record');
for (const attribute of ['data-maturity', 'data-lifecycle', 'data-organizations', 'data-standards',
  'data-blocks', 'data-capabilities', 'data-health-band']) {
  assert.ok(softwareHtml.includes(attribute), `missing card attribute ${attribute}`);
}
const ages = new Set();
for (const match of softwareHtml.matchAll(/data-maturity="([^"]*)"/g)) ages.add(match[1]);
for (const value of ages) assert.ok(softwareHtml.includes(`<option value="${value}"`), `no filter option for maturity ${value}`);
assert.ok(softwareHtml.includes('value="Not assessed"'), 'Not assessed option missing');
assert.ok(softwareHtml.includes('value="Unknown"'), 'Unknown lifecycle option missing');
assert.ok(softwareHtml.includes('value="not-scored"'), 'Not scored health option missing');

const compareMatch = softwareHtml.match(/<script type="application\/json" id="software-compare-data">([\s\S]*?)<\/script>/);
assert.ok(compareMatch, 'compare data missing');
const compare = JSON.parse(compareMatch[1]);
assert.deepEqual(compare.map(row => row.id).sort(), software.map(s => s.id).sort());
for (const row of compare) {
  for (const key of ['maturity', 'lifecycle', 'organisations', 'organizations', 'licence', 'languages', 'standards', 'health', 'limitations']) {
    if (key === 'organisations') continue;
    assert.ok(key in row, `${row.id}: compare data missing ${key}`);
  }
}

// Organizations: every canonical record appears with at least one software link.
for (const org of organizations.items) {
  assert.ok(organizationsHtml.includes(`id="${org.id}"`), `organization page missing ${org.id}`);
  assert.ok(organizationsHtml.includes(org.name), `organization page missing name ${org.name}`);
  assert.ok(software.some(s => (s.organizations || []).some(ref => ref.organization_id === org.id)),
    `${org.id}: organization has no software record`);
}

// Labelled related software: explicit and inferred relationships must both be visible.
for (const [id, needle] of [
  ['openehrtool-v2', 'integrates with (explicit)'],
  ['ferroehr', 'candidate alternative to (inferred)'],
  ['ferrobridge', 'integrates with (explicit)'],
]) {
  const start = softwareHtml.indexOf(`id="${id}"`);
  assert.ok(start >= 0, `card ${id} missing`);
  const next = softwareHtml.indexOf('class="card block-card software-card"', start + 10);
  const card = softwareHtml.slice(start, next > 0 ? next : undefined);
  assert.ok(card.includes('Related software'), `${id}: related software missing`);
  assert.ok(card.includes(needle), `${id}: expected related label ${needle}`);
}

// Search index carries the discovery fields.
const itsSql = searchIndex.documents.find(d => d.id === 'software:openehr-on-sql');
assert.ok(itsSql, 'openehr-on-sql missing from the search index');
for (const field of ['aliases', 'organizations', 'standards', 'languages', 'maturity', 'lifecycle', 'capabilities']) {
  assert.ok(itsSql.fields[field], `search index field ${field} missing for openehr-on-sql`);
}
assert.ok(itsSql.fields.aliases.includes('ITS-SQL'));
assert.ok(searchIndex.documents.some(d => d.collection === 'organizations' && d.key === 'crs4'));
assert.ok(searchIndex.documents.some(d => d.collection === 'organizations' && d.key === 'ferrohealth'));

console.log(`Software discovery passed: ${software.length} cards, ${controls.length} controls, ${organizations.items.length} organizations.`);
