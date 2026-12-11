import { readFile } from 'node:fs/promises';
import { queryCatalog, validateCatalog } from '../../../10_prototype/dataset_catalog/catalog-core.mjs';

const data = await readFile(new URL('../../../10_prototype/dataset_catalog/catalog.fixture.json', import.meta.url), 'utf8');
const catalog = validateCatalog(JSON.parse(data));
const terms = { query: '河口 湿地', format: 'GeoTIFF' };
const summary = (rows) => rows.map(({ id, asset_id, release }) => ({ id, asset_id, release }));
const results = Object.fromEntries(['A', 'E', 'metadata'].map((mode) => [mode, {
  exact_v2: summary(queryCatalog(catalog, { ...terms, mode, release: '2024-demo.2' })),
  exact_v1: summary(queryCatalog(catalog, { ...terms, mode, release: '2023-demo.1' })),
  absent_edition: summary(queryCatalog(catalog, { ...terms, mode, release: 'unlisted-fixture-version' })),
  real_doi_not_in_catalogue: summary(queryCatalog(catalog, { mode, query: '10.5281/zenodo.7254221' })),
}]));
console.log(JSON.stringify({ synthetic: catalog.synthetic, row_count: catalog.records.length, results }));
