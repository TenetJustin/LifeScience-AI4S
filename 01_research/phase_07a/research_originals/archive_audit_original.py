#!/usr/bin/env python3
"""Audit the preserved Phase 07-A archive offline without editing its contents."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
from hashlib import sha256
from html import unescape
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'phase07a_v0.1.0'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(data):
    return sha256(data).hexdigest()


def pointer(value, location):
    for token in location.split('/')[1:]:
        step = token.replace('~1', '/').replace('~0', '~')
        value = value[int(step)] if isinstance(value, list) else value[step]
    return value


def normalized_text(text):
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', text)))


def verify_manifest():
    manifest = ROOT / 'artifact_manifest.json'
    if not manifest.exists():
        return
    entries = read_json(manifest)['entries']
    expected = {row['path']: row for row in entries}
    files = {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob('*')
             if p.is_file() and p != manifest}
    require(len(entries) == len(expected) and set(files) == set(expected), 'Manifest inventory differs.')
    for key, path in files.items():
        raw = path.read_bytes()
        require(digest(raw) == expected[key]['sha256'] and len(raw) == expected[key]['bytes'],
                f'Manifest mismatch {key}')


def csv_rows(archive, name):
    return list(csv.DictReader(io.StringIO(archive.read(name).decode('utf-8-sig'))))


def check_baselines(case_data):
    archives = read_json(ROOT / 'inputs/archive_member_index.json')
    for original in archives:
        path = ROOT / original['archive']
        require(digest(path.read_bytes()) == original['sha256'], f'Original ZIP hash mismatch {path.name}')
        with ZipFile(path) as archive:
            require(archive.testzip() is None, f'CRC error {path.name}')
            require(archive.namelist() == [m['path'] for m in original['members']], f'ZIP members differ {path.name}')
            for row in original['members']:
                contents = archive.read(row['path'])
                require(len(contents) == row['bytes'] and digest(contents) == row['sha256'], row['path'])
    with ZipFile(ROOT / archives[1]['archive']) as prior:
        present = {path.name for path in RELEASE.iterdir() if path.is_file()}
        require(present == {Path(path).name for path in prior.namelist()}, 'Phase 07-A file set differs from first delivery.')
        for entry in prior.namelist():
            require(prior.read(entry) == (RELEASE / Path(entry).name).read_bytes(), f'Phase 07-A history differs {entry}')
    p5 = ROOT / archives[0]['archive']
    with ZipFile(p5) as original:
        prefix = 'phase05_batch02/'
        v1 = csv_rows(original, prefix + 'baseline/data_demand_registry_draft.csv')
        v2 = csv_rows(original, case_data['attachment']['entry'])
        ids = [row['demand_id'] for row in v1]
        require(ids == [row['demand_id'] for row in v2] and len(ids) == len(set(ids)) == 698,
                'Phase 05 candidate IDs are different or duplicated.')
        classification_keys = ('a_topic_id', 'a_topic_path', 'e_candidate_topic_ids')
        require(all(all(before[key] == after[key] for key in classification_keys) for before, after in zip(v1,v2)),
                'Phase 05 A/E paths changed across archived versions.')
        require(digest(p5.read_bytes()) == case_data['attachment']['sha256'], 'Phase 05 target archive mismatch.')
        require(digest(original.read(case_data['attachment']['entry'])) == case_data['attachment']['entry_sha256'],
                'Phase 05 CSV hash mismatch.')
        fields = ('demand_id','name_zh','name_en','observation_unit','scientific_context','ai_tasks_candidate')
        for recorded in case_data['attachment']['candidate_samples']:
            old = v2[recorded['csv_record_line'] - 2]
            require(all(recorded[key] == old[key] for key in fields), 'Phase 05 copied candidate fields differ.')
        changed_columns = Counter(key for before, after in zip(v1, v2) for key in before if before[key] != after[key])
        changed_rows = sum(before != after for before, after in zip(v1, v2))
        return {
            'first_delivery_files_byte_identical':len(present), 'nested_archive_members':sum(len(x['members']) for x in archives),
            'phase05_unique_candidates_each_version':len(ids), 'phase05_changed_candidates_v01_to_v02':changed_rows,
            'phase05_changed_fields_counts':dict(changed_columns), 'phase05_ae_path_changes':0,
            'phase05_test_candidate_copies_checked':len(case_data['attachment']['candidate_samples']),
        }


def snapshots(registry, fixtures):
    indexed = read_json(ROOT / 'evidence/source_index.json')['sources']
    receipts = read_json(ROOT / 'evidence/source_receipts_original.json')
    require(indexed.keys() == receipts.keys(), 'Receipt inventory differs.')
    bodies = {}
    for key, row in indexed.items():
        require(row['receipt'] == receipts[key], f'Modified receipt {key}')
        if 'response_path' not in row:
            continue
        b = (ROOT / row['response_path']).read_bytes()
        require(digest(b) == receipts[key]['sha256'] and len(b) == receipts[key]['bytes'],
                f'Original response hash mismatch {key}')
        if b.startswith(bytes.fromhex('1f8b')):
            b = gzip.decompress(b)
        bodies[key] = b.decode('utf-8', errors='replace')

    standard_proofs = 0
    for standard in registry['standards']:
        for row in standard['evidence']:
            key = row['source_id']
            expected = receipts[key]
            require(all(row[k] == v for k,v in expected.items()), f'Standard source receipt mismatch {key}')
            excerpt = row['verified_excerpt']
            normalized_excerpt = re.sub(r'\s+', ' ', unescape(excerpt))
            require(excerpt.lower() in bodies[key].lower() or
                    normalized_excerpt.lower() in normalized_text(bodies[key]).lower(),
                    f'Standard source excerpt cannot be found {key}')
            standard_proofs += 1

    claims = read_json(ROOT / 'evidence/field_evidence_index.json')['claim_entries']
    locator_kinds = Counter()
    loaded = {}
    for claim in claims:
        entry = pointer(fixtures, claim['validation_cases_pointer'])
        require(entry['id'] == claim['evidence_id'] and entry['target'] == claim['target']
                and entry['state'] == claim['state'] and entry['basis'] == claim['basis'],
                f'Claim index mismatch {claim["evidence_id"]}')
        require(len(entry.get('sources', [])) == len(claim['sources']), f'Claim source count {entry["id"]}')
        for source, link in zip(entry.get('sources', []), claim['sources']):
            key = link['source_id']
            receipt = receipts[key]
            require((source['url'], source['sha256'], source['retrieved_at']) ==
                    (receipt['url'], receipt['sha256'], receipt['retrieved_at']), f'Claim receipt mismatch {key}')
            require(source['locator'] == link['locator'] and source['excerpt'] == link['excerpt']
                    and source['document_id'] == link['document_id'], f'Claim locator mismatch {key}')
            kind = source['locator']['kind']
            loc = source['locator']['value']
            excerpt = source['excerpt']
            if kind == 'json_pointer':
                if key not in loaded:
                    loaded[key] = json.loads(bodies[key])
                value = pointer(loaded[key], loc)
                snippet = json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)
                require(snippet.startswith(excerpt), f'JSON excerpt mismatch {key}{loc}')
            elif kind == 'http_response':
                require(f'HTTP {receipt["status"]}' in excerpt and key in bodies, f'HTTP proof mismatch {key}')
            else:
                require(excerpt in bodies[key], f'Verbatim excerpt mismatch {key} {loc}')
            locator_kinds[kind] += 1
    expected_total = sum(len(f['records']['evidence']) for f in fixtures['fixtures'].values())
    require(expected_total == len(claims) == len({(c['fixture_id'],c['evidence_id']) for c in claims}),
            'Claim index incomplete or has duplicate fixture/evidence IDs.')
    return {
        'capture_receipts':len(receipts),'archived_raw_responses_hash_verified':len(bodies),
        'receipts_only':len(receipts)-len(bodies),'standard_source_excerpt_checks':standard_proofs,
        'claim_entries_index_verified':len(claims),'claim_source_locator_checks':dict(locator_kinds),
    }


def invoke(script, *args, expected=0):
    result = subprocess.run([sys.executable, '-B', str(script), *map(str, args)], cwd=ROOT,
                            text=True,capture_output=True)
    require(result.returncode == expected, f'{script.name}: exit {result.returncode}\n{result.stderr}\n{result.stdout}')
    return result.stdout


def reproduce(case_data):
    source_scripts = ROOT / 'research_originals/scripts'
    history = read_json(ROOT / 'inputs/archive_member_index.json')
    p5 = ROOT / history[0]['archive']
    observed_times = {e['reviewed_at'] for f in case_data['fixtures'].values() for e in f['records']['evidence']}
    require(len(observed_times) == 1, 'Historical fixture build timestamp no longer unique.')
    historical_time = observed_times.pop()

    with TemporaryDirectory(prefix='phase07a-reproduce-') as temp:
        scratch = Path(temp)
        generated = scratch / 'output'
        recorded = scratch / 'source'
        generated.mkdir()
        recorded.mkdir()
        (generated/'validate.py').write_bytes((RELEASE/'validate.py').read_bytes())
        (recorded/'fetch.json').write_bytes((ROOT/'evidence/source_receipts_original.json').read_bytes())
        for file in (ROOT/'evidence/responses').glob('*.raw'):
            (recorded / file.name).symlink_to(file)

        substitutions = {
            "Path('/workspace/phase07a')": f'Path({str(generated)!r})',
            "Path('/tmp/phase07a')": f'Path({str(recorded)!r})',
            "next(Path('/workspace/attachments').glob('*/Phase05_AE_Data_Demand_Research_V0.2.zip'))": f'Path({str(p5)!r})',
            "datetime.now(timezone.utc).isoformat(timespec='seconds')": repr(historical_time),
        }
        for filename in ('makeschema.py','standards.py','dictionary.py','cases.py'):
            content = (source_scripts / filename).read_text(encoding='utf-8')
            for before, after in substitutions.items():
                content = content.replace(before,after)
            script = scratch / filename
            script.write_text(content,encoding='utf-8')
            invoke(script)
        rebuilt = sorted(path.name for path in generated.iterdir() if path.suffix in ('.json','.csv'))
        require(len(rebuilt) == 10, f'Unexpected number of generated structural files {rebuilt}')
        for filename in rebuilt:
            require((generated / filename).read_bytes() == (RELEASE / filename).read_bytes(),
                    f'Reproduced output differs {filename}')

        checked = scratch/'recheck.json'
        validator = generated/'validate.py'
        invoke(validator,'--report',checked)
        actual = read_json(checked)
        original = read_json(RELEASE/'validation_report.json')
        require({k:v for k,v in actual.items() if k!='execution'} ==
                {k:v for k,v in original.items() if k!='execution'}, 'Historical test report changed.')
        exports = Counter()
        for name, bundle in case_data['fixtures'].items():
            candidate = scratch/(name + '.json')
            output = scratch/(name + '.checked.json')
            candidate.write_text(json.dumps(bundle,ensure_ascii=False),encoding='utf-8')
            release = bundle['profile'] == 'release'
            diagnostics = json.loads(invoke(validator,'--bundle',candidate,'--release-output',output,
                                           expected=0 if release else 1))
            if release:
                require(diagnostics['passed'] and read_json(output) == bundle, f'Export differs {name}')
                exports['release_exports_identical'] += 1
            else:
                require(diagnostics['errors'][0]['code']=='release_profile' and not output.exists(),
                        f'Internal bundle escaped release gating {name}')
                exports['internal_exports_rejected'] += 1
        return {
            'schema_and_structured_files_rebuilt_byte_identical':rebuilt,
            'validator_dependencies': actual['validator'], 'summary': actual['summary'],
            'artifact_contract': actual['artifact_contract'], 'export_roundtrip':dict(exports),
            'historical_diagnostics_equivalent_except_execution_timestamp':True,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if args.report:
        require(not args.report.resolve().is_relative_to(ROOT), 'Place the review output outside the archived tree.')
    verify_manifest()
    registry = read_json(RELEASE/'metadata_standards_registry.json')
    cases = read_json(RELEASE/'validation_cases.json')
    result = {
        'executed_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'phase07a_version':'0.1.0',
        'independent_of_prior_report_for':[
            'nested ZIP byte checks and source file hashes', 'candidate baseline difference and ID checks',
            'raw response and source locator reproduction', 'offline regeneration using original working sources'
        ],
        'baseline_checks':check_baselines(cases),
        'original_evidence_checks':snapshots(registry,cases),
        'original_validator_reexecution':reproduce(cases),
        'passed':True,
    }
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.report:
        args.report.write_text(text, encoding='utf-8')
    else:
        print(text,end='')


if __name__ == '__main__':
    main()
