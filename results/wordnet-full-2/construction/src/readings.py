"""Produce one candidate definition per source synset and a concordance of choices."""
from lexicon import *
import math,json
from repairs import resolve_units
syntax=set('CC DT EX IN MD PDT POS PRP PRP$ RP TO WDT WP WP$ WRB'.split())
closed=set("""a an the and or but than of with for in on toward to as that by between both all another if into its his her him their which who whose what where from during any each upon so at without oneself one’s one's though it you this such those these some through until after while throughout over yet per especially""".split())
be=set('is was were been are be being am'.split())
def convention(token,pos,typ,tag,cue,nextpos):
    if typ=='punc' or not re.search(r'\w',token):return 'punctuation'
    if typ in ('num','year','time','curr','math','symb','chem') or re.fullmatch('[0-9,.]+',token):return 'literal'
    if re.fullmatch(r"(?:[0-9]+(?:[:/.-][0-9]+)*(?:th|'?s)?|[a-z]+/sec(?:/sec)?|/./)",token):return 'notation'
    if token in ("else","else's","one's","your","his","her","e.g"):return 'closed'
    if token in ('pre','-teen','-ing','-kin','-let'):return 'affix'
    if tag=='man' and token in ('such','due','all','order'):return 'connective'
    if pos in syntax:return 'syntax'
    if tag=='ignore' and (token in closed or pos=='CD' or not cue or '%' not in cue):return 'closed'
    if tag=='ignore' and token in 'order means virtue respect charge accordance regard spite stead favor behalf lieu addition return terms purpose front relation reason view reference case event behalf'.split():return 'connective'
    if token in be and 'be%2' in cue and pos.startswith('VB') and nextpos in ('VBN','VBG'):return 'auxiliary'
    return ''
def untagged(L,cue,surface,pos):
    stems=[norm(q.lower()) for q in cue.split('|') if q]
    pp=POS.get(pos[:2])
    cand=[k for q in stems for k in L.bypos.get(q,())]
    same=[k for k in cand if stem(k)[-1]==pp]
    if same: return same
    if cand:return cand
    if '_' not in cue and '|' in cue:
        variants=[k for q in stems for k in L.bylemma.get(q,())]
        if variants:return variants
    if '_' in cue:
        return [k for q in stems for k in L.bylemma.get(q.split('%')[0],())]
    return list(L.bylemma.get(surface.lower().replace(' ','_'),()))
def choose(L,sid,ks,context,word):
    """Contextual ranking over admissible candidates. All such choices stay provisional."""
    if len(ks)==1:return ks[0],'unique'
    related=L.near.get(sid,())
    hyper=L.hyper.get(sid,())
    parents={z for s in hyper for z in L.hyper.get(s,())}
    def score(k):
        s=L.sid[k]
        v=12*(s in hyper)+6*(s in parents)+4*(s in related)
        v+=min(5,len(L.bag[s] & context)*1.45)
        v+=1.4*(L.domain[s]==L.domain[sid])
        v+=0.6*math.log1p(L.freq[k])+1.2/L.snum[k]
        if word.lower() in be and stem(k)=='be%2' and L.snum[k]==1:v+=4
        return v,-L.snum[k],k
    best=max(ks,key=score);s=L.sid[best]
    return best,('hypernym' if s in hyper else 'context' if s in related or s in parents or (L.bag[s]&context) else 'prior')
unit_alias={
    'known_as%3':'know%2:31:00::','provided_with%3':'provide%2:40:00::',
    'brought_about%3':'bring_about%2:36:03::','held_dear%3':'hold_dear%2:37:00::',
    'speeded_up%3':'speed_up%2:30:01::','recoils_on':'recoil%2:41:00::',
    'light_years':'light_year%1:23:00::','title_bars':'title_bar%1:10:00::',
    'zinc_sulphide':'zinc_sulfide%1:27:00::','lose_sight':'lose_sight_of%2:39:00::'}
def annotate(L,sid,words,groups):
    definition,examples,spans,miss=aligned(L.text[sid],words)
    tokens=[]; units={};ctx=terms(definition)
    for a,b,i in spans:
        raw=definition[a:b];lower=raw.lower()
        if i is None:
            method='unresolved' if re.search('[a-zA-Z0-9]',raw) else 'punctuation'
            tokens.append(dict(a=a,b=b,text=raw,pos='',method=method,refs=[],rule='alignment-gap'))
            continue
        _,block,_,pos,typ,tag,cue,tags,gs,tid=words[i]
        t=dict(a=a,b=b,text=raw,pos=pos,refs=[],source=tid)
        if block!='def':t['section']=block
        if typ:t['type']=typ
        # Some proposed XML collocations have neither a tag nor a matching
        # compound. Keep their boundaries and read compositional parts separately.
        if gs:
            intact=[]
            for g in gs.split(','):
                status,lem,keys=groups[g]
                if keys or untagged(L,lem,raw,pos) or lem in unit_alias or lem in ('that_is','test_the_waters','on_your_own'):
                    intact.append(g)
                else:
                    t.setdefault('component_of',[]).append([g,lem])
            gs=','.join(intact)
        if gs:t['groups']=gs.split(',')
        methods=[]; rules=[]
        for group in (gs.split(',') if gs else [None]):
            ukey=group or tid
            if ukey not in units:
                status,lem,keys=groups[group] if group else (tag,cue,tags)
                keys0=[L.key[norm(k)] for k in keys if norm(k) in L.key]
                note=None;key=None
                if len(keys0)==1 and len(keys)==1:
                    key=keys0[0]; method=dict(man='manual',auto='auto')[status]
                    rule='source'
                elif not keys0 and group and lem in unit_alias:
                    key=unit_alias[lem];rule='unit-alias';method='inferred'
                elif not keys0 and (sid=='a02667741' and raw.isupper() or sid in ('n06318722','n06380603','v00860482','a01156925') and lower in ('can','will','aabba','brava','sh')):
                    rule='mention';method='grammar'
                else:
                    rule=convention(lower,pos,typ,tag,cue,words[i+1][3] if i+1<len(words) else '') if not (group or keys0) else ''
                    if rule:method='punctuation' if rule=='punctuation' else 'grammar'
                    else:
                        ks=keys0 or untagged(L,lem,raw,pos)
                        if ks:
                            avoid={w for s in lem.split('|') for w in s.split('%')[0].split('_')}
                            key,rule=choose(L,sid,ks,ctx-avoid-{lower},raw)
                            method='inferred'
                            if keys0:rule='alternatives-'+rule
                            note=[L.id[k] for k in ks] if len(ks)>1 else None
                        else:method='unresolved';rule='no-match'
                if keys and not keys0:rule='ignored-'+rule
                units[ukey]=(key,method,rule,note)
            key,method,rule,note=units[ukey]
            if key:t['refs'].append(L.id[key])
            if note:t.setdefault('options',{})[ukey]=note
            methods.append(method);rules.append(rule)
        t['method']=methods[0] if len(set(methods))==1 else 'mixed'
        t['rule']=('component-' if t.get('component_of') else '')+'|'.join(rules)
        if 'unresolved' in methods:t['open']=True
        if 'grammar' in methods:t['grammar']='g.'+pos+'.'+lower
        tokens.append(t)
    record=dict(definition=definition,examples=examples,tokens=tokens,
                links=list(dict.fromkeys(k for t in tokens for k in t['refs'])),
                unresolved=sum(t['method']=='unresolved' or bool(t.get('open')) for t in tokens))
    skipped=[words[i][9] for i in miss if re.search('[a-zA-Z0-9]',words[i][2])]
    if skipped:record['unaligned_source_ids']=skipped
    resolve_units(L,sid,record)
    return record
def records(L):
    # Encode compactly once. References point to individual lexical senses.
    rec={}; links={}; gaps={}; ids={i:k for k,i in L.id.items()}
    active={L.sid[k] for k in L.targets}
    with (L.cache/'records.bin').open('wb') as f:
        for sid,words,gs in read(L.cache):
            r=annotate(L,sid,words,gs)
            links[sid]=[ids[i] for i in r['links']]
            gaps[sid]=r['unresolved']
            f.write(msgpack.packb((sid,r),use_bin_type=True))
    with (L.cache/'edge.bin').open('wb') as f:msgpack.pack((links,gaps),f)
def load_records(L,need):
    out={}
    with (L.cache/'records.bin').open('rb') as f:
        for sid,r in msgpack.Unpacker(f,raw=False):
            if sid in need:out[sid]=r
    return out
if __name__=='__main__':
    import sys
    L=Lexicon(Path(sys.argv[1]))
    records(L)
