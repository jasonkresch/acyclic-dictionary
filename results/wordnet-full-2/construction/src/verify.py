"""Independent corpus-level checks. Run without Python's -O flag."""
import sys,csv,json,re,hashlib,graphlib
from pathlib import Path
from collections import Counter, defaultdict
from emit import rendering
def readtab(path):
    with path.open() as f:
        for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):yield r
def check(cache,out):
    assert __debug__
    report={}
    src={}
    for p,n in zip('nvar',('noun','verb','adj','adv')):
        data=(cache/('data.'+n)).read_bytes()
        for line in data.splitlines():
            if line.startswith(b' '):continue
            off=line[:8];i=int(off)
            assert data[i:i+8]==off
            src[p+off.decode()]=line.partition(b'|')[2].strip().decode()
    assert len(src)==117659
    source_keys={row.split()[0] for row in (cache/'index.sense').read_text().splitlines()}
    registry={};labels=set();keys=set();eligible=set()
    for row in readtab(out/'registry.tsv'):
        id_=row['id'];lab=row['label'];key=row['key']
        assert id_ not in registry and lab not in labels and key not in keys
        assert lab.rsplit('_s',1)[0]==key.rsplit('%',1)[0]
        registry[id_]=lab;labels.add(lab);keys.add(key)
        if not row['status'].startswith('excluded'):eligible.add(id_)
    assert keys==source_keys
    report['registry_keys']=len(keys)
    stats=json.loads((out/'stats.json').read_text())
    targets={row['lemma']:int(row['rank']) for row in readtab(out/'targets.tsv')}
    assert len(targets)==147306
    seen={};all_links={};by_key={};operative={};seeds=set();counts=Counter()
    tagged=0;unresolved=0
    with (out/'entries.jsonl').open() as f,(out/'readings.txt').open() as ft:
        for i,line in enumerate(f,1):
            r=json.loads(line)
            k=r['id'];assert k not in seen and registry[k]==r['label']
            assert r['order']==i
            assert r['target']==(r['lemma'] in targets) and targets.get(r['lemma'])==r['rank']
            assert r['gloss']==src[r['synset']] and r['definition'] and r['gloss'].startswith(r.get('source_definition',r['definition']))
            assert all(x in r['gloss'] for x in r['examples'])
            assert r['key'] in source_keys
            assert r['unresolved']==sum(t['method']=='unresolved' or bool(t.get('open')) for t in r['tokens'])
            op=r['deps']
            assert len(op)==len(set(op))
            assert op==([] if r['role'] in ('start','blocked') else r['links'])
            if r['start']:
                assert r['role']=='start' and r['unresolved']==0
                seeds.add(k)
            assert all(v in seen for v in op)
            assert r['complete']==(not r['unresolved'] and all(seen[v][0] for v in op))
            assert r['depth']==max((seen[v][1]+1 for v in op),default=0)
            if 'gap_via' in r:assert r['gap_via'] in op and not seen[r['gap_via']][0]
            seen[k]=(r['complete'],r['depth']);by_key[r['key']]=k
            cur=0
            for t in r['tokens']:
                a,b=t['a'],t['b']
                assert cur<=a<b<=len(r['definition'])
                assert not r['definition'][cur:a].strip() and t['text']==r['definition'][a:b]
                assert t['method'] in ('manual','auto','inferred','grammar','punctuation','unresolved','mixed','local')
                if t['method']=='local':
                    assert t['binding_id'] in registry and not t['refs'] and t['binding_id'] not in r['links']
                    x,y=t['binding_span'];assert b<=x<y<=len(r['definition'])
                    assert r['definition'][x-1]=='(' and r['definition'][y]==')'
                    embedded=[u for u in r['tokens'] if x<=u['a'] and u['b']<=y]
                    assert len({v for u in embedded for v in u['refs']})>=2 and all(u['method']!='local' for u in embedded)
                    assert any('antecedent_span' in u for u in embedded)
                if 'antecedent_span' in t:
                    x,y=t['antecedent_span'];assert 0<=x<y<=a and r['definition'][x:y]==t['text']
                if t['method']=='grammar':assert t.get('grammar')
                if t['method'] in ('manual','auto','inferred'):assert t['refs']
                for opts in t.get('options',{}).values():assert all(v in registry for v in opts)
                counts[t['method']]+=1;cur=b
            assert not r['definition'][cur:].strip()
            assert r['links']==list(dict.fromkeys(x for t in r['tokens'] for x in t['refs']))
            assert all(x in eligible for x in r['links'])
            all_links[k]=set(r['links']);operative[k]=tuple(op)
            text=''.join(ft.readline() for _ in range(5))
            assert text==rendering(r,registry)
            annotated=text.splitlines()[2].split('    ',2)[2]
            assert re.sub('⟨[^⟩]*⟩','',annotated)==r['definition']
            tagged+=len(r['tokens']);unresolved+=r['unresolved']
        assert ft.read()==''
    assert len(seen)==stats['senses'] and set(seen)==eligible
    assert len(list(graphlib.TopologicalSorter(operative).static_order()))==len(seen)
    assert sum(len(v) for v in operative.values())==stats['operative_links']
    assert sum(len(v) for v in all_links.values())==stats['source_links']
    assert sum(v[0] for v in seen.values())==stats['complete']
    assert counts==stats['references_by_method']
    assert {r['id'] for r in readtab(out/'starts.tsv')}==seeds
    assert len(seeds)==stats['starts']
    witnesses=0
    for line in (out/'decisions.jsonl').open():
        r=json.loads(line)
        if not r['retained']:continue
        path=[by_key[k] for k in r['witness']]
        assert len(path)>1 and r['id']==path[0]==path[-1]
        assert path[1] in all_links[path[0]]
        for k,j in zip(path[1:-1],path[2:]):assert j in operative[k]
        witnesses+=1
    assert witnesses==len(seeds)+stats['blocked']
    report.update(result='PASS',source_glosses=len(src),entries=len(seen),tokens=tagged,
                  unresolved_tokens=unresolved,source_verbatim=True,text_reconstructed=True,
                  earlier_dependencies=True,graphlib_topological_sort=True,cycle_witnesses=witnesses,
                  all_labels_unique=True,closure=True,complete_flags=True,start_list=True)
    print(json.dumps(report,indent=2))
if __name__=='__main__': check(*map(Path,sys.argv[1:]))
