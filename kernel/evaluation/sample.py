"""A supplemental, reproducible spot check of the automatically screened negatives.
This sample was specified after the first interim counts and before reading the rows.
It is not a preregistered test or a completeness estimate.
"""
from hashlib import sha256
from pathlib import Path
import json,csv,sys
def key(r):
    return sha256(('audit-k1/v1|'+r['id']).encode()).hexdigest()
src,out=map(Path,sys.argv[1:3])
r=[json.loads(line) for line in src.read_text(encoding='utf8').splitlines()]
rows=sorted((x for x in r if x['review']=='screen' and x['status']=='none'),key=key)[:60]
assert len(rows)==60
with out.open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['sample_index','id','sense','english','screen_category'])
 for i,x in enumerate(rows,1):
    w.writerow([i,x['id'],x['label'],x['english'],x['category']])
