"""Mechanical numeral syntax audit. No inference of a word sense from spelling."""
from fractions import Fraction
import re

BASE = r'[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
SHAPE = re.compile(fr'(?:{BASE}|\.\d+)(?:%|(?:st|nd|th|rd)|(?:/(?:\d{{1,3}}(?:,\d{{3}})+|\d+)(?:th)?)|(?:\^-?\d+))?')
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')

def digits(s):
    if len(s)==1:
        return ['|∅|','|{∅}|','1 + 1','2 + 1','3 + 1','4 + 1','5 + 1','6 + 1','7 + 1','8 + 1'][int(s)]
    terms=[]
    for i,a in reversed(list(enumerate(s[::-1]))):
        if a=='0': continue
        base = '10' + (str(i).translate(SUP) if i>1 else '')
        terms.append(a if not i else (base if a=='1' else a+'·'+base))
    assert sum(int(a)*10**i for i,a in enumerate(s[::-1]))==int(s)
    return ' + '.join(terms)

def literal(key):
    if not SHAPE.fullmatch(key):
        return None
    s=key.replace(',','')
    # These token shapes have specific observed exceptions to arithmetic.
    if key=='007':
        return ['notation','reference','–','An operative’s identifier. Removing the leading zeros would lose information.']
    if key=='9/11':
        return ['notation','time','–','The cited event is identified by a date. A numerical quotient would lose that reference.']
    if key in ('20/200','140/90','60/40','80/20'):
        why={'20/200':'A visual acuity notation needs the test convention.',
             '140/90':'The context names two ordered pressure measurements, each with units.',
             '60/40':'A ratio for the two named constituents requires a composition convention.',
             '80/20':'The numbers give the two constituents’ shares under a composition convention.'}
        return ['conditional','physical','⟨'+s.replace('/',', ')+'⟩',why[s]]
    if re.search(r'(st|nd|rd|th)$',s) and '/' not in s:
        k=int(s[:-2])
        suffix='th' if 10<=k%100<=20 else {1:'st',2:'nd',3:'rd'}.get(k%10,'th')
        assert s.endswith(suffix)
        return ['conditional','order',f'|{{y ∈ D ∣ y < x}}| = {k-1}',
                'For x in a specified strict linear order D, count predecessors from zero. The ordered collection must be identified.']
    if '^' in s:
        a,b=s.split('^')
        x=Fraction(a)**int(b)
        expression=a+b.translate(SUP)+' = '+str(x)
        note='Exact power of the stated base. A quantity expressed with this factor still needs its unit.'
    elif '/' in s:
        a,b=s.removesuffix('th').split('/')
        x=Fraction(a)/Fraction(b)
        expression=f'{b} · x = {a}'
        note='The fraction gives the solution x of this equation under a ratio reading. Its referent depends on context.'
    elif s.endswith('%'):
        x=Fraction(s[:-1])/100
        expression=f'{key} = {x}'
        note='Divide the stated percentage by one hundred. The population or base amount is external.'
    elif '.' in s:
        x=Fraction(s)
        den=10**len(s.split('.')[1])
        num=int(s.replace('.',''))
        assert x==Fraction(num,den)
        expression=f'{key} = {num}/{den}'
        note='Exact decimal place value. Measurement units, rounding and uncertainty require context.'
    else:
        x=Fraction(s)
        expression=key+' = '+('−('+digits(s[1:])+')' if s.startswith('-') else digits(s.lstrip('+')))
        note='Numerical value only. A calendar, unit, label or other convention can determine what the digits refer to.'
    assert x.denominator>0 and len(expression)>2
    return ['literal','number',expression,note]

if __name__=='__main__':
    import sys,json
    from collections import Counter
    data=json.load(open(sys.argv[1]))
    counts=Counter()
    for r in data['records']:
        v=literal(r[0])
        if v: counts[v[0]]+=1
    print(counts)
