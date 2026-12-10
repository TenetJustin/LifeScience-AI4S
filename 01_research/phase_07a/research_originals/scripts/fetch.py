from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json,subprocess,sys
from pathlib import Path
p=Path('/tmp/phase07a')
def fetch(pair):
    key,url=pair
    dst=p/(key+'.raw')
    result=subprocess.run(['curl','-sSL','--max-time','22','--max-filesize','35000000','-A','Phase07A metadata research (read-only)','-o',str(dst),'-w','%{http_code}\t%{url_effective}\t%{content_type}',url],capture_output=True,text=True)
    status= result.stdout.split('\t')
    d=dict(url=url, status=int(status[0] or 0), resolved_url=status[1] if len(status)>1 else url, content_type=status[2] if len(status)>2 else '', retrieved_at=datetime.now(timezone.utc).isoformat(timespec='seconds'), client_exit=result.returncode)
    if dst.exists():
        b=dst.read_bytes()
        d.update(sha256=sha256(b).hexdigest(),bytes=len(b))
    if result.stderr:
        d['error']=result.stderr.strip()
    return key,d
fn=p/'fetch.json'
data=json.loads(fn.read_text()) if fn.exists() else {}
inputs=[line.split('\t',1) for line in (p/'endpoints.tsv').read_text().splitlines()]
with ThreadPoolExecutor(max_workers=10) as pool:
    for key,d in pool.map(fetch,[i for i in inputs if (not sys.argv[1:] and i[0] not in data) or i[0] in sys.argv[1:]]):
        data[key]=d
        print(key,d['status'],d.get('bytes'),d['resolved_url'],flush=True)
fn.write_text(json.dumps(data,indent=2))
