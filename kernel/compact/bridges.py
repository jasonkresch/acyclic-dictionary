"""Which starts did the selected critical-path pass keep beyond the usage cutoff?"""
from pathlib import Path
import sys,csv,json
out=Path(sys.argv[1])
def rows(name):
    with (out/name).open() as f:
        yield from csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
r=json.loads((out/'summary.json').read_text())
assert r['window_cutoff'].startswith('critical-')
active={a['sense'] for a in rows('window-changes.tsv')}
kept=[a for a in rows('starts.tsv') if a['result']=='derived' and a['sense'] not in active and int(a['original_users'])<100]
cutoff=next(a for a in rows('tradeoffs.tsv') if a['hold_if_direct_users_at_least']=='100')
assert len(kept)==r['window']['english']-int(cutoff['english'])
with (out/'bridges.tsv').open('w') as f:
    cols=['sense','original_users','depth','definition','active_inputs']
    print('sense','prior_direct_users','depth_in_fewer_starts','alternative_in_fewer_starts','inputs_in_fewer_starts',sep='\t',file=f)
    for a in sorted(kept,key=lambda a:(-int(a['original_users']),a['sense'])):
        print(*(a[k] for k in cols),sep='\t',file=f)
