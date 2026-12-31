"""Independently reconstruct paths, terminal coverage and grammar experiments."""
import json, csv, sys, gzip, struct
from pathlib import Path
from collections import Counter, deque
w,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
def read(name):return json.loads((w/name).read_text())
def save(path, obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def tsv(name, header, values):
    with (dest/name).open('w') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n')
        out.writerow(header)
        out.writerows(values)
with gzip.open(w/'data.gz','rb') as f:
    coverage=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))['coverage']
c=read('audit.json')
log=read('log.json')
plan={int(i):v for i,v in read('plan.json').items()}
assert len(plan)==len(c['changed'])==log['summary']['accepted']
subjects=(w/'subjects.txt').read_text().splitlines()
start=set(subjects)
term={i:k for i,_,_,k in coverage['terms']}
base=[i for i,k in term.items() if k==0]
grammar=[i for i,k in term.items() if k==2]
n=len(base)
assert n==c['starts'] and len(grammar)==31 and len(term)==n+83
glosses={}; index={}; labels=[]; users=[]; graph=[]; prior=[]; forms=set(); groups=[]
for i,line in enumerate((w/'input.jsonl').open()):
    label,name,pos,group,text,ds,s,model,spans,example,h,reach=json.loads(line)
    index[label]=i; labels.append(label); prior.append(h);users.append([]);groups.append(group)
    assert bool(s)==(label in start)
    if i in plan:
        text,ds,spans=plan[i]
        assert ds and not model
    assert (i in term)==(not ds)
    if i in term:assert term[i]==(0 if s else 1 if model else 2)
    if i in term or s or i in plan or i>=206941:glosses[i]=text
    for a,b,refs,k,m in spans:
        if k==3:forms.add(text[a:b].lower())
    graph.append(ds)
for i,ds in enumerate(graph):
    for j in ds:users[j].append(i)
N=len(graph)
assert len(index)==N==c['senses']
rank={i:k+1 for k,i in enumerate(base)}
bits={i:1<<k for k,i in enumerate(base+grammar)}
masks=[0]*N
depth=[0]*N
degree=list(map(len,graph))
queue=deque(term)
count=0
while queue:
    i=queue.popleft();count+=1
    masks[i]|=bits.get(i,0)
    for j in users[i]:
        masks[j]|=masks[i]
        depth[j]=max(depth[j],1+depth[i])
        degree[j]-=1
        if not degree[j]:queue.append(j)
assert count==N and not max(degree) and max(depth)==c['longest']
dist=Counter(masks)
def curve(hold):
    counts=[0]*(n+1)
    for m,f in dist.items():
        if not m&hold:counts[(m&((1<<n)-1)).bit_length()]+=f
    for k in range(1,n+1):counts[k]+=counts[k-1]
    return counts
assert curve(0)==coverage['lexical']
ranks=list(range(0,n,100))+[n]
all_grammar=sum(bits[i] for i in grammar)
tests={'published':0,'no_grammar_terminals':all_grammar}
for k in range(1,6):tests[f'top_{k}_only']=all_grammar^sum(bits[i] for i in grammar[:k])
for i in grammar:tests['without_'+labels[i]]=bits[i]
sensitivity={}
for scenario,hold in tests.items():
    row=curve(hold)
    sensitivity[scenario]=[row[k] for k in ranks]
tsv('grammar.tsv',['scenario']+ranks,([key]+vals for key,vals in sensitivity.items()))
tsv('coverage.tsv',['rank','label','downstream','direct','covered','fraction'],[[0,'model + grammar','-','-',coverage['lexical'][0],round(coverage['lexical'][0]/N,8)]]+[[rank[i],labels[i],reach,direct,coverage['lexical'][rank[i]],round(coverage['lexical'][rank[i]]/N,8)] for i,reach,direct,k in coverage['terms'] if k==0])
report={r['label']:r for r in log['records']}
diagnostic={r['label']:r for r in csv.DictReader((w/'diagnostic.tsv').open(),delimiter='\t')}
review=[];rows=[]
for k,label in enumerate(subjects,1):
    i=index[label]
    r=report[label];b=diagnostic[label]
    assert (i in plan)==(r['status']=='accepted')==bool(graph[i])
    reason=' '.join(a['reason'] for a in r['records']) or 'Restored all original word links.'
    if not graph[i]:
        reason=r['detail'].replace('ValueError source gaps: ', 'Missing a complete independent reading for ').replace('sense return: ', 'Return through a sense or synonym · ').replace('ValueError ', 'Review needed · ')
        if label in {'armagnac_s1','cognac_s1','chianti_s1','rioja_s1','moselle_s1'}:
            reason='The namesake region needs its own reading. A larger area would admit products of other origins.'
    route=b['shortest_route'] or '-'
    rows.append([k,label,b['reach'],route,'derived' if graph[i] else 'retained',depth[i],glosses[i],' '.join(labels[j] for j in graph[i]) or '-',reason])
    review.append([i,route,reason])
tsv('starts.tsv',['former_rank','label','former_reach','former_shortest_return','status','depth','reading','inputs','decision'],rows)
tsv('changes.tsv',['label','action','reading','inputs','rationale'],([labels[i],report[labels[i]]['action'],glosses[i],' '.join(labels[j] for j in graph[i]),' '.join(x['reason'] for x in report[labels[i]]['records']) or 'Restore all original word links.'] for i in sorted(set(plan)|set(range(206941,N)))))
stats={k:c[k] for k in ('senses','edges','starts','models','unlinked','longest','mean','thresholds')}
stats['old_senses']=206941
stats['changed']=len(plan)
stats['first_half_removed']=sum(index[l] in plan for l in subjects[:250])
stats['last_half_removed']=sum(index[l] in plan for l in subjects[250:])
stats['last_half_two_way']=sum(diagnostic[l]['shortest_edges']=='2' for l in subjects[250:])
stats['former_longest']=max(prior)
stats['former_mean']=sum(prior)/206941
stats['at_200']=coverage['lexical'][min(200,n)]
stats['at_200_original_labels']=sum((m&((1<<n)-1)).bit_length()<=200 for m in masks[:206941])
stats['old_at_200']=read('info.json')['coverage']['lexical'][min(200,n)]
stats['retained_tail']=[label for label in subjects[250:] if index[label] not in plan]
stats['reinstated_without_rewording']=sum(report[l]['action']=='restore' and index[l] in plan for l in subjects)
stats['individually_rewritten_starts']=500-n-stats['reinstated_without_rewording']
stats['supplement_labels']=labels[206941:]
stats['grammar_forms']=len(forms)
stats['same_or_shorter']=sum(h<=prior[i] for i,h in enumerate(depth[:206941]))
stats['longer']=206941-stats['same_or_shorter']
stats['new_zero_input_senses']=sum(not ds and h>0 for ds,h in zip(graph,prior))
assert stats['new_zero_input_senses']==0
stats['selected']={l:[prior[index[l]],depth[index[l]],[labels[j] for j in graph[index[l]]]] for l in ['sage_s3','rosinweed_s2','france_s1','europe_s1','country_s1','continent_s1'] if l in index}
summary={'terms':{i:[labels[i],glosses[i]] for i in term},'forms':sorted(forms),'ranks':ranks,'summary':sensitivity,'review':review,'extras':list(range(206941,N))}
places=[]
rows=list(csv.DictReader((Path(__file__).parent/'countries.tsv').open(),delimiter='\t'))
assert len(rows)==202 and len({r['label'] for r in rows})==202
assert len({r['code'] for r in rows if r['scope']=='UN member'})==193
geo=Counter()
missing=[]
for r in rows:
    j=index[r['category']]
    i=index[r['label']]
    places.append([i,r['name'],j])
    for l in [r['label']]+list(filter(None,r['source_group_aliases_including_former_names'].split(', '))):
        u=index[l]
        if j not in graph[u]:missing.append([l,labels[j]])
        geo[r['category']]+=1
print('Geography',geo,'missing',missing[:15])
assert not missing and geo['country_s1']==521
summary['places']=sorted(places,key=lambda a:a[1])
stats['direct_geography_links']=geo
save(w/'eval.json',summary)
save(dest/'summary.json',stats)
print(json.dumps(stats)[:900])
