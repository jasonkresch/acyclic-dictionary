"""Sensitivity to retaining high-use starts. Run via solve.py."""
from leverage import scores
def scenarios(anchors,keep,users,fast,proof,stat,measure,report,out,row,n,roots,bits,union,totals,meta,gloss,labels,join,ids):
    # Nested choices among only the starts removed by the compact order.
    # The fast variant holds all starts. Use a 10% window on depth to pick the
    # smallest English list within that window. The threshold is exploratory.
    stats=[]; sets={}
    available=anchors-keep
    for t in [0,1,5,20,50,100,300,1000,3000,10000]:
        retained=keep|{i for i in available if len(users[i])>=t}
        d,order2,h2,active2=fast if t==0 else proof(retained)
        m=stat(d,h2,measure(d,order2)[1])
        stats.append((t,m));sets[t]=retained
    # Refine the 100-user choice by adding back starts on many critical paths.
    # Ties in paths are respected. No feedback to the wording stage.
    retained=sets[100]
    for turn in range(1,9):
        d,order2,h2,active2=proof(retained)
        score=scores(d,order2,h2)
        extra={i for i in anchors-retained if score[i]>=1000}
        if not extra:
            extra=set(sorted(anchors-retained,key=lambda i:(-score[i],-len(users[i]),i))[:8])
        retained=retained|extra
        d,order2,h2,active2=proof(retained)
        m=stat(d,h2,measure(d,order2)[1])
        tag='critical-'+str(turn)
        stats.append((tag,m));sets[tag]=retained
        if m['mean']<=1.10*report['fast']['mean'] and m['walk']<=report['before']['walk']: break
    stats.append((None,report['compact']))
    with (out/'tradeoffs.tsv').open('w') as f:
        row(f,'hold_if_direct_users_at_least',*stats[0][1].keys())
        for t,m in stats: row(f,t if t!=None else 'none',*m.values())
    best=min(((t,m) for t,m in stats if t!=None and m['mean']<=1.10*report['fast']['mean'] and m['walk']<=report['before']['walk']),
             key=lambda p:(p[1]['english'],p[1]['walk'],p[1]['mean']))
    print('Depth window',best,flush=True)
    report['window_cutoff'],report['window']=best
    variants={}
    for key,(t,m) in [('window',best),('fast',stats[0])]:
        retained=sets[t]
        d,order2,h2,active2=fast if t==0 else proof(retained)
        v=[0]*n
        for i in order2: v[i]=bits.get(i,0)|union(v,d[i])
        downstream=totals(v)
        edits=[]
        with (out/(key+'-changes.tsv')).open('w') as f:
            row(f,'sense','draft','depth','reading','inputs')
            for i,k in enumerate(active2):
                if k in meta or (i in anchors and i not in retained):
                    tag,s,why=meta.get(k,('restored',gloss[i],'Original links now usable'))
                    edits.append([i,d[i],tag,s,why])
                    row(f,labels[i],tag,h2[i],s,join(d[i]))
        score=scores(d,order2,h2)
        high=sorted(ids,key=lambda i:(-score[i],-h2[i],i))[:100]
        variants[key]=dict(edits=edits,reach=[downstream[i] for i in roots],priority=[[i,score[i]] for i in high])
    return variants
