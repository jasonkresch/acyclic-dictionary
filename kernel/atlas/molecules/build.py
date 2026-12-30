"""Generate sense proposals for specific structures and ideal compositions."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / 'symbols.tsv').open(encoding='utf-8') as stream:
    Z = {symbol:int(z) for z,symbol in csv.reader(stream,delimiter='\t')}
SUB = str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')
ORDERS = {'-':1,'=':2,'#':3}
VALENCE = {'H':1,'C':4,'O':2,'N':3,'S':4,'[O+]':3,'[O-]':1,'[C-]':3}

def check(ok,msg):
    if not ok:
        raise ValueError(msg)

def counts(formula):
    parts = re.findall(r'([A-Z][a-z]?)([0-9]*)',formula)
    check(parts and ''.join(x+y for x,y in parts)==formula, formula)
    data=Counter()
    for symbol,n in parts:
        k=int(n or 1)
        check(k>0,formula)
        data[Z[symbol]]+=k
    return {str(z):data[z] for z in sorted(data)}

def expand(pattern):
    """Compile the tiny branch/ring notation in catalog.tsv to a full graph."""
    tokens=re.findall(r'\[[CO][+-]\]|[HCONS]|[()123=#-]',pattern)
    check(tokens and ''.join(tokens)==pattern,pattern)
    stack,ring,atoms,edges,text=[],{},[],[],[]
    used=Counter()
    seen=set()
    def bond(i,j,order):
        check(i!=j and (min(i,j),max(i,j)) not in seen,pattern)
        seen.add((min(i,j),max(i,j)))
        edges.append([i,j,order])
        used[i]+=order
        used[j]+=order
    last=0
    pending=None
    for t in tokens:
        if t in ORDERS:
            check(last and pending is None,pattern)
            pending=ORDERS[t]
        elif t=='(':
            check(last and pending is None,pattern)
            stack.append((last,len(atoms)))
            text.append('(')
        elif t==')':
            check(stack and pending is None,pattern)
            last,start=stack.pop()
            check(len(atoms)>start,pattern)
            text.append(')')
        elif t.isdigit():
            check(last and pending is None,pattern)
            if t in ring:
                bond(ring.pop(t),last,1)
            else:
                ring[t]=last
            text.append('¹²³'[int(t)-1])
        else:
            check(t in VALENCE,pattern)
            atoms.append(t)
            if last:
                k=pending or 1
                bond(last,len(atoms),k)
                text.append('–=≡'[k-1])
            last=len(atoms)
            text.append(last)
            pending=None
    check(not stack and not ring and pending is None,pattern)
    labels={}
    for i,token in enumerate(tuple(atoms),1):
        h=VALENCE[token]-used[i]
        check(h>=0 and (h==0 or token in ('C','N','O')),pattern)
        labels[i]=token.replace('+','⁺').replace('-','⁻')
        if h:
            labels[i]+='H'+(str(h).translate(SUB) if h>1 else '')
            for _ in range(h):
                atoms.append('H')
                bond(i,len(atoms),1)
    if labels[1] == 'OH':
        labels[1]='HO'
    charge=[a.count('+')-a.count('-') for a in atoms]
    check(sum(charge)==0,pattern)
    graph={'Z':[Z[t.strip('[]+-')] for t in atoms], 'q':charge, 'bonds':edges}
    return ''.join(labels.get(t,t) for t in text),graph

def rules():
    ruleset={}
    with (HERE/'catalog.tsv').open(encoding='utf-8') as stream:
        for r in csv.DictReader(stream,delimiter='\t'):
            c=r['concept']
            check(c not in ruleset,c)
            model=(r['kind']=='species')
            comp=counts(r['composition'])
            formula='Z = ('+', '.join(comp)+') ∧ n = ('+', '.join(map(str,comp.values()))+')'
            extra={}
            check(r['kind'] in {'species','example','unit','component'},c)
            if r['structure']!='.':
                condensed,graph=expand(r['structure'])
                check(Counter(map(str,graph['Z']))==Counter(comp),c+' '+str(graph))
                extra={'graph':graph,'condensed':condensed}
                formula+=' ∧ q = 0 ∧ G ≅ '+condensed
            else:
                check(not model,c)
                formula+='  ['+r['composition'].translate(SUB)+']'
            family={'species':'Molecular identity','example':'Molecular structure',
                    'unit':'Formula unit','component':'Material component'}[r['kind']]
            note=r['note']
            if model:
                note+=' Neutral species identity only. Bulk properties and uses are outside the graph.'
            ruleset[c]=dict(family=family,formula=formula,level='model' if model else 'partial',
                            modules=['identity','logic','sets','relations','arithmetic','order'],
                            anchors=['particle','matter'],counts=comp,note=note,**extra)
    return ruleset

def records(path):
    ruleset=rules()
    keys=set()
    out=[]
    with open(path,encoding='utf-8') as stream:
        for r in map(json.loads,stream):
            c=r['concept']
            if c in ruleset:
                keys.add(c)
                check(r['pos']=='noun',r['label'])
                out.append(dict(label=r['label'],**ruleset[c]))
    check(keys==ruleset.keys(),str(ruleset.keys()-keys))
    check(len({r['label'] for r in out})==len(out),'duplicate label')
    return sorted(out,key=lambda r:r['label'])

if __name__=='__main__':
    data=records(sys.argv[1])
    with open(sys.argv[2],'w',encoding='utf-8',newline='\n') as stream:
        for row in data:
            print(json.dumps(row,ensure_ascii=False),file=stream)
