"""Build and independently score the two repair passes and the ordering pass."""
from improve import *
from cache import Corpus
from order import *
from solver import optimize
import sys,json
from emit import write_json,compact
def aliases_for(L):
    by=defaultdict(list)
    for k,s in L.sid.items():by[s].append(k)
    return by
def measure(g,op,cut):
    order,complete,depth,path=linearize(g,cut,op)
    return dict(senses=len(g),starts=len(cut-op),blocked=len(cut&op),cut=len(cut),self_loops=sum(k in vs for k,vs in g.items()),
                incomplete=len(path),direct_incomplete=len(op),inherited_incomplete=len(path)-len(op),max_depth=max(depth.values()),
                links=sum(map(len,g.values())),operative_links=sum(len(vs) for k,vs in g.items() if k not in cut))
def save_stage(out,stage,g,op,cut,meta):
    m=measure(g,op,cut)
    print(stage,m,flush=True)
    write_json(out/(stage+'.json'),dict(stage=stage,**m,**meta))
    (out/(stage+'.cuts')).write_text(''.join(k+'\n' for k in sorted(cut)))
def run(cache,out):
    L=Lexicon(cache);data=Corpus(cache);rev={v:k for k,v in L.id.items()};by=aliases_for(L)
    links,gaps=msgpack.unpack((cache/'edge.bin').open('rb'))
    stats=Counter();changes={};cal=Counter()
    def evaluate(sid,raw,r):
        if int(oid(sid),16)%20:return
        cal['sampled_synsets']+=1
        for i,(_,sect,surf,p,typ,tag,lem,ks,group,_) in enumerate(raw):
            if sect!='def' or group or tag!='man' or len(ks)!=1 or norm(ks[0]) not in L.key:continue
            cal['manual_single_word']+=1
            if convention(surf.lower(),p,typ,'un',lem,raw[i+1][3] if i+1<len(raw) else ''):continue
            opts=untagged(L,lem,surf,p)
            if not opts:continue
            ctx=context(r['definition'],lem,surf);gold=L.key[norm(ks[0])]
            x,_=choose(L,sid,opts,ctx,surf);y=rerank(L,sid,opts,ctx,surf)
            cal['predicted']+=1;cal['original_correct']+=x==gold;cal['repaired_correct']+=y==gold
            if x!=y:
                cal['changed']+=1;cal['old_correct_among_changed']+=x==gold;cal['new_correct_among_changed']+=y==gold
    for sid,raw,groups in read(cache):
        r=data[sid];evaluate(sid,raw,r)
        if not (gaps[sid] or any(L.sid[k]==sid for k in links[sid]) or sid in alignments or sid in quote_spans or 'rhyme scheme' in r['definition']):continue
        prev=data[sid]
        decontaminate(L,sid,r,raw,groups,rev)
        if prev!=r:stats['score_corrections']+=1
        before=deepcopy(r)
        repair(L,sid,r,{split_tag(k).replace('_',' ') for k in by[sid]})
        if before!=r:stats['reviewed_corrections']+=1
        if prev!=r:
            stats['affected_synsets']+=1;stats['affected_senses']+=len(by[sid])
            changes[sid]=r
            links[sid]=[rev[v] for v in r['links']]
            gaps[sid]=r['unresolved']
    write_json(out/'calibration.json',cal)
    print('calibration',cal,'changes',stats,flush=True)
    with (cache/'fixes.bin').open('wb') as f:msgpack.pack(changes,f)
    with (cache/'repaired-edge.bin').open('wb') as f:msgpack.pack((links,gaps),f)
    g=closure(L,links);op={k for k in g if gaps[L.sid[k]]}
    cut,rounds,d=break_cycles(g,op)
    save_stage(out,'01_repairs',g,op,cut,dict(method='pilot',rounds=rounds,repairs=stats))
    with (out/'01_decisions.jsonl').open('w') as f:
        for k,o in d.items():print(compact(dict(key=k,**o)),file=f)
    opt,d,log=optimize(g,op,cut)
    save_stage(out,'02_order',g,op,opt,log)
    with (out/'02_decisions.jsonl').open('w') as f:
        for k,o in d.items():print(compact(dict(key=k,**o)),file=f)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
