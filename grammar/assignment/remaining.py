"""Contextual hypotheses for grammatical tokens in dictionary glosses.

The fallback tier records an interpretation compatible with the construction,
without claiming that the text uniquely supports it. No record IDs are used.
"""
import re

_BE = set("be is are been was were being".split())
_HAVE = set("has have had having".split())
_PART = set(("made kept shown put set cut left lost won hung got held caught drawn built"
             " taught bought seen born known thought sent written taken read torn worn"
             " split spread cast shed sunk bound broadcast found borne spread laid grown"
             " done struck fed dug hurt shot fit driven sung brought sold heard felt"
             " run undergone said hit sought bent meant led given shut spent paid").split())
_N = r"(?:\d+(?:[.,]\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twenty|hundred|thousand|million)"
_TIME = r"(?:hours?|minutes?|seconds?|days?|months?|weeks?|years?|centur(?:y|ies)|seasons?|periods?|time|night|morning|summer|winter|spring|autumn|noon|midnight|evening|dawn|era|decades?|lifetime|life)"
_PLURAL = set("people children fish teeth feet mice men women phenomena data fungi bacteria species cattle".split())


def choose(text, spans, index, labels, pos, old):
    a,b = spans[index][:2]
    w = text[a:b].lower()
    left = text[:a].lower()
    raw = text[b:].lstrip()
    right = raw.lower()
    def tag(offset):
        j = index + offset
        if not 0 <= j < len(spans):
            return '', '', ''
        x,y,refs = spans[j][:3]
        surface = text[x:y].lower()
        if len(refs) == 1:
            return surface, labels[refs[0]].rsplit('_s',1)[0], pos[refs[0]]
        return surface, surface, ''
    def cue(num, why):
        return w.replace("'", "") + '_g' + str(num), 'cue', why
    def guess(num, why):
        return w.replace("'", "") + '_g' + str(num), 'tentative', why
    def before(pattern):
        return re.search(r'\b(?:'+pattern+r')\b', left[-78:])
    def after(pattern):
        return re.match(r'(?:'+pattern+r')\b', right)
    def obj(pattern):
        return re.match(r"(?:(?:[\w'-]+) ){0,3}(?:"+pattern+r')\b', right)

    p,prev,pp = tag(-1)
    n,nxt,np = tag(1)
    m,second,mp = tag(2)
    if left[-1:] in ("'",'"','“','‘','`') and text[b:b+1] in ("'",'"','”','’'):
        return None
    if w == 'i' and (re.search(r'\b(group|war|type|class|letter|factor) $',left) or raw.startswith(('=','/','-'))):
        return None
    if w == 'provided':
        if n == 'that' or p not in _BE and n in ('you','he','she','it','they','we'):
            return cue(1,'conditional_clause')
        return None
    if w == 'that':
        if p == 'so':
            intended = re.search(r'\b(?:can|may|could|might|will|would|should)\b',right[:60]) or before(
                'designed|arrange[ds]?|adjusted|allow|ensure|enables?|purpose|in order|intended')
            return guess(7 if intended else 6,'so_that')
        if p == 'such' or left.endswith('in such a way '):
            return guess(6,'result_clause')
        if n in ('which','who','whose','of') or p in ('like','than') and n in ('in','on','at','from'):
            return cue(4,'demonstrative_substitute')
        if after(r'part|portion|time|place|area|person|period|side|point|year|region|date|name|country|day|way') and (
                p in ('for','from','by','before','after','at','of','to','in','since','on','during','with') or not left or m in ('of','which','that')):
            return guess(4,'anaphoric_determiner')
        if n in ('much','many','far','long') and p in ('not','never','quite','only'):
            return cue(5,'demonstrated_degree')
        if p in ('in','except') and n in ('a','an','the','it','they','he','she','there','some','one','all'):
            return cue(2,'clausal_complement')
        if prev in ('argue','teach','show','reveal','prove','hold','indicate','promise','wish','ensure','report',
                    'require','mean','demonstrate','guarantee','sense','suggestion','message','conclusion','convince',
                    'evidence','imply','rule','proof','argument','law','concept','explain','maintain','knowledge',
                    'feeling','fear','demand','condition','awareness','idea','proposal','postulate','belief','theory',
                    'assume','doctrine','assumption','believe','suppose','claim','hope','see','regret','fact','understand',
                    'agree','teach','accept','specify','thought','certainty','understanding','showing','say','recognize',
                    'agree','report','discover','insist','propose','assert','explanation','conclude','determine','tell') and (
                    np == 'noun' or n in ('the','a','an','he','she','it','they','there','any','all','each','one','this','nothing','no','something','we','you')):
            if old == 'that_g2':
                return old,'cue','archive'
            return guess(2,'content_predicate')
        if not old:
            if np=='verb' or n in _BE | _HAVE or n in ('may','must','will','can','would','should','does','did','do','could','might'):
                return cue(1,'relative_predicate')
            if np=='adverb' and (mp=='verb' or m in _BE | _HAVE):
                return cue(1,'modified_relative_predicate')
            if pp=='adjective' and p in ('sure','certain','aware','clear','obvious','possible','afraid','likely','true','necessary'):
                return cue(2,'content_adjective')
            if pp=='verb' and p not in ('called','known','named','made','used','produced') and not p.endswith(('ed','ing')):
                return guess(2,'verb_complement')
            return guess(1,'gloss_relative')
    if w == 'it':
        if after(r'(?:is|was|becomes|seems|would be|will be|may be|might be|can be|appears) (?:\w+ ){0,2}(?:necessary|possible|impossible|easy|hard|difficult|safe|dangerous|legal|illegal|important|likely|true|clear|obvious|desirable|certain|useful|essential|time) (?:for|to|that)') or (
            prev in ('make','find','consider','think','render') and after(r'(?:\w+ ){1,3}(?:for|to|that)')):
            return cue(3,'extraposed_content')
        if after(r'rains|rained|snows|snowed|is raining|is snowing'):
            return cue(2,'weather')
        if after(r'(?:is|was) [\w-]+ who'):
            return guess(4,'focus_clause')
        if old == 'it_g3' or not old:
            return guess(1,'referential_gloss')
    if w == 'each' and right.startswith('other'):
        return cue(2,'reciprocal')
    if w == 'other' and p == 'each':
        return cue(3,'reciprocal')
    if w == 'some' and after(r'species|people|children|men|women|bacteria|fungi'):
        return guess(1,'plural_subset')
    if w == 'under':
        if after(r'normal conditions|normal circumstances'):
            return cue(3,'conditions')
        if after(r'one commander'):
            return cue(2,'commander')
        if after(r'study|treatment|repair|attack|arrest|examination|discussion|way'):
            return guess(7,'ongoing_activity')
    if w == 'between' and old == 'between_g3' and not after(_N):
        return guess(4,'relational_participants')
    if w=='where' and prev in ('situation','condition','case','circumstance','system','process','instance','event','state','example'):
        return guess(3,'abstract_setting')
    if w == 'when' and re.search(r'\b(?:1\d{3}|20\d\d)\b[, ]*$',left):
        return cue(1,'dated_relative')
    if w in ('you','your') and re.search(r"[`“][^’'”]*$",left):
        return guess(1,'quoted_address')
    if w == 'this' and after(r'time|moment|day|week|year|place|instant') and (not left or p in ('at','to','of','in','until','from','during')):
        return guess(1,'deictic_time_place')
    if w in ('they','them','their','themselves'):
        single = re.search(r"\b(?:someone|somebody|anyone|everyone|a person|the person|an individual|a player|the player|a patient|a child|a student|a woman|a man|each \w+)\b[^,;.]{0,65}$",left)
        if single and not re.search(r"\b(?:they|people|children|persons|individuals|players|members|animals|things|others|men|women|those)\b",single[0]):
            return guess(3 if w=='themselves' else 2,'possible_singular_antecedent')
    if old:
        return old,'cue','archive'

    if w in ('who','which','whom','whose'):
        if re.search(r'[,;(]\s*(?:in |of |for |to |by |from )?$',left):
            return guess(3 if w=='whose' else 2,'supplementary_relative')
        if prev in ('learn','discover','decide','ask','determine','know','show','indicate','see','find_out','identify') or '?' in right and not left:
            return guess(2 if w=='whose' else 3,'indirect_question')
        if w in ('who','whom') and p in ('to','from','for','of') and not before(r'person|someone|man|woman|people'):
            return guess(4,'selected_person')
        if p in ('and','or','but','through','along','with','between','on','from','at','in') or left.endswith(') '):
            return cue(1,'relative_continuation')
        return guess(1,'gloss_relative')
    if w == 'when':
        if prev in ('time','day','period','age','occasion','stage','point','instant','moment','hour','season'):
            return cue(1,'temporal_antecedent')
        if np == 'verb' and n.endswith('ing') or after(r'(?:\w+ ){0,4}(?:was|were|had|died|became|began|came|ended|began|went|tried|won|fell)'):
            return guess(4,'simultaneous_event')
        if p in ('only','occurs','produced','results','especially','used','happens') or np=='verb' and n.endswith('ed'):
            return guess(3,'trigger_condition')
        return guess(3,'generic_gloss_condition')
    if w == 'where':
        return guess(3 if before(r'situation|cases?|conditions?|contexts?') else 1,'relative_setting')
    if w == 'what':
        return guess(2 if prev in ('ask','determine','learn','discover','know','decide','wonder') else 1,'interrogative_or_fused')
    if w == 'how':
        if np in ('adjective','adverb'):
            return cue(2,'gradable_property')
        return guess(1 if '?' in right or prev in ('ask','wonder') else 3,'manner_clause')
    if w == 'why':
        return guess(2 if prev in ('reason','explanation','explain','cause') else 1,'reason_clause')
    if w in ('wherein','whoever','whenever'):
        return guess(2 if (w=='wherein' and p in ('respect','way','sense')) or n in ('may','wishes','desired','convenient') else 1,'relative_clause')
    if w == 'whatever':
        return guess(3 if not n or p in ('no','any','nothing','none') else 2 if not left and ',' in right else 1,'free_relative')
    if w == 'whether':
        return guess(1 if prev in ('see','assess','test','know','consider','depend','decide','determine','check','ask','show','indicate','question','verify','learn','on','of','to') or ' or ' not in right else 2,'alternative_clause')

    if w in _BE | _HAVE:
        k=1
        while k<5 and (np=='adverb' or n in ('not','never','also','often','usually','now','sometimes','commonly')):
            k+=1
            n,nxt,np = tag(k)
        part = n in _PART or n.endswith(('ed','en','wn','lt','nt','pt','ung','unk','orn','ood'))
        if w in _HAVE:
            if part or n=='been':
                return guess(2,'perfect_participle')
            if n=='to':
                return cue(3,'obligation')
            return guess(6 if p in ('which','that','it') else 1,'nominal_complement')
        if n.endswith('ing') and np=='verb' and w!='being':
            return cue(5,'progressive_participle')
        if part and np=='verb':
            return cue(4,'passive_participle')
        if part and (np!='adjective' or ' by ' in right) and np!='noun' and n not in ('fit','present','open','different','important','absent','ancient','common','silent','green','sufficient'):
            return guess(4,'possible_passive')
        if n in ('here','there','inside','outside','above','below','near','behind','beside','between','under','located','situated') or n in ('in','on','at') and not obj(r'state|condition|use|effect|form|progress|force|power|danger|contact|charge|motion|trouble|order|place of'):
            return guess(7,'locative_predicate')
        if n=='the' or np=='noun' and raw[:1].isupper():
            return guess(2,'identifying_predicate')
        if n=='to' and w!='being':
            return guess(6,'infinitival_predicate')
        return guess(1,'copular_predicate')
    if w in ('can','could','may','might','will','would','must','should','ought'):
        if n=='you' and '?' in right and w in ('can','could','will','would'):
            return cue({'can':4,'could':4,'will':5,'would':6}[w],'request')
        if w=='can':
            if after(r'(?:(?:not|also|easily|sometimes|only|then) ){0,2}(?:be|occur|happen|cause|lead|give rise|develop|result|become|produce|vary|arise|affect|produce|bring about|exist|appear|damage|kill|change)'):
                return guess(2,'possible_outcome')
            if p in ('who','you','he','she','they','people','one','someone','person','player','patient') or after(r'hold|contain|carry|fly|read|write|speak|move|support|use|accommodate|swim|perform'):
                return guess(1,'capability')
            return guess(2 if p in ('it','which','that') else 1,'modal_gloss')
        if w in ('may','might'):
            return guess(2 if before(r'law|permission|authorized|permitted|right|privilege') and w=='may' else 1,'epistemic_modal')
        if w=='could':
            return guess(5 if ' if ' in right or before(r'if') else 1 if before(r'invented|developed|was|were|who|he|she') else 2,'past_or_possible')
        if w=='will':
            return guess(3 if n in ('hold','contain','carry','accommodate','fit','usually','often','always') else 1,'prospective_modal')
        if w=='would':
            return guess(3 if n in ('usually','often','normally','always') else 5,'hypothetical_gloss')
        if w=='must':
            return guess(1 if before(r'person|who|people|one|he|she|you|they|player|law|rule|required|duty|obligation|requirement|payment') else 3,'requirement_or_necessity')
        return guess(2 if n in ('occur','happen','result','appear','arrive') else 1,'normative_modal')

    if w=='some':
        # Look past prenominal modifiers before judging number.
        for j in range(1,5):
            x,lemma,part = tag(j)
            if part=='noun':
                if x in _PLURAL or x.endswith('s') and not lemma.endswith('s'):
                    return cue(1,'plural_head')
                if lemma in ('amount','extent','quantity','water','money','food','material','substance','evidence','energy','attention','influence','time','importance','difficulty','effort','success','interest','knowledge','value','power','information'):
                    return guess(1,'mass_quantity')
                break
            if part not in ('adjective','adverb'):
                break
        if n in ('are','were','have','can','may','with','but','not','from','in','for','that','of','among') or not right or right[0] in ',;.)':
            return guess(1,'indefinite_subset')
        return guess(2,'unspecified_instance')
    if w in ('any','anything'):
        if before(r'no|not|neither|never|without|lack(?:s|ing)?|hardly|absence|unable|if|nothing|fail(?:s|ing)?|cannot|prevent|avoid|free of') or '?' in right:
            return guess(1,'negative_or_conditional_scope')
        return guess(2,'unrestricted_choice')
    if w=='all':
        if n in ('over','around','through','along','together','out','gone','but','about','round'):
            return guess(3,'full_extent')
        if obj(r'water|material|money|time|food|energy|life|way|world|information|power|space|day|night|week|year|light') or n in ('of','its','his','her','your','their'):
            return guess(2,'whole_quantity')
        return guess(1,'distributed_quantifier')
    if w in ('more','much','less','most'):
        if w=='more' and (re.fullmatch(_N,p) or p=='nothing'):
            return guess(3,'added_quantity')
        if w=='less' and p=='much':
            return guess(4,'negative_extension')
        if w=='most' and p=='the' and np=='noun':
            return guess(4,'maximal_quantity')
        if w=='most' and p!='the' and (n in ('are','have','were','people','of') or obj(r'(?:areas|parts|people|places|plants|members|species|countries|animals|groups)')):
            return guess(1,'majority')
        return guess(2 if np in ('adjective','adverb') or n in ('more','less','greater','better') or p=='the' else 1,'degree_or_amount')
    if w=='another':
        return guess(1 if prev in ('add','include','plus','yet','still','supply','give') or n in ('name','example','instance','term') else 2,'additional_or_distinct')
    if w in ('others','other'):
        return guess(2 if p=='the' else 1,'distinct_referents')
    if w=='either':
        return guess(2 if n in ('side','end','bank','edge') else 1,'paired_alternatives')
    if w in ('few','little','both','no','every','many','each','something','nothing'):
        return guess(2 if w in ('few','little') and p=='a' else 1,'quantified_expression')
    if w in ('they','them','their'):
        return guess(1,'plural_reference')
    if w in ('this','these','those'):
        if w=='this' and n in ('far','much','high','long','wide'):
            return cue(3,'indicated_degree')
        return guess(2,'discourse_reference')
    if w in ('you','your','yourself'):
        return guess(3 if w=='yourself' else 2,'generic_dictionary_person')
    if w in ('itself','himself','herself','oneself','themselves'):
        return guess(2 if p in ('by','it','she','he','they') or pp=='noun' else 1,'reflexive_or_focus')
    if w in ('we','us'):
        return guess(2 if p in ('let','all','of') or n=='live' else 1,'speaker_group')
    if w=='her':
        return guess(2 if n and n not in ('and','or','to','in','as','from','with','by') else 1,'possessive_or_object')
    if w=='but':
        if before(r'not') and not before(r'not only') and n=='rather':
            return cue(4,'correction')
        if p in ('none','nothing','everything','anything','all','everyone','nobody'):
            return cue(2,'exception')
        if n=='one' and (p in _BE or p=='have'):
            return guess(3,'restriction')
        return guess(1,'contrastive_coordination')
    if w=='so':
        if n=='that' or n in ('the','a','it','he','she','they','its','one','you','there','this'):
            return guess(2 if re.search(r'\b(can|could|might|may|will|would|should)\b',right[:60]) or before(r'designed|adjusted|arrange[ds]?|intended') else 1,'outcome_clause')
        if p in ('do','does','did','doing','done','if') or n in ('on','forth'):
            return guess(4,'substitute')
        return guess(3 if np in ('adjective','adverb') or ' that ' in right else 1,'degree_or_result')
    if w=='if':
        return guess(5 if before(r'would') or ' would ' in right and after(r'(?:\w+ ){0,3}(?:were|had)') else 1,'conditional')
    if w=='though':
        return guess(1,'concession')
    if w=='because':
        return guess(2 if before(r'believed|considered|thought|called|named|regarded|known|classified|said|must|likely') else 1,'causal_explanation')
    if w=='especially':
        if n in ('for','to') and before(r'designed|made|intended|created|used|built|developed'):
            return guess(3,'specified_purpose')
        return guess(1 if np in ('adverb','adjective') and not left.endswith((', ','(','; ')) else 2,'selected_example_or_degree')
    if w=='such':
        return guess(3 if n in ('a','an') and ' that ' in right else 1,'identified_kind')
    if w=='like':
        return guess(2 if p.endswith('s') or ' or ' in right[:32] else 1,'example_or_resemblance')
    if w=='than':
        return guess(2 if p in ('other','rather') else 1,'comparison')
    if w=='rather':
        return cue(1,'alternative') if n=='than' else guess(2,'degree')

    if w=='between':
        if after(r'(?:(?:ad|bc|c\.) )?\d{3,4} (?:and|bc|ad)') or obj(r'birth|death|ages|epochs|stages|centuries|wars|meals|sunset|sunrise|midnight|noon|innings|seasons') or prev in ('time','date','years','period','duration','pause'):
            return guess(2,'temporal_interval')
        if re.match(_N+' and '+_N+r'\b',right) or before(r'wavelength|density|frequency|temperatures?|magnitude|scale|degrees') and after(_N):
            return guess(3,'scalar_bounds')
        if before(r'divid(?:e|es|ed|ing)|apportion(?:ed)?|distribution|shared|share|dividing up'):
            return guess(6,'allocation')
        if before(r'choose|choosing|distinguish|distinction|comparison|contrast|differences?|selection|choice|discriminate|alternatives?|distinguishing|similarity|differentiation|preference|differentiating'):
            return guess(5,'comparison_or_contrast')
        if before(r'battles?|wars?|bonds?|relationships?|agreement|contact|transfer|fighting|fight|friendship|interactions?|conflict|match|ties|dispute|race|connections?|hostilities|trade|relations?|communications?|contest|dialogue|negotiations?|struggle|exchanges?|marriage|attraction|conversation|alliance|transactions?|competition|cooperation|dealings|quarrel|association|confrontation|forces?|truce|treaty|coupling|link|collision|combat|debate|balance|contract|arrangement|peace|coexistence|tension|union|correspondence|similarities|ratio'):
            return guess(4,'relationship_or_event')
        if obj(r'persons?|nations?|countries|players?|peoples?|individuals?|groups?|states|members|parties|teams|organizations?|governments?|men|women|friends|companies|opponents|armies|family|families|lovers|words|languages|things|ideas|parents?|participants?|agents?'):
            return guess(4,'related_participants')
        if before(r'located|midway|lies|joint|distance|area|angle|space|region|boundary|strait|river|line|island|ocean|sea|border|gap|bone|position|mountains?|lake|passage|canal|inlet|land|valley|bay|road|coast|channel|junction|situated|separating|lying|flows?|extending|crossing'):
            return cue(1,'spatial_landmarks')
        return guess(1 if raw[:1].isupper() or n in ('the','a','an','its','or','each') else 4,'interval_or_relationship')
    if w=='without':
        if np=='verb' and n.endswith('ing') or after(r"(?:\w+ ){0,2}(?:being|having|regard|delay|interruption|respite|warning|notice|loss|permission|help|assistance|approval|difficulty|changing|restraint|reservation|consent|knowledge|consideration|effort|payment|reference|restriction|regard|intention|regrets?|hesitation|qualification|rotation|stopping|cause|reason|motion|movement|limit|relief|pause|question|damage|injury|effect|discrimination|resistance|exception|violence|doubt|success)"):
            return guess(4,'absent_circumstance')
        if obj(r'tools?|weapons?|machine|equipment|instruments?|knife|aid|use|mortar|fuel|electricity|motor|engine|glasses|gear|parachute'):
            return guess(3,'absent_resource')
        if obj(r'companions?|partner|parents|escort|friends|chaperone|company'):
            return guess(2,'absent_companion')
        if (n.endswith(('tion','ment','ance','ing')) or obj(r'any form of')) and (pp=='verb' or not left):
            return guess(4,'event_nominal')
        return guess(1,'absent_feature')
    if w=='through':
        if obj(_TIME) and not obj(r'time zone|periodic'):
            return guess(2,'temporal_span')
        if before(r'from') and re.match(r'\d',right):
            return guess(4,'range_endpoint')
        if obj(r'use|agency|medium|efforts?|influence|means|action|process|system|intervention|contact|communication|channels?|transmission|heredity|education|treatment|experience|marriage|election|practice|training|force|subsidies|cooperation|intrigue|exchange') or before(r'achieved?|obtained?|acquired?|communicated?|traced?|descent|learned?|transmitted|gained?|accomplished|inherited|expressed|produced|caused|by means|receiv(?:e|ed)|sent'):
            return guess(3,'means_or_intermediary')
        if before(r'mov(?:e|ing|es)|pass(?:ed|es|age|ing)?|driven|drive|flow(?:s|ing)?|go(?:es|ing)?|enter|runs?|running|drawn|travels?|traveling|bore|hole|opening|inserted|cut|extend(?:s|ed|ing)?|air|light|liquid|water|pipe|tube|line|blood|road|path|river|south|north|east|west|sound|carried|carry|penetrate|leads?|pathway|spread|break|cross|shoot|pumped|route|escape|thread|pressure|filter|pour|push|allow') or obj(r'body|skin|tissue|walls?|air|water|lungs?|mouth|nose|gums|openings?|holes?|tube|channels?|passage|pipe|glass|membrane|space|surface|cavity|blood|eyes?|heart|head|center|middle|earth|ground|forest|country|sea|atmosphere|door|port|wound|artery|throat|soil|vein|cells?|system|canal|barrier'):
            return guess(1,'path_or_medium')
        if not n or n in ('and','or','which','it','the','a','an') or raw[:1].isupper():
            return guess(1,'possible_path')
        return guess(3,'possible_means')
    if w in ('during','throughout'):
        if w=='throughout':
            return guess(1 if obj(_TIME+'|war|history|career|reign|ages|growth|course|development') else 2,'duration_or_area')
        return guess(2 if after(r'(?:the )?(?:entire|whole|all)') or prev in ('last','continue','persist','remain') else 1,'event_period')
    if w=='while':
        return guess(2 if after(r'others|another|the other|some') or before(r'whereas|on the one hand') else 1,'simultaneous_clause')
    if w=='since':
        return guess(2 if n in ('it','they','there','he','she','we','you','this') and not before(r'ever|has|have|had') else 1,'origin_or_reason')
    if w=='until':
        return guess(2 if before(r'never|not|cannot|no|unable') else 1,'time_endpoint')
    if w in ('before','after'):
        if w=='after' and (n=='whom' or before(r'named|modeled|modelled|patterned|naming|name given')):
            return guess(4,'namesake')
        if p=='next' or obj(r'position|letter|word|syllable|vowel|consonant|noun|verb|ordinal') or after(r'the (?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+th) in position'):
            return guess(2,'position_in_order')
        if w=='before' and obj(r'audience|tribunal|judge|jury|court|assembly|public|witnesses|congress|committee'):
            return guess(5,'presence')
        if w=='after' and prev in ('chase','pursue','run','go','seek','search','hunt'):
            return guess(5,'pursuit')
        return guess(1,'temporal_sequence')
    if w=='past':
        return guess(3 if obj(r'capacity|limits?|point') else 2 if obj(_TIME+'|stage|age') else 1,'passing_or_excess')
    if w=='among':
        if before(r'distribution|divide|shared|distribute|divided|sharing'):
            return guess(3,'allocation')
        if before(r'exchange|trade|competition|interaction|relations?|agreement|communication|between|conflict|common|struggle|cooperation|war|votes'):
            return guess(4,'interaction')
        return guess(1 if before(r'live|grows?|hidden|scattered|situated|found|living') else 2,'group_setting')

    if w in ('around','about','near'):
        if re.match(r'[~$]?\d',right) or after(r'half|one third|one half|one quarter|one hundred|one thousand|one million|a dozen|a hundred|a thousand|a million'):
            return cue(3 if w=='near' else 2,'numerical_approximation')
        if w=='near':
            return guess(2 if obj(_TIME) else 1,'proximity')
        if w=='about' and n=='to':
            return cue(4,'imminence')
        if before(r'turns?|turning|rotates?|revolves?|circles?|circular|revolution|rotation|orbit|travels?|spins?|passes|goes|moving|move|moved|movement|went|go|run|runs|flow|swing|winds?|path|motion|axis|pivot'):
            return guess(4 if w=='around' else 5,'movement')
        if before(r'worn|wrapped|tied|ring|layer|sheath|placed|band|line|formed|encircles?|surround|wall|covering|border|skin|neck|tissue|membrane') or obj(r'neck|wrist|waist|head|arm|body|shoulders?|mouth|legs?|edge|eyes?|ankle|axis'):
            return guess(1 if w=='around' else 3,'surrounding_structure')
        if w=='about':
            if prev in ('bring','come') and not after(_N):
                return None
            return guess(1,'topic')
        if before(r'found|scattered|spread|distributed|throughout|various|all|widely') or obj(r'world|globe|country'):
            return guess(3,'scattered_sites')
        return guess(6 if before(r'near|vicinity|area|region|living|occurs|nearby|live') else 1,'proximity_or_surrounding')
    if w in ('above','below','under','over'):
        if w in ('above','below'):
            if before(r'rank(?:ed|ing|s)?|officer|grade|status|hierarchy|superior|inferior') or obj(r'rank|admiral|lieutenant|captain|duke|general|sergeant|colonel|major|commander|knight|order|family|genus|class|species'):
                return guess(4,'relative_rank')
            if obj(r'average|zero|normal|minimum|maximum|standard|threshold|expected|freezing|boiling|mean|limit|value|price|temperature|par|cost|market|speed|amount|age|pitch|octave|scale|note') or before(r'frequencies|frequency|temperature|prices?|values?|amount|pitch|octave|degrees|rate|cost'):
                return guess(2,'relative_value')
            return guess(1,'vertical_position')
        if re.match(r'\d',right):
            return cue(4,'numeric_threshold')
        if w=='under':
            if before(r'troops|forces|army|general|soldiers|command|military|fought|served|navy|battle|defeated|fleet|armies|service|captain') or obj(r'control|rule|authority|command|leadership|direction|supervision|domination|influence|constitution|law|government|occupation|treaty|act|management|jurisdiction|guidance|orders|auspices|protection|regime|leadership|commander|power|administration|emperor|king|general'):
                return guess(2,'governing_authority')
            if raw[:1].isupper() or obj(r'reign|president|monarch|dynasty'):
                return guess(6 if before(r'adopted|appointed|established|created|became|during|reigned|founded|developed') else 2,'named_authority')
            if obj(r'conditions?|circumstances|influence|pressure|stress|constraint|rules?|oath|contract|assumption|threat|obligation|agreement|penalty|terms|which|load|tension|duress|license|treaty|anesthesia|strain|control|requirements?|heat|conditions|suspicion|seal|danger|illumination|control|pain'):
                return guess(3,'governing_condition')
            if obj(r'name|heading|category|title|classification|genus|order|group|alias|pseudonym|class|label'):
                return guess(5,'classification')
            if obj(r'age|par|limit|average|value|cost|weight|temperature'):
                return guess(4,'threshold')
            return guess(1,'lower_position')
        if obj(_TIME+'|course|ages|interval|duration'):
            return guess(5,'temporal_extent')
        if before(r'power|influence|authority|control|jurisdiction|victory|triumph|win|won|dominance|domination|rul(?:es?|ed|ing)|dominion|preside|advantage|superiority|preference|mastery|supervision|rights?|defeat|prevail|command|govern'):
            return guess(6,'dominance')
        if before(r'disagreement|quarrel|conflict|dispute|concern|worry|argument|debate|war|fight|fighting|controversy|struggle|competition|talk|controversial'):
            return guess(7,'subject_of_dispute')
        if before(r'all|distributed|spread|scattered|extends?|extending|transmitted|broadcast') or obj(r'area|region|world|distance|country|range|land|territory'):
            return guess(10,'distribution')
        if before(r'worn|wear|cover|laid|placed|served|put|folded|pulled|drawn|layer|sauce|cloth|garment|draped|stretched|poured|fitted|coat|fits?|spread') or obj(r'surface|skin|eyes|face|shoulders?|clothing|body|dress|clothes|head|chest|mouth'):
            return guess(2,'surface_cover')
        if before(r'pass(?:ing|ed|es)?|moves?|moving|go(?:es|ing)?|fly|flying|travel|flows?|walk|jump|cross|crossing|run|runs|roll|climb|bridge|carry|carried|driven|rides?|thrown|sweep|sliding|fall|falls|across|transport'):
            return guess(3,'crossing')
        if n=='again':
            return cue(8,'repetition')
        if p in _BE and not n:
            return guess(9,'finished')
        return guess(1,'higher_position')
    if w=='against':
        if obj(r'law|rules?|wishes|will|principles|norms|orders|rights|convention|authority|custom|nature|expectations|regulations|standards|grain|policies|code'):
            return guess(6,'conflicting_standard')
        if before(r'immun(?:e|ity)|vaccin\w*|protec\w*|guard\w*|antibod\w*|effective|safeguard|defen\w*|secure|shield|barrier|precaution|prevention|insurance|insure|resistance|resistant|shelter|warning|preserve|safety|remedy|drug|medication|antibiotic|treatment|inoculation|fortification') or obj(r'infection|disease|risk|harm|injury|attack|damage|rain|loss|cold|heat|bacteria|viruses|danger|death|fire'):
            return guess(3,'preventive_response')
        if before(r'lean\w*|push\w*|rub\w*|press\w*|strik\w*|hit\w*|rest\w*|held|hold|friction|surface|contact|touch\w*|placed|beat\w*|impact|force|crash\w*|throw\w*|struck|tight|rubbing|braced|knock\w*|squeeze\w*|sliding|blow|pound\w*|bounc\w*|brought|bump\w*|lashes|scrap\w*|collision') or obj(r'surface|wall|skin|teeth|body|palate|ground|floor|chest|side|lips|bottom'):
            return guess(2,'physical_contact')
        if before(r'compete|play(?:s|ed|ing)?|competition|race|contest|game|team|match'):
            return guess(8,'opponent')
        if before(r'compared?|comparison|check|tested|tested|weighed|measure|measured|measuring'):
            return guess(5,'standard')
        if obj(r'background|sky|light|horizon'):
            return guess(4,'background')
        return guess(1,'opposition')
    if w in ('toward','towards'):
        if obj(r'evening|night|nightfall|dawn|noon|morning|midnight'):
            return guess(3,'approaching_time')
        if before(r'attitude|hostile|affection|love|friendly|feelings?|behavior|anger|hostility|hatred|prejudice|sympathy|generous|disposition|favorable|unfavorable|kind|respect|concern|reaction|conduct|inclination|willingness|disposed|loyalty|intolerance|unfriendly|favor|regard|kindness|acts?|treatment|response|bias|desire|emotion|behave|feels?|tolerance') or obj(r'others|people|someone|persons?|strangers|women|men|friends|enemies|life|members'):
            return guess(2,'attitude')
        if before(r'contribut\w*|funds|money|payment|spent|credit|donation'):
            return guess(4,'contribution')
        return guess(1,'direction')
    if w=='along':
        if n=='with':
            return cue(3,'accompaniment')
        return guess(2 if before(r'found|located|border|grows?|growing|common|native|distributed|living|lives?|trees|flowers|leaves|placed|situated|scattered|abundant|occur\w*|inhabit\w*|settlement|town|cities|people|villages|built|arranged|planted|spaced|plants') or obj(r'coasts?|shores?|banks?|streams?|rivers?|beaches') else 1,'route_or_adjacent_sites')
    if w=='across':
        return guess(3 if n=='from' else 2 if before(r'spread|distributed|scattered|found|occur\w*|range|extends?|throughout|common') or obj(r'country|region|world|area|globe') else 1,'crossing_or_distribution')
    if w in ('within','inside','outside'):
        if obj(r'days?|hours?|months?|years?|minutes?|seconds?|weeks?|time|period|interval|century'):
            return guess(4 if w=='outside' else 2,'time_limit')
        if w=='within' and obj(r'miles?|meters?|kilometers?|distance|reach|feet|yards?|radius|sight'):
            return guess(5,'distance')
        if w=='within' and obj(r'limits?|range|margin|bounds|tolerance'):
            return guess(4,'range')
        if obj(r'groups?|organization|society|population|species|genera|family|class|order|company|party|domain|scope|community|church|culture|tribe|team|government|system|profession|institution|category|range|hierarchy|industry|organization|discipline|language|meaning|law|association|department|field|rank'):
            return guess(2 if w=='outside' else 3,'membership')
        return guess(1,'boundary')
    if w=='beyond':
        if obj(_TIME+'|death|age|date'):
            return guess(2,'later_time')
        if obj(r'limits?|range|control|reach|scope|power|ability|capacity|bounds|point|ordinary|usual|normal|necessary|belief|measure|doubt|repair|understanding|comprehension|description|reason|endurance|expectations|knowledge|possibility|recognition|degree|amount|standard|means|what') or before(r'excess|exceed\w*|more|greater|excessive|increase|too'):
            return guess(3,'excess')
        return guess(1,'far_side')
    if w=='upon':
        if p==n and p:
            return cue(5,'repetition')
        if before(r'depend\w*|base[ds]?|reli\w*|rely|contingent|conditional|agreed|agreement|founded|predicated|rest\w*'):
            return guess(3,'dependence')
        return guess(4 if before(r'impos\w*|act\w*|effect|influence|inflict\w*|bestow\w*|call\w*|focus\w*|confer\w*|decid\w*|force\w*|look\w*|attack\w*|prey\w*') else 1,'target_or_surface')
    if w=='onto':
        return guess(2 if obj(r'responsibility|someone|others|another person') and before(r'shift|pass|transfer') else 1,'surface_destination')
    if w=='behind':
        return guess(2 if prev in ('lag','fall','leave','remain','stay') or n in ('schedule','time') else 3 if before(r'reason|cause|motive|force|idea|motivation') else 1,'rear_or_lag')
    if w in ('beneath','beside','underneath'):
        if w=='beside' and right.startswith('the point'):
            return cue(3,'irrelevance')
        return guess(1,'spatial_relation')
    if w=='via':
        return guess(1 if before(r'enter\w*|travel\w*|pass\w*|route|flow\w*|road|path|cross|drain\w*|move\w*|access|transport\w*') or obj(r'anus|door|road|detour|way|vein|mouth|canal|route|nose|artery|blood|river|passage|nerve|port') else 2,'route_or_channel')
    if w=='per':
        if n=='se':
            return None
        return guess(2 if obj(r'directions|instructions|request|agreement|orders') else 1,'rate')
    if w in ('except','besides'):
        return guess(2 if w=='besides' and before(r'none|nothing|no|nobody') else 1,'exception_or_addition')
    if w=='versus':
        return guess(1 if before(r'match|contest|court|game|lawsuit|case') else 2,'contrast_or_opponent')
    if w=='off':
        if before(r'islands?|sea|ocean|coasts?|shores?|atlantic|pacific|gulf|archipelago|cape|fisheries|peninsula|bay|fishing|coastal|waters') or obj(r'coasts?|shores?|cape|islands?|peninsula|mainland') or raw[:1].isupper():
            return guess(3,'coastal_location')
        if prev in ('turn','switch','shut') or obj(r'power|supply|electricity'):
            return guess(2,'deactivation')
        if n in ('course','target') or n=='by':
            return guess(8,'deviation')
        return guess(5 if prev in ('start','drive','run','take','set','go','send') else 1,'separation')
    if w=='out':
        if after(r'of (?:range|date|use|order|proportion|bounds|reach|place|sight|control|focus|balance|alignment|tune|existence|danger|position|doors|touch|action)'):
            return guess(2,'outside_limits')
        if n=='of' and before(r'made|make|built|formed|construct\w*'):
            return guess(7,'material')
        if before(r'remove\w*|take\w*|torn|tear\w*|pull\w*|draw\w*|separate\w*|throw\w*|flush\w*|leav\w*|left|drop\w*|cut\w*|eliminat\w*|extract\w*|pump\w*'):
            return guess(6,'removal')
        if prev in ('stretch','spread','stand','wear','carry','work','point','find','make','figure','give','turn','break','sort','set','bring') and n!='of':
            return None
        return guess(1,'outward')
    if w=='up':
        if n=='to':
            return guess(4 if prev in ('come','walk','go','move','run') else 6,'approach_or_limit')
        if obj(r'road|path|street|river|stream|valley|coast'):
            return guess(5,'route')
        if prev in ('make','call','keep','give','set','look','show','come','put') and not obj(r'hill|mountain'):
            return None
        if before(r'divide\w*|sew\w*|use\w*|eat\w*|cut\w*|break\w*|finish\w*|close\w*|dry\w*|fill\w*|wrap\w*|split\w*|burn\w*|dig\w*'):
            return guess(3,'completion')
        return guess(2 if prev in ('add','build','speed','heat','grow') else 1,'increase_or_ascent')
    return None
