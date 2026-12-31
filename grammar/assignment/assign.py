"""Apply usage rules in context, before inspecting the definition graph."""
import csv, gzip, io, json, sys, hashlib
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
G=HERE.parent
sys.path.insert(0,str(G))
from usage import classify

def read(path):
    op=gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='utf8',newline='') as f:
        yield from csv.DictReader(f,delimiter='\t')

def write(path,fields,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

def dump(path,d):
    path.write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')

def fingerprint(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main(src,out,edits=None):
    from determiners import choose as det
    from prepositions import choose as prep
    from remaining import choose as rest
    groups=dict.fromkeys('the a an and or'.split(),det)
    groups.update(dict.fromkeys('of in to with by for from on at into as'.split(),prep))
    out.mkdir(exist_ok=True,parents=True)
    priority={}
    for name in ('priority','exceptions'):
        if not (HERE/(name+'.tsv')).exists():
            continue
        for r in read(HERE/(name+'.tsv')):
            key=int(r['record']),int(r['start'])
            assert key not in priority
            priority[key]=r
    if edits:
        updated=set()
        for r in read(edits):
            key=int(r['record']),int(r['start'])
            assert key not in updated
            updated.add(key)
            if key in priority:
                assert r['context']==priority[key]['context'] and priority[key]['tier']=='tentative'
            priority[key]=r
    inv=defaultdict(list)
    for r in read(G/'senses.tsv'):
        inv[r['form']].append(r['id'])
    assert len(inv)==163
    kinds={w:t for w,t,n,in_scope in json.load((src/'forms.json').open()) if not in_scope}
    assert fingerprint(src/'reader.jsonl')=='808a61b543b8acb8cc63eae949181592f643dfdc44febdaf249936eacd239601'
    assert fingerprint(src/'occurrences.tsv')=='c7c4b7e684b737762d085da90d62efc0904afa29ef626126da07a4203603369f'
    archive=read(src/'occurrences.tsv')
    labels=[];pos=[]
    for line in (src/'reader.jsonl').open():
        k,p,*_=json.loads(line)
        labels.append(k);pos.append(p)
    seen=set();count=Counter();per=defaultdict(Counter);used=set()
    reasons=Counter();unassigned=[];outside=Counter()
    hits=Counter()
    with (out/'assignments.tsv.gz').open('wb') as f, gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='',compresslevel=5) as z, io.TextIOWrapper(z,encoding='utf8',newline='') as stream:
        w=csv.writer(stream,delimiter='\t',lineterminator='\n')
        w.writerow('record start end form old reading tier reason'.split())
        for line in (src/'reader.jsonl').open():
            k,p,rec,text,_,_,spans,status=json.loads(line)
            if rec in seen:continue
            seen.add(rec)
            for j,(a,b,refs,tag,_) in enumerate(spans):
                if tag!=3: continue
                form=text[a:b].lower()
                row=next(archive)
                assert (rec,k,a,b,form)==(int(row['record']),row['first_label'],int(row['start']),int(row['end']),row['form'])
                old=row['grammar_id']
                key=(rec,a)
                if key in priority:
                    item=priority.pop(key)
                    assert item['word']==form and item['context']==text[:a]+'['+text[a:b]+']'+text[b:]
                    reading,tier,why=item['reading'],item['tier'],item.get('source','editorial')
                elif form not in inv:
                    reading,tier,why='','outside',kinds[form]
                else:
                    ans=groups.get(form,rest)(text,spans,j,labels,pos,old)
                    reading,tier,why=ans or ('','open','no_fit')
                if form in inv:
                    assert (reading in inv[form] and tier in ('review','cue','tentative')) or (not reading and tier in ('open','mention','symbol','phrase','missing','other')), (k,form,text,reading,tier)
                    if reading:used.add(reading)
                    else:unassigned.append((rec,a,form,k,text[:a]+'['+text[a:b]+']'+text[b:],tier,why))
                    c=per[form];c['n']+=1;c[tier]+=1;c['old']+=int(bool(old));c['new']+=int(bool(reading));c['changed']+=int(bool(old) and reading!=old)
                    hits[rec]+=int(not reading)
                else:
                    assert not reading and tier=='outside'
                    outside[kinds[form]]+=1
                count[tier]+=1;reasons[(form,tier,why)]+=1
                w.writerow((rec,a,b,form,old,reading,tier,why))
    assert not priority and next(archive,None) is None
    assert sum(count.values())==491701 and count['outside']==19013
    keys=sorted(per,key=lambda x:(-per[x]['n'],x))
    write(out/'forms.tsv','form senses occurrences previous cue review tentative predicted no_prediction old_revised',
          [(a,len(inv[a]),c['n'],c['old'],c['cue'],c['review'],c['tentative'],c['new'],c['n']-c['new'],c['changed']) for a in keys for c in [per[a]]])
    write(out/'reasons.tsv','form tier reason frequency',[(*k,v) for k,v in sorted(reasons.items())])
    write(out/'unassigned.tsv','record start word entry context tier reason',unassigned)
    report=dict(total=sum(count.values()),listed=sum(c['n'] for c in per.values()),previous=sum(c['old'] for c in per.values()),
         proposed=sum(c['new'] for c in per.values()),changed=sum(c['changed'] for c in per.values()),used_readings=len(used),
         records_with_listed=len(hits),records_all_listed_predicted=sum(n==0 for n in hits.values()),
         counts=count,outside=outside,ledger_sha256=fingerprint(out/'assignments.tsv.gz'))
    dump(out/'summary.json',report)
    print(report,flush=True)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
