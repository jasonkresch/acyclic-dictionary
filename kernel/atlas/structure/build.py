"""Emit annotations for reviewed WordNet concepts. No network or packages needed."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = dict(zip('ilpsraocg', 'identity logic predicates sets relations arithmetic order analysis geometry'.split()))
LEVELS = {'D':'derived','P':'primitive','M':'model','X':'partial'}

def rules():
    result = {}

    def put(keys, family, formula, note, modules, level='D', anchors='', **extra):
        for key in keys.split():
            if key in result:
                raise ValueError('Repeated concept ' + key)
            result[key] = dict(family=family, formula=formula, level=LEVELS[level],
                               modules=[v for k,v in MODULES.items() if k in modules],
                               anchors=anchors.split(), note=note, **extra)
        if not set(modules) <= MODULES.keys():
            raise ValueError(modules)

    with (HERE/'elements.tsv').open(encoding='utf-8') as f:
        for e in csv.DictReader(f,delimiter='\t'):
            if e['concept']:
                z = int(e['Z'])
                note = (f"IUPAC {e['name']} ({e['symbol']}). P(a) is the set of protons in atom a’s nucleus. "
                        "The count identifies the species across isotopes. It omits bulk properties, uses and history.")
                if z in {99,101,104,105}:
                    note += ' Some source aliases differ from current IUPAC designations.'
                if z >= 112:
                    note += " The source uses temporary designations."
                put(e['concept'],'Element identity',f'{{a ∈ A ∣ |P(a)| = {z}}}',note,'ilsra','M','particle',Z=z)

    def chem(keys, formula, note, level='X'):
        put(keys,'Atomic number',formula,note,'ilsrao',level,'particle')
    chem('n13598715','a ↦ |P(a)|','P(a) contains the protons in the nucleus of atom a. Ionization changes electron count independently.','M')
    chem('n14622893','Eₖ = {a ∈ A ∣ |P(a)| = k},  Eₖ ≠ ∅','Species of atoms with k nuclear protons. The substance reading and historical totals require additional claims.')
    chem('a02873557','|P(a)| > 92','a is any atom of the element. P(a) collects nuclear protons. Uranium fails the strict bound.','M')
    chem('n14624191','|P(a)| > 92','Identifies species beyond uranium by nuclear proton count. Radioactivity is a separate claim.')
    chem('n14627373','|P(a)| > 103','Nuclear proton count for the species. A production history cannot be read off the inequality.')
    for lo,hi,item,series in [(57,71,'n14624743','n14625297'),(89,103,'n14584110','n14625110')]:
        chem(item,f'{lo} ≤ |P(a)| ≤ {hi}','For an atom a, use this synset’s inclusive range of nuclear proton counts. Broader class names and reported properties require care.')
        chem(series,f'(Eₖ) for k = {lo}, …, {hi}','Ordered species by nuclear proton count, inclusive. Identifies membership only. Similarities or decay properties require evidence.')
    chem('n14624369 n14624659','|P(a)| ∈ {2, 10, 18, 36, 54, 86}','Traditional six by nuclear proton count. Group 18 also includes Z = 118. The formula implies neither gas phase nor universal inertness.')
    chem('n08267446','(Eₖ) for k = 1, …, 118','Modern species in order of nuclear proton count. Column groupings, periodicity and visual layout remain unspecified.')

    with (HERE/'numbers.tsv').open(encoding='utf-8') as f:
        for key,kind,value in csv.reader(f,delimiter='\t'):
            if kind=='share':
                p,q=value.split('/')
                put(key,'Fractional share',f'y = ({p}/{q})·x',f'For a divisible total x, y combines {p} of {q} equal shares.' + (' Uses the short scale.' if int(q) >= 10**9 else ''),'ia')
                continue
            n=int(value)
            if kind=='rank':
                put(key,'Ordinal position',f'x ∈ S ∧ |{{y ∈ S ∣ y ≺ x}}| = {n-1}',
                    f'Position {n} in a strict linear order of occurrences. Counting starts at one and ≺ means earlier in the order.','ilsrao')
            elif kind=='count':
                put(key,'Cardinal quantity',f'|S| = {n}', 'S is the finite set of counted occurrences. Repeated values at different positions count separately.','isa')
            else:
                if n<2:
                    expr=['|∅|','|{∅}|'][n]
                elif n>=1000 and str(n).rstrip('0')=='1':
                    expr=f'10^{len(value)-1}'
                elif n==144:
                    expr='12·12'
                elif n==1728:
                    expr='12·12·12'
                else:
                    expr=f'{n-1} + 1'
                note=f'Cardinal value {n} in this sense. A spelling can denote the value without being standard numeral notation.'
                put(key,'Cardinal value',expr,note,'sa' if n<2 else 'a','X' if n in (1,2) else 'D')

    for key,n in zip('n13741512 n13741603 n13741698 n13741797 n13741903'.split(),[2,8,10,12,16]):
        put(key,'Digit value',f'd ∈ ℤ ∧ 0 ≤ d < {n}',f'Allowed digit values in base {n}. The glyphs may vary.','ilsao')
    for key,n in zip('a02215567 a02216985 a02218547 a02219287 a02219660 a02219770 a02219876 a02219988 a02220099 a02220207'.split(), range(1,11)):
        put(key,'Component count',f'|C| = {n}','C is the given set of distinct component occurrences. Does not select the decomposition of an object.','isa','X')

    for j,key in enumerate('n13879320 n13879126 n13882201 n13882276 n13882487 n13882563 n13882639 n13882713 n13882804 n13882883'.split(),3):
        put(key,'Polygon',f'|V| = {j}',f'V lists the vertices of a simple plane polygon in cyclic order. Require {j} genuine corners, excluding redundant collinear markers.','isag')
    for j,key in zip([4,5,6,8,10,12,20],'n13915113 n13915209 n13915305 n13915594 n13915690 n13915784 n13915883'.split()):
        put(key,'Polyhedron',f'|F| = {j}',f'F is the set of maximal planar faces of a closed polyhedron. A triangulation of its faces does not change this count.','isag')
    for key,fcount,sides,valence in [('n13916603',4,3,3),('n13916721',6,4,3),('n13917214',8,3,4),('n13917094',12,5,3),('n13917334',20,3,5)]:
        put(key,'Regular solid',f'|F| = {fcount} ∧ ∀f ∈ F, f ≅ R({sides},s) ∧ ∀v ∈ V, deg(v) = {valence}',
            f'Convex polyhedron with vertices V and faces F. Each face matches the same regular {sides}-gon of side s. Exactly {valence} edges meet at each vertex.','ilsrag')

    for row in (HERE/'math.txt').read_text(encoding='utf-8').splitlines():
        if row.startswith('# '):
            family=row[2:]
        elif row:
            spec,formula,note=row.split(' ~ ')
            level,modules,keys=spec.split(' ',2)
            put(keys,family,formula,note,modules,level)
    return result

def records(source):
    mapping=rules()
    covered=set()
    out=[]
    with open(source,encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line)
            concept=row['concept']
            if concept in mapping:
                covered.add(concept)
                out.append(dict(label=row['label'],**mapping[concept]))
    if covered!=mapping.keys():
        raise ValueError('Missing reviewed concepts '+str(sorted(mapping.keys()-covered)))
    out.sort(key=lambda r:r['label'])
    if len(out)!=len(set(r['label'] for r in out)):
        raise ValueError('Repeated labels')
    return out

if __name__=='__main__':
    data=records(sys.argv[1])
    with open(sys.argv[2],'w',encoding='utf-8',newline='\n') as out:
        for r in data:
            print(json.dumps(r,ensure_ascii=False,sort_keys=True),file=out)
