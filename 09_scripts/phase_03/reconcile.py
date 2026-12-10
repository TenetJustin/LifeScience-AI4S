"""Reconcile the supplied Phase 02 workbook, immutable Codex review, and audited revision."""
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHASE2 = ROOT / '02_taxonomy/phase_02'
OUT = PHASE2 / 'reconciliation'
EVIDENCE = ROOT / '07_evidence/phase_03'
WORKBOOK = EVIDENCE / 'codex-sync.numbers'
SCHEMES = 'ABCDE'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def workbook_tables():
    from numbers_parser import Document
    sheets = Document(WORKBOOK).sheets
    assert len(sheets) == 3
    return [[tuple(row) for row in s.tables[0].rows(values_only=True) if any(x is not None for x in row)]
            for s in sheets]


def scenario(scores, weights):
    total = sum(weights)
    assert total > 0
    return {s: round(float(sum(Fraction(str(x)) * Fraction(str(y)) for x, y in zip(v, weights, strict=True))
                           * 20 / Fraction(str(total))), 4) for s, v in scores.items()}


def main():
    matrix, scores_table, weights_table = workbook_tables()
    assert len(matrix) == 25 and len(scores_table) == 6 and len(weights_table) == 5
    assert matrix[0][:6] == ('asset', *SCHEMES)
    assert scores_table[0][1:] == weights_table[0][1:]
    asset_order = [
        'T2T-CHM13v2.0', 'Rice Super Pangenome', 'Tara Oceans OM-RGC', 'GSE132465', 'OpenGenome2',
        'AlphaGenome training resources', 'PDB 20240101', 'AlphaFold human proteome',
        'RFdiffusion validation', 'ATLAS', 'Tahoe-100M', 'HEST-1k', '10x PBMC Multiome',
        'ProteinGym DMS', 'PrimeKG', 'G2F 2018', 'TreeOfLife-10M', 'GeoLifeCLEF 2024', 'BacterAI',
        'LAB-Bench', 'PMC OA Subset', 'MIMIC-IV v3.1', 'USDA SR Legacy', 'Four-chamber heart virtual cohort']
    assert [r[0] for r in matrix[1:]] == asset_order
    paths = [PHASE2 / f'{name}.json' for name in ('assignments', 'evaluation', 'assets')]
    old, eval_old, assets = map(read_json, paths)
    entries = {(r['asset_id'], r['scheme']): r for r in old['assignments'] if r['cohort'] == 'baseline'}
    with (OUT / 'review_decisions.tsv').open() as stream:
        decisions = {(r['asset_id'], r['scheme']): r for r in csv.DictReader(stream, delimiter='\t')}
    original, joined, revised = [], [], []
    for index, row in enumerate(matrix[1:], 1):
        asset_id = f'{index:02}'
        for column, (scheme, cell) in enumerate(zip(SCHEMES, row[1:6], strict=True), 2):
            situation = 'competing' if cell.endswith('†') else 'special' if cell.endswith('§') else 'direct'
            code = cell.rstrip('†§')
            assert code.startswith(scheme) and len(code) == 3
            base = entries[asset_id, scheme]
            diff = []
            if code != base['trial_candidate']:
                diff.append('candidate')
            if situation != base['situation']:
                diff.append('situation')
            if base['primary_candidate'] is None:
                diff.append('identity')
            original.append(dict(asset_id=asset_id, asset=row[0], scheme=scheme, raw_cell=cell,
                                 category=code, situation=situation,
                                 locator=f'工作表 1/表格 1/{chr(64+column)}{index+1}'))
            review = decisions.get((asset_id, scheme))
            assert bool(diff) == bool(review), (asset_id, scheme)
            chosen = review['resolution'].split(',') if review and review['resolution'] else []
            decision = base['primary_candidate'] if not review else chosen[0] if chosen else None
            final_situation = (None if decision is None else 'competing' if len(chosen) > 1 else
                               base['situation'] if not review or base['situation'] == 'special' else 'direct')
            reason = review['reason'] if review else base['rationale']
            joined.append(dict(asset_id=asset_id, asset=row[0], scheme=scheme, gpt_cell=cell,
                               gpt_situation=situation, codex_trial=base['trial_candidate'],
                               codex_primary=base['primary_candidate'], codex_situation=base['situation'],
                               codex_competing='|'.join(base['competing_candidates']),
                               disagreement='|'.join(diff), cause=review['cause'] if review else '',
                               rule=review['rule'] if review else '', reasoning=reason,
                               audited_primary=decision, audited_situation=final_situation,
                               evidence_ids='|'.join(base['evidence_ids'])))
            revised.append(dict(asset_id=asset_id, scheme=scheme, candidate=decision, situation=final_situation,
                                competing_candidates=chosen[1:] if review else base['competing_candidates'],
                                review_status='pending_identity' if decision is None else 'audited_research_trial',
                                rationale=reason, evidence_ids=base['evidence_ids']))

    gpt_scores = {r[0]: list(r[1:]) for r in scores_table[1:]}
    assert sorted(gpt_scores) == list(SCHEMES)
    assert all(1 <= v <= 5 for series in gpt_scores.values() for v in series)
    gpt_weights = {r[0]: list(r[1:]) for r in weights_table[1:]}
    assert len(gpt_weights) == 4 and all(sum(v) == 100 and min(v) >= 0 for v in gpt_weights.values())
    keys = ['coverage','hierarchy','unique_assignment','ai_data','professional_search','longevity','standards','maintenance']
    codex_scores = {s: [eval_old['independent_scores'][s][k][0] for k in keys] for s in SCHEMES}
    both = {}
    for name, w in gpt_weights.items():
        g, c = scenario(gpt_scores, w), scenario(codex_scores, w)
        both[name] = dict(weights=w, gpt=g, codex_on_gpt_preset=c,
                          change_from_scoring={s: round(c[s]-g[s],4) for s in SCHEMES})
    new_e = [r['asset_id'] for r in joined if r['scheme']=='E' and r['codex_situation']=='competing'
             and r['gpt_situation']!='competing']
    gpt_only = [r['asset_id'] for r in joined if r['scheme']=='E' and r['codex_situation']!='competing'
                and r['gpt_situation']=='competing']
    for s in SCHEMES:
        for category in ['direct', 'competing', 'special']:
            assert sum(r['scheme']==s and r['situation']==category for r in original) == eval_old['gpt_reported_aggregate'][s][category]
    assert both['Default']['gpt']=={s:eval_old['gpt_reported_aggregate'][s]['score'] for s in SCHEMES}
    assert both['RetrievalPriority']['gpt']['A']==86 and both['RetrievalPriority']['gpt']['E']==82
    assert new_e == ['04','05','06','14','16','17','18','19'] and gpt_only == ['23']
    inputs = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths + [WORKBOOK]}
    dump(OUT / 'gpt-original.json', dict(evidence_id='P03-PHASE02-WORKBOOK', raw_tables=[matrix,scores_table,weights_table],
                                      assignments=original, scores=gpt_scores, weights=gpt_weights))
    dump(OUT / 'audited-revision.json', dict(version='P02-audited-1', assignments=revised,
                                           historical_sources_sha256=inputs))
    write_csv(OUT / 'reconciliation.csv',joined)
    dump(OUT / 'score-comparison.json', dict(criteria=keys, gpt_criteria=list(scores_table[0][1:]),
                                          gpt_scores=gpt_scores, codex_historical_scores=codex_scores,
                                          codex_historical_scenarios=eval_old['independent_scenarios'],
                                          same_weight_comparison=both,
                                          gpt_E_hierarchy_minus_one=scenario(
                                              {**gpt_scores,'E':[gpt_scores['E'][0],3,*gpt_scores['E'][2:]]},gpt_weights['Default']),
                                          E_new_competing=new_e,E_gpt_only_competing=gpt_only,
                                          differences=sum(bool(r['disagreement']) for r in joined),
                                          historical_sources_sha256=inputs))
    print(f'Phase 02 reconciliation: {len(original)} rows, {sum(bool(r["disagreement"]) for r in joined)} differences or holds.')


if __name__ == '__main__':
    main()
