"""Independently reconstruct paths, terminal coverage and grammar experiments."""
import json, csv, sys, gzip, struct, re
from pathlib import Path
from collections import Counter, deque
w,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
def read(name):return json.loads((w/name).read_text())
def save(path, obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def tsv(name, header, values):
    with (dest/name).open('w') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n')
        out.writerow(header)
        out.writerows(values)
with gzip.open(w/'data.gz','rb') as f:
    coverage=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))['coverage']
c=read('audit.json')
log=read('log.json')
plan={int(i):v for i,v in read('plan.json').items()}
# The published edition must contain every explicit revision, including new names.
assert all(not entry.get('records') or entry['status']=='accepted' for entry in log['records'])
assert len(plan)==len(c['changed'])==log['summary']['accepted']
subjects=(w/'subjects.txt').read_text().splitlines()
start=set(subjects)
term={i:k for i,_,_,k in coverage['terms']}
base=[i for i,k in term.items() if k==0]
grammar=[i for i,k in term.items() if k==2]
n=len(base)
assert n==c['starts'] and len(grammar)==31 and len(term)==n+83
contextual=[]
names={}
glosses={}; index={}; labels=[]; users=[]; graph=[]; prior=[]; forms=set(); groups=[]
for i,line in enumerate((w/'input.jsonl').open()):
    label,name,pos,group,text,ds,s,model,spans,example,h,reach=json.loads(line)
    index[label]=i; labels.append(label); prior.append(h);users.append([]);groups.append(group)
    assert bool(s)==(label in start)
    if i in plan:
        text,ds,spans=plan[i]
        assert ds and not model
    assert (i in term)==(not ds)
    if i in term:
        assert term[i]==(0 if s else 1 if model else 2)
        names[i]=name
        if model and model['contextual']:contextual.append(i)
    if i in term or s or i in plan or i>=206941:glosses[i]=text
    for a,b,refs,k,m in spans:
        if k==3:forms.add(text[a:b].lower())
    graph.append(ds)
for i,ds in enumerate(graph):
    for j in ds:users[j].append(i)
N=len(graph)
assert len(index)==N==c['senses']
rank={i:k+1 for k,i in enumerate(base)}
bits={i:1<<k for k,i in enumerate(base+grammar)}
masks=[0]*N
depth=[0]*N
degree=list(map(len,graph))
queue=deque(term)
count=0
while queue:
    i=queue.popleft();count+=1
    masks[i]|=bits.get(i,0)
    for j in users[i]:
        masks[j]|=masks[i]
        depth[j]=max(depth[j],1+depth[i])
        degree[j]-=1
        if not degree[j]:queue.append(j)
assert count==N and not max(degree) and max(depth)==c['longest']
dist=Counter(masks)
def curve(hold):
    counts=[0]*(n+1)
    for m,f in dist.items():
        if not m&hold:counts[(m&((1<<n)-1)).bit_length()]+=f
    for k in range(1,n+1):counts[k]+=counts[k-1]
    return counts
assert curve(0)==coverage['lexical']
ranks=list(range(0,n,10 if n<100 else 100))+[n]
all_grammar=sum(bits[i] for i in grammar)
tests={'published':0,'no_grammar_terminals':all_grammar}
for k in range(1,6):tests[f'top_{k}_only']=all_grammar^sum(bits[i] for i in grammar[:k])
for i in grammar:tests['without_'+labels[i]]=bits[i]
sensitivity={}
for scenario,hold in tests.items():
    row=curve(hold)
    sensitivity[scenario]=[row[k] for k in ranks]
tsv('grammar.tsv',['scenario']+ranks,([key]+vals for key,vals in sensitivity.items()))
tsv('coverage.tsv',['rank','label','downstream','direct','covered','fraction'],[[0,'model + grammar','-','-',coverage['lexical'][0],round(coverage['lexical'][0]/N,8)]]+[[rank[i],labels[i],reach,direct,coverage['lexical'][rank[i]],round(coverage['lexical'][rank[i]]/N,8)] for i,reach,direct,k in coverage['terms'] if k==0])
tsv('starts.tsv',['rank','label','reading','downstream','direct'],([rank[i],labels[i],glosses[i],reach,direct] for i,reach,direct,k in coverage['terms'] if k==0))
stats={k:c[k] for k in ('senses','edges','starts','models','unlinked','longest','mean','thresholds')}
stats['at_100']=coverage['lexical'][min(100,n)]
stats['supplement_labels']=labels[206941:]
stats['grammar_forms']=len(forms)
# Count distinct spellings separately from sense IDs and grammatical rules.
word_form=re.compile(r"[a-z]+(?:[-'’][a-z]+)*['’]?")
stats['grammar_word_forms']=sum(bool(word_form.fullmatch(f)) for f in forms)
stats['grammar_letters_only']=sum(bool(re.fullmatch('[a-z]+',f)) for f in forms)
stats['start_synonym_groups']=len({groups[i] for i in base})
def input_kind(i,kind):
    if kind==2:return 'Grammar only'
    return 'Physical models and conventions' if i in contextual else 'Mathematics'
inputs=[[input_kind(i,k),names[i],labels[i],reach,direct,glosses[i]]
        for i,reach,direct,k in coverage['terms'] if k]
assert len(inputs)==len({row[2] for row in inputs})==83
stats['supplied_inputs']=dict(Counter(row[0] for row in inputs))
tsv('inputs.tsv',['group','word','label','downstream','direct','reading'],inputs)
assert not any(not ds and h>0 for ds,h in zip(graph,prior))
# Verify that a specific kind follows its defining category, as a real input.
requirements = {
    'cognac_s1': ['brandy_s1','cognac_s2'],
    'armagnac_s1': ['brandy_s1','armagnac_s2'],
    'chianti_s1': ['wine_s1', 'tuscany_s1','chianti_s2'],
    'brandy_s1': ['wine_s1'],
    'cognac_s2': ['france_s1'],
    'armagnac_s2': ['gascony_s1'],
    'chianti_s2': ['tuscany_s1'],
    'gregorian_calendar_s1': ['solar_calendar_s1', 'date_s6'],
    'solar_calendar_s1': ['calendar_s1'],
    'date_s6': ['calendar_s1'],
    'residence_s3': ['dwell_s3'],
    'residence_s1': ['dwell_s3'],
    'color_spectrum_s1': ['disperse_s5'],
    'visible_spectrum_s1': ['disperse_s5'],
    'write_s7': ['symbol_s1'],
    'written_symbol_s1': ['write_s7', 'symbol_s1'],
    'written_language_s1': ['written_symbol_s1'],
    'printing_s3': ['written_symbol_s1'],
    'print_s11': ['printing_s3'],
    'publication_s1': ['print_s11'],
    'print_s1': ['text_s1', 'publication_s1'],
    'print_s8': ['put_s3', 'print_s1'],
    'printer_s2': ['print_s11'],
    'photography_s3': ['print_s10'],
    'fear_s1': ['emotion_s1', 'anticipation_s1', 'danger_s3', 'pain_s3'],
    'emotion_s1': ['feeling_s1'],
    'anxious_s2': ['anxiety_s2'],
    'attack_s1': ['attack_s5', 'military_force_s1'],
    'attack_s5': ['hurt_s9','damage_s6'],
    'vulnerable_s1': ['attack_s5'],
    'fight_s2': ['fight_s6'],
    'armed_forces_s1': ['fight_s6'],
    'military_service_s1': ['armed_forces_s1'],
    'military_service_s3': ['armed_forces_s1'],
    'conscription_s1': ['military_service_s3'],
    'orient_s4': ['position_s1'],
    'importance_s1': ['attention_s1'],
    'coherent_s1': ['orderly_s4'],
    'orderly_s1': ['soldier_s1','officer_s1'],
    'batman_s1': ['orderly_s1'],
    'person_s1': ['human_being_s1'],
    'person_s4': ['entity_s1','have_s2','mind_s1'],
    'human_being_s1': ['person_s4','be_s2','human_s1'],
    'human_s4': ['characteristic_s5','human_being_s1'],
    'piece_s1': ['part_s1'],
    'deem_s1': ['form_s17','judgment_s1','be_s2'],
    'autonomic_nervous_system_s1': ['nervous_system_s1','gland_s1','heart_s2'],
    'gland_s1': ['organ_s1'],
    'sympathetic_nervous_system_s1': ['autonomic_nervous_system_s1','prepare_s1','danger_s1'],
    'parasympathetic_nervous_system_s1': ['autonomic_nervous_system_s1','digestion_s2'],
    'parasympathetic_s1': ['autonomic_nervous_system_s1','digestion_s2'],
    'accord_s4': ['compatibility_s2','feeling_s1'],
    'adoption_s2': ['legal_s1','process_s1','parent_s1','person_s1'],
    'relational_s1': ['related_s1'],
    'taxonomy_s3': ['relation_s1'],
    'loved_one_s1': ['love_s7'],
    'generation_s2': ['line_of_descent_s1'],
    'thrust_s9': ['force_s11','accept_s7'],
    'body_s1': ['organism_s1'],
    'human_body_s1': ['body_s1','human_being_s1'],
    'human_head_s1': ['head_s1','human_being_s1'],
    'forehead_s1': ['face_s1'],
    'skull_s1': ['head_s1'],
    'neck_s1': ['head_s1','body_s1'],
    'position_s4': ['body_s1','limb_s1'],
    'motion_s3': ['position_s7'],
    'deal_s10': ['expression_s3'],
    'matrix_s1': ['expression_s6'],
    'imitate_s1': ['look_s3'],
    'use_s8': ['do_s4','purpose_s1'],
    'put_to_work_s1': ['do_s4','work_s1'],
    'job_s1': ['earn_s1','money_s1'],
    'earn_s1': ['work_s1'],
    'pay_s2': ['money_s1','exchange_s4'],
    'hire_s3': ['agree_s2','pay_s2','work_s1'],
    'employee_s1': ['hire_s3','job_s1'],
    'chartered_s1': ['hire_s4'],
    'union_s1': ['employee_s1','employer_s1'],
    'chemical_compound_s1': ['chemical_bond_s1','atom_s1','chemical_element_s1'],
    'bound_s10': ['union_s4'],
    'zygote_s1': ['union_s9'],
}
for label in ('head_s1','caput_s2'):
    requirements[label]=['body_s1','animal_s1','sense_organ_s1','eye_s1']
for label in ('face_s1','human_face_s1'):
    requirements[label]=['head_s1','front_s1','person_s1']
for label in ('body_s5','trunk_s3','torso_s1'):
    requirements[label]=['body_s1','head_s1','neck_s1','limb_s1']
family='kinship_s2 relationship_s4 family_relationship_s1'
for label in family.split():
    requirements[label]=['blood_s4','marriage_s1','adoption_s2']
salience='outstanding_s2 prominent_s1 salient_s2 spectacular_s4 striking_s4'
for label in salience.split():requirements[label]=['quality_s1','focus_s8']
requirements.update({
    'lisp_s1':['speech_sound_s1','s_s5','z_s2','digraph_s1','voiced_s1','voiceless_s1'],
    'lisp_s2':['programing_language_s1'],
    'object_s1':['entity_s1','touch_s13'], 'physical_object_s1':['entity_s1','touch_s13'],
    'object_s2':['goal_s1'], 'object_s4':['entity_s1','think_about_s1'],
    'object_s3':['grammar_s1','verb_s2','preposition_s1'],
    'referent_s1':['entity_s1'], 'reference_s10':['entity_s1'],
    'language_s1':['communicate_s1','meaningful_s1','message_s2','rule_s1'],
    'word_s1':['language_s1'], 'form_s1':['word_s1'],
    'grammar_s1':['language_s1','word_s1','rule_s1'],
    'sentence_s1':['language_s1','grammatical_s1'],
    'phrase_s1':['sentence_s1'], 'clause_s1':['sentence_s1','subject_s5','verb_s2'],
    'find_s4':['perceive_s2','presence_s1'], 'find_s3':['find_s4','expect_s1'],
    'find_s5':['find_s4','search_s6'], 'come_upon_s1':['find_s4','unexpectedly_s1'],
    'discover_s3':['find_s4'], 'convict_s3':['find_s13'], 'chlorophyll_s1':['find_s4'],
    'art_s2':['creation_s1','beauty_s1'], 'art_s1':['art_s2'],
    'work_of_art_s1':['work_s2','art_s1'], 'fine_arts_s1':['work_of_art_s1']
})
for label, parents in requirements.items():
    for parent in parents:
        i, j = index[label], index[parent]
        assert j in graph[i] and depth[j] < depth[i], (label, parent)
for label, excluded in {'residence_s1':'dwell_s1','residence_s3':'dwell_s1',
                        'scatter_s5':'loosely_s1','disperse_s1':'loosely_s1',
                        'date_s6':'gregorian_calendar_s1','leap_year_s1':'gregorian_calendar_s1'}.items():
    assert index[excluded] not in graph[index[label]], (label, excluded)
# Check entire paths, including paths through a different name in the same
# WordNet group. The direction here is always entry to prerequisite.
def excludes(entries, forbidden):
    blocked={groups[index[l]] for l in forbidden.split()}
    for label in entries.split():
        todo=[index[label]]
        seen=set(todo)
        for i in todo:
            assert groups[i] not in blocked, (label,labels[i])
            for j in graph[i]:
                if j not in seen:seen.add(j);todo.append(j)
excludes('symbol_s1 write_s7 write_s2 written_symbol_s1 written_language_s1 character_set_s1',
         'print_s8 print_s1 print_s11 printing_s3 publication_s1 paper_s1')
excludes('print_s1 print_s11 publication_s1','print_s8')
# The physical second can occur via measurement (e.g. the speed of
# light). The letter s must never resolve to the time abbreviation.
excludes('lisp_s1 lisp_s2 lisp_s3 fricative_s2','th_s1')
assert index['second_s1'] not in graph[index['lisp_s1']]
assert not users[index['s_s1']] and not users[index['th_s1']]
excludes('object_s1 physical_object_s1 object_s2 object_s4 language_s1 word_s1','grammar_s1 object_s3')
excludes('language_s1','word_s1 symbol_s1')
excludes('find_s4 find_s5 search_s1 situation_s2','come_upon_s1 find_s3')
excludes('find_s3 come_upon_s1','accident_s1')
excludes('art_s1 art_s2 artificial_s1 exhibition_s2 style_s2','work_of_art_s1')
excludes('artificial_s1 style_s2','art_s1 art_s2')
excludes('fear_s1 fear_s2 fear_s4 fear_s5 fright_s1 fearfulness_s1 anxiety_s2 afraid_s1',
         'fight_s6 fight_s1 flee_s1 attack_s5 attack_s1 military_service_s1 military_service_s3 armed_forces_s1 anxiety_s1')
excludes('fear_s1 anxiety_s2 attack_s5','symbol_s1 written_symbol_s1 print_s8')
excludes('coherent_s1 consistent_s3 logical_s3 ordered_s3 arrangement_s2 fear_s1 fight_s6','orderly_s1')
excludes('person_s4','person_s1 person_s2 person_s3 human_s1 human_being_s1 human_s4')
excludes('piece_s1','part_s2 human_s4')
excludes('human_being_s1','person_s1 judgment_s1 deem_s1')
excludes('deem_s1','distance_s1 move_s6 reach_s5')
excludes('accord_s4 sympathetic_nervous_system_s1','parasympathetic_nervous_system_s1')
excludes('accord_s4 parasympathetic_nervous_system_s1 parasympathetic_s1','sympathetic_nervous_system_s1')
excludes('adoption_s2 parent_s1 marriage_s1',family)
excludes('relational_s1 taxonomy_s3 generation_s2 dna_s1 loved_one_s1 ungulate_s1 hoofed_mammal_s1','adoption_s2')
excludes(salience,'thrust_s9')
excludes('body_s1 human_body_s1','head_s1 face_s1 body_s5')
excludes('head_s1 caput_s2','face_s1 brain_s1 skull_s1 neck_s1 body_s5')
excludes('face_s1 human_face_s1','forehead_s1 chin_s1 ear_s3')
excludes('motion_s3 movement_s1','position_s4 body_s5')
excludes('body_s1 head_s1 face_s1 use_s8','hire_s3 work_s1 job_s1')
excludes('pay_s2 work_s1 job_s1 job_s2 chartered_s1','hire_s3 employee_s1')
excludes('hire_s3','job_s1 employee_s1 union_s1')
excludes('chemical_compound_s1 compound_s2 bound_s10 zygote_s1','union_s1 employee_s1 hire_s3')
for j in graph[index['deem_s1']]:
    excludes(labels[j],'hold_s14')
assert index['human_s1'] in base and index['hold_s14'] in base
assert {labels[j] for j in graph[index['person_s4']]}=={'entity_s1','have_s2','mind_s1'}
# The compound has a more specific reading than the biological noun. Its
# only route into the original source group is the direct biological input.
compound=index['human_being_s1']
assert groups[compound]!=groups[index['human_s1']] and groups.count(groups[compound])==1
for j in graph[compound]:
    if j!=index['human_s1']:
        excludes(labels[j],'human_s1 human_being_s1')
assert index['knowledge_s1'] in base and index['cognition_s1'] in base
excludes('attack_s5 attack_s13 attack_s15 fight_s2 fight_s6 vulnerable_s1 harm_s1 orient_s4 arrest_s4',
         'attack_s1 military_service_s1 military_service_s3 military_force_s1 armed_forces_s1 war_s1')
for entry in log['records']:
    if any('so_s1' in r.get('relink',{}) for r in entry.get('records',[])):
        i=index[entry['label']]
        assert index['so_s1'] not in graph[i]
        assert any(k==3 and glosses[i][a:b].lower()=='so' for a,b,refs,k,m in plan[i][2])
def revisions(file):
    return {index[json.loads(line)['label']] for line in
            (Path(__file__).parent/file).read_text().splitlines() if line.strip()}
revised = set().union(*(revisions(file+'.jsonl') for file in
                        ('specific','meanings','usage','people','foundations','anatomy-work','language','find-readings')))
revised.update(index[l] for l in ('god_s2','deity_s1'))
group_bit = Counter()
for k,i in enumerate(sorted(revised)):
    group_bit[groups[i]] |= 1 << k
seen = [0] * N
for i in sorted(range(N),key=depth.__getitem__):
    ancestors=0
    for j in graph[i]: ancestors |= seen[j]
    if i in revised:
        assert not (ancestors & group_bit[groups[i]]), labels[i]
        assert graph[i], labels[i]
    seen[i] = ancestors | group_bit[groups[i]]
stats['checked_revisions']=len(revised)
stats['selected']={l:{'depth':depth[index[l]],'inputs':[labels[j] for j in graph[index[l]]]} for l in ['sage_s3','rosinweed_s2','france_s1','europe_s1','country_s1','continent_s1','wine_s1','tuscany_s1','calendar_s1','date_s6',*requirements]}
summary={'terms':{i:[labels[i],glosses[i]] for i in term},'forms':sorted(forms),'word_forms':stats['grammar_word_forms'],'ranks':ranks,'summary':sensitivity,'extras':[index[l] for l in ('serbia_s2','south_sudan_s1','palestine_s3')]}
places=[]
rows=list(csv.DictReader((Path(__file__).parent/'countries.tsv').open(),delimiter='\t'))
assert len(rows)==202 and len({r['label'] for r in rows})==202
assert len({r['code'] for r in rows if r['scope']=='UN member'})==193
geo=Counter()
missing=[]
for r in rows:
    j=index[r['category']]
    i=index[r['label']]
    places.append([i,r['name'],j])
    for l in [r['label']]+list(filter(None,r['source_group_aliases_including_former_names'].split(', '))):
        u=index[l]
        if j not in graph[u]:missing.append([l,labels[j]])
        geo[r['category']]+=1
print('Geography',geo,'missing',missing[:15])
assert not missing and geo['country_s1']==521
summary['places']=sorted(places,key=lambda a:a[1])
summary['contextual']=contextual
stats['direct_geography_links']=geo
save(w/'eval.json',summary)
save(dest/'summary.json',stats)
print(json.dumps(stats)[:900])
