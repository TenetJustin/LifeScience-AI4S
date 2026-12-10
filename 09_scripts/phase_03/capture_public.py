"""Capture bounded public catalog metadata for Phase 03."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / '07_evidence/phase_03'
LOGS = ROOT / '12_logs/codex_execution/phase_03'
spec = importlib.util.spec_from_file_location('phase02_capture', ROOT / '09_scripts/phase_02/capture.py')
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)
fetch.BASE = EVIDENCE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('ids', nargs='*')
    args = parser.parse_args()
    log = LOGS / f'capture-{args.label}.json'
    if log.exists():
        parser.error('use a new run label')
    specs = [s for s in json.loads((EVIDENCE / 'requests.json').read_bytes())
             if not args.ids or s['id'] in args.ids]
    if not specs or (args.ids and {s['id'] for s in specs} != set(args.ids)):
        parser.error('unknown evidence ID')
    previous = {r['id'] for f in LOGS.glob('capture-*.json')
                for r in json.loads(f.read_bytes())['attempts'] if r['status'] == 'saved'}
    if previous.intersection(s['id'] for s in specs):
        parser.error('use a new evidence ID for a second successful capture')
    (EVIDENCE / 'snapshots').mkdir(exist_ok=True)
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(fetch.capture, specs))
    fetch.dump(log, {'attempts': rows})
    for row in rows:
        print(row['id'], row['status'], row['http_status'], row['curl_exit'], row['matched_markers'])


if __name__ == '__main__':
    main()
