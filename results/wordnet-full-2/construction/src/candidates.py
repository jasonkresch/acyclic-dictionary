"""Cumulative definition alternatives, rewrites and local expansions."""
from editor import *
from reviewed import PASS_ALTERNATIVE,PASS_DEMONSTRATIVE,hand_alt,apply_review
from prepare import *
import sys
from collections import defaultdict,Counter

def run(cache,out):
    L=Lexicon(cache);data=Corpus(cache);rev={v:k for k,v in L.id.items()};by=aliases_for(L)
    links,gaps=msgpack.unpack((cache/'repaired-edge.bin').open('rb'))
    changes=msgpack.unpack((cache/'fixes.bin').open('rb'))
    labels={i:L.label[k] for k,i in L.id.items()}
    g=closure(L,links);op={k for k in g if gaps[L.sid[k]]}
    prior=set((out/'02_order.cuts').read_text().splitlines())
    files=(out/'candidates.jsonl').open('w')
    evidence={};counts=Counter()
    def current(s):return changes[s] if s in changes else data[s]
    def select(s,stage,rule,candidate,info=None):
        before=current(s) if stage!='repair' else data[s]
        if candidate==before:return
        ids=[rev[v] for v in candidate['links']]
        details=dict(stage=stage,rule=rule,**(info or {}))
        evidence.setdefault(s,[]).append(details)
        print(compact(dict(synset=s,ids=[L.id[k] for k in by[s]],before=before['definition'],before_links=before['links'],selected=True,detail=details,candidate=candidate)),file=files)
        counts[rule]+=1
        changes[s]=candidate
        for k in by[s]:
            g[k]=tuple(ids)
            if candidate['unresolved']:op.add(k)
            else:op.discard(k)
    def solve(stage,record=True,trials=4):
        nonlocal prior
        cut,d,log=optimize(g,op,prior,trials=trials)
        log['cumulative_changes_by_rule']=dict(counts)
        save_stage(out,stage,g,op,cut,log)
        with (out/(stage[:2]+'_decisions.jsonl')).open('w') as f:
            for k,o in d.items():print(compact(dict(key=k,**o)),file=f)
        prior=cut
        if record:
            with (cache/'opt.bin').open('wb') as f:msgpack.pack((sorted(cut),d,log),f)
            with (cache/'changed.bin').open('wb') as f:msgpack.pack((changes,evidence),f)
        files.flush()
    for s in sorted(changes):select(s,'repair','reading-review',changes[s])
    for s in sorted(by):
        if gaps[s]:
            alt=independent_alternative(s,current(s))
            if alt:select(s,'alternative','independent-clause',alt[0],dict(reason=alt[1]))
        for k in by[s]:
            if k not in g[k]:continue
            r=current(s)
            alt=hand_alt(s,r)
            if alt is None and s in PASS_ALTERNATIVE:alt=remove_repetition(k,r)
            if alt and alt['links'] and not alt['unresolved']:select(s,'alternative','redundant-self-disjunct',alt,dict(removed=k))
    solve('03_alternatives',False)
    for s in sorted(by):
        if gaps[s]:
            edit=gap_edits(s,current(s))
            if edit:select(s,'rewrite','explicit-phrase',edit)
        for k in by[s]:
            if k not in g[k]:continue
            r=current(s);candidate=numeric(k,r);rule='unit-conversion'
            if not candidate:
                if s in PASS_DEMONSTRATIVE:candidate=self_edit(L,rev,s,r,k);rule='explicit-antecedent'
            if candidate and candidate['links'] and not candidate['unresolved']:select(s,'rewrite',rule,candidate,dict(replaced_key=k))
    apply_review(L,current,select,by,g)
    solve('04_rewrites',False)
    # Consider both orientations of every reciprocal pair. Use an earlier
    # anchor and a compact explanation. Embed at most one gloss per source.
    candidates=[]
    for k in sorted(g):
        s=L.sid[k]
        if s[0]!='n':continue
        for v in g[k]:
            y=L.sid[v]
            if k not in g[v] or s==y:continue
            original=current(s);other=current(y)
            exp=expansion(L,rev,s,original,k,y,other,v)
            if exp:
                candidate,info=exp
                score=(not info['hypernym'],len(candidate['definition']),s,y,k,v)
                candidates.append((score,candidate,info))
    used=set();paired=set()
    for (_,_,s,y,k,v),candidate,info in sorted(candidates,key=lambda x:x[0]):
        pair=tuple(sorted((s,y)))
        if s in used or pair in paired:
            print(compact(dict(synset=s,selected=False,reason='one embedding per entry and reciprocal pair',detail=info,candidate=candidate)),file=files)
            continue
        select(s,'rewrite','local-expansion',candidate,info)
        used.add(s);paired.add(pair)
    solve('05_expansions',True,8)
    files.close()
    print(counts,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
