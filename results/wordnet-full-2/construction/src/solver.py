"""Alternative greedy ordering with low-degree contractions and cycle certificates."""
from order import *
import random

def certificate(g,rev,k,cut):
    """Bidirectional BFS to a return edge, avoiding the other proposed starts."""
    if k in g[k]:return [k,k]
    a={v:k for v in g[k] if v not in cut}
    b={v:k for v in rev[k] if v not in cut}
    x=set(a);y=set(b)
    while x and y:
        meet=(x&y)
        if meet:
            j=min(meet)
            f=[j];h=[j]
            while f[-1]!=k:f.append(a[f[-1]])
            while h[-1]!=k:h.append(b[h[-1]])
            return f[::-1]+h[1:]
        p,adj,front=(a,g,x) if len(x)<=len(y) else (b,rev,y)
        new=set()
        for v in sorted(front):
            for u in adj[v]:
                if u not in cut and u not in p:new.add(u);p[u]=v
        # A vertex reached in either direction already gives a path.
        if p is a:x=new;y=set(b) if new.intersection(b) else y
        else:y=new;x=set(a) if new.intersection(a) else x

def reverse(g):
    rev={k:[] for k in g}
    for k,vs in g.items():
        for v in vs:rev[v].append(k)
    return rev

def reduce_once(core,open_keys,variant):
    # Sources and sinks cannot be on cycles. Bypass a sole predecessor
    # or successor by composing its incident paths. Never bypass an open
    # vertex's last resolved neighbor if that would force a supplied gap.
    rnd=random.Random(7343+variant)
    a={k:set(v) for k,v in core.items()}
    b={k:set(v) for k,v in reverse(core).items()}
    selected=[];decisions={}
    queue=set(a);rounds=[];n=0
    def remove(k,join):
        aa=a.pop(k);bb=b.pop(k)
        if join:
            for u in bb:a[u].update(aa)
            for v in aa:b[v].update(bb)
        for u in bb:
            if u!=k:a[u].discard(k);queue.add(u)
        for v in aa:
            if v!=k:b[v].discard(k);queue.add(v)
    def take(k,rule):
        decisions[k]=dict(rule=rule,round=n+1,size=len(a),indegree=len(b[k]),outdegree=len(a[k]),self_loop=k in core[k])
        selected.append(k);remove(k,False)
    while a:
        before=len(selected)
        while queue:
            work=sorted(queue);queue.clear()
            for k in work:
                if k not in a:continue
                if k in a[k]:
                    take(k,'return-path')
                elif not a[k] or not b[k]:
                    remove(k,False)
                elif (len(a[k])==1 or len(b[k])==1) and (k in open_keys or (not a[k]&open_keys and not b[k]&open_keys)):
                    remove(k,True)
        if not a:break
        def score(k):
            i=len(b[k]);o=len(a[k]);both=len(b[k]&a[k])
            f=(i*o)**0.5
            if variant==1:f=(i**0.65*o**0.35)+both
            if variant==2:f=(i+o)**0.5+both
            if variant==3:f=(i*o)**0.5+2*both
            if variant>3:f=(i*o)**0.5*(1.0+0.5*rnd.random())+both
            return k in open_keys,-f,-i,k
        # Minimize repeated dense scans while preserving dynamic updates.
        batch=sorted(a,key=score)[:max(1,len(a)//220)]
        rounds.append(dict(live=len(a),bypassed_returns=len(selected)-before,branch=len(batch)))
        for k in batch:take(k,'score')
        n+=1
    return selected,decisions,rounds

def optimize(g,op,prior=None,trials=6):
    comps=cyclic(g,g);core={}
    for comp in comps:
        s=set(comp)
        for k in comp:core[k]=tuple(v for v in g[k] if v in s)
    rev=reverse(core);score_log=[]
    winner=None
    for variant in range(trials):
        proposed,decisions,rounds=reduce_once(core,op,variant)
        cut=set(proposed)
        for k in reversed(proposed):
            if not certificate(core,rev,k,cut):cut.remove(k)
        score_log.append(dict(trial=variant,proposed=len(proposed),cut=len(cut),blocked=len(cut&op)))
        objective=(len(cut&op),len(cut),variant)
        if winner is None or objective<winner[0]:winner=objective,cut,decisions,rounds
    if prior:
        cut=set(prior)
        active=set(core)-cut
        if not cyclic(core,active):
            cut.intersection_update(core)
            for k in sorted(cut,reverse=True):
                if not certificate(core,rev,k,cut):cut.remove(k)
            score_log.append(dict(trial='prior',cut=len(cut),blocked=len(cut&op)))
            objective=(len(cut&op),len(cut),trials)
            if objective<winner[0]:
                winner=objective,cut,{k:dict(rule='prior') for k in sorted(cut)},[]
    objective,cut,decisions,rounds=winner
    for k,d in decisions.items():
        d['retained']=k in cut
        if k in cut:
            d['witness']=certificate(core,rev,k,cut)
            assert d['witness']
    assert not cyclic(core,core.keys()-cut)
    return cut,decisions,dict(start_components=len(comps),cyclic_senses=len(core),chosen_trial=objective[2],trials=score_log,rounds=rounds)
