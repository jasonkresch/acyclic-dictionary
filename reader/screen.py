"""Compare each linked sense to its same-spelling alternatives using the frozen reader.

This is a triage test. It cannot certify meaning. Nothing this file predicts
changes the dictionary. The only automatic relinks use reviewed context rules.
"""
from pathlib import Path
from collections import defaultdict,Counter
import json,sys,math,re,gzip
work,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
def rows():
    with (work/'live.jsonl').open() as f:
        for l in f:yield json.loads(l)
stop=set("""the of and in that for an on or by with a at it from any as is are be was were his her its their to this into used having have has one more other can such specific something someone some not usually often also but they which especially who whose whom about all between either than certain each e g where what only may very many large small through first i primarily same act process quality relating characteristic united states kind made make being had when like etc then known another sometimes consisting characterized group person around parts your you she them done doing including particular typically they most two several common people things thing these those how within three out different""".split())
rx=re.compile(r"[a-z]+")
def words(text):
    return {w for w in rx.findall(text.lower()) if len(w)>=3 and w not in stop}
pos=[]; gloss=[]; group=[]; head=[]; label=[]; samples=[]; freq=Counter();seen=set()
choices=defaultdict(list)
for i,(l,n,p,g,t,d,s,f,ts,e,h,r) in enumerate(rows()):
    label.append(l);head.append(n.lower());group.append(g);pos.append(p)
    gloss.append(t);samples.append(e);choices[n.lower()].append(i)
    if g not in seen:freq.update(words(t));seen.add(g)
alln=len(seen)
weight={w:math.log((1+alln)/(1+v)) for w,v in freq.items()}
# Ignore singleton overlap, the headword itself and highly generic vocabulary.
# Each token can contribute only once. Two or more content words needed.
lex={}
for name,ids in choices.items():
    if len(ids)<2:continue
    own=words(name)
    for j in ids:
        lex[j]=words(gloss[j]+' '+samples[j])-own
def normalized(s):
    return re.sub('[^a-z0-9]','',s.lower())
stat=Counter(); levels=defaultdict(Counter); cases=[]; scanned=[]; multi=[]; repeats=Counter()
for i,(l,n,p,g,t,d,s,f,ts,e,h,r) in enumerate(rows()):
    counts=levels[h];counts['entries']+=1
    origins=[]; aligned=set()
    for a,b,targets,k,m in ts:
        for j in targets:
            origins.append((a,b,j,m))
            if j in d:aligned.add(j)
    for j in d:
        if j not in aligned:origins.append((-1,-1,j,-1))
    stat['lexical_edges']+=len(d);counts['edges']+=len(d)
    clauses=words(t)-words(n)
    compared=amb=inf=unclear=0
    for a,b,j,m in origins:
        assert 0<=j<len(label) and j!=i
        if a>=0:assert b>a and b<=len(t)
        else:counts['unplaced']+=1
        if m==2:inf+=1
        targets=choices[head[j]]
        if len(targets)>1:
            amb+=1
            context=clauses-words(t[a:b] if a>=0 else head[j])
            current=0;best=second=0;candidate=None;evidence=None
            for k in targets:
                if k==i or group[k]==g or gloss[k]==t:continue
                if k!=j:compared+=1
                common=context&lex[k]
                if not common:continue
                value=sum(weight.get(w,0) for w in sorted(common))
                if k==j:current=value
                elif value>best:second=best;best=value;candidate=k;evidence=common
                elif value>second:second=value
            if candidate is not None and len(evidence)>=2 and best>=9 and best>=current+5 and best>=second+2:
                cases.append((h,-r,l,a,label[j],label[candidate],m,round(best-current,2),','.join(sorted(evidence))))
                unclear+=1
        if a>=0 and ' ' in head[j] and len(head[j])>len(t[a:b])+3 and normalized(t[a:b]) in normalized(head[j]):
            multi.append((h,l,a,t[a:b],label[j]))
    counts.update(dict(targets=len(origins),polysemous=amb,alternatives=compared,inferred=inf,flags=unclear))
    scanned.append((h,l,len(d),len(origins),amb,compared,inf,unclear))
assert len(scanned)==206941
def save(path,header,items,zipped=False):
    with path.open('wb') as raw:
        f=gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') if zipped else raw
        f.write((header.replace(' ','\t')+'\n').encode())
        for r in items:f.write(('\t'.join(map(str,r))+'\n').encode())
        if zipped:f.close()
save(out/'inventory.tsv.gz','depth label inputs screened_positions polysemous alternative_comparisons inferred context_flags',sorted(scanned),True)
save(out/'by-depth.tsv','depth entries edges targets unplaced polysemous alternatives inferred flags',[(h,*(c[k] for k in 'entries edges targets unplaced polysemous alternatives inferred flags'.split()))for h,c in sorted(levels.items())])
save(out/'context.tsv','depth downstream label offset current candidate method margin shared_words',((h,-r,*v)for h,r,*v in sorted(cases)))
save(work/'split.tsv','depth label offset surface current',sorted(multi))
print(sum(levels.values(),Counter()),len(multi))
