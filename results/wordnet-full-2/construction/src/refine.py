"""Remove dispensable wording changes and repeat the exact structural checks."""
import csv,sys
from prepare import *
from solver import certificate,reverse

def main(cache,root):
    out=root/'experiments'
    by=defaultdict(list);rev={};sid={}
    for r in csv.DictReader((root/'baseline/registry.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE):
        k=r['key'];sid[k]=r['synset'];by[sid[k]].append(k);rev[r['id']]=k
    base=Corpus(cache)
    links,gaps=msgpack.unpack((cache/'repaired-edge.bin').open('rb'))
    fix=msgpack.unpack((cache/'fixes.bin').open('rb'))
    altered,ev=msgpack.unpack((cache/'changed.bin').open('rb'))
    c,d,meta=msgpack.unpack((cache/'opt.bin').open('rb'));cut=set(c)
    g={k:tuple(links[s]) for k,s in sid.items()}
    def assign(s,entry):
        for k in by[s]:g[k]=tuple(rev[v] for v in entry['links'])
        gaps[s]=entry['unresolved']
    for s,entry in altered.items():assign(s,entry)
    # Preserve every repair and successful gap completion. Prefer original
    # wording when it would require no further assumptions in this graph.
    tally=Counter()
    marked={'n13721893','n10962041','n05535484','n12410032','n11099085','n11281555','n01111520',
            'n07504343','n04605057','n08975902','n09070487','n08768881','n09562704',
            'n09584559','n09573682','n09215023','n02521241','n14613368','n07085375'}
    def unsuitable(s,e):
        if s in marked:return True
        for t in e['tokens']:
            if t['method']=='local':
                a,b=t['binding_span']
                d=e['definition'][a:b]
                if re.search(r"(?:(?:son|sister|brother|wife|mother|husband|daughter|father|half-brother|King|Saint|Prince|Sir|General|Mr\.) this |this (?:beginning|origin|end|name|this|woman of the|something)\b|\bthis \w+ or \w+ of this |\bthis (?:[a-z]+) this )",d):return True
            if 'antecedent_span' in t:
                a,b=t['antecedent_span']
                if e['definition'][a:b]!=t['text'] or b>t['a']:return True
        return False
    with (out/'06_review.jsonl').open('w') as f:
        for s in sorted(list(altered),key=lambda s:(-len(altered[s]['definition']),s)):
            if ev[s][-1]['stage']=='repair':continue
            prior=fix[s] if s in fix else base[s]
            if prior['unresolved']:continue
            changed=altered[s];bad=unsuitable(s,changed)
            # Most local definitions expand an edge that was part of a pair.
            # A return to any unsupplied synonym prevents restoring that edge.
            targets=set(by[s])-cut
            enables_cycle=False;stack=list(links[s]);seen=set()
            while targets and stack:
                k=stack.pop()
                if k in targets:enables_cycle=True;break
                if k in cut or k in seen:continue
                seen.add(k);stack.extend(g[k])
            decision='reject-on-review' if bad else 'retain' if enables_cycle else 'restore'
            if decision!='retain':
                assign(s,prior)
                if s in fix:
                    altered[s]=prior;ev[s]=ev[s][:1]
                else:
                    del altered[s];del ev[s]
                if bad and enables_cycle:cut.update(by[s])
            tally[decision]+=1
            print(compact(dict(synset=s,decision=decision,earlier_source_would_cycle=enables_cycle)),file=f)
    op={k for k,s in sid.items() if gaps[s]}
    opt,d,log=optimize(g,op,cut,trials=6)
    log['review']=dict(tally)
    save_stage(out,'06_reviewed',g,op,opt,log)
    with (cache/'final-opt.bin').open('wb') as f:msgpack.pack((sorted(opt),d,log),f)
    with (cache/'final-changed.bin').open('wb') as f:msgpack.pack((altered,ev),f)
    counts=Counter()
    with (out/'selected.tsv').open('w') as f:
        print('synset\tsenses\tstage\trule\tsource\tselected',file=f)
        for s in sorted(altered):
            e=ev[s][-1]
            print(s,len(by[s]),e['stage'],e['rule'],base[s]['definition'],altered[s]['definition'],sep='\t',file=f)
            counts[e['rule']]+=1
            for t in altered[s]['tokens']:
                if t['method']=='local':
                    x,y=t['binding_span'];assert t['binding_id'] not in altered[s]['links']
                    assert altered[s]['definition'][x-1]=='(' and altered[s]['definition'][y]==')'
    print('Final selected synsets',counts,'Review',tally,flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
