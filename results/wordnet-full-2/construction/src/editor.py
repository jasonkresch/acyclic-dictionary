"""Token-safe edits and local definitions. All external words have mapped keys."""
from improve import *
from copy import deepcopy
import string
def fragment(*items):
    """A fragment is a literal string paired with its exact token offsets."""
    chunks=[];tt=[];length=0
    for item in items:
        if isinstance(item,str):
            assert not item.strip()
            chunks.append(item);length+=len(item);continue
        s,tokens=item
        for t in tokens:
            v=t.copy();v['a']+=length;v['b']+=length
            if 'binding_span' in v:
                v['binding_span']=[x+length for x in v['binding_span']]
            tt.append(v)
        chunks.append(s);length+=len(s)
    return ''.join(chunks),tt

def piece(s,pos,k=None,why='editorial'):
    toks=[];parts=list(re.finditer(r'\S+',s))
    for m in parts:
        t=dict(a=m.start(),b=m.end(),text=m[0],pos=pos,rule=why,refs=[])
        if k:
            t.update(method='inferred',refs=[oid(k)])
            if len(parts)>1:t['groups']=['edit-'+oid(k)[:8]]
        elif pos=='PUNC':t.update(method='punctuation')
        else:t.update(method='grammar',grammar='g.'+pos+'.'+m[0].lower())
        toks.append(t)
    return s,toks

def span(r,a,b,prefix=''):
    tt=[]
    for t in r['tokens']:
        if t['a']>=b or t['b']<=a:continue
        assert a<=t['a'] and t['b']<=b
        v=t.copy();v['a']-=a;v['b']-=a
        if prefix:
            v['origin_synset']=prefix
            if 'groups' in v:v['groups']=[prefix+'-'+x for x in v['groups']]
        if 'binding_span' in v:v['binding_span']=[x-a for x in v['binding_span']]
        tt.append(v)
    return r['definition'][a:b],tt

def setdef(r,content):
    d,tt=content
    assert d==d.strip() and d
    for t in tt:assert t['text']==d[t['a']:t['b']],(d,t)
    return refresh(dict(r,definition=d,tokens=tt))
def replace(r,a,b,new):
    return setdef(r,fragment(span(r,0,a),new,span(r,b,len(r['definition']))))
def replace_word(r,old,new):
    d=r['definition'];assert old in d,(d,old)
    a=d.index(old)
    return replace(r,a,a+len(old),new)
def seq(*items):
    chunks=[]
    for item in items:
        if chunks:chunks.append(' ')
        chunks.append(piece(*item))
    return fragment(*chunks)

def occurrences(r,key):
    tag=oid(key)
    tt=[t for t in r['tokens'] if tag in t['refs']]
    if not tt or any(len(t['refs'])!=1 for t in tt):return []
    a=tt[0]['a'];b=tt[-1]['b']
    if any(t['a']>=a and t['b']<=b and tag not in t['refs'] for t in r['tokens']):return []
    if len(tt)>1 and not all(t.get('groups') and t['groups']==tt[0].get('groups') for t in tt):return []
    return a,b

def independent_alternative(sid,r):
    """Prefer the independent half of a source explanation when it is equivalent."""
    if sid=='r00180611':
        return setdef(r,span(r,r['definition'].index('without'),len(r['definition']))),'The second source clause independently states the absence of outside assistance.'
    if sid=='a02251773':
        return setdef(r,span(r,0,5)),'The source gloss gives two equivalent expressions of solitude. Retain its unambiguous first adjective.'
    if sid=='v00646135':
        return setdef(r,span(r,0,r['definition'].index(' or test'))),'The source gives the action followed by a figurative restatement. Keep the explicit preliminary investigations.'
    return None

def gap_edits(sid,r):
    """Small, separately identified edits of missing or unindexed readings."""
    if sid=='n03639360':
        return replace_word(r,'(un)loaded',seq(('loaded','VBN','load%2:35:10::'),('or','CC'),('unloaded','VBN','unload%2:35:00::')))
    if sid=='n04854893':
        return seq_to_row(r,('lack','NN','lack%1:26:00::'),('of','IN'),('concern','NN','concern%1:09:00::'),('for','IN'),('moral principles','NNS','moral_principle%1:09:00::'))
    if sid=='n05800153':
        return replace_word(r,'roadworthy',seq(('safe','JJ','safe%3:00:01::'),('for','IN'),('use','NN','use%1:04:00::'),('on','IN'),('the','DT'),('road','NN','road%1:06:00::')))
    if sid=='n07408965':
        d=r['definition'];a=d.index('unburned')
        return setdef(r,fragment(span(r,0,a),span(r,a+9,a+18),' ',seq(('that','WDT'),('has','VBZ'),('not','RB','not%4:02:00::'),('burned','VBN','burn%2:30:00::')),span(r,a+18,len(d))))
    if sid=='n07723968':
        return replace_word(r,'crunchy',piece('crisp','JJ','crisp%5:00:00:tender:01'))
    if sid=='n13243466':
        return replace_word(r,'earnings/share',seq(('earnings','NNS','earnings%1:21:01::'),('per','IN'),('share','NN','share%1:21:01::')))
    if sid=='n15283327':
        return replace_word(r,'steps/min',seq(('steps','NNS','step%1:04:00::'),('per','IN'),('minute','NN','minute%1:28:00::')))
    if sid in ('v00907930','v01048492'):
        return replace_word(r,'whiningly',seq(('in','IN'),('a','DT'),('plaintive','JJ','plaintive%5:00:00:sorrowful:00'),('high-pitched','JJ','high-pitched%3:00:00::'),('voice','NN','voice%1:07:00::')))
    if sid=='v02532079':
        return replace_word(r,'; test the waters with',fragment(' ',seq(('to','TO'),('gauge','VB','gauge%2:31:00::'),('the','DT'),('likely','JJ','likely%3:00:00::'),('reaction','NN','reaction%1:19:01::'))))
    return None
def seq_to_row(r,*items):return setdef(r,seq(*items))

def remove_repetition(k,r):
    d=r['definition'];q=occurrences(r,k)
    if not q:return
    a,b=q
    if d[a:b].lower()!=split_tag(k).replace('_',' '):return
    if a==0 and (d[b:].startswith('; ') or d[b:].startswith(' or ') or d[b:].startswith(', ')):
        off=4 if d[b:].startswith(' or ') else 2
        rest=d[b+off:]
        first=next((t for t in r['tokens'] if t['a']>=b+off),None)
        if not first or not first['refs'] or first['pos'][:2]!=('VB' if '%2:' in k else 'JJ' if '%3:' in k or '%5:' in k else 'NN'):return
        if len(rest.split())<2:return
        # Keep the independent alternative plus every qualifier.
        return setdef(r,span(r,b+off,len(d)))
    if b==len(d) and a>6 and (d[:a].endswith(' or ') or d[:a].endswith('; ')):
        off=4 if d[:a].endswith(' or ') else 2
        if d[a-off-1] in ',;:':return
        return setdef(r,span(r,0,a-off))

def numeric(k,r):
    if '%1:23:' not in k:return
    q=occurrences(r,k);d=r['definition']
    if not q:return
    a,b=q
    m=re.fullmatch(r'(\d[\d,]*) (.+?) (formerly )?equals? (\d[\d,]*) (.+?)',d)
    if m and m.span(2)==(a,b) and ' in ' in m[5]:
        n=int(m[1].replace(',',''));j=int(m[4].replace(',',''))
        if n<=0 or j<=0:return
        # Preserve every country and currency. Quantify the unit in terms of the other.
        end=m.start(5)
        if j==1:
            ratio=fragment(piece('1/'+m[1],'CD'),' ',piece('of','IN'))
            first=m[5].split(' ')[0].lower()
            art=piece('an' if first[0] in 'aeiou' and not first.startswith('u') else 'a','DT')
            tail=fragment(ratio,' ',art,' ',span(r,end,len(d)))
        elif n==1:tail=span(r,m.start(4),len(d))
        else:return
        prior=fragment(piece('formerly','RB','formerly%4:02:00::'),' ') if m[3] else ''
        return setdef(r,fragment(seq(('a','DT'),('monetary unit','NN','monetary_unit%1:23:00::')),' ',prior,piece('equal','JJ','equal%3:00:00::'),' ',piece('to','TO'),' ',tail))
    if d[:a] in ('a ','an ') and d[b:].startswith(' is ') and len(d[b+4:].split())>=2:
        return setdef(r,span(r,b+4,len(d)))
def head(L,rev,sid,r,limit):
    """Locate an independent nominal category before the reference to be expanded."""
    d=r['definition'];tt=r['tokens']
    score=[]
    for i,t in enumerate(tt):
        if t['b']>limit:break
        if t.get('section') in ('classif','aux'):continue
        if t['pos'] not in ('NN','NNS') or len(t['refs'])!=1 or t.get('groups'):continue
        k=rev[t['refs'][0]];s=L.sid[k]
        if s[0]!='n' or s==sid:continue
        surface=t['text']
        if not re.fullmatch('[a-z][a-z-]+',surface):continue
        p=d[:t['a']]
        plain=re.sub(r'^\([^)]*\)\s*','',p)
        direct=s in L.hyper[sid]
        if not direct and (i>8 or re.search(r'[;:,]|\b(?:of|in|from|at|as|with|that|to|by|for|on|or|and|who|which)\b',plain)):continue
        if i+1<len(tt) and tt[i+1]['pos'] in ('NN','NNS') and not direct:continue
        if surface in ('one','example','form','kind','type','part','word','name','term','member','number','variety','quantity','group','set','act','body','process','state','end','use','quality','manner','class','family','genus','species','system','side','result','style','time','person') and not direct:continue
        if surface in ('one','type','term','example','use','quantity','name','word','kind','number'):continue
        score.append((not direct,i,t,k))
    if not score:return
    _,_,t,key=min(score)
    return t,key,not min(score)[0]

def point_to_head(r,ref,anchor,source_prefix=''):
    """Express a return mention as an anaphor tied to the stated category."""
    a,b=ref;d=r['definition']
    t,h,_=anchor
    if re.search(r"(?:[a-zA-Z0-9]-|\b(?:that|this|our|my|his|her|its|your|each|every|some|any|another|other|their|many|all|two|several|these|those|no|such) )$",d[:a],re.I):return
    if d[b:].startswith('-') or d[b:].startswith("'s"):return
    m=re.search(r'\b(a|an|the) $',d[:a],re.I)
    if m:a=m.start()
    if a and not d[a-1].isspace() and d[a-1] not in '([':return
    if a>0:
        prev=[u for u in r['tokens'] if u['b']<=a]
        if prev and prev[-1]['pos'] in ('JJ','JJR','JJS','PRP$','CD','DT','POS'):return
    tail=[u for u in r['tokens'] if u['a']>=b]
    if tail and tail[0]['pos'] in ('NN','NNS','NNP','NNPS'):return
    if t['pos']=='NNS':return
    # An explicitly introduced noun permits a singular demonstrative.
    local=[u for u in r['tokens'] if u['a']>=ref[0] and u['b']<=ref[1]]
    if local and local[-1]['pos']=='NNS':return
    pronoun=piece('this','DT',why='demonstrative')
    typed=piece(t['text'],'NN',h,why='antecedent')
    typed[1][0]['antecedent_span']=[t['a'],t['b']]
    return fragment(span(r,0,a,source_prefix),pronoun,' ',typed,span(r,b,len(d),source_prefix))

def self_edit(L,rev,sid,r,k):
    """Revise direct repetition after a fully expressed antecedent."""
    q=occurrences(r,k);d=r['definition']
    if not q or sid[0]!='n':return
    a,b=q
    if d[:a].lower() in ('','the ','a ','an ','your ') and d[b:].startswith(' is '):
        if d[b+4:].startswith(('a ','an ','the ')):
            return setdef(r,span(r,b+4,len(d)))
    if not (';' in d[:a] or '(' in d[:a] or d[a].isupper()):return
    if d[a:b].lower()!=split_tag(k).replace('_',' '):return
    anchor=head(L,rev,sid,r,a)
    if not anchor:return
    replaced=point_to_head(r,q,anchor)
    if replaced:return setdef(r,replaced)

def expansion(L,rev,sid,r,k,ysid,y,v):
    """Replace a back-reference by an explicit typed antecedent in an inline gloss."""
    if sid==ysid or sid[0]!='n' or r['unresolved'] or y['unresolved']:return
    q=occurrences(r,v);z=occurrences(y,k)
    if not q or not z:return
    a,b=q;d=r['definition']
    if d[a:b].lower()!=split_tag(v).replace('_',' '):return
    if y['definition'].count(';')>2 or len(d)+len(y['definition'])>345:return
    if d[:a].count('(')!=d[:a].count(')') or d[b:].startswith(('-',"'s")):return
    if any(d[a:b].startswith(x) for x in ('the ','a ','an ')):return
    if any(L.sid[rev[x]]==sid for x in r['links']):return
    if any(L.sid[rev[x]]==ysid for x in y['links']):return
    if any(L.sid[rev[x]]==sid and rev[x]!=k for x in y['links']):return
    if len(set(y['links'])-{oid(k)})<2:return
    anchor=head(L,rev,sid,r,a)
    if not anchor:return
    t,h,direct=anchor
    # Neither the local expression nor the anchor may require an undefined
    # topic. Require distinct, informative predicates on each side.
    if h==v or L.sid[h] in (sid,ysid):return
    # Reject combinations which would separate modifiers from their heads,
    # substitute a noun in a quotation, conflate a plural or duplicate names.
    if t['text'].endswith('s') and not t['text'].endswith(('ss','us','is','ous')):return
    tail=[u for u in r['tokens'] if u['a']>=b]
    if tail and tail[0]['pos'] in ('NN','NNS','NNP','NNPS'):return
    if d[b:b+1]=='-':return
    if re.search(r'\b(?:named|called|known as|termed|referring to|expression|formerly|trade name) $',y['definition'][:z[0]]):return
    if y['definition'][z[0]:z[1]].lower()!=split_tag(k).replace('_',' '):return
    if '`' in y['definition'] or '`' in d:return
    if re.search(r'(?:\b[A-Z][a-z]+|[a-z]+[’\x27]s) $',y['definition'][:z[0]]):return
    if d.count('(')>2 or y['definition'].count('(')>2:return
    if t['text'] in ('feeling','way','form','this','type','son','daughter','wife','husband','member','thing','stuff','expression'):return
    if y['definition'].startswith('(') and ')' in y['definition'] and len(y['definition'].split(')',1)[1].split())<5:return
    if re.search(r'\b(?:name|called|known|used|word|class)\b',d[max(a-24,0):a]):return
    if len(set(y['links'])-{oid(k),oid(h)})<2:return
    if not any(u['refs'] and u['pos'].startswith(('NN','VB','JJ')) and oid(k) not in u['refs'] for u in y['tokens']):return
    body=point_to_head(y,z,anchor,ysid)
    if not body:return
    if body[0].startswith('this '+t['text']+' '):return
    if re.search(r'\b(?:a|an|the|his|her|that|my|your|this|as|of the|their|both|each|several|called|known|named|number of|the [a-z]+) this ',body[0]):return
    if len(body[0].split())<5:return
    if len(body[0])>210:return
    # Copy the entire embedded gloss, replacing only the referring noun phrase.
    # The direct edge becomes a local definition with the full predicate as scope.
    start=b+2;stop=start+len(body[0])
    label=span(r,a,b)
    for u in label[1]:
        u.update(method='local',rule='inline-definition',refs=[],binding_id=oid(v),binding_span=[start-a,stop-a])
        u.pop('options',None)
    updated=setdef(r,fragment(span(r,0,a),label,' ',piece('(','PUNC'),body,piece(')','PUNC'),span(r,b,len(d))))
    assert set(updated['links'])==(set(r['links'])-{oid(v)}) | (set(y['links'])-{oid(k)})
    return updated,dict(anchor=h,anchor_span=[t['a'],t['b']],hypernym=direct,expanded_key=v,expanded_source=ysid,replaced_key=k,binding_span=[start,stop])
