"""Check edits, graph, ordinal coverage and the standalone table against the packed bytes."""
from itertools import combinations
from pathlib import Path
import csv, gzip, json, struct, sys

work,table_folder=map(Path,sys.argv[1:3])
snapshot=sys.argv[3:]==['--audited']
base=Path(__file__).resolve().parent
with gzip.open(work/'data.gz','rb') as data:
    read=lambda: data.read(struct.unpack('<I',data.read(4))[0])
    info=json.loads(read())
    names=json.loads(read())
rows=[json.loads(line) for line in (work/'input.jsonl').open()]
labels=[r[0] for r in rows]
assert [r[1] for r in rows]==names
index={l:i for i,l in enumerate(labels)}
changes=[]
if not snapshot:
    changes=[r for f in ('pairs','self','resolve') for r in json.loads((base/(f+'.json')).read_text())]
    for record in changes:
        for label in record['labels']:
            row=rows[index[label]]
            assert all(word in record['text'] for word,k in record['spans'])
            if row[7]:
                assert record['formula']==row[7]['formula']
            row[4]=record['text']
            row[5]=[index[k] for word,k in record['spans']]
            row[6]=False

    # Reconstruct the intended graph from the edit tables, independently of
    # display alignment. Every edited edge and every index are checked below.
    with (base/'sense-review.tsv').open() as f:
        review=list(csv.DictReader(f, delimiter='\t'))
    assert len({r['label'] for r in review})==268
    for edit in review:
        row=rows[index[edit['label']]]
        old,new=index[edit['old']],index[edit['new']]
        row[5]=[new if j==old else j for j in row[5]]
    slots=set()
    with (base/'perfect.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            slots.add((rows[index[r['witness']]][4],int(r['offset'])))
    assert len(slots)==605
    for row in rows:
        if not row[8]:
            continue
        remove=set()
        keep=set()
        for a,b,refs,method,*_ in row[8]:
            if (row[4],a) in slots and method==2 and len(refs)==1 and rows[refs[0]][1:3]==['have','verb']:
                remove.add(refs[0])
            else:
                keep.update(refs)
        if remove:
            row[5]=[j for j in row[5] if j not in remove-keep]

plan=json.loads((work/'plan.json').read_text())
with (work/'live.jsonl').open() as stream:
    for i,line in enumerate(stream):
        old=json.loads(line)
        assert rows[i][:7]==old[:7],old[0]
        if str(i) in plan:
            text,inputs,spans=plan[str(i)]
            if snapshot:
                assert inputs and not rows[i][7]
                rows[i][6]=False
            else:
                assert bool(inputs)==bool(rows[i][5])
            assert len(set(inputs))==len(inputs)
            rows[i][4]=text
            rows[i][5]=inputs
assert i+1==len(rows)

if snapshot:
    assert info['illustrations']==json.loads((work/'illustrations.json').read_text())
    assert all(str(i) in plan for i in info['illustrations'])

def closure(i,adj):
    seen=set()
    todo=[i]
    while todo:
        for j in adj[todo.pop()]:
            if j not in seen:
                seen.add(j)
                todo.append(j)
    return seen

deps=[r[5] for r in rows]
rev=[[] for _ in rows]
for i,inputs in enumerate(deps):
    for j in inputs:
        rev[j].append(i)
for l in ('gamete_s1','free_radical_s1','dorsal_fin_s1','pectoral_fin_s1','valve_s5'):
    assert not closure(index[l],deps).intersection(index[k] for k in
        ['sock_s1','glove_s2','hosiery_s1','hose_s1','stocking_s1','tights_s1']),l
for record in changes:
    for label in record['labels']:
        i=index[label]
        assert all(rows[j][3]!=rows[i][3] for j in closure(i,deps))
# Decode the graph again from the actual distribution columns, including
# prerequisites that have no inline token. Check optional lookups separately.
def packed(data):
    v=shift=0
    for b in data:
        v |= (b&127)<<shift
        if b & 128:
            shift+=7
        else:
            yield v
            v=shift=0
    assert not shift
def first(seq):
    n=0
    for x in seq:
        if x:
            yield x-1
        else:
            yield n
            n+=1
with gzip.open(work/'data.gz','rb') as f:
    col=lambda: f.read(struct.unpack('<I',f.read(4))[0])
    for _ in range(4): col()
    gloss_ids=first(packed(col()))
    flags=col()
    glosses=json.loads(col())
    examples=json.loads(col())
    counts=packed(col())
    col(); col()
    code=packed(col())
    multi=iter(json.loads(col()))
    overrides=json.loads(col())
    col(); col()
    reuse=packed(col())
    col()
    reaches=list(packed(col()))
    assert not f.read(1)
inline=[]
for count in counts:
    targets={}
    for k in range(count):
        c=next(code)
        if c==1:
            targets.update(dict.fromkeys(t-1 for t in next(multi) if t>0))
        elif c and c%2==0:
            targets[c//2-1]=None
    inline.append(list(targets))
assert len(reaches)==len(labels)
for i,g in enumerate(gloss_ids):
    assert glosses[g]==rows[i][4],labels[i]
    if snapshot:
        assert bool(flags[i]&4)==bool(rows[i][6]),labels[i]
        assert examples.get(str(g),'')==rows[i][9],labels[i]
    assert overrides.get(str(i),inline[g])==deps[i],labels[i]
    assert next(reuse)==len({rows[u][3] for u in rev[i]}),labels[i]
for l in ['have_s2','sense_s1','sense_s2','sense_s3','sense_s4','sense_s5','organism_s1','water_s1','electricity_s1','unpaired_s1','body_s1','give_s2','good_s5']:
    i=index[l]
    assert reaches[i]==len(closure(i,rev)),l
print('Reconstructed every lexical input, gloss and direct reuse count.')
# Recount by forward derivation, independent of the rank-propagation pass.
terms=info['coverage']['terms']
assert set(i for i,d in enumerate(deps) if not d)=={i for i,*rest in terms}
assert terms==sorted(terms,key=lambda t:(-t[1],labels[t[0]]))
for i,down,direct,kind in terms:
    assert direct==len(rev[i])
    assert kind==(0 if rows[i][6] else 1 if rows[i][7] else 2)
    assert down==reaches[i]==len(closure(i,rev)),labels[i]
for mode in ['lexical','all']:
    left=list(map(len,deps))
    known=set()
    def grant(i):
        todo=[i]
        for k in todo:
            assert not left[k] and k not in known
            known.add(k)
            for j in rev[k]:
                left[j]-=1
                if not left[j]:
                    todo.append(j)
    for i,down,direct,kind in terms:
        if mode=='lexical' and kind:
            grant(i)
    counts=[len(known)]
    for i,down,direct,kind in terms:
        if mode=='all' or not kind:
            grant(i)
            counts.append(len(known))
    assert counts==info['coverage'][mode]
    assert len(known)==len(rows)
assert len(known)==206941
print('Every downstream count and coverage prefix passed.')
table_folder.mkdir(parents=True,exist_ok=True)
with (table_folder/'coverage.tsv').open('w') as out:
    out.write('rank\tsense\tdownstream\tdirect\tknown\tknown_percent\n')
    k=0
    for i,down,direct,kind in terms:
        if kind:
            continue
        k+=1
        n=info['coverage']['lexical'][k]
        out.write(f'{k}\t{labels[i]}\t{down}\t{direct}\t{n}\t{n*100/len(rows):.6f}\n')

def semantic_tests():
    # Test the four characterizations on three items of one kind and one of another.
    kind = {0,1,2}
    similar = [{0,1},{1,2}]
    units = [{0,1},{0,2},{0,1,2}]
    match = lambda p: p in units and any(p == {i,j} and i != j and {i,j} in similar
                                         for i in p for j in p)
    count = lambda p: len(p) == 2 and p <= kind
    assert match({0,1}) and count({0,1})
    assert count({1,2}) and not match({1,2})  # similar, but not a unit
    assert count({0,2}) and not match({0,2})  # unit, but not similar
    assert not count({1,3}) and not count({1,1}) and not match({0,1,2})
    M = [p for p in units if match(p)]
    for n in range(5):
        for group in combinations(range(4), n):
            A = set(group)
            paired = set().union(*(p for p in M if p <= A))
            unpaired = A - paired
            missing_mate = {x for x in A if any(p & A == {x} for p in M)}
            assert missing_mate <= unpaired
            assert missing_mate == {x for x in A if x < 2 and 1 - x not in A}
            assert unpaired - missing_mate == A & {2,3}
            assert paired == ({0,1} if {0,1} <= A else set())
            assert unpaired == {x for x in A if x > 1 or 1 - x not in A}
    print('Semantic cases passed, including all 16 presence sets.')

semantic_tests()
