import { readFile } from 'node:fs/promises';
import { strict as assert } from 'node:assert';
import { queryCatalog, validateCatalog } from '../../../10_prototype/dataset_catalog/catalog-core.mjs';

const snapshot = JSON.parse(await readFile(new URL('../../../10_prototype/dataset_catalog/catalog.fixture.json', import.meta.url), 'utf8'));
const catalog = validateCatalog(snapshot);
assert.equal(catalog.synthetic, true);
const modes = ['A', 'E', 'metadata'];

function candidateRecord(data, mode, id) {
  return queryCatalog(data, { mode, query: id }).find((record) => record.id === id);
}

function evidence(snapshot, pointer) {
  // Resolve only local fixture pointers. URLs and unrelated locator syntaxes are never followed.
  if (!/^\/records\/\d+\/[a-z_]+$/u.test(pointer)) return null;
  const [, , position, field] = pointer.split('/');
  return snapshot.records[Number(position)]?.[field] ?? null;
}

function exactLink(data, id, kind, mode) {
  const item = candidateRecord(data, mode, id);
  const edge = item?.relations.find((row) => row.kind === kind);
  if (!edge) return null;
  const target = data.records.find((row) => row.id === edge.target);
  return { subject: item.id, subject_release: item.release, predicate: edge.kind,
    object: edge.target, object_release: target?.release ?? null, target_present: Boolean(target) };
}

const current = 'DEMO-WETLAND-2024';
const previous = 'DEMO-WETLAND-2023';
const source = Object.fromEntries(modes.map((mode) => [mode, exactLink(catalog, current, 'supersedes', mode)]));
for (const edge of Object.values(source)) {
  assert.deepEqual(edge, { subject: current, subject_release: '2024-demo.2', predicate: 'supersedes',
    object: previous, object_release: '2023-demo.1', target_present: true });
}
const reverse = exactLink(catalog, previous, 'supersedes', 'metadata');
assert.equal(reverse, null);
const derivation = exactLink(catalog, current, 'derived_from', 'metadata');
assert.equal(derivation.object, 'DEMO-TIDAL-COVER');
assert.equal(derivation.object_release, '2024-demo.1');
const bibliographic = exactLink(catalog, 'DEMO-ECO-BIBLIO', 'describes', 'metadata');
assert.equal(bibliographic.object, 'DEMO-PHENOLOGY');
const sourceRecord = candidateRecord(catalog, 'metadata', current);
const priorEditionEvidence = sourceRecord.evidence.find(({ locator }) => locator === '/records/1/release');
assert.equal(evidence(snapshot, priorEditionEvidence.locator), '2023-demo.1');

const modified = structuredClone(snapshot);
modified.records[0].relations[1].target = 'DEMO-MISSING-OBJECT';
modified.records[0].evidence[0].locator = '/records/99/release';
const incomplete = validateCatalog(modified);
const missingTarget = exactLink(incomplete, current, 'derived_from', 'metadata');
assert.equal(missingTarget.target_present, false);
assert.equal(missingTarget.object_release, null);
const missingPointer = candidateRecord(incomplete, 'metadata', current).evidence[0].locator;
assert.equal(evidence(modified, missingPointer), null);
const restrictedOrAbsent = queryCatalog(catalog, { mode: 'metadata', query: '10.1594/pangaea.898389' });
assert.deepEqual(restrictedOrAbsent, []);

process.stdout.write(JSON.stringify({ synthetic_snapshot: catalog.synthetic, fixture_rows: catalog.records.length,
  switches_preserve_release_target: source, reverse_edge_not_inferred: reverse === null,
  derivation, bibliographic, exact_prior_edition_pointer: priorEditionEvidence.locator,
  exact_prior_edition_value: evidence(snapshot, priorEditionEvidence.locator), unresolved_target: missingTarget,
  unresolved_evidence_pointer: missingPointer, unresolved_evidence_value: evidence(modified, missingPointer),
  real_unindexed_doi_hits: restrictedOrAbsent.length, external_requests: 0 }));
