"""Apply contextual judgments to occurrences first, then project required edges.

Input is the exact distribution reviewed, indexed as in snapshot.cjs. Proposals
that would introduce a cycle must be reported. No depth- or reach-based sense
substitutions and no removal of a required input for the sake of acyclicity.
"""
import csv,json,sys,re
from collections import Counter,defaultdict
from pathlib import Path
from contexts import reading

work,out=map(Path,sys.argv[1:3])
initial=sys.argv[3:]==['--before-repairs']
assert len(sys.argv)==3 or initial
base=Path(__file__).resolve().parent
out.mkdir(parents=True,exist_ok=True)
labels=[];texts=[];links=[];depth=[];reach=[];groups=[];original=[];seeds=[];formulas=[]
for line in (work/'live.jsonl').open():
    l,n,p,g,t,d,s,f,ts,e,h,r=json.loads(line)
    labels.append(l);groups.append(g);texts.append(t);links.append(ts);original.append(d)
    depth.append(h);reach.append(r);seeds.append(s);formulas.append(bool(f))
idx={l:i for i,l in enumerate(labels)}
N=len(labels)
assert len(idx)==N==206941
reviews={}
for l,a,b,c,why in list(csv.reader((base/'assessment.tsv').open(),delimiter='\t'))[1:]:
    i=idx[l];key=(i,int(a),idx[b])
    assert key not in reviews and depth[i]<=3
    assert any(x==int(a) and idx[b] in refs for x,y,refs,k,m in links[i]),l
    if c not in ('?','GRAMMAR'):assert c in idx,c
    reviews[key]=(c,why)
assert len(reviews)==1020
followup={}
for l,a,b,c,why in list(csv.reader((base/'followup.tsv').open(),delimiter='\t'))[1:]:
    i=idx[l];key=(i,int(a),idx[b])
    assert key not in followup and key not in reviews
    assert any(x==int(a) and idx[b] in refs for x,y,refs,k,m in links[i]),l
    assert c in idx
    followup[key]=(c,why)
rewrites={idx[l]:e for e in json.loads((base/'clarify.json').read_text()) for l in e['labels']}
if not initial:
    for entry in json.loads((base/'repair.json').read_text()):
        for label in entry['labels']:
            assert idx[label] not in rewrites
            rewrites[idx[label]]=entry
todo=defaultdict(dict);pending=[];log=[]
def proposal(i,a,j,c,src,reason):
    assert (i,a,j) not in todo[i]
    assert c in idx or c in ('GRAMMAR','?','REMOVE'),c
    assert c!=labels[i],(labels[i],a,c)
    todo[i][i,a,j]=[c,src,reason]

# Special cases require resegmenting words and correcting two glosses
# that conflict with the existing formula in the same entry.
split={
 'arborvitae_s1':[(15,39,[(15,20,'asian_s2'),(21,24,'GRAMMAR'),(25,39,'north_american_s2')])],
 'paul_mccartney_s1':[(8,26,[(8,17,'rock_star_s1'),(18,21,'GRAMMAR'),(22,26,'bass_s9')])],
 'squadron_s2':[(3,17,[(3,12,'air_force_s1'),(13,17,'unit_s3')])],
 'genus_monilia_s1':[(81,96,[(81,89,'branched_s2'),(90,96,'chain_s9')])],
 'sea_level_s1':[(67,84,[(67,71,'high_tide_s1'),(72,75,'GRAMMAR'),(76,84,'low_tide_s1')])],
 'tristan_s1':[(1,12,[(1,12,'middle_ages_s1')])]
}
reword={'gram_s1':(17,'weight','mass','mass_s1'),'action_potential_s1':(36,'cell wall','cell membrane','cell_membrane_s1')}
special={
 ('distance_s5',25):'point_in_time_s1', ('area_s6',16):'two-dimensional_s1',
 ('entity_s1',81):'alive_s1', ('farther_s4',47):'REMOVE', ('well_s10',146):'REMOVE'
}
# Use the same judgement for an identical occurrence in another member
# of the same synset. Never project onto a different definition or homonym.
shared=defaultdict(set)
for (i,a,j),(c,why) in reviews.items():
    if i in rewrites or c not in idx or labels[i] in split:continue
    b=next(y for x,y,refs,k,m in links[i] if a==x and j in refs)
    shared[groups[i],texts[i],a,b,j].add(c)
for name in ('mccartney_s1','sir_james_paul_mccartney_s1'):
    split[name]=split['paul_mccartney_s1']
    special[name,73]='write_s6'
    special[name,114]='bear_s4'
split['tristram_s1']=split['tristan_s1']
for name in ('gm_s1','g_s1','gramme_s1'):reword[name]=reword['gram_s1']
def role(i,a,b):
    return 'active' if any(a<=x<b and set(refs).intersection(original[i]) for x,y,refs,k,m in links[i]) else 'lookup'
for i in sorted(range(N),key=lambda i:(depth[i],-reach[i],i)):
    l=labels[i];t=texts[i]
    if i in rewrites:continue
    for a,b,refs,k,m in links[i]:
        for j in refs:
            old=labels[j]
            if any(u<=a<v for u,v,_ in split.get(l,())):continue
            if l in reword and a==reword[l][0]:continue
            if (l,a) in special:
                proposal(i,a,j,special[l,a],'span','Align the occurrence with its local reading or omit a quoted self-reference.')
            elif (i,a,j) in reviews:
                c,reason=reviews[i,a,j]
                if c=='?' and j not in original[i]:
                    # Do not keep a misleading optional link to an unrelated sense.
                    pending.append([i,a,old,'?',reason,'withheld lookup'])
                    c='REMOVE'
                proposal(i,a,j,c,'context',reason)
            elif (i,a,j) in followup:
                c,why=followup[i,a,j]
                proposal(i,a,j,c,'followup',why)
            elif depth[i]>3 and len(match:=shared.get((groups[i],t,a,b,j),()))==1 and groups[idx[next(iter(match))]]!=groups[i]:
                proposal(i,a,j,next(iter(match)),'parallel','Identical wording, source meaning and position in the same synset.')
            elif m==2 and depth[i]>3:
                result=reading(old,t,a,b,l)
                if result and result[0]!=old and result[0]!=l:
                    proposal(i,a,j,result[0],'pattern',result[1])
for l in (*split,*reword):todo[idx[l]]
for i in rewrites:todo[i]
print('proposed',len(todo),sum(map(len,todo.values())),flush=True)
def revise(i):
    l=labels[i];t=texts[i];before=original[i];outspans=[];notes=[]
    if i in rewrites:
        assert before or seeds[i]
        # Formula inputs stay fixed, and the remaining terms are lookups.
        formula=formulas[i]
        entry=rewrites[i];t=entry['text'];after=[];at=0
        for lit,key in entry['spans']:
            j=idx[key]
            found=re.compile(r'(?<!\w)'+re.escape(lit)+r'(?!\w)').search(t,at)
            assert found,(l,lit)
            pos,at=found.span()
            assert j!=i and groups[j]!=groups[i]
            assert not (pos and t[pos-1].isalnum()) and not (at<len(t) and t[at].isalnum())
            outspans.append([pos,at,[j],0 if before and (not formula or j in before) else 1,12])
            if before and j not in after:after.append(j)
        if formula:
            assert set(before)<=set(after);after=before
        return [t,after,outspans]
    # Separate dependencies are independent of ordinary spans.
    positioned={j for a,b,refs,k,m in links[i] for j in refs if j in before}
    translated=defaultdict(list)
    for a,b,refs,k,m in links[i]:
        if any(u<=a<v for u,v,_ in split.get(l,())):
            for j in set(refs).intersection(before):
                newlabel={'rock_bass_s1':'bass_s9','rock_star_s1':'rock_star_s1'}.get(labels[j])
                if l=='tristram_s1':newlabel='middle_ages_s1'
                assert newlabel,(l,labels[j])
                if idx[newlabel] not in translated[j]:translated[j].append(idx[newlabel])
            continue
        if not refs:outspans.append([a,b,refs,k,m]);continue
        new=[];grammar=False;source=m
        for j in refs:
            action=todo[i].get((i,a,j))
            c=action[0] if action else labels[j]
            if c=='?':c=labels[j];source=14
            elif action:source=15 if action[1]=='pattern' else 12
            if c=='GRAMMAR':grammar=True;continue
            if c=='REMOVE':
                assert j not in before
                continue
            target=idx[c]
            if target not in new:new.append(target)
            if j in before and target not in translated[j]:translated[j].append(target)
        if new:outspans.append([a,b,new,0,source])
        elif grammar:outspans.append([a,b,[],3,3])
    after=[]
    for j in before:
        for target in translated[j] if j in positioned else [j]:
            if target not in after:after.append(target)
    for u,v,items in split.get(l,()):
        for a,b,c in items:outspans.append([a,b,[],3,3] if c=='GRAMMAR' else [a,b,[idx[c]],1,12])
    if l in reword:
        a,old,new,lab=reword[l]
        assert t[a:a+len(old)]==old
        t=t[:a]+new+t[a+len(old):]
        delta=len(new)-len(old)
        for span in outspans:
            if span[0]==a:
                for j in set(span[2]).intersection(before):
                    assert sum(j in x[2] for x in outspans)==1
                    after[after.index(j)]=idx[lab]
                span[1]+=delta;span[2]=[idx[lab]];span[4]=12
            elif span[0]>a:span[0]+=delta;span[1]+=delta
    last=0
    for span in sorted(outspans):
        a,b,refs,k,m=span
        assert last<=a<b<=len(t) and i not in refs,(l,span);last=b
        if refs:span[3]=0 if set(refs).intersection(after) else 1
    return [t,after,sorted(outspans)]
plan={i:revise(i) for i in todo}
deps=[plan[i][1] if i in plan else d for i,d in enumerate(original)]
# The graph being edited is a DAG. Find any new closed walk, expose it,
# and defer one implicated substitution. Never replace it with an unrelated sense.
sys.setrecursionlimit(10000)
def cycle():
    state=bytearray(N);stack=[]
    def step(i):
        if state[i]==1:return stack[stack.index(i):]+[i]
        if state[i]==2:return
        state[i]=1;stack.append(i)
        for j in deps[i]:
            if state[j]==2:continue
            found=step(j)
            if found:return found
        stack.pop();state[i]=2
    for i in range(N):
        if not state[i]:
            found=step(i)
            if found:return found

def hold(i,key,why):
    c,src,reason=todo[i][key]
    pending.append([i,key[1],labels[key[2]],c,reason,why])
    todo[i][key]=['?',src,reason]
    plan[i]=revise(i);deps[i]=plan[i][1]
for i in plan:
    if original[i] and not deps[i]:
        for key,val in list(todo[i].items()):
            if val[0]=='GRAMMAR' and key[2] in original[i]:
                hold(i,key,'would leave no word inputs')
witness=[]
while True:
    chain=cycle()
    if not chain:break
    ev=[]
    for i,j in zip(chain,chain[1:]):
        if j in original[i]:continue
        for key,val in todo[i].items():
            if val[0]==labels[j] and key[2] in original[i]:
                ev.append((int(val[1] in ('parallel','pattern')),depth[i],key))
    if not ev:raise ValueError([labels[j] for j in chain])
    _,_,key=max(ev)
    witness.append([labels[key[0]],str(key[1]),' -> '.join(labels[j] for j in chain)])
    hold(key[0],key,'cycle')
assert all(bool(deps[i])==bool(original[i]) for i in range(N))
def table(path,cols,rows):
    with path.open('w') as f:
        print(cols.replace(' ','\t'),file=f)
        for r in rows:print(*r,sep='\t',file=f)
for i,edits in todo.items():
    for (ii,a,j),(c,src,why) in edits.items():
        if c=='?':
            if not any(x[0]==i and x[1]==a and x[2]==labels[j] for x in pending):pending.append([i,a,labels[j],c,why,'uncertain'])
        else:log.append([i,a,labels[j],c,'active' if j in original[i] else 'lookup',src,why])
    for u,v,items in split.get(labels[i],()):
        log.append([i,u,texts[i][u:v],' '.join(k for a,b,k in items),role(i,u,v),'span','Resegment overlapping phrases.'])
    if labels[i] in reword:
        a,old,new,c=reword[labels[i]]
        log.append([i,a,old,c,role(i,a,a+len(old)),'span','Use '+new+' in accord with the formula.'])
    if i in rewrites:log.append([i,0,texts[i],plan[i][0],'active' if original[i] else 'lookup','reword','Replace a circular or mismatched gloss.'])
def ranked(log):
    for i,*rest in sorted(log,key=lambda v:(depth[v[0]],-reach[v[0]],v[0],v[1])):
        yield [depth[i],labels[i],*rest]
table(out/'changes.tsv','depth label offset from to role basis rationale',ranked(log))
table(out/'unresolved.tsv','depth label offset current proposed reason status',ranked(pending))
table(out/'cycles.tsv','label offset path',witness)
if not initial:(work/'plan.json').write_text(json.dumps(plan,separators=(',',':'),ensure_ascii=False))
print('edits',len(log),'entries',len(set(r[0] for r in log)),'impacted',len(plan),'open',len(pending),'witnesses',len(witness))
print(Counter((r[5],r[4])for r in log));print(Counter((r[-1])for r in pending))
print(Counter((r[2],r[3])for r in log if r[5]=='pattern').most_common(40))
