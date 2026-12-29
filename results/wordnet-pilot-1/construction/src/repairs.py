"""Explicit editorial overrides. Keep the original spans and text untouched."""
import re
# Source alternatives stay recoverable from sid and token IDs.
word_map={
    'n00073032':('recoils on','recoil%2:41:00::'),
    'n00694866':('meting out','mete_out%2:40:00::'),
    'n00992732':('carbon-14','carbon_14%1:27:00::'),
    'n04435378':('mah-jong','mahjong%1:04:00::'),
    'n05495172':('medulla oblongata','medulla_oblongata%1:08:00::'),
    'n05756698':('pavolvian','pavlovian%3:01:00::'),
    'n08152198':('west indies','west_indies%1:15:00::'),
    'n09320239':('isthmus of darien','isthmus_of_darien%1:17:00::'),
    'n09502481':('scandanavian','scandinavian%3:01:02::'),
    'n11258353':('old testment','old_testament%1:10:00::'),
    'n14752952':('cortone acetate','cortone_acetate%1:27:00::'),
    'n14861042':('k-dur 20','k-dur_20%1:27:00::'),
    'v02492694':('socio-economic','socioeconomic%3:01:00::'),
    'a00977105':('speeded up','speed_up%2:30:01::'),
    'a00986027':('(over)abundance','overabundance%1:07:00::'),
}
def resolve_units(L,sid,r):
    tokens=r['tokens']
    repairs=[]
    if sid in word_map:repairs.append(word_map[sid])
    if r['unresolved']:
        repairs+= [('middle ages','middle_ages%1:28:00::'),('provided with','provide%2:40:00::'),
                  ('brought about','bring_about%2:36:03::'),('that is',None)]
    if not repairs:return
    for j,(phrase,k) in enumerate(repairs):
        for m in re.finditer(r'(?<!\w)'+re.escape(phrase)+r'(?!\w)',r['definition'].lower()):
            members=[t for t in tokens if m.start()<=t['a'] and t['b']<=m.end()]
            if not any(t['method']=='unresolved' for t in members) and sid not in word_map:continue
            if not members:continue
            for t in members:
                t['before_repair']={n:t.pop(n) for n in ['method','rule','groups','refs','open','options','grammar'] if n in t}
                t.update(rule='editorial',method='inferred' if k else 'grammar',refs=[L.id[k]] if k else [])
                if len(members)>1:t['groups']=['repair'+str(j)]
                if not k:t['grammar']='g.expression.'+phrase.replace(' ','_')
    r['unresolved']=sum(t['method']=='unresolved' or bool(t.get('open')) for t in tokens)
    r['links']=list(dict.fromkeys(k for t in tokens for k in t['refs']))
