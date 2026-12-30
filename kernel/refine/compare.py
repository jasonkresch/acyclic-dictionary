"""Summarize the control, exploratory trials and release in that order."""
from pathlib import Path
import json,sys
control,unfiltered,trial,priority,comparison,release=map(Path,sys.argv[1:7])
with (release/'comparisons.tsv').open('w') as f:
    print('run','ready_rules','eligible_prior_starts_only','starts','removed','added','edges','mean_depth','maximum','walk','alias_flags',sep='\t',file=f)
    for name,p in [('unchanged wording',control),('before review',unfiltered),('screened · count first · before follow-up',trial),('screened · prior terms first · before follow-up',priority),('screened · count first',comparison),('screened · prior terms first',release)]:
        r=json.loads((p/('control.json' if p==control else 'summary.json')).read_text())
        a=r['refined']
        print(name,r['ready'],r['fixed_pool'],a['english'],r['removed'],r['new_starts'],a['edges'],round(a['mean'],6),a['maximum'],round(a['walk'],6),r.get('alias_watch','-'),sep='\t',file=f)

