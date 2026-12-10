#!/usr/bin/env python3
"""Verify the publicly retained research handoff without making network requests."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import parse_qsl, urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / 'phase07a_v0.1.0'
UPSTREAM = ROOT / 'upstream' / 'phase05_v0.2'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(data):
    return sha256(data).hexdigest()


def lookup(document, pointer):
    for token in pointer.split('/')[1:]:
        token = token.replace('~1', '/').replace('~0', '~')
        document = document[int(token)] if isinstance(document, list) else document[token]
    return document


def verify_files():
    provenance = load(ROOT/'history/archive_provenance.json')
    research_members = provenance['original_delivery']['members']
    allowed = {r['file'] for r in provenance['registry_publication_redactions']}
    identical = 0
    for member in research_members:
        path = RESEARCH/Path(member['path']).name
        if path.name not in allowed:
            check(digest(path.read_bytes()) == member['sha256'], f'Historical artifact differs: {path.name}')
            identical += 1
    for redaction in provenance['registry_publication_redactions']:
        current_value = lookup(load(RESEARCH/redaction['file']), redaction['pointer'])
        check(current_value == redaction['public_value'], 'A documented URL substitution differs.')

    phase05_index = load(UPSTREAM/'member_index.json')
    path = UPSTREAM/Path(phase05_index['archive']).name
    check(digest(path.read_bytes()) == phase05_index['sha256'], 'Phase 05 upstream ZIP hash mismatch.')
    members = phase05_index['members']
    with ZipFile(path) as zipped:
        check(zipped.testzip() is None, 'Phase 05 ZIP CRC failed.')
        check(zipped.namelist() == [m['path'] for m in members], 'Phase 05 archive membership differs.')
        for member in members:
            relative = member['path']
            original = zipped.read(relative)
            check(digest(original) == member['sha256'] and (UPSTREAM/relative).read_bytes() == original,
                  f'Phase 05 member differs: {relative}')

    def registry(rel):
        value = (UPSTREAM/'phase05_batch02'/rel).read_text(encoding='utf-8-sig')
        return list(csv.DictReader(StringIO(value)))

    before = registry('baseline/data_demand_registry_draft.csv')
    after = registry('data_demand_registry_v0.2.csv')
    ids = [item['demand_id'] for item in before]
    check(ids == [item['demand_id'] for item in after] and len(ids) == len(set(ids)) == 698,
          'Phase 05 ID baseline differs.')
    classification_cols = ('a_topic_id', 'a_topic_path', 'e_candidate_topic_ids')
    changes = sum(any(a[c] != b[c] for c in classification_cols) for a,b in zip(before,after))
    check(changes == 0, 'Phase 05 Phase A/E path baseline differs.')
    return {
        'identical_original_phase07a_files':identical,
        'documented_source_redirect_substitutions':len(provenance['registry_publication_redactions']),
        'identical_upstream_members':len(members), 'phase05_unique_ids':len(ids),
        'phase05_v01_to_v02_candidate_changes':sum(a != b for a,b in zip(before,after)),
        'phase05_v01_to_v02_ae_path_changes':changes,
    }


def verify_sources():
    sources = load(ROOT/'evidence/source_index.json')['sources']
    field_index = load(ROOT/'evidence/field_evidence_index.json')['claim_entries']
    standard = load(RESEARCH/'metadata_standards_registry.json')
    cases = load(RESEARCH/'validation_cases.json')
    source_checks = 0
    for entry in standard['standards']:
        for evidence in entry['evidence']:
            receipt = sources[evidence['source_id']]['receipt']
            fields = ('url','sha256','retrieved_at','status','bytes')
            check(all(evidence.get(key)==receipt.get(key) for key in fields), 'Standard capture index differs.')
            source_checks += 1
    fixture_sources = 0
    for claim in field_index:
        record = lookup(cases,claim['validation_cases_pointer'])
        check(record['id']==claim['evidence_id'] and record['target']==claim['target']
              and record['basis']==claim['basis'] and record['state']==claim['state'],
              'Evidence pointer anchor differs.')
        check(len(record.get('sources',[])) == len(claim['sources']), 'Evidence source count differs.')
        for capture, link in zip(record.get('sources',[]), claim['sources']):
            receipt = sources[link['source_id']]['receipt']
            check(all(capture[key]==receipt[key] for key in ('url','sha256','retrieved_at'))
                  and capture['locator']==link['locator'] and capture['excerpt']==link['excerpt'],
                  'Field source receipt differs.')
            fixture_sources += 1
    return {'receipts':len(sources), 'standard_source_references':source_checks,
            'fixture_evidence_records':len(field_index),'fixture_source_references':fixture_sources}


def verify_publication():
    forbidden = {'sig','jwt','token','access_token','x-amz-signature','code','signature'}
    pattern = re.compile(r'https?://[^\s<>"\x27]+')
    credential = re.compile(r'(?i)(-----BEGIN [A-Z ]*PRIVATE KEY-----|\bghp_[a-z0-9]{20,}|\bgithub_pat_[a-z0-9_]{20,})')
    local_files=[]

    def inspect(data, label):
        text=data.decode('utf-8')
        check(not credential.search(text), f'Credential signature found in {label}.')
        for url in pattern.findall(text):
            uri=urlsplit(url.rstrip('),.\x60]}'))
            keys={k.lower() for k,_ in parse_qsl(uri.query)}
            check(not (forbidden & keys) and not uri.username and not uri.password,
                  f'Non-public URL parameters found in {label}.')
    for f in sorted(ROOT.rglob('*')):
        if not f.is_file():
            continue
        label=f.relative_to(ROOT).as_posix()
        check(f.suffix not in ('.raw','.pyc'), f'Unexpected raw or generated artifact {label}.')
        data=f.read_bytes()
        if f.suffix=='.zip':
            check(f.parent==UPSTREAM, f'Unexpected archive {label}.')
            with ZipFile(f) as zipped:
                for member in zipped.namelist():
                    inspect(zipped.read(member), member)
        else:
            check(len(data)<2_000_000, f'Unexpectedly large artifact {label}.')
            inspect(data,label)
        local_files.append((len(data),label))
    largest=max(local_files)
    return {'external_raw_response_files':0,'files_checked':len(local_files),
            'largest_file':largest[1], 'largest_file_bytes':largest[0],
            'detected_credential_patterns':0}


def rerun():
    previous=load(RESEARCH/'validation_report.json')
    with TemporaryDirectory(prefix='phase07a-git-verification-') as d:
        path=Path(d)/'verification.json'
        subprocess.run([sys.executable,'-B',str(RESEARCH/'validate.py'),'--report',str(path)],check=True)
        actual=load(path)
        compare_keys=('passed','cases','summary','artifact_contract','validator')
        check(all(previous[key]==actual[key] for key in compare_keys), 'Historical test outcomes differ.')
        check(previous['input_sha256'].keys()==actual['input_sha256'].keys(), 'Validator input set differs.')
        differences={key for key in previous['input_sha256'] if previous['input_sha256'][key]!=actual['input_sha256'][key]}
        check(differences=={'metadata_standards_registry.json'}, 'An unexpected validator input changed.')
        return actual


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args=parser.parse_args()
    result={'executed_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'study_version':'0.1.0','repository_edition':'1.0.1-public',
            'archive_integrity':verify_files(),'source_traceability':verify_sources(),
            'public_repository_scan':verify_publication(),'validator_report':rerun(),'passed':True}
    output=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.report:
        args.report.write_text(output,encoding='utf-8')
    else:
        print(output,end='')


if __name__=='__main__':
    main()
