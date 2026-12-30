"""Generate proposals only. Run from the directory containing edit.py."""
from collections import Counter, defaultdict
import re

IDs, kinds, desc, roles, inputs, names = {}, {}, {}, {}, {}, defaultdict(list)
for line in open('../words.tsv', encoding='utf8'):
    key, role, number, kind, d, notation = line.rstrip('\n').split('\t')
    IDs[key], kinds[key], desc[key], roles[key] = number, kind, d, role
    names[number].append(key)
for line in open('../links.tsv', encoding='utf8'):
    key, current, source = line.rstrip('\n').split('\t')
    inputs[key] = tuple(source.split())
assert IDs.keys() == inputs.keys()

def lemma(key):
    return key.rsplit('_s',1)[0]

def packed(key):
    return re.sub(r'(\d+)$', r'_s\1', key)

def counted(text):
    return len(re.findall("[A-Za-z0-9'-]+", text))

def eligible(key):
    return kinds[key] in {'base','word'}

def repeats(key, deps):
    return any(IDs[key]==IDs[i] for i in deps)

def mutual(key, deps):
    return any(repeats(key, inputs[i]) for i in deps)

def clean_text(d):
    return ' '.join(d.strip().split())

# A conservative surface check. A retained content word must have a label,
# its own or that of a multiword expression. The term list here is grammar.
grammar=set("""a an the on at with from in to of by during after before for between
or and but nor than among under over through into as against without upon within
toward out off up down away apart around about across along beyond beside
that which where when who whom whose while oneself himself herself itself
one's its their his her them they you your our it something anything another
either both some any such other each one two three four five six seven eight
nine ten many all more than less especially can may must would will to e.g
usually often especially sometimes also etc""".split())

def forms(x):
    plurals={x,x+'s',x+'es',x+'d',x+'ed',x+'ing',x+'er',x+'est',x+"'s"}
    if x.endswith('y'):
        plurals |= {x[:-1]+'ies',x[:-1]+'ied'}
    if x.endswith('e'):
        plurals |= {x[:-1]+'ing',x+'r',x+'st'}
    if len(x)>1:
        plurals |= {x+x[-1]+'ing', x+x[-1]+'ed'}
    if x=='be':
        plurals |= {'is','are','were','was','being','been'}
    if x=='have':
        plurals |= {'had','has','having'}
    if x=='do':
        plurals |= {'did','done'}
    for root,irr in [('give','given gave'),('go','went gone'),('man','men'),('woman','women'),('child','children'),('leaf','leaves'),('life','lives'),('tooth','teeth'),('foot','feet'),('make','made'),('see','seen saw')]:
        if x==root:
            plurals.update(irr.split())
    return plurals

def lex(s):
    return re.findall("[a-z]+(?:'[a-z]+)?",s.lower())

def vocabulary(deps):
    return {w for k in deps for b in lex(lemma(k)) for w in forms(b)}

def audit(d, deps):
    tokens=set(lex(d))
    words=vocabulary(deps)
    if tokens - words - grammar:
        return False
    if any(not vocabulary([k]).intersection(tokens) for k in deps):
        return False
    return True

# Literal senses of common false friends cannot be assumed in formulae.
problem=set("""act_s1 certain_s1 various_s1 involve_s1 relate_s1 usually_s1
about_s2 strong_s9 old_s2 have_s2 make_s18 thing_s2 use_s1
male_s5 place_s2 small_s4 cause_s7 area_s2 american_indian_s1 family_s1
western_s3 job_s1 interest_s1 part_s1 first_s1 language_s1
words_s1 material_s6 particular_s4 term_s1 class_s1""".split())

# Keep distinct concepts distinct when edited definitions could coincide.
sources=defaultdict(set)
for k in IDs:
    sources[(roles[k],desc[k].lower())].add(IDs[k])
out={}
polysemy=Counter((lemma(i),roles[i]) for i in IDs)
allowed=set('''be2 characteristic5 color1 person1 someone1 people1 thing8
inhabitant1 eye1 plant2 short7 hair1 not1 high8 large2 low6 small3
resemble1 shape1 body1 culture3 strong1 make5 location1 very3 group1
organism1 person1'''.split())
def propose(k,d,deps,reason,*,manual=False,review=False):
    if not eligible(k):
        return
    deps=tuple(dict.fromkeys(deps))
    d=clean_text(d)
    assert all(i in IDs for i in deps),(k,deps)
    if (not deps or repeats(k,deps) or not d or d==desc[k] or
            (d.rstrip('.').lower()==lemma(k).replace('_',' '))):
        return
    if len(deps)==1 and roles[deps[0]]==roles[k]:
        return
    if not manual:
        if (len(deps)>=len(inputs[k]) or len(d)>=len(desc[k]) or
            (sources.get((roles[k],d.lower()),set())-{IDs[k]})):
            return
        # Only explicit grammatical articles, prepositions, and conjunctions
        # may follow in the templates. No ellipses or incomplete compounds.
        if re.search(r'\b(?:and|or|an?|the|for|either|not|from|to|of|that|which|with|as|by|than|into|who|on)\s*$',d) or d[-1] in ',;:-':
            return
        if d.count('(')!=d.count(')') or 'etc.' in d or '`' in d:
            return
        if not audit(d,deps):
            return
        if re.search(r'\b(?:or|and) (?:[a-z-]+ing|[a-z-]+ed)\b',d) and d.startswith('with '):
            return
        if len(d.split())==1:
            return
        if re.search(r'\b(?:being not|with a [aeiou]|with an [bcdfgjklmnpqrstvwxyz]|with the property of|with a tendency to|with a quality of|a public institution|of or characteristic of or)\b',d):
            return
        review |= bool(set(deps)&problem) or len(deps)>5
        review |= any(polysemy[lemma(i),roles[i]]>2 and ''.join(i.rsplit('_s',1)) not in allowed for i in deps)
        review |= any(i in deps for i in ('unit_s1','force_s6','side_s1','branch_s1','place_s1','function_s1','time_s1','character_s1'))
        review |= bool(re.search(r'\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\b',d))
        review |= reason in {'detach trailing example','omit quoted variant'}
    review |= mutual(k,deps) or (manual and len(deps)>=len(inputs[k]) and not repeats(k,inputs[k]))
    if set(deps)==set(inputs[k]):
        return
    out.setdefault((k,d),(' '.join(deps),reason,'review' if review else 'ready',manual))

# Contextual edits anchored to individual senses. Labels in the cards use
# lemma + sense number as a compact literal spelling of lemma_s<number>.
# Propagate only to synonyms with the identical gloss, never to related
# concepts merely sharing a spelling.
def card(text):
    for row in text.strip().splitlines():
        if row.startswith('#') or not row.strip():
            continue
        name,d,items=row.split('|')
        k=packed(name.strip('?'))
        deps=[packed(i) for i in items.split()]
        assert k in IDs,k
        assert all(i in IDs for i in deps), (k,deps)
        for other in names[IDs[k]]:
            if desc[other]==desc[k] and roles[other]==roles[k]:
                reason=('resolve reflexive wording' if repeats(k,inputs[k]) else 'retain distinctive clause')
                propose(other,d,deps,reason,manual=True,review=name.startswith('?'))

def shorten(k):
    d=desc[k]
    dep=inputs[k]
    p=roles[k]
    if not dep or not eligible(k):
        return
    def prefix(regex,drop,add,reason,*,new=(),test=None,review=False):
        m=re.match(regex,d)
        if not m or not all(lemma(i) in names for i,names in zip(dep,drop)) or len(dep)<=len(drop):
            return
        tail=d[m.end():]
        rest=dep[len(drop):]
        if not tail or re.match(r'(?:and|or|but|than|also|either|both)\b',tail):
            return
        if test and not test(tail,rest):
            return
        if any(vocabulary([i]) & set(lex(tail)) for i in dep[:len(drop)]):
            return
        propose(k,add+tail,tuple(new)+rest,reason,review=review)

    if p=='adjective':
        # Restrict the topic of 'of' to actual noun phrases. Retain any
        # explicit distinctiveness ('or characteristic of').
        def topic(t,r):
            return (roles[r[-1]]=='noun' and all(roles[i] in {'noun','adjective'} for i in r)
                and not re.search(r'[();,:]|\b(?:involving|having|typical|pertaining|related|relating|denoting|characteristic|responsible|resembling|concerned|dealing|causing|associated)\b',t))
        prefix(r'of or (?:relating|pertaining|related) to ',[{'relate','pertain','related'}],
               'of ','topical of-phrase',test=topic)
        prefix(r'(?:of or )?(?:relating|pertaining|related) to or characteristic of ',[{'relate','pertain','related'}],
               'of or characteristic of ','retain explicit characteristic',
               test=lambda t,r:r[0]=='characteristic_s5' and len(r)>1 and topic(t,r[1:]))
        def feature(t,r):
            return (roles[r[0]]!='verb' and any(roles[i]=='noun' for i in r)
                    and not re.search(r'[;():]|\b(?:been|having|being|marked|showing|causing|making|made|becoming|show|lack|followed|used|occurring)\b',t))
        prefix(r'having ',[{'have'}],'with ','attributive with-phrase',test=feature)
        prefix(r'(?:marked|characterized|characterised|distinguished) by ',
               [{'mark','marked','characterize','characterise','distinguish'}],
               'with ','feature as a with-phrase',test=feature,
               review=bool(re.search(r'\b(?:tendency|desire|capacity|ability|absence|presence|quality|possibility|process|degree)\b',d)))
        prefix(r'(?:made|composed|consisting) of ',[{'make','compose','consist'}],
               'of ','material phrase',test=topic,review=True)
    elif p=='noun':
        def gerund(t,r):
            return (roles[r[0]]=='verb' and t.split()[0].endswith('ing')
                    and t.split()[0] in vocabulary([r[0]])
                    and not re.search(r'[;():]|\b(?:which|that|while|where|who|whose)\b',t))
        prefix(r'(?:the|an) act of ',[{'act'}],'','action expressed by gerund',test=gerund)
        prefix(r'the (?:process|activity) of ',[{'process','activity'}],'',
               'process expressed by gerund',test=gerund,review=True)
        def being(t,r):
            return (r[0]=='be_s2' and len(r)>1 and roles[r[1]] in {'adverb','adjective','noun'}
                and not re.search(r'[;():]|\b(?:which|that|while|where|who|whose|another|itself)\b',t))
        prefix(r'the (?:quality|property|state|condition) of (?=being )',[{'quality','property','state','condition'}],
               '','nominal being-phrase',test=being)
        prefix(r'the trait of (?=being )',[{'trait'}],'','trait as nominal predication',test=being,review=True)
        # Keep profession, office and all object/complement phrases intact.
        if len(dep)>=3 and dep[1]=='be_s2' and re.fullmatch(r'(?:a |an |the )?(?:person|someone|somebody|man|woman|child|worker|animal|plant) who is [^;(),]+',d):
            left,right=d.split(' who is ',1)
            if roles[dep[2]] in {'adjective','adverb'} and not re.search(r'\b(?:or|and|but|that|who|which|can|must|will|is|are|was|be)\b',right):
                if ' ' in right:
                    if re.search(r'\b(?:in|of|with|for|on|from|by|at|to|about|as|through)\b',right):
                        propose(k,left+' '+right,dep[:1]+dep[2:],'reduced relative clause')
                elif left in {'a person','a man','a woman','a child'}:
                    article='an' if right[0] in 'aeiou' else 'a'
                    propose(k,article+' '+right+' '+left[2:],dep[2:]+dep[:1],'attributive adjective',
                            review=right.startswith(('h','u','one','eu','a')))
    elif p=='verb':
        # make_s5 explicitly glosses the causing of being or becoming.
        if len(dep)>2 and dep[0]=='cause_s6' and dep[1] in {'be_s2','become_s1'}:
            prefix(r'cause to (?:be|become) ',[{'cause'},{'be','become'}],
                   'make ','causative make',new=['make_s5'],
                   test=lambda t,r:roles[r[0]]=='adjective' and not re.search(r'[;():,]|\b(?:or|and|to|that|an?|the)\b',t))
    # Only attested examples, never restrictive parentheticals. Split retained
    # and excised tokens independently. A repeated token cannot disappear.
    m=re.fullmatch(r'(.{18,}?)(?: \((?:such as|for example|e\.g\.,?|as in|as for example) [^()]+\)|; (?:such as|for example|e\.g\.,?|as in) .+)',d)
    if m:
        td=m[1]
        keep=[i for i in dep if vocabulary([i])&set(lex(td))]
        if len(keep)>=3 and counted(td)>=5:
            propose(k,td,keep,'detach trailing example',review=('as in ' in d or bool(re.search(r'\b(?:such|especially|usually|often|typically|example)\b',td))))

    # Remove variant spelling, usage note or cross-reference, not a scoped
    # domain or a register specification applying to the target itself.
    m=re.fullmatch(r"(.+?) \(`[^']+' is (?:sometimes |often )?(?:used )?informally for `[^']+'\)",d)
    if m:
        keep=[i for i in dep if vocabulary([i])&set(lex(m[1]))]
        if keep:
            propose(k,m[1],keep,'omit quoted variant')

# Manual sense cards are inserted below.
card("""
europe1|the second smallest continent|second13 small3 continent1
europe1|the continent that forms a vast peninsula of Eurasia|continent1 form18 vast1 peninsula1 eurasia1
?live1|have one's home in|have2 home1
?live1|occupy an area as a home|occupy2 area1 home1
variety1|a collection of different sorts of things|collection1 different1 sort1 thing8
?perform1|carry out an action|carry_out2 action1
?dark7|of a color low in brightness|color1 low6 brightness1
greek3|of or characteristic of Greece, its people or their language|characteristic5 greece1 people1 language1
?deep4|relatively strong in its effect|relatively1 strong1 effect1
?connect1|fasten or put together two or more pieces|fasten1 put_together1 piece1
?found2|bring an organization or undertaking into existence|bring2 organization1 undertaking1 existence1
easily1|with ease|ease1
germany1|a central European republic reunited in 1990|central3 european2 republic2 reunite2
remember1|have a recollection of|have2 recollection3
?require1|call for something as useful, just or proper|call_for1 useful2 just1 proper1
raise5|increase the level or amount of something|increase7 level1 amount3
land1|the ground on which real estate is situated|ground1 real_estate1 be2 situated1
?glossy3|of paper, fabric or leather with a smooth, shiny surface|paper1 fabric1 leather1 smooth5 shiny1 surface1
father1|a male parent|male4 parent1
father1|a man who begets a child|man1 beget1 child2
living5|of persons who are alive|person1 be2 alive1
mother1|a woman who has given birth to a child|woman1 give_birth1 child2
?practice6|carry out the work of a job or profession|carry_out2 work1 job1 profession2
?release13|let something out of one's grip|let3 grip1
?cause7|make someone act in a specified manner|make5 someone1 act7 specified1 manner1
financial1|of money or its management|money1 management1
financial1|of or relating to finance|relate2 finance3
iran1|a theocratic Islamic republic in the Middle East in western Asia|theocratic1 islamic1 republic2 middle_east1 western5 asia1
?superior7|of high quality or performance|high8 quality2 performance3
?incline3|have a tendency or disposition to do or be something|have3 tendency2 disposition3 do4 be2
?admit1|declare something to be true or real|declare4 be2 true3 real4
crown1|the reigning monarch as a symbol of the power and authority of a monarchy|reigning1 monarch1 symbol2 power1 authority1 monarchy1
?average7|approximating the statistical norm or expected value|approximate1 statistical1 norm2 expected_value1
?terrorist1|a radical who employs terror as a political weapon|radical3 employ2 terror4 political1 weapon2
?rose1|a shrub of the genus Rosa|shrub1 genus_rosa1
chew3|bite and grind food with the teeth|bite10 grind9 food2 tooth1
fit6|be the right size or shape|be2 right13 size1 shape1
free2|grant freedom from confinement|grant12 freedom1 confinement3
?open5|cause to become open|cause6 become1 open16
sticky1|with the properties of an adhesive|property2 adhesive1
purchase5|acquire something in exchange for money|acquire1 exchange4 money1
purchase5|acquire something by a financial transaction|acquire1 financial1 transaction1
open7|become open|become1 open16
partner1|the person to whom one is married|person1 be2 married2
destroy2|damage irreparably|damage6 irreparably1
?hire3|engage someone for paid work|engage8 someone1 paid1 work1
groove1|a long narrow furrow cut by a natural process or a tool|long3 narrow6 furrow2 cut26 natural_process1 tool1
?moderately1|to a sufficient but limited degree|sufficient1 limited2 degree2
?declare4|state that something is so|state9 be2 so4
toothed3|with an irregularly notched margin as though gnawed|irregularly4 notched1 margin1 gnaw1
?earn1|receive money as salary, wages or the proceeds of a transaction|receive1 money1 salary1 wage1 proceeds1 transaction1
?stop14|prevent something from happening or developing|prevent1 happen1 develop5
?take6|get something into one's hands|get2 hand1
marked1|easily noticeable|easily1 noticeable1
save2|protect from ruin, destruction or harm|protect1 ruin4 destruction1 harm2
represent4|be a delegate, spokesperson, proxy or substitute for someone|be2 delegate1 spokesperson1 proxy1 substitute1 someone1
western3|of or characteristic of the West|characteristic5 west1
prove2|show by evidence that something is valid|show7 evidence1 be2 valid1
?put_together1|create by combining components or members|create2 combine5 component3 member1
?disapproval2|the expression of a feeling of disapproval|expression3 feeling1 disapproval1
use_up1|expend all of a resource or material|expend1 all1 resource1 material1
?open19|visible to all|visible1 all1
?perform2|carry out a function|carry_out2 function3
wholly1|to the full extent|full7 extent1
?take_on1|come to have a certain form, attribute or aspect|come5 have3 certain1 form3 attribute1 aspect1
?korea1|the Asian peninsula separating the Yellow Sea from the Sea of Japan|asian2 peninsula1 separate3 yellow_sea1 sea_of_japan1
?portray1|describe in words|describe2 words1
circumstance2|the set of facts surrounding a situation or event|set1 fact1 surround2 situation2 event1
?nile1|the river that flows north through eastern Africa into the Mediterranean|river1 flow8 north9 eastern1 africa1 mediterranean1
?hook2|a sharp curve or crook|sharp15 curve1 crook2
?yugoslavia2|a former country of southeastern Europe formed in 1918 and bordering the Adriatic Sea|former3 country2 southeastern1 europe1 form17 border6 adriatic_sea1
stress1|the relative prominence of a syllable or musical note|relative3 prominence1 syllable1 musical_note1
?belgian2|of or characteristic of Belgium or its people|characteristic5 belgium1 people1
biennial1|a plant whose life cycle normally takes two seasons from germination to death|plant2 life_cycle2 normally1 take4 season2 germination1 death1
?cortex1|the layer of unmyelinated neurons forming the grey matter of the cerebrum|layer5 unmyelinated1 neuron1 form18 grey_matter1 cerebrum1
?extract6|separate by distillation|separate7 distillation1
socialist2|advocating or following the principles of socialism|advocate3 follow19 principle3 socialism1
outdoor2|of the outdoors or activities there|outdoors1 activity1 there2
scramble4|climb awkwardly|climb4 awkwardly1
virgin_mary1|the mother of Jesus|mother1 jesus1
bewilder1|be a mystery to someone|be2 mystery1 someone1
fowl2|the flesh of a wild or domestic bird used as food|flesh1 wild4 domestic5 bird1 use8 food2
lava1|molten rock issuing from a volcano|molten1 rock2 issue15 volcano2
pitted1|with cell-like cavities|cell-like1 cavity1
?suffering3|psychological pain|psychological1 pain2
jacob2|the son of Isaac and brother of Esau who fathered the twelve patriarchs of Israel|son1 isaac1 brother1 esau1 father9 patriarch3 israel2
?force12|urge or constrain a person to act|urge3 constrain2 person1 act6
?unmarried1|not married or relating to that state|not1 married2 relate2 state2
?gymnospermophyta1|plants with naked seeds not enclosed in an ovary|plant2 naked5 seed2 not1 enclose3 ovary1
?taliban1|a fundamentalist Islamic militia that took Kabul in 1996|fundamentalist2 islamic1 militia1 take23 kabul1
constantinople1|the largest city and former capital of Turkey, rebuilt on the site of ancient Byzantium|large2 city1 former3 capital3 turkey2 rebuild1 site1 ancient3 byzantium1

?noah1|the Hebrew patriarch who saved his family and the animals from the flood by building an ark|hebrew3 patriarch3 save4 family4 animal1 flood1 build3 ark2
reflect2|think deeply about a subject|think4 deeply1 subject1
reindeer1|an Arctic deer with large antlers in both sexes|arctic3 deer1 large2 antler1 both1 sex2
david3|the second king of the Israelites, who killed Goliath|second13 king1 israelite1 kill3 goliath1
?grating4|unpleasantly harsh in sound|unpleasantly1 harsh2 sound2
?correlation_coefficient1|a statistic from −1 to +1 representing how closely two variables co-vary|statistic1 represent5 closely1 variable2 co-vary1
""")
card("""
?ability1|the quality that enables someone to perform|quality1 enable1 someone1 perform1
?ability1|the quality that permits or facilitates achievement|quality1 permit5 facilitate1 achievement1
absolutely2|totally and definitely|totally1 definitely1
abstract7|existing only in the mind|exist1 only3 mind1
achromatic_color1|a color without hue|color1 hue1
?act2|something people do or cause to happen|people1 do4 cause6 happen1
acorn1|the nut of an oak tree|nut1 oak_tree1
?admiral1|the supreme commander of a fleet|supreme2 commander1 fleet4
abel2|the son of Adam and Eve who was killed by Cain|son1 adam1 eve1 kill3 cain1
abraham1|the first of the Old Testament patriarchs and father of Isaac|first7 old_testament1 patriarch3 father1 isaac1
?administrative1|of or responsible for administration|responsible1 administration1
?have2|possess something concrete or abstract|possess2 concrete4 abstract7
?use8|make something work for a particular purpose|make5 work11 particular4 purpose1
united_states1|the North American republic of 50 states|north_american2 republic2 state1
?people1|a group of human beings|group1 human_being1
?people1|persons taken collectively|person1 take8 collectively1
?resemble1|be similar to|be2 similar1
?resemble1|bear a likeness to|bear3 likeness1
?yellow3|of the color between green and orange in the color spectrum|color1 green1 orange2 color_spectrum1
red5|of the color next to orange at the end of the color spectrum|color1 orange2 end1 color_spectrum1
red5|of a color resembling that of blood|color1 resemble1 blood1
?member1|one of the persons who compose a social group|person1 compose1 social_group1
language1|a systematic means of communication through sounds or conventional symbols|systematic1 means2 communication1 sound1 conventional6 symbol1
?wood1|the hard fibrous substance under the bark of trees|hard3 fibrous1 substance1 bark1 tree1
?form2|a category distinguished by a shared characteristic or quality|category2 distinguish3 share6 characteristic1 quality1
?area1|a geographical region with an indefinite boundary|geographical_region1 indefinite1 boundary1
?africa1|the second largest continent, south of Europe|second13 large2 continent1 south7 europe1
?man1|an adult male person|adult3 male4 person1
?woman1|an adult female person|adult3 female3 person1
?mark18|be a distinctive feature, attribute or trait of|be2 distinctive1 feature1 attribute1 trait1
?species1|a taxonomic group whose members can interbreed|taxonomic_group1 member2 interbreed1
?money1|the most common medium of exchange, serving as legal tender|most3 common5 medium_of_exchange1 serve2 legal_tender1
?develop1|create something new, such as a product or an idea|create2 new1 product1 idea1
drug1|a substance for use as a medicine or narcotic|substance1 use1 medicine2 narcotic1
?classification1|arranging things in classes or categories of the same type|arrange1 thing8 class1 category1 same3 type1
?locate1|discover the location of something|discover1 location1
?property1|a tangible or intangible possession|tangible1 intangible3 possession2
?order1|a command from a superior that must be obeyed|command1 superior1 obey1
?free13|able to act at will, without compulsion or restraint|able3 act6 at_will1 compulsion3 restraint1
?normal2|conforming to or constituting a norm or standard|conform_to3 constitute1 norm1 standard1
?character1|an imaginary person in a work of fiction|imaginary2 person1 work2 fiction1
engage1|carry out or participate in an activity|carry_out2 participate2 activity1
?play1|a dramatic work intended for actors to perform on a stage|dramatic_work1 intend1 actor1 perform3 stage3
kill3|cause to die|cause6 die4
?lose1|fail to keep or maintain something|fail1 keep6 maintain1
?meaning1|the message intended or expressed|message1 intend1 express4
?method1|a way of doing something, especially a systematic one|way1 do4 especially1 systematic1
?statement1|a message expressed in words|message1 express4 word1
world_war_ii1|the war between the Allies and the Axis from 1939 to 1945|war1 allies1 axis3

?trade8|engage in buying and selling|engage1 buy2 sell2
?trade10|be sold at a certain price or under certain conditions|sell3 certain1 price2 condition7
?literature2|the humanistic study of a body of creative writing|humanistic3 study6 body6 creative1 writing2
hearing4|hearing attentively|hear1 attentively1
magnoliophyta1|flowering plants that produce seeds enclosed in an ovary|flowering3 plant2 produce2 seed2 enclose3 ovary1
cedar3|a tree of the genus Cedrus|tree1 genus_cedrus1
lighthearted1|carefree and happy|carefree1 happy1
?sweetly1|in an affectionate or loving manner|affectionate1 loving1 manner1
?grating4|having an unpleasantly harsh sound|have3 unpleasantly1 harsh2 sound1
chainlike1|with the form of a chain|form3 chain3
?announce2|state something publicly or officially|state9 publicly1 officially1
give_suck1|feed with milk from the breast|feed3 milk2 breast2
drink_down1|drink something entirely|drink6 entirely1

?written_symbol1|a symbol in writing or print|symbol1 writing2 print1
?germinate1|produce buds or branches|produce2 bud1 branch2
?personnel2|the department responsible for hiring, training and placing employees|department1 responsible1 hire3 train10 place25 employee1
parent1|a person who begets, gives birth to, or raises a child|person1 beget1 give_birth1 raise10 child2
?prepare2|make food ready to eat by applying heat|make5 food2 ready7 eat1 apply6 heat1
?lay6|produce eggs|produce2 egg1

""")
for key in IDs:
    shorten(key)
ambig=defaultdict(set)
for (key,d),(_,_,_,manual) in out.items():
    ambig[roles[key],d.lower()].add(IDs[key])
tally=Counter()
with open('proposals.tsv','w',encoding='utf8') as stream:
    for (key,d),(ins,reason,status,manual) in out.items():
        if len(ambig[roles[key],d.lower()])>1 and not manual:
            continue
        print(key,d,ins,reason,status,sep='\t',file=stream)
        tally[reason,status]+=1
print(sum(tally.values()),tally)
# Assert invariants and report coverage from the actual emitted rows.
seen=set()
base_targets=set()
base_self=set()
with open('proposals.tsv',encoding='utf8') as stream:
    for row in stream:
        k,d,raw,reason,status=row.rstrip('\n').split('\t')
        deps=raw.split()
        assert d and reason and eligible(k) and deps and not repeats(k,deps)
        assert status in ('ready','review') and set(inputs[k])!=set(deps)
        assert status!='ready' or not mutual(k,deps)
        seen.add(k)
        if kinds[k]=='base':
            base_targets.add(k)
            if repeats(k,inputs[k]):
                base_self.add(k)
print('ready',sum(q for (_,s),q in tally.items() if s=='ready'))
print('targets',len(seen),'base',len(base_targets),'base self',len(base_self))
