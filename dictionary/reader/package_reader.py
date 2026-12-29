"""Package frozen dictionary records for offline reading. No construction or sense selection."""
from pathlib import Path
from edition import describe
import argparse, base64, gzip, json, hashlib, collections
HERE = Path(__file__).resolve().parent
def lines(src):
    with src.open(encoding='utf-8') as f:
        for row in f:
            yield json.loads(row)
def js(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def b64(data):
    return base64.b64encode(data).decode('ascii')
def digest(data):
    return hashlib.sha256(data).hexdigest()
def pack(src):
    indices,labels,bykey={},set(),{}
    for i,r in enumerate(lines(src)):
        assert r['id'] not in indices and r['label'].casefold() not in labels
        indices[r['id']]=i
        bykey[r['key']]=i
        labels.add(r['label'].casefold())
    baseline=src.parent.parent/'baseline'
    prior=set()
    with (baseline/'read_order.tsv').open(encoding='utf8') as f:
        next(f)
        for line in f:
            order,label,ident,depth,role,ok,prereqs=line.rstrip('\n').split('\t')
            if role=='start':prior.add(indices[ident])
    stats=collections.Counter();stats['before']=len(prior)
    synsets={};texts={};glosses=[]; entries=[];heights=[];seen=set()
    changes={}; labels.clear()
    assert len(prior)==json.loads((baseline/'stats.json').read_text())['starts']
    methods=['manual','auto','inferred','grammar','punctuation','unresolved','mixed','other','local','rewrite','alternative','repair']
    pos=['noun','verb','adjective','adverb','other']
    for i,r in enumerate(lines(src)):
        assert r['order']==i+1
        spelling=r['spelling'].replace('_',' ')
        s=r['start']
        if r['target']:seen.add(r['lemma'])
        text=r['definition']
        assert all(ord(c)<=65535 for c in text)
        tokens=[]
        for t in r['tokens']:
            a,b=t['a'],t['b']
            assert text[a:b]==t['text'], (r['id'],text,a,b,t['text'])
            refs=[indices[j] for j in t['refs']]
            record=[a,b,refs,methods.index(t['method'])]
            if t.get('groups') or 'binding_id' in t:record.append(','.join(t.get('groups',[])))
            if 'binding_id' in t:
                record.extend([indices[t['binding_id']],*t['binding_span']])
            tokens.append(record)
            stats[t['method']]+=1
        full=set(j for token in tokens for j in token[2])
        assert full=={indices[j] for j in r['links']}
        active=set(indices[k] for k in r['deps'])
        assert active==(set() if s else full)
        assert all(j<i for j in active)
        assert bool(r['complete']) == bool(s or (not r['unresolved'] and all(entries[j][6] for j in active))),r['label']
        heights.append(max((heights[j]+1 for j in active),default=0))
        assert heights[-1]==r['depth']
        stats['dependencies']+=len(active)
        stats['directGaps']+=int(bool(r['unresolved']))
        if r.get('change','unchanged')!='unchanged':
            changes[i]=[r['change'],r.get('source_definition',text),[indices[j] for j in r.get('source_links',[])],r.get('evidence','')]
        stats['seeds']+=int(s);stats['complete']+=int(r['complete'])
        stats['unresolved_local']+=int(r['unresolved'])
        stats['target_senses']+=int(r['target']);stats['no_links']+=int(not(s or active))
        gloss=[text,r['examples'],tokens]
        fingerprint=hashlib.sha256(js(gloss).encode()).digest()
        if fingerprint not in texts:
            texts[fingerprint]=len(glosses)
            glosses.append(gloss)
        c=texts[fingerprint]
        g=synsets.setdefault(r['synset'],len(synsets))
        entries.append([r['label'],spelling,pos.index(r['pos']),c,int(s),r['unresolved'],int(r['complete']),r['id'],int(r['target']),g])
    witnesses={}
    for d in lines(src.parent/'decisions.jsonl'):
        if not d['retained']:continue
        i=indices[d['id']]
        witness=[bykey[key] for key in d['witness']]
        assert entries[i][4] and witness[0]==witness[-1]==i
        for a,b in zip(witness,witness[1:]):
            assert a==i or not entries[a][4]
            assert any(b in token[2] for token in glosses[entries[a][3]][2])
        witnesses[i]=witness
    assert len(witnesses)==stats['seeds']
    data={'glosses':glosses,'concepts':list(synsets),'entries':entries,'witnesses':witnesses,'changes':changes,'prior':sorted(prior)}
    stats['inherited']=len(entries)-stats['complete']-stats['directGaps']
    stats['changed']=len(changes)
    stats['removed']=len(prior-set(witnesses))
    stats['added']=len(set(witnesses)-prior)
    stats['spellingStarts']=len({entries[i][1].lower() for i in witnesses})
    stats['zeroSpells']=len({entries[i][1].lower() for i,h in enumerate(heights) if not h})
    stats['zero']=heights.count(0)
    stats.update({'entries':len(entries),'targets':len(seen),'max_depth':max(heights),'glosses':len(glosses)})
    gz=gzip.compress(js(data).encode(),compresslevel=8,mtime=0)
    return gz,dict(stats)
def assemble(data,edition):
    notices={title:(HERE/path).read_text(encoding='utf8') for title,path in {
        'Princeton WordNet 3.0':'wordnet-license.txt',
        'Gloss annotations and headword selection':'attribution.txt',
        'DM Sans':'dm-sans-OFL.txt','DM Mono':'dm-mono-OFL.txt','Fraunces':'fraunces-OFL.txt'}.items()}
    fonts=''
    for f in sorted(HERE.glob('*.woff2')):
        fonts+="@font-face{font-family:'%s';font-style:%s;font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2');font-display:swap}\n"%(
            f.name.split('_')[0],'italic' if 'Italic' in f.name else 'normal',700 if '700' in f.name else 400,b64(f.read_bytes()))
    css='\n'.join((HERE/f).read_text(encoding='utf8') for f in ('style.css','extras.css'))
    code='\n'.join((HERE/f).read_text(encoding='utf8') for f in ('app.js','views.js','evidence.js','graph.js','revision.js','learning.js'))
    template=(HERE/'template.html').read_text(encoding='utf8')
    assert '</script' not in code.lower()
    for key,value in [('/*SCRIPT*/',code),('/*STYLE*/',css),('/*FONTS*/',fonts),('__EDITION__',js(edition)),('__LICENSES__',js(notices)),('__DATA__',b64(data))]:
        assert template.count(key)==1,key
        template=template.replace(key,value)
    return template.encode('utf8')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('entries',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--cache',type=Path,help='Optional local cache of compressed reader data')
    args=ap.parse_args()
    if args.cache and args.cache.is_file():
        data=args.cache.read_bytes()
        stats=json.loads(Path(str(args.cache)+'.json').read_text())
    else:
        data,stats=pack(args.entries)
        print(json.dumps(stats,indent=2))
        if args.cache:
            args.cache.write_bytes(data)
            Path(str(args.cache)+'.json').write_text(json.dumps(stats,indent=2))
    edition=describe(stats)
    original=args.entries.parent.parent/'baseline'/'read_order.tsv'
    edition['blocked']=[row.split('\t')[1] for row in original.read_text().splitlines()[1:] if row.split('\t')[4]=='blocked']
    html=assemble(data,edition)
    args.output.write_bytes(html)
    print('Reader bytes',len(html),'SHA-256',digest(html))

