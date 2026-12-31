"""Run Python 3 solve.py for diagnostics or solve.py [submission.jsonl ...] to apply edits."""
from collections import deque, Counter, defaultdict
import csv,json,re,sys

def load():
    global labels,index,G,N,H,subjects,bits,group,zero
    labels=[]; G=[]; H=[]; group=[]; starts=[]
    for ln in open('source.jsonl', encoding='utf8'):
        label,g,d,h,b,reach,grp,p=json.loads(ln)
        labels.append(label); G.append(d); H.append(h)
        if b: starts.append(label)
        group.append(grp)
    N=len(G); index={l:i for i,l in enumerate(labels)}
    zero={i for i,d in enumerate(G) if not d}
    subjects=[index[l.strip()] for l in open('subjects.txt',encoding='utf8')]
    bits={i:1<<j for j,i in enumerate(subjects)}
    assert len(labels)==len(index) and set(starts)==set(map(labels.__getitem__,subjects))
    assert all(H[i]>H[x] for i,d in enumerate(G) for x in d)

def rows(needed):
    return {i:json.loads(ln) for i,ln in enumerate(open('source.jsonl',encoding='utf8')) if i in needed}

def closure(order,starts):
    masks=[0]*N
    for i in order:
        m=starts.get(i,0)
        for x in G[i]: m|=masks[x]
        masks[i]=m
    return masks

def path(src,dst,allowed):
    if src==dst: return [src]
    q=deque([src]); prev={src:None}
    while q:
        x=q.popleft()
        for y in G[x]:
            if y in prev or (y!=dst and not allowed(y)):continue
            prev[y]=x
            if y==dst:
                p=[y]
                while prev[p[-1]]!=None: p.append(prev[p[-1]])
                return p[::-1]
            q.append(y)
    return []

def links(p,r):
    return list(dict.fromkeys(x for a,z,v,role,m in p if role==r for x in v))

def names(indices,sep=' '):
    return sep.join(labels[i] for i in indices)

def inspect():
    M=closure(sorted(range(N),key=H.__getitem__),bits)
    S=rows(bits); routes={}; needed=set(bits)
    for i in subjects:
        routes[i]=[[i]+path(x,i,lambda y:M[y]&bits[i]) for x in links(S[i][7],1) if M[x]&bits[i]]
        routes[i].sort(key=len)
        for p in routes[i]: needed.update(p)
    data=rows(needed)
    with open('diagnostic.tsv','w',encoding='utf8') as f,open('routes.tsv','w',encoding='utf8') as g:
        a=csv.writer(f,delimiter='\t',lineterminator='\n'); b=csv.writer(g,delimiter='\t',lineterminator='\n')
        a.writerow('rank label reach returns total shortest_edges shortest_route blocked original_reading preceding_definition'.split())
        b.writerow('rank label target edges route preceding_entry preceding_definition'.split())
        for k,i in enumerate(subjects,1):
            p=routes[i]; d=links(data[i][7],1)
            a.writerow([k,labels[i],data[i][5],len(p),len(d),len(p[0])-1 if p else '',names(p[0]) if p else '',names(t[1] for t in p),data[i][1],data[p[0][-2]][1] if p else ''])
            for t in p:b.writerow([k,labels[i],labels[t[1]],len(t)-1,names(t),labels[t[-2]],data[t[-2]][1]])
    print(Counter(len(p[0])-1 if p else None for p in routes.values()))
    print('maximum return count',max(map(len,routes.values())))
    print('all zero?',names(i for i in subjects if not routes[i]))

# Only grammatical fillers can be left outside an explicit reading.
grammar=set("""a an the of at by with under above in inside near into to onto on for off out from
through throughout up down within without across over along among around between beyond against
about below behind before after until during while than toward towards via per as like since except
if because although whereas whether so or and both also but either neither nor that this these
those which what when where whose who whom whereby how why it its itself they them their themselves
he she him her his we us our you your yourself oneself one's each another other others any some one
all no several many more most few much something anything someone somebody anyone such especially
be is was were am been being are can may might would must shall will could should do does did has
have had having two three four five six seven eight nine ten eleven twelve hundred thousand million
upon between before among during than after further into throughout while as whose""".split())
word=re.compile(r"\w+(?:['’]\w+)*")
tag=re.compile(r"\[\[([^\[\]|]+)\|([^\[\]|]+)\]\]")

def require(ok,msg):
    if not ok:raise ValueError(msg)

def missing(g,p,strict):
    gaps=[]
    for u,v in zip([0]+[r[1] for r in p],[r[0] for r in p]+[len(g)]):
        for w in word.finditer(g,u,v):
            if w.group()=='s' and w.start() and g[w.start()-1] in "'’":continue
            if strict or not (w.group().lower().replace('’',"'") in grammar or re.fullmatch(r'\d+(?:st|nd|rd|th)?',w.group())):
                gaps.append(w.group())
    return gaps

def parse(text,lookup):
    g=''; pos=0; p=[]
    for t in tag.finditer(text):
        surface,label=t.groups()
        require(surface.strip()==surface and word.search(surface),'invalid linked surface')
        g+=text[pos:t.start()]; pos=t.end()
        p.append([len(g),len(g)+len(surface),[lookup[label]],0,17]); g+=surface
    g+=text[pos:]
    require(not re.search(r'[\[\]|\r\n\t]',g),'malformed markup')
    require(bool(p),'missing lexical readings')
    gaps=missing(g,p,False)
    require(not gaps,'unlinked words: '+' '.join(gaps))
    for a,z in zip([0]+[r[1] for r in p],[r[0] for r in p]+[len(g)]):
        for t in word.finditer(g,a,z):
            p.append([t.start(),t.end(),[],3,3])
    return g,sorted(p)

def resolve_list(value):
    require(isinstance(value,list) and value,'expected a nonempty list')
    return [index[x] for x in value]

def compose(i,records,original):
    label,g,d,_,start,_,_,p=original
    require(i in bits or i not in zero,"fixed source root")
    edits=[]; add=[]; opt=set(); relink={}
    for record in records:
        require(set(record)<=set('label text optional extra add relink reason'.split()),'unknown field')
        require(record['reason'].strip(),'missing reason')
        keys=set(record)&{'text','optional','add','relink'}
        require(len(keys)==1,'need one action')
        k=keys.pop()
        require('extra' not in record or k=='text','extra needs text')
        if k=='text':edits.append(record)
        elif k=='relink':
            require(not start and not relink and isinstance(record[k],dict) and record[k], 'invalid relink')
            relink={index[a]:index[b] if b is not None else None for a,b in record[k].items()}
        elif k=='add':
            require(not start,'add requires a nonstart')
            add.extend(resolve_list(record[k]))
        else:
            require(not start,'cannot restore partial start reading')
            opt.update(resolve_list(record[k]))
    if relink:
        # Change a reviewed reading in place, preserving the exact words, offsets,
        # other senses, optional lookups and any nonverbal prerequisites.
        require(not (edits or opt or add),'conflicting relink')
        before=links(p,0)
        require(set(relink)<=set(before),'expected active reading absent')
        for span in p:
            a,z,refs,role,_=span
            if role or not set(refs).intersection(relink):continue
            targets=list(dict.fromkeys(relink.get(j,j) for j in refs))
            if None in targets:
                require(len(refs)==1 and g[a:z].lower()=='so' and labels[refs[0]]=='so_s1',
                        'only the reviewed grammatical so can be retagged')
                span[2:]=[[],3,3]
            else:
                span[2:]=[targets,0,17]
        d=links(p,0)+[x for x in d if x not in before]
    elif edits:
        require(len(set(x['text'] for x in edits))==1,'conflicting rewrites')
        # Preserve structural prerequisites not represented by any of the original spans.
        old=[x for x in d if x not in links(p,0)]
        g,p=parse(edits[0]['text'],index)
        d=links(p,0)+old
        for edit in edits:
            if 'extra' in edit:add.extend(resolve_list(edit['extra']))
    elif start:
        gaps=missing(g,p,True)
        require(not gaps,'source gaps: '+' '.join(gaps))
        require(all((r==1 and v) or (r==3 and not v) for a,z,v,r,m in p),'incomplete original reading')
        d=links(p,1)
        p=[[a,z,v,0,17] if r==1 else [a,z,v,r,m] for a,z,v,r,m in p]
    elif opt:
        require(opt<=set(d) and opt<=set(links(p,0)),'optional requires active visible inputs')
        require(opt.isdisjoint(add),'optional conflicts with add')
        for a,z,v,r,m in p:
            if r==0 and opt.intersection(v):require(set(v)<=opt,'partial span demotion')
        d=[x for x in d if x not in opt]
        p=[[a,z,v,1,17] if r==0 and opt.intersection(v) else [a,z,v,r,m] for a,z,v,r,m in p]
    d=list(dict.fromkeys(d+add))
    require(d and links(p,0),'empty reading')
    require(set(links(p,0))<=set(d),'active link omitted')
    require(all(0<=a<z<=len(g) and (k==0 or p[k-1][1]<=a) for k,(a,z,*_) in enumerate(p)),'invalid spans')
    return [g,d,p]

def witness(d,origin):
    q=deque(dict.fromkeys(d)); prev=dict.fromkeys(d)
    while q:
        x=q.popleft()
        if group[x]==group[origin]:
            p=[x]
            while prev[p[-1]]!=None:p.append(prev[p[-1]])
            return names(p[::-1])
        for y in G[x]:
            if y not in prev:prev[y]=x;q.append(y)
    return ''

def order_graph():
    remaining=list(map(len,G)); rev=[[] for _ in G]
    for i,d in enumerate(G):
        for x in d:rev[x].append(i)
    order=[i for i,n in enumerate(remaining) if not n]
    depth=[0]*N
    for x in order:
        for i in rev[x]:
            depth[i]=max(depth[i],depth[x]+1)
            remaining[i]-=1
            if not remaining[i]:order.append(i)
    require(len(order)==N,'cycle in final graph')
    require(all(G[i] or i in zero for i in range(N)),'new start')
    return order,max(depth)

def choose(candidates,notes):
    def reject(i,msg):
        notes[i]['status']='rejected';notes[i]['detail']=msg
        del candidates[i]
    # Stage nonstart changes together. Restoring a rejected entry can reactivate
    # old paths, so repeat until none of the proposed edges returns to its sense.
    guards={}
    for i,(_,d,_) in candidates.items():
        if i in bits:continue
        guards[i]=d if notes[i]['action'] in ('text','relink') else [x for x in d if x not in G[i]]
        G[i]=d
    while True:
        changed=False
        for i in list(guards):
            w=witness(guards[i],i)
            if w:
                G[i]=original[i][2]; del guards[i]
                reject(i,'sense return: '+labels[i]+' '+w); changed=True
        if not changed:break
    # Bitsets track actual start dependencies plus all encountered synonyms
    # of any revised sense. Edges point from a gloss to its prerequisites.
    order,_=order_graph()
    protected={i:1<<(len(bits)+k) for k,i in enumerate([*subjects,*guards])}
    bygroup=defaultdict(int)
    for i,b in protected.items():bygroup[group[i]]|=b
    marks={i:bits.get(i,0)|bygroup[s] for i,s in enumerate(group) if s in bygroup}
    seen=closure(order,marks)
    def aggregate(d):
        m=0
        for x in d:m|=seen[x]
        return m
    dependencies={i:aggregate(d) for i,d in guards.items() if d}
    # Start order is supplied, highest reach first. Keep prior commitments and
    # update only the masks whose paths have just acquired new prerequisites.
    for i in subjects:
        if i not in candidates:continue
        d=candidates[i][1];m=aggregate(d)
        for k,v in dependencies.items():
            if m&bits.get(k,0):m|=v
        if m&protected[i]:
            reject(i,'sense return: '+labels[i]+' '+witness(d,i));continue
        bad=next((k for k,v in dependencies.items() if m&protected[k] and v&bits[i]),None)
        if bad!=None:
            reject(i,'would reopen sense return for '+labels[bad]+' via '+labels[i]+' '+witness(d,bad));continue
        for k,v in dependencies.items():
            if v&bits[i]:dependencies[k]|=m
        dependencies[i]=m
        G[i]=d
    _,depth=order_graph()
    for i,d in guards.items():assert not witness(d,i)
    for i in subjects:
        if i in candidates:assert not witness(G[i],i)
    return depth

def run(paths):
    global original,N
    submissions=defaultdict(list);unknown=[];supplement=[];added=[];reserved=set(index)
    for name in paths:
        for n,line in enumerate(open(name,encoding='utf8'),1):
            if not line.strip():continue
            try:
                record=json.loads(line)
                if 'name' in record:
                    l=record['label']; nme=record['name']
                    require(l.strip() and l not in reserved and nme.strip() and record['reason'].strip(),'invalid or duplicate supplement')
                    require(set(record)=={'label','name','text','reason'},'unexpected supplement fields')
                    text,spans=parse(record['text'],index)
                    supplement.append([l,nme,text,links(spans,0),spans])
                    reserved.add(l)
                    added.append(dict(label=l,status='accepted',action='new',records=[record]))
                    continue
                i=index[record['label']]
                submissions[i].append(record)
            except (KeyError,TypeError,ValueError,AttributeError) as e:
                unknown.append(dict(status='rejected',file=name,line=n,detail=str(e),record=line.strip()))
    for l,_,_,d,_ in supplement:
        index[l]=N; labels.append(l); G.append(d); group.append(-N-1); N+=1
    original=rows(set(submissions)|set(bits))
    notes={}; candidates={}
    for i in sorted(original):
        commands=submissions.get(i,[])
        hastext=any('text' in r for r in commands)
        superseded=[r for r in commands if hastext and 'optional' in r]
        commands=[r for r in commands if r not in superseded]
        action='text' if hastext else 'adjust' if commands else 'restore'
        if any('relink' in r for r in commands):action='relink'
        notes[i]=dict(label=labels[i],start=i in bits,action=action,
                      status='accepted',records=commands,superseded=superseded)
        try:
            candidates[i]=compose(i,commands,original[i])
        except (KeyError,TypeError,ValueError,AttributeError) as e:
            notes[i].update(status='rejected',detail=type(e).__name__+' '+str(e))
    depth=choose(candidates,notes)
    stats=dict(entries=N,supplements=len(supplement),accepted=len(candidates),starts_restored=sum(i in bits for i in candidates),
               starts_remaining=sum(not G[i] for i in subjects),max_depth=depth,unknown=len(unknown))
    with open('supplement.json','w',encoding='utf8') as f:json.dump(supplement,f,ensure_ascii=False,separators=(',',':'))
    with open('plan.json','w',encoding='utf8') as f:json.dump(candidates,f,ensure_ascii=False,separators=(',',':'))
    with open('log.json','w',encoding='utf8') as f:json.dump(dict(summary=stats,records=list(notes.values())+added+unknown),f,ensure_ascii=False,indent=2)
    print(stats)
    for n in unknown:print(n['file'],n['line'],n['detail'])
    for n in notes.values():
        if n['status']=='rejected' and n['records']:print(n['label'],n['detail'])

if __name__=='__main__':
    load()
    if len(sys.argv)>1:run(sys.argv[1:])
    else:inspect()
