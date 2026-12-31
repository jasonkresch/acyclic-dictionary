"""Deterministic sample without reference to the proposed sense or spelling."""
import csv
import hashlib
import heapq
import json
from pathlib import Path
import sys
tmp = Path(sys.argv[1])
with Path(__file__).with_name('senses.tsv').open(encoding='utf8') as f:
    readings = {r['id']:r['reading'] for r in csv.DictReader(f,delimiter='\t')}

def choices():
    with (tmp/'occurrences.tsv').open(encoding='utf8') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if not r['grammar_id']:
                continue
            key = f"occurrence/{r['record']}/{r['start']}/{r['end']}"
            yield (hashlib.sha256(key.encode()).digest(),r)

sample = [r for _,r in heapq.nsmallest(60,choices())]
wanted = {int(r['record']) for r in sample}
examples = {}
with (tmp/'reader.jsonl').open(encoding='utf8') as f:
    for line in f:
        label, _, record, t, *_ = json.loads(line)
        if record in wanted:
            examples[record] = t
with (tmp/'sample.tsv').open('w', encoding='utf8',newline='') as f:
    out = csv.writer(f,delimiter='\t',lineterminator='\n')
    out.writerow(['n','record','first_label','id','reading','excerpt'])
    for n,r in enumerate(sample,1):
        a, b = int(r['start']), int(r['end'])
        t = examples[int(r['record'])]
        excerpt = t[max(0,a-75):a]+'['+t[a:b]+']'+t[b:b+75]
        out.writerow([n,r['record'],r['first_label'],r['grammar_id'],readings[r['grammar_id']],excerpt])
