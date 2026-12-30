"""Rank starts by distinct downstream reach, then measure exact prefix closure."""
import sys,json,gzip,csv,os
from collections import Counter
from pathlib import Path
src,english,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True,parents=True)
labels=[];base=[];plain=[];kinds=[];isSeed=[]
with src.open() as f:
    for line in f:
        l,_,_,_,_,k,d,*_=json.loads(line)
        labels.append(l);base.append(d);kinds.append(k)
with english.open() as f:
    for i,line in enumerate(f):
        l,v,d=json.loads(line)
        assert l==labels[i]
        plain.append(d);isSeed.append(v)
n=len(labels);ix={l:i for i,l in enumerate(labels)}
assert n==len(plain)==len(ix)==206941
ids=range(n)
def modified(file,key):
    ds=base.copy()
    with (out/file).open() as f:
        for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
            ds[ix[r['sense']]]=[ix[l] for l in r[key].split()]
    return ds
def totals(mask,starts):
    width=(len(starts)+7)//8
    accum=[[0]*width for _ in range(8)]
    unit=int.from_bytes(bytes([1])*width,'little')
    for b in range(8):
        for pos in range(0,n,255):
            t=sum((m>>b)&unit for m in mask[pos:pos+255])
            accum[b]=[x+y for x,y in zip(accum[b],t.to_bytes(width,'little'))]
    return {i:accum[b%8][b//8]-1 for b,i in enumerate(starts)}
def analyze(key,ds):
    rev=[[] for i in ids]
    for i,d in enumerate(ds):
        for j in d: rev[j].append(i)
    terms=[i for i in ids if not ds[i]]
    seed={i for i in terms if (isSeed[i] if key=='english' else kinds[i]=='base')}
    # Topological walk. Each label carries a set of all required terminals.
    missing=list(map(len,ds));q=terms.copy()
    mask=[0]*n
    for b,i in enumerate(terms): mask[i]=1<<b
    for j in q:
        for i in rev[j]:
            mask[i]|=mask[j]
            missing[i]-=1
            if not missing[i]:q.append(i)
    assert len(q)==n and all(mask)
    counts=totals(mask,terms)
    termtypes={i:0 if i in seed else 1 if key!='english' and kinds[i]=='model' else 2 for i in terms}
    ranked=sorted(terms,key=lambda i:(-counts[i],labels[i]))
    data={'terms':[[i,counts[i],len(rev[i]),termtypes[i]] for i in ranked]}
    for version in ['lexical','all']:
        order=[i for i in ranked if i in seed] if version=='lexical' else ranked
        free=[i for i in terms if i not in seed] if version=='lexical' else []
        # Upper bound for any selection of k starts. Count labels that
        # individually require at most k ranked terminals, even if their
        # particular k-element sets disagree. Never count a supplied terminal twice.
        selected=set(order)
        indexed=sum(1<<b for b,i in enumerate(terms) if i in selected)
        sizes=Counter((mask[i]&indexed).bit_count() for i in ids if ds[i])
        have=0
        for k in range(len(order)+1):
            have+=sizes[k]
            print(key,version,k,sizes[k],have,round(have*100/n,6),
                  round((have+k+len(free))*100/n,6),sep='\t',file=limits)
        rank=[0]*n
        for k,i in enumerate(order,1):rank[i]=k
        for i in q:
            if ds[i]:rank[i]=max(rank[j] for j in ds[i])
        hist=Counter(rank)
        # Independent verification with forward propagation, granting one start at a time.
        missing=list(map(len,ds))
        reached=0; values=[]; checks={}
        with (out/('coverage-'+key+'.tsv')).open('w') if version=='lexical' else open(os.devnull,'w') as f:
            print('rank','sense','downstream','direct_users','newly_derived','derived','derived_pct_of_corpus','covered','covered_pct_of_corpus','derived_pct_of_nonterminals',sep='\t',file=f)
            for k,t in enumerate([None]+order):
                queue=free.copy() if t is None else [t]
                for j in queue:
                    for i in rev[j]:
                        missing[i]-=1
                        if missing[i]==0:queue.append(i)
                reached+=len(queue)
                assert hist[k]==len(queue)
                values.append(reached)
                derived=reached-k-len(free)
                new=len(queue)-(1 if k else len(free))
                print(k,labels[t] if k else '-',counts[t] if k else '-',len(rev[t]) if k else '-',
                      new,derived,f'{derived*100/n:.6f}',reached,f'{reached*100/n:.6f}',f'{derived*100/(n-len(terms)):.6f}',sep='\t',file=f)
                for kind,amount,total in [('known',reached,n),('derived',derived,n),('nonterminal',derived,n-len(terms))]:
                    for p in [10,25,50,75,90,95,99,99.5,99.9,100]:
                        if amount*100>=total*p:
                            checks.setdefault((kind,p),(k,labels[t] if k else '-',amount,round(amount*100/total,6)))
        assert reached==n
        data[version]=values
        for (kind,p),row in checks.items():
            print(key,version,kind,p,*row,sep='\t',file=table)
        if version=='lexical':
            print(key,len(order),len(free),'unreferenced',sum(counts[i]==0 for i in order),'≤5',sum(counts[i]<=5 for i in order),
                  'known at 100/300/500/1000',*[round(values[k]*100/n,3) for k in (100,300,500,1000)],
                  '50/90/95/99',*[checks[('known',p)][0] for p in (50,90,95,99)],flush=True)
    return data
dataset={}
with (out/'milestones.tsv').open('w') as table,(out/'bounds.tsv').open('w') as limits:
    print('order','starts_ranked','k','need_exactly_k','need_at_most_k','ceiling_derived_pct','ceiling_covered_pct',sep='\t',file=limits)
    print('order','starts_ranked','numerator','target_pct','rank','last_sense','count','percentage',sep='\t',file=table)
    for key,d in [('compact',modified('changes.tsv','after')),('window',modified('window-changes.tsv','inputs')),
                  ('fast',modified('fast-changes.tsv','inputs')),('before',base),('english',plain)]:
        dataset[key]=analyze(key,d)
(out/'coverage.json').write_text(json.dumps(dataset,separators=(',',':')))
