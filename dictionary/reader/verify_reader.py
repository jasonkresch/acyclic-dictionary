"""Read the packaged page back and compare it with every frozen source record."""
from pathlib import Path
import gzip,base64,re,json,hashlib,sys,graphlib
src,html=map(Path,sys.argv[1:3])
buf=html.read_bytes()
blob=re.search(rb'<script type="application/octet-stream" id="dataset">([^<>]+)</script>',buf)[1]
data=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
E=data['entries']
G=data['glosses']
W=data['witnesses']
graph={}
ids={row[7]:i for i,row in enumerate(E)}
assert len(set(r[0].lower() for r in E))==len(E)==len(ids)
info=json.loads((src.parent/'stats.json').read_text())
target=set()
missing=set()
methods=['manual','auto','inferred','grammar','punctuation','unresolved','mixed','other','local','rewrite','alternative','repair']
pos=['noun','verb','adjective','adverb','other']
depth=[]
count=0
for i,line in enumerate(src.open(encoding='utf8')):
    item=json.loads(line)
    label,spelling,p,c,start,u,ok,id_,t,g=E[i]
    assert item['order']==i+1 and id_==item['id'] and label==item['label']
    assert pos[p]==item['pos'] and item['spelling'].replace('_',' ')==spelling and data['concepts'][g]==item['synset']
    assert (start,u,ok,t)==(item['start'],item['unresolved'],item['complete'],item['target'])
    if t:target.add(item['lemma'])
    text,examples,tokens=G[c]
    assert text==item['definition'] and examples==item['examples']
    assert len(tokens)==len(item['tokens'])
    refs=[]
    for (a,b,js,k,*extra),tok in zip(tokens,item['tokens']):
        assert text[a:b]==tok['text'] and [a,b]==[tok['a'],tok['b']]
        assert methods[k]==tok['method'] and [E[j][7] for j in js]==tok['refs']
        assert (extra[0] if extra else '')==','.join(tok.get('groups',[]))
        refs.extend(js)
        count+=1
        if 'binding_id' in tok:
            assert extra[1:]==[ids[tok['binding_id']],*tok['binding_span']]
    if item.get('change','unchanged')!='unchanged':
        assert data['changes'][str(i)]==[item['change'],item.get('source_definition',text),[ids[j] for j in item.get('source_links',[])],item.get('evidence','')]
    graph[i]=() if start else tuple(dict.fromkeys(refs))
    assert {E[j][7] for j in graph[i]}==set(item['deps'])
    assert all(j<i for j in graph[i])
    depth.append(max((depth[j]+1 for j in graph[i]),default=0))
    assert depth[i]==item['depth']
    if not start and (u or any(j in missing for j in graph[i])):missing.add(i)
    assert (i not in missing)==bool(ok)
    assert bool(start)==(str(i) in W)
assert i+1==len(E)==info['senses']
baseline=src.parent.parent/'baseline'
with (baseline/'read_order.tsv').open() as f:
    next(f)
    assert sorted(ids[r[2]] for line in f if (r:=line.split('\t'))[4]=='start')==data['prior']
assert len(target)==info['target_headwords'] and len(W)==info['starts']
assert len(missing)==info['direct_incomplete']+info['inherited_incomplete']
links=sum(map(len,graph.values()))
assert links==info['operative_links']
assert len(list(graphlib.TopologicalSorter(graph).static_order()))==len(graph)
for i,path in W.items():
    assert path[0]==path[-1]==int(i) and len(path)>=2
    assert path[1] in {ref for tok in G[E[int(i)][3]][2] for ref in tok[2]}
    assert all(b in graph[a] for a,b in zip(path[1:],path[2:]))
steps=sorted(range(len(E)),key=lambda i:(depth[i],-E[i][4],i))
rank={i:k for k,i in enumerate(steps)}
assert all(rank[j]<rank[i] for i in graph for j in graph[i])
assert all(E[i][4] for i in steps[:len(W)])
print(json.dumps(dict(status='PASS',html_sha256=hashlib.sha256(buf).hexdigest(),heads=len(target),
  senses=len(E),tokens=count,links=links,max_depth=max(depth),cycle_witnesses=len(W),
  missing=len(missing),acyclic=True,learning_order_valid=True),indent=2))

