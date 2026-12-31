"""Join submitted judgments by stable sense label or by exact tagged form ID."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from literals import literal

here=Path(__file__).resolve().parent
work,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True, parents=True)
data=json.loads((work/'inventory.json').read_text())
impact=json.loads((work/'impact.json').read_text())
domains=set('logic number order space time relation language physical experience social reference other'.split())

def read(name):
    lines=(here/(name+'.tsv')).read_text().splitlines()
    values={}
    for s in lines[1:]:
        key,*row=s.split('\t')
        assert key not in values and all(row) and len(row)==len(lines[0].split('\t'))-1, (key,s)
        values[key]=row
    return values

def tsv(name,header,rows):
    with (out/(name+'.tsv')).open('w') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)

def unpack(row):
    s,d,f,r=row
    assert d in domains and len(r)>10,row
    if f in ('-','–','—'): f=''
    if s in ('exact','formal','anchored','conditional','partial','literal'): assert f,row
    return s,d,f,r

primary=read('senses')
review=read('checks')
formdata=read('forms')
assert len(primary)==531 and len(review)==89 and set(review)<=set(primary)
assert {k for k,row in primary.items() if row[0]=='exact'}<=set(review)
assert len(formdata)==980
summary={}
payload={'summary':impact['summary'],'senses':[],'forms':[]}
for title,group in [('starts','starts'),('grammar-inputs','zero')]:
    rows=[]
    counts=Counter()
    domains_by_status=defaultdict(Counter)
    for l,pos,text,reach,*_ in data[group]:
        m=impact['terms'][l]
        assert reach==m['reach']
        s,d,f,r=unpack(primary[l])
        assert s in ('exact','anchored','partial','outside')
        verdict,f2,r2=review.get(l,['','',''])
        if verdict:
            assert verdict in ('exact','disputed','incomplete'),(l,verdict)
            # Full credit requires two independent affirmative readings.
            if (s=='exact')!=(verdict=='exact'):
                s='disputed'
                if not f and f2 not in ('-','–','—'): f=f2
                r+=' Second review — '+r2
        counts[s]+=1
        domains_by_status[d][s]+=1
        rows.append([l,pos,m['group'],text,s,d,f,r,m['direct'],reach,' '.join(m['top']),primary[l][0],verdict or '-'])
        payload['senses'].append([l,s,d,f,r])
    rows.sort(key=lambda a:-a[9])
    tsv(title,'label pos synonym_group gloss status domain formula reason direct_users downstream top_direct_users_by_reach initial_screen second_screen',rows)
    summary[title]=dict(labels=len(rows),distinct_glosses=len({x[3] for x in rows}),groups=len({x[2] for x in rows}),
                        status=counts,domains=domains_by_status,no_dependents=sum(x[8]==0 for x in rows))

scope=read('scope')
assert set(scope)=={str(i) for i in range(100)}
verdicts=Counter()
scope_rows=[]
payload['scope']={}
for i in range(100):
    verdict,formula,reason=scope[str(i)]
    assert verdict in ('stable','mixed','grammatical','external','unclear')
    if formula in ('-','—','–'):formula=''
    assert bool(formula)==(verdict=='stable')
    entry=data['records'][i]
    verdicts[verdict]+=1
    scope_rows.append([i,entry[0],entry[3],verdict,formula,reason])
    payload['scope'][i]=[verdict,formula,reason]
tsv('scope-check','id form stored_spans verdict formula reason',scope_rows)
summary['scope-check']=dict(forms=100,contexts=1200,tags=sum(row[2] for row in scope_rows),counts=verdicts)
forms=[]
counts,spans,expanded=Counter(),Counter(),Counter()
sample_size=0
for i,rec in enumerate(data['records']):
    key,variants,old,raw,stored,exp,labels,active,english,prior,samples=rec
    by_case=data['count'][i]
    assert sum(by_case.values())==raw and set(by_case)==set(variants)
    mechanical=literal(key)
    assert (mechanical is None)==(str(i) in formdata)
    status,domain,formula,note=unpack(mechanical or formdata[str(i)])
    if not mechanical:
        sample_size+=len(samples[:4])
    assert status in ('formal','conditional','grammar','lexical','notation','uncertain','literal')
    counts[status]+=1
    spans[status]+=raw
    expanded[status]+=exp
    payload['forms'].append([i,key,status,domain,formula,note])
    forms.append([i,key,' | '.join(f'{k} × {v}' for k,v in by_case.items()),raw,stored,exp,labels,active,status,domain,formula,note,
                  'syntax' if mechanical else 'sample',' '.join(s[0] for s in samples[:4])])
tsv('grammar-forms','id key spellings_and_counts stored_spans gloss_records expanded_spans sense_labels active_labels status domain formula reason review_basis example_labels',forms)
assert len(forms)==2495 and sum(spans.values())==490928 and sum(expanded.values())==843893
summary['grammar-forms']=dict(forms=len(forms),spellings=sum(map(len,data['count'])),stored_tags=sum(spans.values()),expanded_tags=sum(expanded.values()),counts=counts,stored_by_status=spans,expanded_by_status=expanded,sample_windows=sample_size)
summary['coverage']=impact['summary']
(work/'payload.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')))
(out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
curves=impact['curves']
tsv('sensitivity','english_starts '+' '.join(curves), ([i]+[v[i] for v in curves.values()] for i in range(501)))
for k,v in summary.items():
    if k!='coverage':print(k,v.get('status',v.get('counts')),v.get('stored_by_status',''))
