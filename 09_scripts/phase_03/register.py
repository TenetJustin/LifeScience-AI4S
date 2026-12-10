"""Register immutable handoff files, G1 evidence, and public review snapshots."""
from datetime import datetime
import hashlib
from zoneinfo import ZoneInfo

from reconcile import ROOT, EVIDENCE, read_json, dump

TZ=ZoneInfo('Asia/Shanghai')
LOG=ROOT/'12_logs/codex_execution/phase_03'
RAW=EVIDENCE/'gpt_v1.0'
CHAT='https://chatgpt.com/c/6b18f86b-a86c-83e8-a1cf-1a67cd859c60'
HANDOFF_IDS={
    'README.md':'P03-HANDOFF-README',
    'phase03_v1_report_reconstructed.md':'P03-HANDOFF-REPORT',
    'validation.json':'P03-HANDOFF-VALIDATION',
    'taxonomy_a_nodes.csv':'P03-A-NODES-CSV',
    'taxonomy_e_nodes.csv':'P03-E-NODES-CSV',
    'taxonomy_a_nodes.json':'P03-A-NODES-JSON',
    'taxonomy_e_nodes.json':'P03-E-NODES-JSON',
    'a_to_e_crosswalk.csv':'P03-CROSSWALK-A',
    'a_to_e_crosswalk.json':'P03-CROSSWALK-JSON',
    'e_to_a_crosswalk.csv':'P03-CROSSWALK-E',
    'boundary_revisions.csv':'P03-REVISION-10',
    'stress_cases_29.csv':'P03-STRESS-29',
    'authority_reference_detail.csv':'P03-AUTHORITY-19',
    'rebuild_phase03.py':'P03-HANDOFF-GENERATOR',
}


def relative(path):
    return path.relative_to(ROOT).as_posix()


def local(path, evid, publisher, role, source=None, locator=None, version=None):
    raw=path.read_bytes()
    sha=hashlib.sha256(raw).hexdigest()
    return dict(id=evid,system='PROJECT',publisher=publisher,role=role,version=version,
                version_basis='用户交接及来源文件' if version else None,
                source_url=source,effective_url=source,
                retrieved_at=datetime.fromtimestamp(path.stat().st_mtime,TZ).isoformat(timespec='seconds'),
                path=relative(path),locator=locator or path.name,http_status=None,
                source_bytes=len(raw),source_sha256=sha,stored_bytes=len(raw),
                stored_sha256=sha,storage_encoding=None,format=path.suffix.lstrip('.'),
                run_log=relative(LOG/'handoff.md'))


def main():
    assert {p.name for p in RAW.iterdir() if p.is_file()}==set(HANDOFF_IDS)
    handoff=[local(RAW/name,eid,'GPT / 用户附件','uploaded_reconstructed_research_baseline',version='1.0')
             for name,eid in HANDOFF_IDS.items()]
    handoff.extend([
        local(EVIDENCE/'codex-sync.numbers','P03-PHASE02-WORKBOOK','GPT / 用户附件','uploaded_phase_02_original_matrices'),
        local(EVIDENCE/'g1-confirmation.md','P03-G1-CONFIRMATION','项目负责人','user_confirmed_dual_track_decision'),
        local(ROOT/'08_governance/version_history/MASTER_PLAN_pre_unified_2026-12-10.md','P03-PLAN-ACTIVE','项目负责人 / Codex','g1_synchronized_master_plan'),
        local(ROOT/'12_logs/gpt_research/g1_dual_track_chat_export.md','P03-G1-CHAT','GPT','gpt_chat_export',CHAT,
              'b03d3f05-bb52-4d0a-b585-3fe1d329f325'),
        local(ROOT/'12_logs/gpt_research/phase_03_v1_chat_export.md','P03-V1-CHAT-PREFIX','GPT','gpt_chat_export_prefix',CHAT,
              '70403d63-d165-499d-b10d-220996efb443'),
        local(ROOT/'12_logs/gpt_research/phase_03_sync_chat_export.md','P03-SYNC-CHAT','GPT','gpt_chat_export',CHAT,
              '181bf6ac-a460-4cd8-9316-9b8c6742979e'),
    ])
    requests={x['id']:x for x in read_json(EVIDENCE/'requests.json')}
    failed=[]
    for log in sorted(LOG.glob('capture-*.json')):
        for row in read_json(log)['attempts']:
            if row['status']!='saved':
                failed.append({**row,'run_log':relative(log)})
                continue
            spec=requests[row['id']]
            version={'P03-SRC-26':'v4.66','P03-SRC-26B':'v4.66-assessment-only','P03-SRC-27':'Version 7'}.get(row['id'])
            handoff.append(dict(id=row['id'],system='PHASE03-ASSETS',publisher=spec['publisher'],
                role=spec.get('role','public_research_metadata'),version=version,
                version_basis='来源题录或版本声明' if version else None,
                source_url=row['request_url'],effective_url=row['effective_url'],retrieved_at=row['finished_at'],
                path=row['path'],http_status=row['http_status'],source_bytes=row['bytes_received'],source_sha256=row['sha256'],
                stored_bytes=row['stored_bytes'],stored_sha256=row['stored_sha256'],storage_encoding='gzip',
                format=row['format'],run_log=relative(log)))
    assert len({r['id'] for r in handoff})==len(handoff)
    dump(EVIDENCE/'registry.json',{'schema_version':1,'evidence':handoff})
    dump(EVIDENCE/'unverified_requests.json',{'schema_version':1,'attempts':failed})
    print(f'Phase 03 registered {len(handoff)} records, {len(failed)} unsuccessful source attempts.')


if __name__=='__main__':
    main()
