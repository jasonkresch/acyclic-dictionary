"""Describe dependency exposure without assigning a new edge or sense."""
from pathlib import Path
from collections import Counter
import json,sys
graph,display,out=map(Path,sys.argv[1:4])
data=json.loads(graph.read_text())
links=data['deps']
rows=json.loads(display.read_text())['rows']
def count(buckets):
    cut={r['id'] for r in rows if r['bucket'] in buckets}
    via=[False]*len(links)
    ext=[False]*len(links)
    total=Counter()
    for i,(k,parents) in enumerate(links):
        if k:
            via[i]=k in cut
            ext[i]=k not in cut
        else:
            via[i]=any(via[j] for j in parents)
            ext[i]=any(ext[j] for j in parents)
            total['touching_any']+=via[i]
            total['also_other_starts']+=via[i] and ext[i]
            total['only_selected_starts']+=via[i] and not ext[i]
            total['already_no_starts']+=not via[i] and not ext[i]
            total['other_starts_only']+=not via[i] and ext[i]
    assert total['also_other_starts']+total['only_selected_starts']==total['touching_any']
    assert total['touching_any']+total['other_starts_only']+total['already_no_starts']==len(links)-len(rows)
    return dict(selected=len(cut),**total)
summary=dict(denominator_nonstarts=len(links)-len(rows),derived=count({'derived'}),self_contained=count({'derived','primitive'}))
out.write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
