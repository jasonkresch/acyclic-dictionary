"""Exploratory evaluation of frozen alternatives. No generation of new wording here."""
import collections as co
import json,sys,gzip,hashlib,statistics
from pathlib import Path
from itertools import chain
from collections import deque
HERE=Path(__file__).resolve().parent
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
labels=[]; gloss=[]; kind=[]; group=[]; orig=[]; src=[]; ranks=[]; gaps=[]
with open(sys.argv[1]) as f:
    for line in f:
        l,_,_,g,s,k,d,v,_,_,rank,_,gap=json.loads(line)
        labels.append(l); gloss.append(s); kind.append(k); group.append(g)
        orig.append(d); src.append(v); ranks.append(rank); gaps.append(gap)
n=len(labels); ids=range(n); ix={l:i for i,l in enumerate(labels)}
assert n==len(ix)==206941
roots=[i for i in ids if kind[i]=='base']
anchors=set(roots)
pinned={ix['sensation_s1']}
order=sorted(ids,key=ranks.__getitem__)
bits={i:1<<k for k,i in enumerate(roots)}
def join(ds):
    return ' '.join(labels[j] for j in ds)
def row(f,*items):
    print(*items,file=f,sep='\t')
def write(name,s):
    (out/name).write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
def union(mask,ds):
    v=0
    for j in ds: v|=mask[j]
    return v
def reach(deps,order):
    mask=[0]*n
    for i in order:
        mask[i]=bits.get(i,0) if not deps[i] else union(mask,deps[i])
    return mask
def reverse(deps):
    uses=[[] for _ in ids]
    for i,ds in enumerate(deps):
        for j in ds: uses[j].append(i)
    return uses
users=reverse(orig)
B=reach(orig,order)
def shortest(i,forbidden):
    # The inactive gloss of i is enabled alone. Stop at any other old start.
    seen=set()
    q=deque([(i,)])
    while q:
        path=q.popleft()
        for j in (src[i] if len(path)==1 else orig[path[-1]]):
            if j==i: return path
            if j not in forbidden and j not in seen and B[j]&bits[i]:
                seen.add(j)
                q.append(path+(j,))
    return ()
loops={i:shortest(i,set()) for i in roots}
print('Shortest cycles',co.Counter(map(len,loops.values())),flush=True)
# Pack self-loops and then a maximum matching between starts and reciprocal neighbors.
cert={i:(i,) for i in roots if i in src[i]}
mates={}
def match(i,seen):
    for j in src[i]:
        if i not in orig[j] or j in seen: continue
        seen.add(j)
        if j not in mates or match(mates[j],seen):
            mates[j]=i
            return True
    return False
for i in roots:
    if i not in cert: match(i,set())
for j,i in mates.items(): cert[i]=(i,j)
used=set(chain.from_iterable(cert.values()))
for i in sorted(roots,key=lambda i:(len(loops[i]),i)):
    if i in cert: continue
    path=shortest(i,used)
    if path:
        cert[i]=path
        used.update(path)
assert sum(map(len,cert.values()))==len(used)
with (out/'cycles.tsv').open('w') as f:
    row(f,'length','closed_path')
    for i,path in cert.items():
        assert all(b in src[a] for a,b in zip(path,path[1:]+(i,)))
        row(f,len(path),join(path+(i,)))
print('Vertex-disjoint cycles',len(cert),flush=True)
if '--diagnose' in sys.argv: sys.exit()

# Original nonterminal definitions and inactivated base glosses. A rule has AND inputs.
# Multiple rules for a target are alternatives. No model changes and no new free tokens.
rules=[]; target=[]; incoming=[[] for _ in ids]; waiting=[[] for _ in ids]
meta={}; ignored=co.Counter(); per_base=co.defaultdict(list)
def register(i,ds):
    k=len(rules)
    rules.append(ds); target.append(i); incoming[i].append(k)
    for j in ds: waiting[j].append(k)
    return k
for i in ids:
    d=src[i]
    # Known wrong-sense links. A shorter route must not win by bringing them back.
    if labels[i] in {'happen_s1','bank_account_s1','place_s9'}: continue
    if i in anchors and (i in pinned or gaps[i] or not d or any(group[j]==group[i] for j in d)): continue
    register(i,d)
first_new=len(rules)
exclude={line.split('\t')[0] for line in (HERE/'exclude.tsv').read_text().splitlines()} if (HERE/'exclude.tsv').exists() else set()
for family in ['chains','foundations','editing','pairs','selfref','idioms']:
    path=HERE/'drafts'/family/'proposals.tsv'
    stream=gzip.open(str(path)+'.gz','rt') if not path.exists() else path.open()
    with stream:
        for no,line in enumerate(stream,1):
            label,prose,refs,reason,status=line.rstrip('\n').split('\t')
            why=family+'/'+str(no)
            assert label in ix,why
            i=ix[label]
            if i in anchors: per_base[i].append(why)
            assert status in ('ready','review'),(why,status)
            if status!='ready' or why in exclude:
                ignored['review' if status!='ready' else 'excluded']+=1
                continue
            ds=list(dict.fromkeys(ix[l] for l in refs.split()))
            if not ds or not prose.strip() or kind[i] not in ('base','word') or i in pinned or any(group[j]==group[i] for j in ds):
                ignored['guard']+=1
                continue
            k=register(i,ds)
            meta[k]=(why,prose,reason)
def proof(kept):
    # Multi-source breadth first search on a directed hypergraph.
    count=list(map(len,rules))
    h=[-1]*n; active=[-1]*n; q=[]
    for i in ids:
        if i in kept or (not orig[i] and i not in anchors):
            h[i]=0
            q.append(i)
    for j in q:
        for k in waiting[j]:
            count[k]-=1
            if count[k]: continue
            i=target[k]
            if h[i]<0:
                active[i]=k
                h[i]=h[j]+1
                q.append(i)
            elif h[i]==h[j]+1 and k<active[i]: active[i]=k
    assert len(q)==n
    deps=[rules[k] if k>=0 else [] for k in active]
    assert all(h[i]==(1+max(h[j] for j in ds) if ds else 0) for i,ds in enumerate(deps))
    assert all(not deps[i] or i not in kept for i in roots)
    return deps,q,h,active
def indispensable(kept,graph):
    # Run one counterfactual for every kept anchor in parallel. Bit b indicates
    # "not yet derivable without b". Start with a valid single-proof witness.
    deps,q=graph[:2]
    masks=reach(deps,q)
    # Omit nodes that cannot participate in a derivation of a start.
    needed=set(kept)
    scan=sorted(kept)
    for i in scan:
        for k in incoming[i]:
            for j in rules[k]:
                if j not in needed: needed.add(j);scan.append(j)
    work=deque(i for i in q if i in needed and (len(incoming[i])>1 or i in kept))
    pending=set(work)
    while work:
        i=work.popleft()
        pending.remove(i)
        if not masks[i]: continue
        m=masks[i]
        for k in incoming[i]:
            m &= union(masks,rules[k])
            if not m: break
        if m==masks[i]: continue
        masks[i]=m
        for k in waiting[i]:
            j=target[k]
            if j in needed and masks[j] and j not in pending: pending.add(j);work.append(j)
    return {i for i in kept if masks[i]&bits[i]}
def prune(required,order):
    # Try deleting a batch. If impossible, hold the right half, process the
    # left, undo temporary assumptions, then decide the right half.
    relevant=set(order)
    scan=list(order)
    for i in scan:
        for k in incoming[i]:
            for j in rules[k]:
                if j not in relevant: relevant.add(j);scan.append(j)
    small={j:[k for k in waiting[j] if target[k] in relevant] for j in scan}
    count=list(map(len,rules)); q=[]; known=bytearray(n); kept=set(required)
    def add(batch):
        start=len(q)
        for i in batch:
            if not known[i]: known[i]=1;q.append(i)
        while start<len(q):
            j=q[start];start+=1
            for k in small[j]:
                count[k]-=1
                if count[k]: continue
                i=target[k]
                if not known[i]: known[i]=1;q.append(i)
    def undo(mark):
        while len(q)>mark:
            j=q.pop();known[j]=0
            for k in small[j]: count[k]+=1
    def drop(batch):
        batch=[i for i in batch if not known[i]]
        if not batch: return
        if len(batch)==1:
            kept.add(batch[0]);add(batch)
            return
        mid=len(batch)//2
        mark=len(q)
        add(batch[mid:]);drop(batch[:mid]);undo(mark)
        add(i for i in batch[:mid] if i in kept)
        drop(batch[mid:])
    add(i for i in scan if not orig[i] and (i in required or i not in anchors))
    drop(order)
    assert len(q)==len(scan)
    return kept
def measure(ds,q):
    h=[0]*n; E=[0.]*n
    for i in q:
        if ds[i]:
            h[i]=1+max(h[j] for j in ds[i])
            E[i]=1+sum(E[j] for j in ds[i])/len(ds[i])
    return h,E
def stat(ds,h,E):
    a=sorted(h)
    return dict(english=sum(not ds[i] for i in roots),terminals=h.count(0),
                edges=sum(map(len,ds)),mean=sum(h)/n,median=statistics.median(a),
                p90=a[int(.9*n)],maximum=max(h),walk=sum(E)/n,deepest=labels[h.index(max(h))])
baseH,baseE=measure(orig,order)
fast=proof(anchors)
required=indispensable(anchors,fast)
print('Rules',len(meta),'Individually removable',len(anchors-required),'exclusions',ignored,flush=True)
option=sorted(anchors-required,key=lambda i:(len(users[i]),i))
candidates=[]
import random
rng=random.Random(610)
perms=[option,option[::-1],sorted(option),sorted(option,reverse=True)]
perms.extend(rng.sample(option,len(option)) for _ in range(28))
for perm in perms:
    keep=prune(required,perm)
    if keep in candidates: continue
    candidates.append(keep)
    if keep==required: break
sizes=co.Counter(map(len,candidates))
print('Distinct candidate sets',sizes,flush=True)
# Score all smallest sets plus the original three reference orderings.
candidates=[k for j,k in enumerate(candidates) if j<3 or len(k)==min(sizes)]
trials=[]
for keep in candidates:
    deps,q,h,active=proof(keep)
    trials.append((len(keep),sum(h),max(h)))
keep=candidates[trials.index(min(trials))]
deps,q,h,active=proof(keep)
assert indispensable(keep,(deps,q))==keep
assert pinned<=keep
for i in ids:
    if kind[i] in ('model','other'): assert deps[i]==orig[i]
_,E=measure(deps,q)
fastE=measure(*fast[:2])[1]
report={'senses':n,'fixed_lower':len(cert),'shortest_cycles':dict(co.Counter(map(len,loops.values()))),
        'ready_rules':len(meta),'skipped':dict(ignored),'necessary_given_options':len(required),
        'candidate_sizes':dict(sizes),'sets_tested':trials,'before':stat(orig,baseH,baseE),'fast':stat(fast[0],fast[2],fastE),'compact':stat(deps,h,E)}
print(report,flush=True)

def draft(i):
    return meta.get(active[i],('restored',gloss[i],'Original links now usable'))
changed=[i for i in ids if active[i] in meta or (i in anchors and i not in keep)]
summary=co.Counter(draft(i)[0].split('/')[0] for i in changed)
report.update(changed=len(changed),by_family=dict(summary),
              shorter=sum(y<x for x,y in zip(baseH,h)),longer=sum(y>x for x,y in zip(baseH,h)),
              words_before=sum(len(gloss[i].split()) for i in changed),
              words_after=sum(len(draft(i)[1].split()) for i in changed),
              restored=sum(draft(i)[0]=='restored' for i in changed))
with (out/'changes.tsv').open('w') as f:
    row(f,'sense','prior_type','draft','old_depth','new_depth','original','reading','before','after','reason')
    for i in sorted(changed,key=lambda i:(kind[i],h[i]-baseH[i],i)):
        tag,s,reason=draft(i)
        row(f,labels[i],kind[i],tag,baseH[i],h[i],gloss[i],s,join(orig[i]),join(deps[i]),reason)
def totals(mask):
    # A byte at each bit position lets us add 255 rows without cross-column carries.
    width=(len(roots)+7)//8
    accum=[[0]*width for _ in range(8)]
    unit=int.from_bytes(bytes([1])*width,'little')
    for b in range(8):
        for pos in range(0,n,255):
            t=sum((m>>b)&unit for m in mask[pos:pos+255])
            accum[b]=[x+y for x,y in zip(accum[b],t.to_bytes(width,'little'))]
    return {i:accum[b%8][b//8]-1 for b,i in enumerate(roots)}
# Reverse reach including every formerly inactive English start, also if now defined.
def all_reach():
    v=[0]*n
    for i in q: v[i]=bits.get(i,0)|union(v,deps[i])
    return totals(v)
oldreach=totals(B)
newreach=all_reach()
rev=reverse(deps)
def result(i):
    if i not in keep: return 'derived'
    if i in pinned: return 'protected'
    if i not in required: return 'joint choice'
    if any(k in meta for k in incoming[i]): return 'still circular'
    if per_base.get(i): return 'held for review'
    return 'no new wording'
report['starts']=dict(co.Counter(map(result,roots)))
report['candidates_for_starts']=len(per_base)
report['with_ready']=sum(any(k in meta for k in incoming[i]) for i in roots)
report['concepts_before']=len({group[i] for i in roots})
report['concepts_after']=len({group[i] for i in keep})
report['removed_loop_lengths']=dict(co.Counter(len(loops[i]) for i in anchors-keep))
report['directly_reworded']=sum(gloss[i]!=draft(i)[1] for i in anchors-keep)
with (out/'starts.tsv').open('w') as f:
    row(f,'sense','result','original_users','new_users','original_downstream','new_downstream','shortest_loop','packed','draft_count','depth','definition','original_loop','active_inputs')
    for i in sorted(roots,key=lambda j:-newreach[j]):
        row(f,labels[i],result(i),len(users[i]),len(rev[i]),oldreach[i],newreach[i],len(loops[i]),int(i in cert),len(per_base.get(i,[])),h[i],draft(i)[1],join(loops[i]+(i,)),join(deps[i]))
with (out/'depth.tsv').open('w') as f:
    row(f,'depth','before','hold_starts','compact')
    counts=list(map(co.Counter,(baseH,fast[2],h)))
    for d in range(1+max(map(max,counts))): row(f,d,*(c[d] for c in counts))
with gzip.GzipFile(filename='',fileobj=(out/'order.tsv.gz').open('wb'),mode='wb',mtime=0) as f:
    f.write(b'sense\tdepth\tinputs\n')
    for i in q: f.write(f'{labels[i]}\t{h[i]}\t{join(deps[i])}\n'.encode())
# One-change trials on the original order. Only trials guaranteed acyclic by height.
trial_ids=[i for i in changed if orig[i] and max(baseH[j] for j in deps[i])<baseH[i]-1]
# Prioritize the old chain if there are many edits. One canonical longest path per sense.
flows=[1]*n
for i in reversed(order):
    if orig[i]: flows[max(orig[i],key=baseH.__getitem__)]+=flows[i]
trial_ids=sorted(trial_ids,key=lambda i:(labels[i] not in ('happen_s1','bank_account_s1','place_s9'),-flows[i]))[:32]
impacts=[]
for i in trial_ids:
    alt=baseH.copy()
    alt[i]=1+max(baseH[j] for j in deps[i])
    seen=set([i]); queue=[i]
    for j in queue:
        for k in users[j]:
            if k not in seen and baseH[k]==baseH[j]+1: queue.append(k);seen.add(k)
    for j in sorted(queue[1:],key=baseH.__getitem__):
        alt[j]=1+max(alt[k] for k in orig[j])
    impacts.append([i,len([j for j in seen if alt[j]<baseH[j]]),sum(baseH[j]-alt[j] for j in seen)/n,max(alt)])
impacts.sort(key=lambda x:-x[2])
with (out/'single-edits.tsv').open('w') as f:
    row(f,'sense','senses_shortened','mean_depth_saved','maximum_after','old_gloss','new_reading')
    for i,c,d,m in impacts: row(f,labels[i],c,d,m,gloss[i],draft(i)[1])
report['eligible_trials']=sum(bool(orig[i]) and max(baseH[j] for j in deps[i])<baseH[i]-1 for i in changed)
report['trials']=len(impacts)
changed_set=set(changed)
report['unchanged_loops']=sum(not any(j in changed_set for j in path) for path in cert.values())
print('After',report['starts'],summary,'trials',len(impacts),flush=True)
patch=dict(report=report,edits=[[i,deps[i],*draft(i)] for i in changed],
           starts=[[i,result(i),oldreach[i],newreach[i],loops[i],i in cert] for i in roots],impacts=impacts)
from leverage import scores
oldscore=scores(orig,order,baseH); newscore=scores(deps,q,h)
priority=sorted(ids,key=lambda i:(-newscore[i],-h[i],i))
with gzip.GzipFile(filename='',fileobj=(out/'leverage.tsv.gz').open('wb'),mode='wb',mtime=0) as f:
    f.write(b'sense\toriginal_depth\tdepth\toriginal_affected\taffected\told_walk\twalk\n')
    for i in priority:
        f.write(f'{labels[i]}\t{baseH[i]}\t{h[i]}\t{oldscore[i]}\t{newscore[i]}\t{baseE[i]:.6f}\t{E[i]:.6f}\n'.encode())
with (out/'priorities.tsv').open('w') as f:
    row(f,'sense','affected','direct_users','depth','reading','inputs')
    for i in priority[:100]:
        row(f,labels[i],newscore[i],len(rev[i]),h[i],draft(i)[1],join(deps[i]))
patch['priority']=[[i,newscore[i]] for i in priority[:100]]
from variants import scenarios
patch["variants"]=scenarios(anchors,keep,users,fast,proof,stat,measure,report,out,row,n,roots,bits,union,totals,meta,gloss,labels,join,ids)
write("summary.json",report)
(out/'reader.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')))
