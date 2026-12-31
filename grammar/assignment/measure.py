"""Replay the pinned graph with the new occurrence ledger in two conditions."""
from collections import defaultdict, Counter, deque
from pathlib import Path
import gc, sys, json, gzip, shutil, hashlib
from assign import HERE,G,read,write,dump,fingerprint
K=G/'kernel'
sys.path.insert(0,str(K))
import combined, audit, strict

def tags(src, out, condition):
    groups=defaultdict(list)
    include={'cue','review'}
    if condition=='proposed':
        include.add('tentative')
    for row,old in zip(read(out/'assignments.tsv.gz'),read(src/'occurrences.tsv'),strict=True):
        assert all(row[k]==old[k] for k in ['record','start','end','form'])
        assert row['old']==old['grammar_id']
        assert (row['tier']=='outside')==(old['rule']=='outside')
        groups[int(row['record'])].append((row['reading'] if row['tier'] in include else '',row['form']))
    return groups

def close(candidates, inputs, seeds):
    # Each input and paid entry is counted once. A conjunction becomes
    # usable when its last unmet member is supplied.
    known={k:(0,'input' if k in inputs else 'seed',[]) for k in sorted(inputs|seeds)}
    wait=defaultdict(list)
    for k,options in candidates.items():
        for m,ds in options:
            assert ds
            link=[k,m,ds,len(ds)]
            for d in ds:wait[d].append(link)
    q=deque(known)
    while q:
        for group in wait[q.popleft()]:
            group[3]-=1
            if group[3]==0:
                k,m,ds,_=group
                if k not in known:
                    known[k]=(1+max(known[d][0] for d in ds),m,ds)
                    q.append(k)
    return known

def strict_test(common, proof, folder):
    labels,status,record,lex,idx,gr,_,starts,inputs,uses,_,_=common
    focus=set(gr)|starts
    candidates={}
    q=deque(sorted(focus))
    # Demand only the 796 targets and their possible ancestors, stopping
    # at any unavailable reader route before following further links.
    while q:
        k=q.popleft()
        if k in candidates or k in inputs: continue
        routes=[]
        if k in idx and status[idx[k]]!='Start':
            i=idx[k]
            links={labels[d] for d in lex[i]}
            if status[i]=='Active':links.update(s for s,f in uses[record[i]])
            if '' not in links:
                assert links
                routes.append(('reader',sorted(links)))
        for r in proof['routes'].get(k,[]):
            if r['route']!='reader':
                routes.append((r['route'],r['requires']))
        candidates[k]=routes
        for _,ds in routes:q.extend(ds)
    print('Potential ancestors',len(candidates),flush=True)
    strict.check(proof,candidates,inputs,set(gr),close,folder)
    result=audit.read(folder/'strict.json')
    paid=set(result['ordinary']+result['grammar'])
    assert paid<=focus and len(paid)==result['upper']
    known=close(candidates,inputs,paid)
    assert focus<=known.keys()
    # Keep only supporting lessons used by a target for a compact witness.
    keep=focus|inputs
    stack=list(keep)
    for k in stack:
        for d in known[k][2]:
            if d not in keep:
                stack.append(d)
                keep.add(d)
    dest=folder/'strict.tsv'
    write(dest,'id level requires route',[(k,l,' '.join(ds),m) for k,(l,m,ds) in known.items() if k in keep])
    prior={}
    for r in read(dest):
        k=r['id']; m=r['route']; ds=r['requires'].split()
        assert k not in prior and set(ds)<=prior.keys()
        assert int(r['level'])==max((prior[d]+1 for d in ds),default=0)
        if m=='reader':
            assert status[idx[k]]!='Active' or all(j for j,_ in uses[record[idx[k]]])
        if ds: assert (m,ds) in candidates[k]
        else: assert k in paid|inputs
        prior[k]=int(r['level'])
    assert keep==prior.keys()
    return dict(lower=result['lower'], upper=result['upper'], disjoint=len(result['disjoint']),
                ordinary=len(result['ordinary']),grammar=len(result['grammar']),lessons=len(keep),depth=max(prior.values()))

def run(src,out,temp,condition):
    tmp=temp/condition
    tmp.mkdir(parents=True,exist_ok=True)
    folder=out/condition
    folder.mkdir(parents=True,exist_ok=True)
    assert fingerprint(out/'assignments.tsv.gz')==audit.read(out/'summary.json')['ledger_sha256']
    groups=tags(src,out,condition)
    arc=combined.Archive(src,G.parent/'results/category',G/'senses.tsv')
    forms={r['id']:r['form'] for r in read(G/'senses.tsv')}
    listed=set(forms.values())
    cache={}
    for rec,pairs in groups.items():
        assert all(not g or forms[g]==f for g,f in pairs)
        known=tuple(sorted({arc.index[g] for g,f in pairs if g}))
        cache[rec]=combined.Tags(known,known,sum(not g and f in listed for g,f in pairs),sum(f not in listed for g,f in pairs))
    arc.tags=[cache.get(json.loads(line)[2],combined.EMPTY) if arc.kind[i]=='Active' else combined.EMPTY
              for i,line in enumerate((src/'reader.jsonl').open())]
    arc.hashes['assignments.tsv.gz']=fingerprint(out/'assignments.tsv.gz')
    changes=arc.changes(K,'guarded')
    summary=combined.run(arc,arc.reader('matched'),changes,'guarded','matched',tmp,3000000)
    print(condition,'full',summary['lower'],summary['upper'],flush=True)
    del arc,cache
    gc.collect()
    common=list(audit.data(src))
    common[9]=groups
    full=audit.verify('guarded','matched',tmp,common,prove=True)
    p=audit.read(tmp/'proof.json')
    assert full['starts']==len(p['starts'])
    full['starts_by_id']=p['starts']
    with (folder/'proof.json.gz').open('wb') as f,gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as z:
        z.write((tmp/'proof.json').read_bytes())
    s=strict_test(common,p,folder)
    dump(folder/'counts.json',dict(full=full,strict=s))
    print(condition,s,flush=True)

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run Python with assertions enabled')
    run(*map(Path,sys.argv[1:4]),sys.argv[4])
