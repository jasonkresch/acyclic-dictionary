"""Explore shared starting senses with proposed glosses and exact closure tests."""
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

prior=Path(sys.argv[3]); old=Path(sys.argv[4])
def rows(p):
    with p.open() as f:yield from csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
baseline_counts=Counter(j for options in swaps.values() for j in options)
assert len(roots)==1233 and len(baseline_counts)==752 and max(baseline_counts.values())==1
with (out/'fixed-exchanges.tsv').open('w') as f:
    row(f,'start','replacement','old_loop')
    for i in roots:
        for j in swaps[i]:row(f,labels[i],labels[j],join(loops[i]+(i,)))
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
taxpath=prior/'classes.tsv'
if taxpath.exists():readtax(taxpath)
def above(i,j):
    return i in tax and j in tax and tax[i][0] in tax[j][2]
guard={'happen_s1','bank_account_s1','place_s9'}
def allowed(i,ds):
    return bool(ds) and i not in pinned and not any(group[i]==group[j] for j in ds)
blocked_path=prior/'hold-original.tsv'

for p in [blocked_path,HERE/'hold-original.tsv']:
    if p.exists():guard.update(l.split('\t')[0] for l in p.read_text().splitlines())
# The optional English explanation replaces only the two named rules, in both comparisons.
skeleton=orig.copy()
special={}
if '--old-only' not in sys.argv and '--model-control' not in sys.argv:
    for line in (HERE/'organism.tsv').read_text().splitlines():
        l,s,refs,reason,status=line.split('\t')
        if status!='ready':continue
        i=ix[l]
        assert l in ('alive_s1','organism_s1') and i not in special
        ds=[ix[j] for j in refs.split()]
        assert allowed(i,ds)
        special[i]=('life',s,reason)
        skeleton[i]=ds
free={i for i in ids if not skeleton[i] and i not in anchors}
assert len(free) in (83,84)
for i in ids:
    if i in special:meta[register(i,skeleton[i])]=special[i];continue
    if i in anchors and (labels[i] in guard or gaps[i] or not allowed(i,src[i])):continue
    register(i,src[i])
exclude={line.split('\t')[0] for line in (HERE/'exclude.tsv').read_text().splitlines()} if (HERE/'exclude.tsv').exists() else set()
decisions={r[0]:r[1:] for r in (ln.split('\t') for ln in (HERE/'adjudication.tsv').read_text().splitlines())}
drafts=defaultdict(list)
for path in sorted((HERE/'drafts').glob('*.tsv')):
    if '--old-only' in sys.argv:continue
    for no,line in enumerate(path.read_text().splitlines(),1):
        label,prose,refs,reason,status=line.split('\t')
        why=path.stem+'/'+str(no);i=ix[label]
        assert status in ('ready','review','held'),(why,status)
        if why in decisions:
            expected,subs,comment=decisions[why]
            assert label==expected and status!='held'
            r=refs.split()
            if subs!='-':
                for swap in subs.split(','):
                    left,right=swap.split('=')
                    assert right in ix
                    r[r.index(left)]=right
            refs=' '.join(r);reason=comment;status='ready'
        ds=list(dict.fromkeys(ix[l] for l in refs.split() if l in ix))
        if why in exclude:status='excluded'
        if status=='ready' and (not allowed(i,ds) or kind[i] not in ('base','word') or not prose.strip() or any(l not in ix for l in refs.split())):status='guard'
        if '--no-shorter' in sys.argv and len(prose.split())<len(gloss[i].split()):status='shorter'
        drafts[i].append((why,status,prose,refs,reason))
        if status!='ready':
            ignored[status]+=1
            continue
        meta[register(i,ds)]=(why,prose,reason)


previous={p.stem:[r.split('\t') for r in p.read_text().splitlines()] for p in (prior/'drafts').glob('*.tsv')}
former_derived=set()
for r in rows(old/'audit.tsv'):
    i=ix[r['sense']]
    if r['result']=='derived':former_derived.add(i)
    if r['result']!='still circular':continue
    for code in r['proposal_status'].split():
        tag,status=code.split(':')
        if status!='ready' or 'prior/'+tag in exclude:continue
        file,no=tag.split('/')
        l,s,ref,why,_=previous[file][int(no)-1]
        ds=[ix[x] for x in dict.fromkeys(ref.split())]
        assert l==labels[i] and allowed(i,ds)
        if '--no-shorter' in sys.argv and len(s.split())<len(gloss[i].split()):continue
        if not any(set(rules[k])==set(ds) for k in incoming[i]):
            meta[register(i,ds)]=('prior/'+tag,s,why)
print('Available',len(meta),'screened',len(anchors&set(drafts)),dict(ignored),flush=True)
def proof(kept):
    # Multi-source breadth first search on a directed hypergraph.
    count=list(map(len,rules))
    h=[-1]*n; active=[-1]*n; q=[]
    for i in ids:
        if i in kept or i in free:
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
    return dict(english=h.count(0)-(84 if ds is orig else len(free)),terminals=h.count(0),
                edges=sum(map(len,ds)),mean=sum(h)/n,median=statistics.median(a),
                p90=a[int(.9*n)],maximum=max(h),walk=sum(E)/n,deepest=labels[h.index(max(h))])
baseH,baseE=measure(orig,order)

# Treat every altered or optional rule as a decision point. Untouched nodes can
# still be contracted in Study VII order, even with new prerequisites for life.
def contract(extras):
    global front,bits,M,recipes,F
    front=sorted(anchors|extras|set(special)|{i for i in ids if len(incoming[i])>1})
    bits={i:1<<k for k,i in enumerate(front)}
    # Collapse every non-choice part of the DAG to sets of optional inputs.
    M=[0]*n
    for i in order:
        M[i]=bits[i] if i in bits else union(M,orig[i])
    recipes={}
    for i in front:
        opts=set(union(M,rules[k]) for k in incoming[i])
        recipes[i]=[a for a in sorted(opts) if not (a&bits[i]) and not any(b!=a and (b&a)==b for b in opts)]
    F=packed(front)
def packed(ds):return sum(bits[i] for i in ds)
def unpack(v):
    while v:
        b=v&-v;yield front[b.bit_length()-1];v-=b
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
def solve(eligible,lock=frozenset()):
    # First test all one-at-a-time omissions, with every other eligible start supplied.
    U=packed(eligible)
    assert not block(F^U)
    forced=set(lock)|{i for i in eligible-lock if not recipes[i] or block((F^U)|bits[i])}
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
        return (int(i in anchors),tax.get(i,('',0))[1],len(users[i]),-i)
    # On equal counts prefer fewer additions, then broader classes and direct reuse.
    preference=sorted(candidates,key=orderkey)
    width=len(candidates)+1
    cost=np.array([width*width+width*int(i not in anchors)-(preference.index(i)+1)/width for i in candidates])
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

def obstructions(keep,graph):
    # Simultaneously withdraw each start in its own counterfactual.
    d,q,h,_=graph
    units={i:1<<k for k,i in enumerate(sorted(keep))}
    v=[0]*n
    for i in q:v[i]=units.get(i,0)|union(v,d[i])
    todo=deque(i for i in q if v[i] and (i in keep or len(incoming[i])>1))
    pending=set(todo)
    while todo:
        i=todo.popleft();pending.remove(i)
        m=v[i]
        for k in incoming[i]:
            m&=union(v,rules[k])
            if not m:break
        if v[i]==m:continue
        v[i]=m
        for k in waiting[i]:
            j=target[k]
            if v[j] and j not in pending:todo.append(j);pending.add(j)
    traps={};possible=defaultdict(set)
    # A single substitute must hit a closed blocked set. Any one such
    # set for each withdrawal therefore gives an exhaustive candidate filter.
    for i in sorted(keep):
        u=units[i]
        assert v[i]&u,labels[i]
        todo=[i];seen={i}
        for j in todo:
            for k in incoming[j]:
                blockers=[l for l in rules[k] if v[l]&u]
                assert blockers
                z=min(blockers,key=lambda x:(x not in seen,h[x],x))
                if z not in seen:seen.add(z);todo.append(z)
        assert keep&seen=={i}
        for j in seen:
            assert all(any(l in seen for l in rules[k]) for k in incoming[j])
            if j!=i and kind[j]=='word':possible[j].add(i)
        traps[i]=todo
    return traps,possible

def test_new(start,possibilities):
    from itertools import combinations
    extra={j for j,v in possibilities.items() if len(v)>1}
    contract(extra)
    findings={};cur=F^packed(start)
    for j in sorted(extra):
        X=sorted(i for i in possibilities[j] if not block((cur^bits[j])|bits[i]))
        feasible=[(a,b) for a,b in combinations(X,2) if not block((cur^bits[j])|bits[a]|bits[b])]
        findings[j]=(X,feasible)
    return findings

contract(set())
control,forced,cuts,rounds=solve(anchors)
print('Minimum in prior pool',len(control),forced,cuts,flush=True)
ctrl_graph=proof(control)
traps,possible=obstructions(control,ctrl_graph)
with (out/'obstructions.tsv').open('w') as f:
    row(f,'start','members','closed_set')
    for i,t in traps.items():row(f,labels[i],len(t),join(t))
findings={} if '--quick' in sys.argv else test_new(control,possible)
useful={j for j,(singles,ps) in findings.items() if ps}
with (out/'shared-tests.tsv').open('w') as f:
    row(f,'proposed_start','obstructions_hit','single_removals','joint_pairs','definition')
    for j,(singles,ps) in findings.items():
        row(f,labels[j],join(sorted(possible[j])),join(singles),' | '.join(join(pair) for pair in ps),gloss[j])
print('Shared candidates',len(findings),'multiply usable',len(useful),join(sorted(useful))[:400],flush=True)
notes={};reject={}
for ln in (HERE/'pool.tsv').read_text().splitlines():
    label,vote,note=ln.split('\t');j=ix[label]
    (notes if vote=='allow' else reject)[j]=note
choices=set(notes) if '--explore' not in sys.argv else useful|set(notes)
choices-=set(reject)
disallowed={ix[r['start']] for r in rows(old/'exchanges.tsv') if r['direction']=='prefer alternative'}
choices-=disallowed
assert all(kind[j]=='word' and orig[j] for j in choices)
def prior_term(eligible,kept):
    cand=sorted((i,j) for i in eligible for j in eligible if i!=j and above(j,i))
    moves=[]
    while True:
        denied={};m=F^packed(kept)
        for i,j in cand:
            if i not in kept or j in kept:continue
            if i not in denied:denied[i]=block(m|bits[i])
            if not denied[i]&bits[j]:continue
            if not block(denied[i]^bits[j]):
                kept=kept-{i}|{j};moves.append((i,j))
                break
        else:return kept,moves
contract(choices)
pool=anchors|choices
keep,obliged,cutcount,steps=solve(pool)
keep,shifts=prior_term(anchors,keep)
assert pinned<=keep and not block(F^packed(keep))
deps,q,h,active=proof(keep)
_,E=measure(deps,q)
assert all(orig[i]==deps[i] for i in ids if kind[i] in ('model','other') and i not in special)
assert all((i in keep)==(not deps[i]) for i in pool)
print('Selected',len(keep),join(sorted(keep-anchors)),'vs',len(control),'priorities',len(shifts),flush=True)
paid={}
with (out/'payments.tsv').open('w') as f:
    row(f,'new_start','without_it','old_starts_restored','net_saving_in_isolation','reason')
    for j in sorted(keep-anchors):
        fixed=keep-{j}
        substitutes,*_=solve(anchors|fixed,lock=fixed)
        assert fixed<=substitutes and not block(F^packed(substitutes))
        paid[j]=sorted(substitutes-fixed)
        row(f,labels[j],len(substitutes),join(paid[j]),len(paid[j])-1,notes.get(j,'Structural trial'))
with (out/'baseline-selection.tsv').open('w') as f:
    row(f,'sense','supplied_before','supplied_control','supplied_selected')
    for i in sorted(pool):
        row(f,labels[i],int(i in anchors),int(i in control),int(i in keep))
report=dict(senses=n,screened=len(anchors&set(drafts)),ready=len(meta),skipped=dict(ignored),
    prior_starts=len(anchors),original_swaps=len(baseline_counts),swappable_starts=sum(bool(v) for v in swaps.values()),
    old_pool_count=len(control),old_forced=forced,free=len(free),
    shared_obstructions=len(findings),paired_candidates=len(useful),paid_pool=join(sorted(choices)),
    lower_forced=obliged,cut_count=cutcount,rounds=steps,general_swaps=len(shifts),
    new_starts=len(keep-anchors),removed=len(anchors-keep),
    before=stat(orig,baseH,baseE),selected=stat(deps,h,E))

def draft(i):
    if i in keep:return 'shared',gloss[i],notes.get(i,'Trial shared input')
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
    if i not in anchors:return 'shared'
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
observed_set=set(observed)|former_derived|set(changed)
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

with (out/'alias-paths.tsv').open('w') as f:
    row(f,'sense','reading','path','edits_on_path')
    for i in sorted(aliases):
        base=checkbits[i]
        seen=set();q2=deque([(i,)])
        while q2:
            a=q2.popleft()
            if len(a)>1 and group[a[-1]]==group[i]:break
            for j in deps[a[-1]]:
                if v[j]&base and j not in seen:
                    seen.add(j);q2.append(a+(j,))
        assert group[a[-1]]==group[i] and len(a)>1
        row(f,labels[i],draft(i)[0],join(a),' '.join(labels[j]+'='+draft(j)[0] for j in a if j in changed))
print('Aliases',len(aliases),'paid',join(sorted(paid)),flush=True)
assert report['screened']==1233 or '--old-only' in sys.argv or '--pilot' in sys.argv
report.update(expanded=sum(len(draft(i)[1].split())>len(gloss[i].split()) for i in anchors-keep),
              rewritten_old_words=sum(len(gloss[i].split()) for i in anchors-keep if draft(i)[1]!=gloss[i]),
              rewritten_new_words=sum(len(draft(i)[1].split()) for i in anchors-keep if draft(i)[1]!=gloss[i]))

report.update(starts=dict(Counter(map(result,observed))),with_ready=sum(any(k in meta for k in incoming[i]) for i in roots),
  concepts_before=len({group[i] for i in roots}),concepts_after=len({group[i] for i in keep}),
  direct_self=sum(i in src[i] for i in roots),one_return=sum(sum(bool(B[j]&(1<<k)) for j in src[i])==1 for k,i in enumerate(roots)),
  direct_rewrites=sum(gloss[i]!=draft(i)[1] for i in anchors-keep),alias_watch=len(aliases))
with (out/'audit.tsv').open('w') as f:
    row(f,'sense','result','old_users','new_users','old_downstream','new_downstream','before','reading','active_inputs','old_loop','fixed_exchanges','paid_alternatives','proposal_status','return_if_restored_or_retried','alias_watch','depth')
    for i in sorted(observed,key=lambda j:(-oldreach[j],labels[j])):
        row(f,labels[i],result(i),len(users[i]),len(rev[i]),oldreach[i],newreach[i],gloss[i],draft(i)[1],join(deps[i]),
            join(loops[i]+(i,)) if i in anchors else '',join(swaps.get(i,[])),join([j for j in paid if i in paid[j]]),
            ' '.join(x[0]+':'+x[1] for x in drafts[i]),join(actual[i]+(i,)) if actual.get(i) else '',int(i in aliases),h[i])
with gzip.GzipFile(filename='',fileobj=(out/'order.tsv.gz').open('wb'),mode='wb',mtime=0,compresslevel=5) as f:
    f.write(b'sense\tdepth\tinputs\n')
    for i in q:f.write(f'{labels[i]}\t{h[i]}\t{join(deps[i])}\n'.encode())
patch={'edits':[[i,deps[i],*draft(i)] for i in changed],
'starts':[[i,result(i),oldreach[i],newreach[i],loops.get(i,actual.get(i,())),0] for i in observed],
'notes':{i:[join(swaps.get(i,[])),[j for j in paid if i in paid[j]],actual.get(i,[]),i in aliases] for i in observed}}
write('summary.json',report)
(out/'reader.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')))

