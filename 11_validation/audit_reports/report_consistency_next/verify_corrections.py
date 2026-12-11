from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = '528cf064b0522b27aa2b0218fec2d728a93b795c'
BRIEF = '01_research/phase_00_protocol.md'
RECONCILIATION = '02_taxonomy/phase_02/reconciliation/RECONCILIATION.md'
M1 = '02_taxonomy/m1/README.md'
OUTLINE = '13_deliverables/report/REPORT_OUTLINE.md'


def digest(content):
    return sha256(content).hexdigest()


def main():
    amended = {}
    for path in (BRIEF, RECONCILIATION, M1, OUTLINE):
        base = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        contents = (ROOT / path).read_bytes()
        assert contents != base
        amended[path] = (base, contents)

    registered = json.loads((ROOT / '07_evidence/storage_manifest.json').read_text())
    external = {row['id']: row for row in registered['external_evidence']}
    cited = {BRIEF: ['PROJECT-BRIEF', 'PROJECT-USER-REQUIREMENTS'],
             RECONCILIATION: ['P03-PHASE02-WORKBOOK']}
    for path, ids in cited.items():
        prior, changed = (value.decode('utf-8') for value in amended[path])
        links = re.findall(r'\]\(([^)]+)\)', changed)
        storage = [link for link in links if link.endswith('07_evidence/storage_manifest.json')]
        assert len(storage) == 1
        assert ((ROOT / path).parent / storage[0]).resolve() == ROOT / '07_evidence/storage_manifest.json'
        for value in ids:
            reference = external[value]
            assert reference['placement'] == 'external'
            name = PurePosixPath(reference['path']).name
            assert name in prior and name not in changed
            assert f'`{value}`' in changed

    for path in (BRIEF, M1):
        contents = amended[path][1].decode('utf-8')
        assert 'D-025' in contents and 'Codex' in contents and '/DECISIONS.md)' in contents
    outline = amended[OUTLINE][1].decode('utf-8')
    assert '16.06 交付正式数据资源工作簿。16.14 交付招聘要求与证据的对应表。' in outline
    assert (ROOT / '13_deliverables/report/requirements_traceability/README.md').is_file()

    receipt = {
        'diagnostic_baseline': BASELINE,
        'working_file_sha256': {path: {'before': digest(old), 'after': digest(new)}
                                for path, (old, new) in amended.items()},
        'resolved': {
            'RC-01': sorted(eid for ids in cited.values() for eid in ids),
            'RC-02': 'D-025 referenced from two historical pages',
            'RC-03': '16.06 workbook and 16.14 requirements table separated',
        },
        'pending': {'RC-04': 'formal report, figures and complete workbook'},
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
