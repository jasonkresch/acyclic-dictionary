"""Compare the published baseline with the rebuilt sense graph. No ranking inputs."""
from pathlib import Path
from collections import Counter
import gzip,json,struct,sys,csv

work,out=map(Path,sys.argv[1:])
plan=json.loads((work/'plan.json').read_text())
before=[];after=[];starts=[];oldreach=[];olddepth=[];names=[]
summary=Counter()
for i,row in enumerate((work/'live.jsonl').open()):
    l,n,p,g,t,d,s,f,ts,e,h,r=json.loads(row)
    text,inputs,spans=plan.get(str(i),(t,d,ts))
    names.append(l);before.append(d);after.append(inputs)
    oldreach.append(r);olddepth.append(h);starts.append(s)
    assert bool(d)==bool(inputs)
    summary['wording_changes']+=int(text!=t)
    summary['input_sets_changed']+=int(set(d)!=set(inputs))
    summary['edges_removed']+=len(set(d)-set(inputs))
    summary['edges_added']+=len(set(inputs)-set(d))
    summary['reviewed_wording_or_link_changes']+=int((text,inputs,spans)!=(t,d,ts))

# Last packed column contains the per-label downstream counts.
def decode(block):
    n=shift=0
    for b in block:
        n|=(b&127)<<shift
        if b<128:
            yield n
            n=shift=0
        else:shift+=7
    assert not shift

with gzip.open(work/'data.gz') as f:
    while header:=f.read(4):
        size,=struct.unpack('<I',header)
        block=f.read(size)
        assert len(block)==size
newreach=list(decode(block))
N=len(names)
assert len(newreach)==N
users=[[]for _ in names];oldusers=Counter()
queue=[];newdepth=[0]*N;remaining=list(map(len,after))
for i,(d,inputs) in enumerate(zip(before,after)):
    oldusers.update(d)
    for j in inputs:users[j].append(i)
    if not inputs:queue.append(i)
for i in queue:
    for j in users[i]:
        newdepth[j]=max(newdepth[j],1+newdepth[i])
        remaining[j]-=1
        if remaining[j]==0:queue.append(j)
assert len(queue)==N
for i in range(N):
    summary['depth_increased' if newdepth[i]>olddepth[i] else 'depth_decreased' if newdepth[i]<olddepth[i] else 'depth_unchanged']+=1
    summary['reach_changed']+=int(newreach[i]!=oldreach[i])
summary['depth_sum_before']=sum(olddepth)
summary['depth_sum_after']=sum(newdepth)
summary['longest_before']=max(olddepth)
summary['longest_after']=max(newdepth)
for key,deps in [('edges_before',before),('edges_after',after)]:summary[key]=sum(map(len,deps))
assert summary['edges_after']==summary['edges_before']+summary['edges_added']-summary['edges_removed']
(out/'impact.json').write_text(json.dumps(dict(summary),indent=2,sort_keys=True)+'\n')
with (out/'reach.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow('label english_start direct_before direct_after downstream_before downstream_after change'.split())
    ranked=sorted(range(N),key=lambda i:(-abs(newreach[i]-oldreach[i]),names[i]))
    for i in ranked:
        if newreach[i]!=oldreach[i] or oldusers[i]!=len(users[i]):
            w.writerow([names[i],int(starts[i]),oldusers[i],len(users[i]),oldreach[i],newreach[i],newreach[i]-oldreach[i]])
print(summary)
