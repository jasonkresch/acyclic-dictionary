"""Annotation corrections applied without changing source wording."""
import re,math
from collections import Counter
from lexicon import *
from readings import untagged,choose,convention
from copy import deepcopy

def split_tag(k):
    return k.rsplit('%',1)[0]
def rerank(L,sid,ks,context,word):
    """Match references without using the source sentence as its own evidence."""
    related=L.near.get(sid,());hyper=L.hyper.get(sid,())
    parents={z for s in hyper for z in L.hyper.get(s,())}
    def score(k):
        s=L.sid[k]
        v=12*(s in hyper)+6*(s in parents)+4*(s in related)
        if sid!=s:v+=min(5,len(L.bag[s]&context)*1.45)
        v+=1.4*(L.domain[s]==L.domain[sid])
        v+=0.6*math.log1p(L.freq[k])+1.2/L.snum[k]
        if word.lower() in ('is','was','were','been','are','be','being','am') and stem(k)=='be%2' and L.snum[k]==1:v+=4
        return v,-L.snum[k],k
    return max(ks,key=score)

def context(definition,cue,word):
    return terms(definition)-{w for s in cue.split('|') for w in s.split('%')[0].split('_')}-{word.lower()}

def refresh(record):
    record['links']=list(dict.fromkeys(x for t in record['tokens'] for x in t['refs']))
    record['unresolved']=sum(t['method']=='unresolved' or bool(t.get('open')) for t in record['tokens'])
    return record

def decontaminate(L,sid,r,raw,groups,rev):
    words={w[9]:w for w in raw};memo={}
    for t in r['tokens']:
        if t['method']!='inferred' or len(t['refs'])!=1 or len(t.get('options',{}))!=1:continue
        if L.sid[rev[t['refs'][0]]]!=sid:continue
        u,opts=next(iter(t['options'].items()))
        if u not in memo:
            cue=groups[u][1] if u in groups else words[t['source']][6]
            memo[u]=rerank(L,sid,[rev[j] for j in opts],context(r['definition'],cue,t['text']),t['text'])
        k=memo[u]
        if L.id[k]!=t['refs'][0]:
            t['prior_refs']=t['refs'];t['refs']=[L.id[k]];t['rule']='no-self-overlap'
    return refresh(r)

# Explicitly checked source alignments. Source typos remain visible.
alignments={
'n03021531':[('alkalating agent','alkylating_agent%1:06:00::')],
'n03550420':[('chiefly','chiefly%4:02:00::'),('military','military%3:01:00::')],
'n04448511':[('adult-onset diabetes mellitus','adult-onset_diabetes_mellitus%1:26:00::')],
'n04448826':[('adult-onset diabetes mellitus','adult-onset_diabetes_mellitus%1:26:00::')],
'n06993225':[('Banto','bantu%1:10:00::'),('Herero','herero%1:18:00::')],
'n07163381':[('US','us%1:15:00::')],
'n07689003':[('chiefly','chiefly%4:02:00::'),('New England','new_england%1:15:00::')],
'n07689313':[('chiefly','chiefly%4:02:00::'),('southern','southern%3:00:02::')],
'n07788609':[('Dungeness crab','dungeness_crab%1:05:00::')],
'n08068924':[('manufacturers','manufacture%2:36:00::')],
'n08180484':[('chiefly','chiefly%4:02:00::'),('British','british%3:01:00::')],
'n08402339':[('alma mater','alma_mater%1:14:00::')],
'n09355397':[('Minamata Bay','minamata_bay%1:17:00::')],
'n10819755':[('Marcus Aurelius','marcus_aurelius%1:18:00::')],
'n11214926':[('Sri Lanka','sri_lanka%1:15:00::')],
'n11237275':[('Pius VI','pius_vi%1:18:00::')],
'n11389003':[('William III','william_iii%1:18:00::')],
'n11406460':[('World Warr II','world_war_ii%1:04:00::')],
'n11413263':[('Coriolis force','coriolis_force%1:19:00::'),('Coriolis effect','coriolis_effect%1:19:00::')],
'n11440123':[('Coriolis force','coriolis_force%1:19:00::')],
'n11960245':[('Dahlia pinnata','dahlia_pinnata%1:20:00::')],
'n12097013':[('New Zealand','new_zealand%1:15:00::')],
'n12158443':[('Cucurbita pepo','cucurbita_pepo%1:20:00::')],
'n12647231':[('California','california%1:15:00::')],
'n13001366':[('broad','broad%3:00:04::')],
'n14960963':[('VX gas','vx_gas%1:27:00::')],
'n15018169':[('VX','vx_gas%1:27:00::')],
'v00003316':[('air','air%1:27:00::')],
'v00427558':[('idiom','idiom%1:10:01::')],
'a02599269':[('Abkazia','abkhazia%1:15:00::')],
'r00385946':[('chiefly','chiefly%4:02:00::'),('Scottish','scottish%3:01:00::')]}
notations={'n06306945','n06308674','n06328207','n06335832','n06830838','n07118747','n07118990','a01157494','a01921868','n08002384'}
formulas={'n13734349','n14617189','n14808752','n14860455','n14873344','n03062651'}
# These uses are quotations of linguistic forms, not the entities those words name.
quote_spans={
    'n07037059':['Magnificat anima mea Dominum'],
    'n02701260':['amens'],
    'n06301012':['beatus'],
    'n06803954':["m'aider"],
    'n14686020':['d(iesel) e(ngine) r(oad) v(ehicle)'],
    'n04017807':['P(atrol) T(orpedo)'],
    'r00191178':["'et al.'",'et alii','et aliae','et alia']}
def overwrite(t,method,rule,refs,**more):
    for field in ['options','groups','open','grammar','component_of']:t.pop(field,None)
    t.update(method=method,rule=rule,refs=refs,**more)
def literal(t,rule):
    if t['method']=='punctuation':return
    old=t['refs']
    overwrite(t,'grammar',rule,[],grammar='g.'+rule+'.'+t['text'].lower(),mentioned_ids=old)
def repair(L,sid,r,aliases):
    d=r['definition'];tt=r['tokens']
    for j,(phrase,k) in enumerate(alignments.get(sid,[])):
        assert k in L.sid,(k,sid)
        n=d.index(phrase)
        ts=[t for t in tt if t['a']>=n and t['b']<=n+len(phrase)]
        if not ts:continue
        for t in ts:
            overwrite(t,'inferred','reviewed-alignment',[L.id[k]])
            if len(ts)>1:t['groups']=['aligned'+str(j)]
    for phrase in quote_spans.get(sid,[]):
        a=d.find(phrase)
        if a<0:continue
        for t in tt:
            if a<=t['a'] and t['b']<=a+len(phrase):literal(t,'form-quotation')
    if 'rhyme scheme' in d or 'rhyme pattern' in d:
        for t in tt:
            if re.fullmatch('[a-g]{2,9}',t['text']) and t['text'] not in ('be','a','add','fee'):literal(t,'rhyme-notation')
    for t in tt:
        if t['method']=='unresolved' and sid in notations:literal(t,'spelling')
        if t['method']=='unresolved' and sid in formulas:literal(t,'notation')
    # Label syntax is local. Ordinary proper names and topical references remain lexical.
    names=[m.span(1) for m in re.finditer(r"\((?:trade names?|trademarks?|brand names?) ([^()]*)\)",d,re.I)]
    if sid=='n02674482':names.append((d.index('Datril'),d.index(' are trademarks')))
    for a,b in names:
        fragment=d[a:b]
        # Require an attested alias of the same synset, never the word 'name' or its context.
        for alias in sorted(aliases,key=lambda x:(-len(x),x)):
            for m in re.finditer(r'(?<!\w)'+re.escape(alias)+r'(?!\w)',fragment,re.I):
                for t in tt:
                    if a+m.start()<=t['a'] and t['b']<=a+m.end():literal(t,'brand-label')
    for m in re.finditer(r"`([^`']+)'.{0,24}?(?:\bterm\b|\binformal\b|\bslang\b|\bused\b|\bBritish\b)",d,re.I):
        if m[1].lower() not in aliases:continue
        for t in tt:
            if m.start(1)<=t['a'] and t['b']<=m.end(1):literal(t,'form-quotation')
    for alias in sorted(aliases,key=lambda x:(-len(x),x)):
        if alias not in d.lower():continue
        for m in re.finditer(r"(?:formerly (?:called|known as)|(?:pen|ancient|former|earlier) name (?:was |of )?)\s*`?("+re.escape(alias)+r")(?!\w)",d,re.I):
            for t in tt:
                if m.start(1)<=t['a'] and t['b']<=m.end(1):literal(t,'name-form')
    return refresh(r)
