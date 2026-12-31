"""Find one detachable example in an English gloss. Offsets are Unicode slices."""
import json
import re
import sys

MARK = re.compile(r'\b(such as|for example|for instance|as in|as when|as with|e\.\s?g\.)(?=[ ,)])', re.I)
CLOSE = re.compile(r'\b(?:a|an|the|of|at|about|by|in|for|to|from|with|without|on|into|upon|like|as|and|or|if|than|who|that|which|used|including|especially|having|using|being|are|is|be|between|within|usually|such|may|but|then|through|under|around|against|their|his|its|her)$', re.I)
GENERIC = set("""
a act acts all almost also an and another any anything are as at be between by can certain
condition different do during each especially for forms from has have having he her him
his how in individuals into is it its itself kind many more much of off often on one only
or other our out over particular people person place process quality rather same several
she so some someone something state than that the their them there they thing this those
to type up used using usually various way when where which who whose with you your
""".split())

# Cores that lose an essential qualifier or remain too broad, or have
# a grammatical defect already in the source. Applies identically to synonyms.
WEAK = re.compile(
    r'\b(?:a relation between things or events|a pain that is felt|the result of developing|'
    r'the percentage of all rental units are|with one side be|the meaning of these words have|'
    r'a series of question put|a genus of tropical American plants have|execute and instrument|'
    r'a short message dedicating it|one of the small sacs|a family of herbaceous vines|'
    r'tall tufted perennial grasses|some particular purpose|some particular cause|'
    r'avoid responsibilities and duties|coach \(to|score a line on with|in an activity and indulge|'
    r'the highest leaders in an organization|a sound or television recording|'
    r'allowing you to pass satisfactorily|creates plans to be used in making|'
    r'a block of solid substance|call in an official matter|a posture or manner of sitting|'
    r'a genus of evergreen or deciduous shrubs|a hard protective sheath|'
    r'an instance of intense argument|a performer who reads without preparation|'
    r'the rapist is known to the victim|the rate at which words are produced|'
    r'an event that involves rising|decorate or cover lavishly|the time of life between youth|'
    r'the dry seedlike fruit|the person who plays the position of forward|an area where merchandise can be displayed|'
    r'only in terms of what He is not|enzymatic conversion reaction)\b', re.I)


def nominal_list(row, pos, start, body, tail):
    """Only accept a bare marker after a tagged noun before a simple list."""
    d, spans = row[4], row[8]
    head = [sp for sp in spans if sp[1] == start]
    def nominal(sp, allowed):
        return sp[3] == 0 and sp[2] and all(pos[i] in allowed for i in sp[2])
    if not head or not nominal(head[-1], {'noun'}):
        return False
    if not re.fullmatch(r"[a-zA-Z',; -]+\.?", tail) or len(tail.split()) > 12:
        return False
    if re.search(r"\b(?:that|which|when|where|as|such|than|those|used|to|is|are|using|other|especially|etc|\w+ing)\b",tail,re.I):
        return False
    pieces = []
    cursor = body
    for sp in spans:
        a,b,ids,role,method = sp
        if a < body:
            continue
        if d[cursor:a].strip(',; '):
            return False
        cursor = b
        if d[a:b].lower() in ('and','or','a','an','the'):
            continue
        if not nominal(sp, {'noun', 'adjective'}):
            return False
        pieces.append(sp)
    return bool(pieces) and nominal(pieces[-1], {'noun'}) and not d[cursor:].strip(' .')

def bounds(row, pos, m):
    d = row[4]
    term = m[1].lower().replace('e. g.', 'e.g.')
    left, right = d[:m.start()], d[m.end():]
    if left.endswith(' ('):
        j = d.find(')',m.end())
        if j<0 or right.startswith(')') or '(' in d[m.end():j]:
            return
        a,b = m.start()-2,j+1
        if d[b:] and d[b] not in ' ,;:.':
            return
        content = d[m.end():j].lstrip(' ,')
        context = 'parentheses'
    elif term == 'for example' and right.startswith(')'):
        a,b = left.rfind(' ('),m.end()+1
        if a < 0 or ')' in d[a:m.start()]:
            return
        content = d[a+2:m.start()].strip(', ')
        context = 'parentheses-final'
    else:
        content = right.lstrip(' ,')
        b = len(d)
        if not content or right.startswith(')') or re.search(r'[():]|\. [A-Z]',content):
            return
        if left.endswith((', ', '; ', ': ')):
            a = len(left)-2
            context = 'delimited'
            if ',' in content or ';' in content:
                # A single comma can close the example and resume the definition.
                # Only accept at least three enumerated nouns, all tagged.
                if term not in ('e.g.', 'such as') or content.count(',')+content.count(';') < 2:
                    return
                if not nominal_list(row,pos,a,len(d)-len(content),content):
                    return
                context = 'delimited-list'
            if term == 'for example' and d[a] != ';':
                return
        elif term in ('such as','e.g.') and left.endswith(' '):
            a = len(left)-1
            if not nominal_list(row,pos,a,len(d)-len(content),content):
                return
            context = 'noun-list'
        else:
            return
    if a<=0 or not d[a-1].isalnum() and d[a-1] not in ".)'":
        return
    if not re.search(r'[A-Za-z]',content) or CLOSE.search(content.rstrip('. ')) or content.lower().startswith(('with regard to ', 'regard to ')):
        return
    # Only one top-level adjunct. Distinguish examples from relative clauses.
    if d[:a].count('(')!=d[:a].count(')') or d[b:].count('(')!=d[b:].count(')'):
        return
    if re.match(r'(?:that (?:is|are|made|of)|are|is|follows?|would|can|those|should)\b',content,re.I):
        return
    return a,b,context,term

def candidate(row,pos):
    label,name,part,group,d,needed,supplied,notation,spans,usage = row
    marks = list(MARK.finditer(d))
    if len(marks)!=1:
        return
    bound = bounds(row,pos,marks[0])
    if not bound:
        return
    a,b,context,term = bound
    core = (d[:a]+d[b:]).strip()
    if any(x<k<y for x,y,*_ in spans for k in (a,b)):
        return
    kept = {i for x,y,ids,role,_ in spans if role==0 and (y<=a or x>=b) for i in ids}
    removed = {i for x,y,ids,role,_ in spans if role==0 and a<=x and y<=b for i in ids}
    if not kept.intersection(needed) or not removed:
        return
    # Require independent descriptive material, ignoring initial domain labels.
    body = re.sub(r'^\([^()]*\)\s*','',core)
    words = re.findall("[a-z]+(?:[-'][a-z]+)*",body.lower())
    signal = set(words)-GENERIC
    weak_marker = term.startswith('as ')
    if len(words)<4 or len(signal)<3 or len(body)<21 or len(kept)<2:
        return
    if context == 'noun-list' and (len(signal)<4 or len(words)<6):
        return
    if weak_marker and context!='parentheses' and (len(words)<6 or len(signal)<4):
        return
    if CLOSE.search(body.rstrip('. ')) or WEAK.search(body):
        return
    if re.search(r'[ ,;:]$| {2}| [.,;:]|[,;:]\s*[,;:]|\(\s*\)',core):
        return
    if weak_marker and re.search(r'\b(?:as if|as though|rather than|instead of|compared with|in contrast to|as opposed to)\b',d,re.I):
        return
    return dict(label=label, start=a, end=b, rule=context+'-'+term.replace(' ','-').replace('.',''))

def key(d):
    return d.strip().rstrip('.').lower()

def main(source,output):
    protected, pos, rows, owner = set(), [], [], {}
    with open(source,encoding='utf8') as stream:
        for line in stream:
            r=json.loads(line)[:10]
            pos.append(r[2])
            k=key(r[4])
            if owner.setdefault(k,r[3]) != r[3]:
                owner[k]=None
            if r[0] in ('hops_s1','beer_s1'):
                protected.add(r[3])
            if not r[6] and r[7] is None and MARK.search(r[4]):
                rows.append(r)
    candidates=[]
    for r in rows:
        if r[3] in protected:
            continue
        match=candidate(r,pos)
        if match:
            k=key(r[4][:match['start']]+r[4][match['end']:])
            if owner.setdefault(k,r[3]) != r[3]:
                owner[k]=None
            candidates.append((match,k,r[3]))
    result = [match for match,k,group in candidates if owner[k]==group]
    with open(output,'w',encoding='utf8') as f:
        json.dump(result,f,ensure_ascii=False,indent=1)
        f.write('\n')

if __name__=='__main__':
    main(*sys.argv[1:])
