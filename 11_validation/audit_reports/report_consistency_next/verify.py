"""Recalculate internal report claims using only a fixed local Git snapshot."""
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import csv
import io
import json
import posixpath
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASE = '528cf064b0522b27aa2b0218fec2d728a93b795c'
P02 = '02_taxonomy/phase_02/'
P03 = '02_taxonomy/phase_03/'
HANDOFF = '07_evidence/phase_03/gpt_v1.0/'
M1 = '02_taxonomy/m1/'
REPORT = '13_deliverables/report/'
INDEX = REPORT + 'design_decisions/README.md'
TRACE = REPORT + 'requirements_traceability/README.md'
OUTLINE = REPORT + 'REPORT_OUTLINE.md'
BRIEF = '01_research/phase_00_protocol.md'
RECON = P02 + 'reconciliation/RECONCILIATION.md'
FIXTURE = '10_prototype/dataset_catalog/'
BROWSER = '11_validation/audit_reports/dataset_catalog_prototype_next/verification.json'
ENTRY = '13_deliverables/interactive/'
LINK = re.compile(r'\[[^]\n]+\]\(([^\s)]+)\)')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@cache
def raw(path):
    return git('show', f'{BASE}:{path}')


def text(path):
    return raw(path).decode('utf-8-sig')


def parse(path):
    return json.loads(text(path))


def table(path):
    return list(csv.DictReader(io.StringIO(text(path), newline=''), delimiter='\t' if path.endswith('.tsv') else ','))


def marked_line(path, *markers):
    matches = [i for i, line in enumerate(text(path).splitlines(), 1) if all(marker in line for marker in markers)]
    assert len(matches) == 1, (path, markers, matches)
    return {'path': path, 'line': matches[0], 'sha256': sha256(raw(path)).hexdigest()}


def keyed(rows, *fields):
    records = {tuple(row[field] for field in fields): row for row in rows}
    assert len(records) == len(rows), fields
    return records


def count_status(rows, field):
    return dict(sorted(Counter(row[field] if row[field] is not None else 'unknown' for row in rows).items()))


def phase02():
    original = parse(P02 + 'reconciliation/gpt-original.json')
    codex = parse(P02 + 'assignments.json')
    revision = parse(P02 + 'reconciliation/audited-revision.json')
    gpt_rows, codex_rows, revision_rows = (keyed(data['assignments'], 'asset_id', 'scheme') for data in (original, codex, revision))
    comparison_rows = keyed(table(P02 + 'reconciliation/reconciliation.csv'), 'asset_id', 'scheme')
    assert gpt_rows.keys() == revision_rows.keys() == comparison_rows.keys() < codex_rows.keys()
    assert len(gpt_rows) == 120 and len(codex_rows) == 150
    assert all(codex_rows[key]['cohort'] == 'supplement' for key in codex_rows.keys() - gpt_rows.keys())
    assert Counter(scheme for _, scheme in gpt_rows) == {scheme: 24 for scheme in 'ABCDE'}
    for key, row in comparison_rows.items():
        assert row['gpt_cell'] == gpt_rows[key]['raw_cell'], key
        assert row['gpt_situation'] == gpt_rows[key]['situation'], key
        assert row['codex_trial'] == (codex_rows[key]['trial_candidate'] or ''), key
        assert row['codex_situation'] == codex_rows[key]['situation'], key
        assert row['audited_primary'] == (revision_rows[key]['candidate'] or ''), key
        assert row['audited_situation'] == (revision_rows[key]['situation'] or ''), key
    by_cause = Counter(row['cause'] for row in comparison_rows.values() if row['disagreement'])
    assert by_cause == {'rule': 16, 'boundary': 13, 'source_fact_unresolved': 5}
    allocation_diffs = sum(bool({'candidate', 'situation'} & set(row['disagreement'].split('|'))) for row in comparison_rows.values())
    assert allocation_diffs == 31
    for table_rows, name in ((gpt_rows, 'GPT'), (revision_rows, 'revised')):
        assert len({asset for asset, _ in table_rows}) == 24, name
    original_e = [row for key, row in gpt_rows.items() if key[1] == 'E']
    codex_e = [codex_rows[key] for key in gpt_rows if key[1] == 'E']
    revised_e = [row for key, row in revision_rows.items() if key[1] == 'E']
    new_competing = {key[0] for key in gpt_rows if key[1] == 'E' and codex_rows[key]['situation'] == 'competing' and gpt_rows[key]['situation'] != 'competing'}
    gpt_only = {key[0] for key in gpt_rows if key[1] == 'E' and codex_rows[key]['situation'] != 'competing' and gpt_rows[key]['situation'] == 'competing'}
    recorded = parse(P02 + 'reconciliation/score-comparison.json')
    assert set(recorded['E_new_competing']) == new_competing and len(new_competing) == 8
    assert set(recorded['E_gpt_only_competing']) == gpt_only and len(gpt_only) == 1
    score_inputs = parse(P02 + 'evaluation.json')['independent_scores']
    codex_criterion_order = parse(P02 + 'evaluation_input.json')['criteria']
    assert recorded['criteria'] == codex_criterion_order
    codex_scores = {scheme: [score_inputs[scheme][criterion][0] for criterion in codex_criterion_order] for scheme in score_inputs}
    assert recorded['codex_historical_scores'] == codex_scores
    assert recorded['gpt_scores'] == original['scores']
    publication_claims = {'Default': ('79', '83', '76', '81'), 'Equal': ('80', '80', '77.5', '80'),
                          'RetrievalPriority': ('86', '82', '84', '81'), 'GovernancePriority': ('74', '82', '69', '76')}
    markdown_labels = {'Default': '默认', 'Equal': '等权', 'RetrievalPriority': 'GPT 检索优先', 'GovernancePriority': 'GPT 治理优先'}
    recalculated = {}
    cells = 0
    for name, weights in original['weights'].items():
        saved = recorded['same_weight_comparison'][name]
        assert len(weights) == 8 and saved['weights'] == weights
        weights = [Fraction(str(weight)) for weight in weights]
        scores = [
            {scheme: 20 * sum(weight * score for weight, score in zip(weights, vector, strict=True)) / sum(weights)
             for scheme, vector in matrix.items()}
            for matrix in (original['scores'], codex_scores)
        ]
        for score_column, recomputed in zip(('gpt', 'codex_on_gpt_preset'), scores, strict=True):
            assert recomputed == {key: Fraction(str(value)) for key, value in saved[score_column].items()}, name
            cells += len(recomputed)
        values = [str(float(side[scheme])).removesuffix('.0') for side in scores for scheme in 'AE']
        assert tuple(values) == publication_claims[name]
        location = marked_line(RECON, '| ' + markdown_labels[name] + ' | ' + ' | '.join(values) + ' |')
        recalculated[name] = {'gpt_A_E_codex_A_E': values, 'published_location': location}
    return {'version_rows_GPT_Codex_revision': [len(gpt_rows), len(codex_rows), len(revision_rows)],
            'E_common24_status_GPT_Codex_revision': [count_status(rows, 'situation') for rows in (original_e, codex_e, revised_e)],
            'E_codex_new_competing': len(new_competing), 'E_gpt_only_competing': len(gpt_only),
            'allocation_diffs': allocation_diffs, 'additional_identity_only': sum(by_cause.values()) - allocation_diffs,
            'score_cells': cells, 'presets': recalculated,
            'design_index_locators': [marked_line(INDEX, '| R01 |', '79/83', '76/81', '86/82', '84/81', '77.5/80'),
                                      marked_line(INDEX, '| R02 |', '120、150（含补样）和 120', 'v2')]}


def by_node(rows):
    result = {row['node_id']: row for row in rows}
    assert len(result) == len(rows)
    return result


def tree_summary(nodes):
    parents = {row['parent_id'] for row in nodes.values() if row['parent_id']}
    assert parents <= nodes.keys()
    leaves = nodes.keys() - parents
    return {'nodes': len(nodes), 'leaves': len(leaves)}, leaves


def phase03():
    summary = {}
    leaf_ids = {}
    baseline_nodes = {}
    for track in 'AE':
        imported = parse(P03 + 'baseline/taxonomy_' + track.lower() + '.json')['nodes']
        original = parse(HANDOFF + 'taxonomy_' + track.lower() + '_nodes.json')
        assert imported == original
        nodes = by_node(imported)
        summary[track], leaf_ids[track] = tree_summary(nodes)
        assert all(row['is_leaf'] == (key in leaf_ids[track]) for key, row in nodes.items())
        summary[track]['levels'] = dict(sorted(Counter(row['level'] for row in nodes.values()).items()))
        baseline_nodes.update(nodes)
    original = parse(HANDOFF + 'a_to_e_crosswalk.json')
    assert original == parse(P03 + 'baseline/crosswalk.json')['mappings']
    fields = ('a_node_id', 'e_node_id', 'relation_a_to_e', 'relation_e_to_a')
    key_rows = lambda rows: set(keyed(rows, *fields))
    assert key_rows(original) == key_rows(table(HANDOFF + 'a_to_e_crosswalk.csv')) == key_rows(table(HANDOFF + 'e_to_a_crosswalk.csv'))
    inverse = {'equivalent': 'equivalent', 'narrower_than': 'broader_than', 'broader_than': 'narrower_than'}
    assert all(row['relation_e_to_a'] == inverse[row['relation_a_to_e']] for row in original)
    assert leaf_ids == {track: {row[track.lower() + '_node_id'] for row in original} for track in 'AE'}
    report = parse(HANDOFF + 'validation.json')
    assert {track: stats['nodes'] for track, stats in summary.items()} == report['totals']
    assert {track: stats['leaves'] for track, stats in summary.items()} == report['leaves']
    relations = dict(Counter(row['relation_a_to_e'] for row in original))
    assert len(original) == report['mapping_count'] == 226 and relations == report['relation_counts']
    pairs = {'a_node_id', 'e_node_id'}
    review = parse(P03 + 'review/crosswalk.json')['mappings']
    assert keyed(review, *sorted(pairs)).keys() == keyed(original, *sorted(pairs)).keys()
    review_statuses = count_status(review, 'status')
    assert review_statuses['revise'] == 12 and review_statuses['shared_scope_evidence_needed'] + review_statuses['hold'] == 11
    proposal = parse(M1 + 'crosswalk.json')['mappings']
    history = parse(M1 + 'node_history.json')
    candidates = by_node(parse(M1 + 'candidate_nodes.json')['nodes'])
    cc = {}
    for track in 'AE':
        cc[track], _ = tree_summary({key: row for key, row in candidates.items() if row['scheme'] == track})
    assert set(baseline_nodes) == {row['old_node_id'] for row in history['historical_paths']}
    assert len(baseline_nodes) == len(history['historical_paths']) == 642 and history['formal_migration'] is False
    old = [row for row in proposal if row['phase03_pair']]
    new = [row for row in proposal if not row['phase03_pair']]
    assert len(old) == 226 and len(new) == 1 and len(proposal) == 227
    # Match directional tables without treating reverse rows as an extra set of semantic relations.
    withheld_directional = {}
    for direction, reverse in (('a_to_e', False), ('e_to_a', True)):
        start, end = ('e_node_id', 'a_node_id') if reverse else ('a_node_id', 'e_node_id')
        csv_keys = set(keyed(table(M1 + direction + '.csv'), 'from_node_id', 'to_node_id', 'relation'))
        json_keys = {(row[start], row[end], row[direction] if row[direction] is not None else '') for row in proposal}
        assert csv_keys == json_keys
        withheld_directional[direction] = sum(row[direction] is None for row in proposal)
    counts = {'conflict_items': len(parse(M1 + 'conflict_review.json')['items']),
              'mapping_decisions': len(table(M1 + 'mapping_decisions.tsv')),
              'stress_cases': len(parse(M1 + 'stress_review.json')['cases']),
              'historic_boundary_reviews': len(parse(M1 + 'boundary_review.json')['items'])}
    assert counts == {'conflict_items': 18, 'mapping_decisions': 23, 'stress_cases': 29, 'historic_boundary_reviews': 10}
    return {'GPT_V1': summary, 'GPT_V1_directional_pair_count': len(original), 'GPT_V1_relations_A_to_E': relations,
            'prior_independent_mapping_status_counts': review_statuses, 'M1': cc,
            'm1_old_paths': len(baseline_nodes), 'm1_candidate_pair_count': len(proposal), 'm1_new_pairs': len(new),
            'm1_relation_not_assigned_by_direction': withheld_directional,
            'm1_review_counts': counts, 'design_index_locator': marked_line(INDEX, '| R03 |', '642', '227'),
            'historical_report_locator': marked_line(HANDOFF + 'phase03_v1_report_reconstructed.md', '| 总节点 | 310 | 332 |')}


def prototype():
    model = parse(FIXTURE + 'catalog.fixture.json')
    assert model['synthetic'] is True
    records = keyed(model['records'], 'id')
    receipt = parse(BROWSER)
    observations = keyed(receipt['cases'], 'case')
    assert len(observations) == receipt['total'] == receipt['passed'] == 11
    assert all(row['passed'] is True for row in observations.values())
    expected_ids = {track: sorted(row['id'] for row in model['records'] if row['classification'].get(track)) for track in 'AE'}
    expected_ids['metadata'] = sorted(record[0] for record in records)
    actual_ids = observations[('switch_a_e_and_metadata',)]['observations']
    assert {key: sorted(values) for key, values in actual_ids.items()} == expected_ids
    checked_hash_count = 0
    for path, digest in receipt['app_paths_sha256'].items():
        assert sha256(raw(FIXTURE + path)).hexdigest() == digest, path
        checked_hash_count += 1
    evidence_boundary = {key: receipt[key] for key in ('actual_assets_accessed', 'granted_permissions', 'real_user_acceptance_sessions')}
    assert all(value == 0 for value in evidence_boundary.values())
    entry = parse(ENTRY + 'verification.json')
    assert sha256(raw(entry['static']['entry'])).hexdigest() == entry['static']['entry_sha256']
    assert all(sha256(raw(path)).hexdigest() == sha for path, sha in entry['static']['unchanged_input_sha256'].items())
    return {'synthetic_release_rows_by_view': {key: len(rows) for key, rows in expected_ids.items()},
            'distinct_synthetic_asset_identities': len({row['asset_id'] for row in model['records']}),
            'historical_interactive_cases': len(observations), 'checked_file_digests': checked_hash_count,
            'historical_entry_cases': len(entry['loopback_browser']['cases']), 'real_use_counters': evidence_boundary,
            'report_locators': [marked_line(INDEX, '| R11 |', '七条', '11 项'),
                                marked_line(TRACE, '| Q2 数据库及完整交付 |', '合成记录')]}


def evidence_and_references(paths):
    index = keyed(parse('07_evidence/evidence_registry.json')['evidence'], 'id')
    archive = keyed(parse('07_evidence/storage_manifest.json')['external_evidence'], 'id')
    phase = keyed(parse('07_evidence/phase_03/registry.json')['evidence'], 'id')
    fields = ('path', 'version', 'stored_sha256', 'stored_bytes', 'source_sha256')
    for subset in (archive, phase):
        assert subset.keys() <= index.keys()
        assert all(all(row.get(field) == index[key].get(field) for field in fields) for key, row in subset.items())
    assert all(row['placement'] == 'external' and row['retained_copy'] for row in archive.values())
    external_paths = {row['path']: key[0] for key, row in archive.items()}
    ancestors = {str(directory) for path in paths for directory in PurePosixPath(path).parents}
    status = Counter()
    exceptions = []
    checked = (OUTLINE, TRACE, INDEX, ENTRY + 'README.md', BRIEF, RECON, M1 + 'README.md')
    for path in checked:
        for number, line in enumerate(text(path).splitlines(), 1):
            for target in LINK.findall(line):
                address = urlsplit(target)
                if address.scheme or address.netloc:
                    status['external_URL_pointer_unvisited'] += 1
                    continue
                destination = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(address.path)))
                if destination in paths or destination in ancestors:
                    status['tracked_relative_target'] += 1
                    continue
                evidence_id = external_paths.get(destination)
                outcome = 'missing_relative_target_external_evidence_indexed' if evidence_id else 'missing_relative_target_unknown'
                status[outcome] += 1
                exceptions.append({'source': path, 'line': number, 'target': destination,
                                   'outcome': outcome, 'storage_evidence_id': evidence_id})
    ids = ('PROJECT-BRIEF', 'PROJECT-USER-REQUIREMENTS', 'PROJECT-PLAN')
    reqs = parse(REPORT + 'requirements_traceability/verification.json')
    assert set(reqs['requirement_ids']) == set(ids) and all((key,) in index for key in ids)
    assert reqs['matrix_sha256'] == sha256(raw(TRACE)).hexdigest() and reqs['formal_type_coverage'] is None
    q_rows = Counter(re.findall(r'^\| (Q[123]) ', text(TRACE), re.MULTILINE))
    assert q_rows == reqs['rows_per_question']
    return {'central_evidence_ids': len(index), 'phase03_subset_ids': len(phase),
            'external_storage_subset_ids': len(archive), 'compared_index_fields': list(fields),
            'source_originals_opened': 0, 'q_source_ids': list(ids), 'traceability_question_rows': q_rows,
            'links_in_markdown_scanned': list(checked), 'link_counts': dict(sorted(status.items())),
            'link_exceptions': exceptions}


def release_and_registers(paths):
    tracker = parse('TASK_TRACKER.json')
    statuses = keyed(tracker['tasks'], 'id')
    requirement_ids = ('13.15', '16.02', '16.05', '16.06', '16.11', '16.12', '16.13', '16.14', '16.15')
    formal_units = parse('04_standards/m1/formal_classification_registry.json')['publications']
    open_intake = parse('11_validation/audit_reports/g2_type_intake_next/review.json')
    dreq_ids = []
    for line in text('01_research/phase_05/specialist/registry.jsonl').splitlines():
        item = json.loads(line)
        assert item['admission'] == 'candidate_only' and item['independent_scientific_acceptance'] == 'pending'
        dreq_ids.append(item['demand_id'])
    assert len(dreq_ids) == len(set(dreq_ids)) == 698
    design = parse(REPORT + 'design_decisions/index.json')
    entries = keyed(design['records'], 'id')
    assert len(entries) == 12
    chart_extensions = {'.png', '.svg', '.jpeg', '.jpg', '.webp', '.pdf', '.xlsx', '.ods'}
    packaged = sorted(path for path in paths if path.startswith('13_deliverables/') and PurePosixPath(path).suffix.lower() in chart_extensions)
    assert not packaged and not formal_units and open_intake['formal_admissions'] == 0
    findings = [
        {'id': 'RC-01', 'status': 'confirmed_navigation_gap',
         'locators': [marked_line(BRIEF, '招聘任务', '研究要求'), marked_line(RECON, 'Numbers 原件')],
         'change': 'In public-facing references, link to the evidence registry or stable evidence IDs and mark the original restricted.'},
        {'id': 'RC-02', 'status': 'confirmed_stale_authority_in_linked_historical_text',
         'locators': [marked_line(BRIEF, '科学验收按计划由 GPT 独立复审与项目负责人确认'),
                      marked_line(M1 + 'README.md', '项目负责人 G2 签核'), marked_line('DECISIONS.md', '| D-025 |')],
         'change': 'Give precedence to D-025 in report prose and cite archived governance wording only with the historical context.'},
        {'id': 'RC-03', 'status': 'confirmed_scope_attribution_ambiguous',
         'locators': [marked_line(OUTLINE, '正式版本的实际交付表属于 16.06 与 16.14'),
                      marked_line('MASTER_PLAN.md', '| 16.06 | 生成完整 Excel 数据资源库'),
                      marked_line('MASTER_PLAN.md', '| 16.14 | 生成招聘方要求与交付成果的对应表')],
         'change': 'Distinguish the formal workbook under 16.06 from the requirements index under 16.14.'},
        {'id': 'RC-04', 'status': 'pending_deliverables',
         'locators': [marked_line(INDEX, '| R12 |', '待验'), marked_line(OUTLINE, '最终对外材料依 G5 审核')],
         'change': 'Reconcile final PDF claims, tables and figures against source data and complete workbook when frozen outputs exist.'},
    ]
    return {'tracker_snapshot': {key: statuses[(key,)]['status'] for key in requirement_ids},
            'gates': tracker['gates'], 'formal_publications': len(formal_units),
            'formal_type_admissions_in_named_intake': open_intake['formal_admissions'],
            'candidate_dreq_ids': len(dreq_ids), 'design_index_source_commit': design['baseline'],
            'design_index_entries': len(entries), 'formal_pdf_workbook_image_files_in_deliverables': packaged,
            'findings': findings}


def main():
    paths = {path for path in git('ls-tree', '-rz', '--name-only', BASE).decode().split('\0') if path}
    result = {'audit_task': '16.13', 'baseline': BASE, 'coverage': 'selected current internal report claims; local immutable sources',
              'overall_verdict': 'partial', 'phase02': phase02(), 'phase03': phase03(), 'prototype_receipts': prototype(),
              'evidence_and_links': evidence_and_references(paths), 'release_and_findings': release_and_registers(paths)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
