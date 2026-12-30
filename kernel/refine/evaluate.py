"""Compare frozen alternatives against the Compact edition, including one-for-one exchanges."""
from collections import Counter,defaultdict,deque
import sys,json,gzip,statistics,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
labels=[]; gloss=[]; kind=[]; group=[]; orig=[]; src=[]; ranks=[]; gaps=[];pos=[]
with open(sys.argv[1]) as f:
    for line in f:
        l,p,g,k,s,d,v,h,_,_,_,u=json.loads(line)
        labels.append(l); gloss.append(s); kind.append(k); group.append(g);pos.append(p)
        orig.append(d); src.append(v); ranks.append(h); gaps.append(u)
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
def swappable(i):
    # A single replacement must occur in every return path.
    # Testing members of any one witness is sufficient and exhaustive.
    return [j for j in loops[i][1:] if kind[j]=='word' and not shortest(i,{j})]
swaps={i:swappable(i) for i in roots}
print('Swaps:',Counter(map(len,swaps.values())), 'gaps:',Counter(gaps[i] for i in roots),flush=True)
with (out/'exchanges.tsv').open('w') as f:
    row(f,'start','instead','start_gloss','instead_gloss','users_before','users_instead','old_loop')
    for i in roots:
        for j in swaps[i]:
            row(f,labels[i],labels[j],gloss[i],gloss[j],len(users[i]),len(users[j]),join(loops[i]+(i,)))
if '--pairs' in sys.argv:sys.exit()
rules=[]; target=[]; incoming=[[] for _ in ids]; waiting=[[] for _ in ids]
meta={}; ignored=Counter(); per_base=defaultdict(list)
def register(i,ds):
    k=len(rules)
    rules.append(ds); target.append(i); incoming[i].append(k)
    for j in ds: waiting[j].append(k)
    return k
# Enforce a direction whenever a verified, more general option exists.
tax={}
def readtax(p):
    for line in p.read_text().splitlines():
        label,syn,nc,anc=line.split('\t')
        tax[ix[label]]=syn,int(nc),set(anc.split())
taxpath=HERE/'classes.tsv'
if taxpath.exists():readtax(taxpath)
def above(i,j):
    return i in tax and j in tax and tax[i][0] in tax[j][2]
guard={'happen_s1','bank_account_s1','place_s9'}
def allowed(i,ds):
    return bool(ds) and i not in pinned and not any(group[i]==group[j] for j in ds)
blocked_path=HERE/'hold-original.tsv'
if blocked_path.exists() and not {"--no-edits","--before-review"}&set(sys.argv):guard.update(l.split('\t')[0] for l in blocked_path.read_text().splitlines())
for i in ids:
    if i in anchors and (labels[i] in guard or gaps[i] or not allowed(i,src[i])):continue
    register(i,src[i])
exclude={line.split('\t')[0] for line in (HERE/'exclude.tsv').read_text().splitlines()} if (HERE/'exclude.tsv').exists() else set()
drafts=defaultdict(list)
for path in sorted((HERE/'drafts').glob('*.tsv')):
    if '--no-edits' in sys.argv or (path.stem=='followup' and {'--before-review','--pre-followup'}&set(sys.argv)):continue
    for no,line in enumerate(path.read_text().splitlines(),1):
        label,prose,refs,reason,status=line.split('\t')
        why=path.stem+'/'+str(no);i=ix[label]
        assert status in ('ready','review','held'),(why,status)
        ds=list(dict.fromkeys(ix[l] for l in refs.split() if l in ix))
        if why in exclude and '--before-review' not in sys.argv:status='excluded'
        if status=='ready' and (not allowed(i,ds) or kind[i] not in ('base','word') or not prose.strip() or any(l not in ix for l in refs.split())):status='guard'
        drafts[i].append((why,status,prose,refs,reason))
        if status!='ready':
            ignored[status]+=1
            continue
        meta[register(i,ds)]=(why,prose,reason)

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
def measure(ds,q):
    h=[0]*n; E=[0.]*n
    for i in q:
        if ds[i]:
            h[i]=1+max(h[j] for j in ds[i])
            E[i]=1+sum(E[j] for j in ds[i])/len(ds[i])
    return h,E
def stat(ds,h,E):
    a=sorted(h)
    return dict(english=h.count(0)-84,terminals=h.count(0),
                edges=sum(map(len,ds)),mean=sum(h)/n,median=statistics.median(a),
                p90=a[int(.9*n)],maximum=max(h),walk=sum(E)/n,deepest=labels[h.index(max(h))])
baseH,baseE=measure(orig,order)
# Candidate starts include the original starts plus broader, individually verified replacements.
editor={}
for line in (HERE/'direction.tsv').read_text().splitlines():
    a,b,note=line.split('\t');i=ix[a];j=ix[b]
    assert j in swaps[i] and not above(i,j)
    editor[i,j]=note
pairs={(i,j) for i in roots for j in swaps[i] if above(j,i) or (i,j) in editor}
assert all(kind[j]=='word' and orig[j] for i,j in pairs)
parents={j for i,j in pairs}
front=sorted(anchors|parents|{i for i in ids if len(incoming[i])>1})
pool=anchors|parents
bits={i:1<<k for k,i in enumerate(front)}
def packed(ds):return sum(bits[i] for i in ds)
def unpack(v):
    while v:
        b=v&-v;yield front[b.bit_length()-1];v-=b
# Collapse every non-choice part of the DAG to sets of optional inputs.
M=[0]*n
for i in order:
    M[i]=bits[i] if i in bits else union(M,orig[i])
recipes={}
for i in front:
    opts=set(union(M,rules[k]) for k in incoming[i])
    recipes[i]=[a for a in sorted(opts) if not (a&bits[i]) and not any(b!=a and (b&a)==b for b in opts)]
F=packed(front)
def block(m):
    while m:
        old=m
        for i in unpack(m):
            for needs in recipes[i]:
                if not needs&m:
                    m^=bits[i]
                    break
        if old==m:break
    return m
def solve(eligible):
    # First test all one-at-a-time omissions, with every other eligible start supplied.
    U=packed(eligible)
    forced={i for i in eligible if block((F^U)|bits[i])}
    core=block(F^packed(forced))
    if not core:return forced,len(forced),0,0
    selectable=set(unpack(core&U))
    # A closed blocked set requires one supplied vertex. Solve a lower-bound
    # hitting problem, add a violated closed subset and repeat to convergence.
    import numpy as np
    from scipy.optimize import milp, LinearConstraint, Bounds
    import random
    rng=random.Random(731)
    candidates=sorted(selectable)
    def orderkey(i):
        return (int(i in parents),tax.get(i,('',0))[1],len(users[i]),-i)
    # Strictly prefer named broader concepts, then wider classes and direct reuse.
    preference=sorted(candidates,key=orderkey)
    cost=np.array([1.0-(preference.index(i)+1)/(len(preference)+1)**2 for i in candidates])
    cuts=set()
    must={}
    for i in unpack(core):
        need=core
        for r in recipes[i]:need&=r
        must[i]=need
    for i,d in must.items():
        for j in unpack(d):
            if i<j and must[j]&bits[i]:cuts.add((bits[i]|bits[j])&U)
    print('Open core',len(selectable),len(must),'mutual cuts',len(cuts),flush=True)
    def cyclecuts(m):
        # Each mandatory arc is in every recipe at its source. A directed
        # cycle of mandatory arcs requires at least one selected member.
        adj={i:must[i]&m for i in unpack(m)}
        pending=m
        while pending:
            r=pending
            for i in unpack(pending):
                if not (adj[i]&pending):pending^=bits[i]
            if r==pending:break
        if not pending:return
        for start in unpack(pending):
            seen=bits[start]
            todo=[(start,bits[start])]
            for u,path in todo:
                t=adj[u]&pending
                if t&bits[start]:
                    assert path&U
                    cuts.add(path&U)
                    break
                for v in unpack(t&~seen):
                    todo.append((v,path|bits[v]))
                seen|=t
    def shrink(m,key):
        # Try excluding groups together first to shrink large remainders.
        stride=len(key)//2
        while stride>1:
            for j in range(0,len(key),stride):
                sub=packed(key[j:j+stride])
                if not sub&m:continue
                t=block(m&~sub)
                if t:m=t
            stride//=2
        for i in key:
            if m&bits[i]:
                t=block(m^bits[i])
                if t:m=t
        assert m&U
        return m&U
    rounds=0
    while True:
        if cuts:
            A=np.array([[float(bool(v&bits[i])) for i in candidates] for v in sorted(cuts)])
            result=milp(cost,integrality=np.ones(len(cost)),bounds=Bounds(0,1),
                constraints=LinearConstraint(A,1,np.inf),options={'mip_rel_gap':0.0})
            assert result.success
            selected={i for i,x in zip(candidates,result.x) if x>.5}
        else:selected=set()
        m=block(core&~packed(selected))
        if not m:break
        trials=list(unpack(m))
        count=len(cuts)
        cyclecuts(m)
        if len(cuts)==count:
            for _ in range(5):
                rng.shuffle(trials);cuts.add(shrink(m,trials))
        assert len(cuts)>count
        rounds+=1
        if rounds%5==0:print('cuts',rounds,len(cuts),len(selected),len(trials),flush=True)
    return forced|selected,len(forced),len(cuts),rounds
def preference(i,j):
    if (i,j) in editor:return editor[i,j]
    if above(j,i):return 'The alternative is a broader WordNet class.'
    if above(i,j):return 'The earlier start is the broader WordNet class.'
    if i in tax and j in tax:return 'No class inclusion established.'
    return 'Class comparison unavailable.'
def direction(eligible,kept):
    # Check every comparable pair against *all* alternatives. The exchange
    # must preserve closure. This is not a frequency or word-length proxy.
    cand=sorted((i,j) for i in eligible for j in eligible if i!=j and (above(j,i) or (i,j) in editor))
    history=[]; seen=set()
    while True:
        assert frozenset(kept) not in seen
        seen.add(frozenset(kept))
        blocked={}; m=F^packed(kept)
        for i,j in cand:
            if i not in kept or j in kept or j not in admissible:continue
            if i not in blocked:blocked[i]=block(m|bits[i])
            if not blocked[i]&bits[j]:continue
            if not block(blocked[i]^bits[j]):
                kept=kept-{i}|{j}
                history.append((i,j))
                break
        else:return kept,history,cand,blocked
restricted,mandatory,_,_=solve(anchors)
print('Previous start pool',len(restricted),mandatory,flush=True)
priority=not {'--no-edits','--before-review','--count-first'}&set(sys.argv)
narrow={i for i,j in pairs}
# A specific start with a known broader exchange may be infeasible to
# remove even with every other eligible node available (e.g. a vetoed alias).
impossible={i for i in narrow if block((F^packed(pool))|bits[i])}
admissible=pool-(narrow-impossible) if priority else pool
print('Preference constraints',len(pool-admissible),'exceptions',join(sorted(impossible)),'unresolved',block(F^packed(admissible)).bit_count(),flush=True)
assert not block(F^packed(admissible))
keep,forced,cuts,rounds=solve(admissible)
print('Applying semantic preferences',len(keep),flush=True)
keep,shifts,comparisons,blocked=direction(pool,keep)
print('Wider pool',len(pool),'selected',len(keep),'forced',forced,'shifts',len(shifts),'cuts',cuts,rounds,flush=True)
assert not block(F^packed(keep))
# The matching lower bound already certifies no single deletion can work.
assert len(keep)>=forced
assert pinned<=keep
deps,q,h,active=proof(keep)
_,E=measure(deps,q)
assert all(orig[i]==deps[i] for i in ids if kind[i] in ('model','other'))
assert all((i in keep)==(not deps[i]) for i in pool)
report=dict(senses=n,prior_starts=len(anchors),screened=len(anchors&set(drafts)),
    ready=len(meta),skipped=dict(ignored),fixed_pool=len(restricted),fixed_forced=mandatory,
    eligible=len(pool),forced=forced,cuts=cuts,rounds=rounds,
    direction_first=priority,restricted_count=len(pool-admissible),infeasible_specifics=[labels[i] for i in sorted(impossible)],
    swaps=sum(map(len,swaps.values())),exchangeable=sum(bool(d) for d in swaps.values()),
    preferred_pairs=len(pairs),taxonomy=sum(above(j,i) for i in roots for j in swaps[i]),
    reverse_taxonomy=sum(above(i,j) for i in roots for j in swaps[i]),
    comparable_pairs=len(comparisons),direction_changes=len(shifts),
    new_starts=len(keep-anchors),removed=len(anchors-keep),
    before=stat(orig,baseH,baseE),refined=stat(deps,h,E))
print(report,flush=True)
if '--no-edits' in sys.argv:
    write('control.json',report)
    with (out/'control.tsv').open('w') as f:
        row(f,'sense','direction','active_inputs')
        for i in sorted(anchors^keep):
            row(f,labels[i],'supplied' if i in keep else 'derived',join(deps[i]))
    sys.exit()

def draft(i):
    if i in keep:return "broader",gloss[i],"Supply the more general or conceptually prior term."
    return meta.get(active[i],('restored',gloss[i],'Original links now usable'))
changed=[i for i in ids if active[i] in meta or i in anchors^keep]
summary=Counter(draft(i)[0].split('/')[0] for i in changed)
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
observed=roots+sorted(keep-anchors)
bits={i:1<<k for k,i in enumerate(observed)}
def mark(ds,ordr):
    v=[0]*n
    for i in ordr:v[i]=bits.get(i,0)|union(v,ds[i])
    return v
def totals(mask):
    # A byte at each bit position lets us add 255 rows without cross-column carries.
    width=(len(observed)+7)//8
    accum=[[0]*width for _ in range(8)]
    unit=int.from_bytes(bytes([1])*width,'little')
    for b in range(8):
        for pos in range(0,n,255):
            t=sum((m>>b)&unit for m in mask[pos:pos+255])
            accum[b]=[x+y for x,y in zip(accum[b],t.to_bytes(width,'little'))]
    return {i:accum[b%8][b//8]-1 for b,i in enumerate(observed)}
oldreach=totals(mark(orig,order))
after=mark(deps,q)
newreach=totals(after)
rev=reverse(deps)
def result(i):
    if i not in anchors:return 'broader'
    if i not in keep:return 'derived'
    if i in pinned:return 'protected'
    if any(k in meta for k in incoming[i]):return 'still circular'
    return 'held for review'
def current_loop(i):
    # Shortest witness with one proposed rule reactivated and all other final choices fixed.
    def witness(first):
        seen=set();paths=deque([(i,)])
        while paths:
            a=paths.popleft()
            for j in (first if len(a)==1 else deps[a[-1]]):
                if j==i:return a
                if j not in seen and after[j]&bits[i]:
                    paths.append(a+(j,));seen.add(j)
        return ()
    if i not in keep:return ()
    choices=[rules[k] for k in incoming[i] if k in meta] or [src[i]]
    path=witness(choices[0])
    assert path or not incoming[i]
    return path
actual={i:current_loop(i) for i in keep}
observed_set=set(observed)
alias=defaultdict(list)
for i in ids:
    if i in observed_set:alias[group[i]].append(i)
related=defaultdict(list)
for i in ids:
    for j in alias.get(group[i],()):
        if j!=i and deps[j]:related[j].append(i)
# Audit same-synset returns through other labels separately from sense-label acyclicity.
checkbits={i:1<<k for k,i in enumerate(related)}
v=[0]*n
for i in q:
    v[i]=union(v,deps[i])
    for j in alias.get(group[i],()):v[i]|=checkbits.get(j,0)
aliases={i for i in related if any(v[j]&checkbits[i] for j in deps[i])}
assert '--no-edits' in sys.argv or len(anchors&set(drafts))==2434, 'incomplete handoff'
report.update(starts=dict(Counter(map(result,observed))),with_ready=sum(any(k in meta for k in incoming[i]) for i in roots),
  concepts_before=len({group[i] for i in roots}),concepts_after=len({group[i] for i in keep}),
  direct_self=sum(i in src[i] for i in roots),one_return=sum(sum(bool(B[j]&(1<<k)) for j in src[i])==1 for k,i in enumerate(roots)),
  direct_rewrites=sum(gloss[i]!=draft(i)[1] for i in anchors-keep),alias_watch=len(aliases))
with (out/'audit.tsv').open('w') as f:
    row(f,'sense','result','old_users','new_users','old_downstream','new_downstream','before','reading','active_inputs','old_loop','eligible_exchanges','preferred_alternatives','proposal_status','return_if_restored_or_retried','alias_watch','depth')
    for i in sorted(observed,key=lambda j:(-oldreach[j],labels[j])):
        row(f,labels[i],result(i),len(users[i]),len(rev[i]),oldreach[i],newreach[i],gloss[i],draft(i)[1],join(deps[i]),
            join(loops[i]+(i,)) if i in anchors else '',join(swaps.get(i,[])),join([j for j in swaps.get(i,[]) if (i,j) in pairs]),
            ' '.join(x[0]+':'+x[1] for x in drafts[i]),join(actual[i]+(i,)) if actual.get(i) else '',int(i in aliases),h[i])
with (out/'exchanges.tsv').open('w') as f:
    row(f,'start','instead','prior_gloss','alternative_gloss','direction','evidence','outcome')
    for i in roots:
        for j in swaps[i]:
            row(f,labels[i],labels[j],gloss[i],gloss[j],
                'prefer alternative' if (i,j) in pairs else 'prefer original' if above(i,j) else 'unranked',
                preference(i,j),'both derived' if i not in keep and j not in keep else 'both supplied' if i in keep and j in keep else 'alternative supplied' if j in keep else 'original supplied')
with (out/'directions.tsv').open('w') as f:
    row(f,'specific','preferred','basis','specific_supplied','preferred_supplied','decision')
    for i,j in comparisons:
        row(f,labels[i],labels[j],preference(i,j),int(i in keep),int(j in keep),
         'both derived' if i not in keep and j not in keep else 'both required in this solution' if i in keep and j in keep else 'broader supplied' if j in keep else 'would restore a prohibited specific start' if j not in admissible else 'swap cannot close')
with gzip.GzipFile(filename='',fileobj=(out/'order.tsv.gz').open('wb'),mode='wb',mtime=0,compresslevel=5) as f:
    f.write(b'sense\tdepth\tinputs\n')
    for i in q:f.write(f'{labels[i]}\t{h[i]}\t{join(deps[i])}\n'.encode())
patch={'edits':[[i,deps[i],*draft(i)] for i in changed],
'starts':[[i,result(i),oldreach[i],newreach[i],loops.get(i,actual.get(i,())),0] for i in observed],
'notes':{i:[join(swaps.get(i,[])),[j for j in swaps.get(i,[]) if (i,j) in pairs],actual.get(i,[]),i in aliases] for i in observed}}
write('summary.json',report)
(out/'reader.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')))

