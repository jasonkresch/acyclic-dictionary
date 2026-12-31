"""Candidate readings of prepositions in dictionary glosses.

Explicit phrase and governor cues precede tentative syntactic defaults.
A headless gloss can still have a governed relation (e.g. 'get rid of').
"""
import re

_WORDS = set('of in to with by for from on at into as'.split())
_NUMBER = r'(?:\d[\d,./-]*|one|two|three|four|five|six|seven|eight|nine|ten|hundred|several|many|million|thousand)\b'
_GEO = re.compile(r'(?:(?:the|modern|ancient|central|southern|northern|western|eastern|tropical|temperate|coastal|southeastern|northeastern|southwestern|northwestern|and|of|parts|regions|areas|warm|cold|arid|extreme|southernmost|mainland|especially|inland|much|all) )*(?:[A-Z][a-z]+\b|USA?\b|UK\b|world\b|tropics\b|[\w-]+ regions\b)')
_COLOR = set('blue white yellow red orange purple black pink green gray grey brown violet pale dark scarlet cream lavender reddish yellowish bluish purplish greenish whitish'.split())
_NAMED = set('island kingdom country province republic city town village county month state duchy empire district peninsula gulf sea bay strait cape lake port river university college treaty battle war'.split())
_AREA = set('part area state province country region capital territory city district section portion coast shore bay county island peninsula town subdivision'.split())

def _mapping(*rows):
    result = {}
    for num, code, heads in rows:
        for head in heads.split():
            if head in result:
                raise ValueError(head)
            result[head] = num, code
    return result

_OF = _mapping(
 (1,'part','region side portion part section area division district end middle center centre edge coast back front top bottom base tip surface beginning start close boundary corner rear border layer piece segment fragment half quarter component element constituent ingredient branch arm tributary mouth extension stem seed leaf flower fruit root heart skin flesh bark shell wing leg tail head wall floor roof skeleton structure capital interior exterior outside inside margin extremity pole peak summit slope ridge valley bank shore basin depth lengthwise centerline organ tissue cell nerve muscle opening cavity joint nucleus handle blade wheel remains remainder apex trunk bud limb lobe cover stage phase point center_of_gravity'),
 (2,'selection','member membership rest minority majority proportion percentage fraction first second third last best largest smallest oldest only greatest highest lowest subset those that others'),
 (3,'portion','number amount quantity mass volume supply sum total load handful mouthful cupful bit drop lump grain pinch sheet strip slice slab block chunk pile heap deposit stock reserve share bottleful pound gram liter gallon ton acre mile million billion dozen couple pair multitude abundance'),
 (4,'substance','made constructed fashioned built manufactured woven carved'),
 (5,'holder','property possession estate belongings wealth'),
 (6,'bearer','color colour appearance size shape character feature attribute characteristic quality trait behavior nature value importance significance power strength intensity ability capacity function purpose role style manner extent range level rate degree ratio angle velocity temperature pressure speed position location age height length width diameter weight frequency direction sound taste flavor texture smell odor pattern identity name meaning definition status condition health complexity origin life habitat language religion culture custom tradition habit dialect'),
 (7,'agent','movement flow flight passage growth occurrence activity development work action motion rise fall death birth emergence evolution arrival departure existence survival decay increase decrease expansion contraction performance operation secretion rotation migration'),
 (8,'patient','use application loss control treatment removal destruction production formation construction creation manufacture cultivation preparation consumption acquisition distribution transfer sale purchase payment protection management making provision transport transportation release discharge exchange measurement calculation evaluation killing actuation transmission absorption administration introduction discovery invention prevention preservation recognition selection establishment elimination conversion withdrawal displacement change transformation modification replacement delivery inflammation infection disease injury disorder damage paralysis enlargement swelling obstruction rupture breakdown deterioration deficiency'),
 (9,'topic','picture portrait representation depiction description study knowledge theory account story history book image photograph drawing map model copy symbol sign record idea concept notion awareness perception understanding view opinion news science analysis investigation examination discussion consideration observation expression indication evidence proof explanation interpretation statement memory vision version doctrine principle god goddess deity patron_saint'),
 (10,'origin','native inhabitant resident citizen people people_of_color population'),
 (11,'kind','kind sort type form variety class breed species example instance case mode method way system_of_rules category subtype'),
 (12,'cause','result effect consequence product outcome symptom manifestation cause_of_death because virtue die'),
 (15,'relation','son daughter brother sister father mother wife husband child parent friend ancestor descendant successor predecessor companion lover disciple pupil student follower king queen ruler emperor sultan duke prince lord president governor commander chief leader officer minister director founder originator advocate supporter opponent enemy ally writer composer creator inventor author designer discoverer maker builder owner operator holder keeper teacher master representative agent manager player practitioner'),
 (16,'governed','source means basis site charge place lack absence presence sense feeling fear desire love need want possibility probability likelihood risk danger support opposite equivalent advantage disadvantage practice_of_law period time cause reason occasion object subject target focus center_of_attention instead regardless spite behalf capable incapable independent dependent typical indicative suggestive worthy free full devoid aware unaware afraid fond guilty certain conscious similar proud short consist comprise remind approve disapprove speak think hear know suspect warn tell accuse conceive dispose rid'),
 (17,'makeup','group collection set cluster series succession sequence chain order family genus tribe subfamily assemblage system network body team array arrangement combination mixture compound complex association union organization row line band fleet flock herd bunch list community emulsion solution alloy crowd aggregate compose make_up'),
 (21,'loss','deprive rob relieve'),
 (23,'specification','act process practice art skill task business fact event opportunity course state_of_mind'),
 (24,'unit','unit metric_unit monetary_unit unit_of_measurement'),
 (25,'landmark','north south east west northeast northwest southeast southwest ahead left right upstream downstream westward eastward northward southward')
)
_BOTANY=set('tree plant herb shrub bush vine grass fern orchid perennial annual biennial climber weed fish bird mammal animal insect butterfly snake reptile frog moss flower fungus lizard palm conifer evergreen deciduous_tree subshrub seaweed lily wildflower species people genus inhabitant native resident language'.split())
_WITH = _mapping(
 (1,'together','along together go accompany live stay travel associate association coincide'),
 (2,'feature','characterize mark endow born equip'),
 (3,'instrument','hit beat strike stab pierce cut shoot dig fasten secure attach sew write draw scrub rub wipe treat clean remove open play manipulate bind tie kill hammer propel catch lift'),
 (4,'manner','move walk act speak perform dance behave talk proceed utter say'),
 (6,'contents','provide furnish supply cover fill load coat line paint decorate adorn color mix_in flavor season impregnate saturate stuff stain dot stud serve surround crowd sprinkle smear spread pack fit make enclose overlay garnish pad tinge plant charge afflict infect'),
 (7,'interaction','interact react reaction unite connect connection identify contact negotiate meet join communicate cooperate compete fight argue struggle interfere converse relationship relation intercourse trade exchange share marry mate collaborate correspond dispute link union partnership'),
 (8,'concern','concern deal do angry pleased satisfy familiar busy occupy obsessed cope'),
 (11,'accord','accordance accord agreement compliance conformity consistent compatible agree comply disagree conform conflict'),
 (13,'standard','compare comparison contrast identical synonymous equal equivalent'),
 (14,'combination','mix combine blend merge fuse mingle combination add dilute alloy')
)
def choose(text, spans, index, labels, pos, old):
    a,b,_,kind,*_=spans[index]
    w=text[a:b].lower()
    if kind!=3 or w not in _WORDS:
        return None
    if a and b<len(text) and text[a-1] in "`'\"‘“" and text[b] in "'\"’”":
        return None
    def tag(j):
        if not 0<=j<len(spans):
            return '','',''
        start,end,refs,*_=spans[j]
        literal=text[start:end].lower()
        if len(refs)==1:
            k=refs[0]
            return literal,labels[k].rsplit('_s',1)[0],pos[k]
        return literal,literal,''
    p,h,hp=tag(index-1)
    n,g,gp=tag(index+1)
    left=text[max(0,a-90):a].lower().rstrip()
    right=text[b:b+110].lstrip()
    r=right.lower()
    u=re.sub(r'^(?:a|an|the|its|their|his|her|your|one.s|some|any|this|that) ','',r)
    head=u.split(' ',1)[0].strip('.,;:()')
    geo=_GEO.match(right)
    gerund=n.endswith('ing') and gp=='verb' or n in ('being','having','doing')
    def cue(k,why):
        return w+'_g'+str(k),'cue',why
    def weak(k,why):
        return w+'_g'+str(k),'tentative',why
    def archive():
        return old,'cue','archive'
    def prev(pattern):
        return re.search(r'\b(?:'+pattern+r')$',left)
    def obj(pattern):
        return re.match(r'(?:'+pattern+r')\b',u)
    if w=='of':
        # A preceding quantifier may be absent from the lexical spans.
        if not old and prev(r'one|ones|any|all|which|some|several|many|both|each|few|most|either|neither|none|\d+%'):
            return cue(2,'partitive')
        if not old and prev(r'\d+/\d+(?:th|rd|nd|st)?|10\^-\d+\)'):
            return cue(3,'fraction')
        if not old and prev(r'in terms|in favor|in lieu|in place|in search|on behalf|in honor|in view|by virtue|in spite|instead|regardless'):
            return cue(16,'governed')
        if not old and prev(r'fish|fishes|trees|plants|herbs|birds') and (geo or obj('upper|northern|marine|coastal|shallow|fresh|western|eastern|southern|warm|cold|tropical')):
            return weak(10,'habitat')
        if not old and prev(r'bones|sutures|coasts|branches|parts|sides|organs|receptors'):
            return weak(1,'part')
        if not old and prev(r'properties|azimuth|radius|position|diameter|angle|extent|magnitude|volume|height|weight|length|size|power|value'):
            return weak(6,'bearer')
        if not old and prev(r'depriv\w+ (?:you|him|her|something|someone|somebody)|absolve oneself|rid (?:you|him|her|oneself)|off'):
            return weak(21,'loss')
        if not old and prev(r'you|him|her|them|oneself|me|us|those'):
            return weak(16,'governed')
        if not old and prev('something|anything|person|thing|man|woman') and re.match(r'(?:[\w-]+ ){0,3}(?:value|quality|importance|kind|size|nature|worth|character|integrity|ability|skill)\b',u):
            return weak(20,'quality')
        if not old and left.endswith(','):
            return weak(19,'domain')
        if not old and prev('form|set|result|loss|arrangement|family|process|reciprocal'):
            h=left.split()[-1]
        if obj('genus|family|subfamily|order|tribe|phylum|class') and h not in ('member','name','head','type_genus','type_species','genus','order','family','class','group','subfamily'):
            return cue(2,'taxonomy')
        if n=='or' and r.startswith(('or relat','or pertain','or characteristic','or denot','or concern','or belong','or having','or resembl')):
            return cue(19,'domain')
        if h in ('state','quality','trait','condition','property','fact','act','process','activity','practice','art','way','method','power','function','feeling') and (gerund or n in ('not','being')):
            return cue(23,'specification')
        if h in ('height','length','degree','rate','depth','weight','value','diameter','distance','width','size','age','temperature','period','speed','mass','volume','pressure','angle','number') and re.match(_NUMBER,u):
            return cue(13,'measure')
        if h in _AREA and re.match(r'(?:the )?(?:north|south|east|west|central|upper|lower|modern|ancient|mainland|tropical)',r) and geo:
            return cue(1,'region')
        if old:
            return archive()
        if obj('year|century|age of|period of|middle ages|past|future|present|(?:early |late )?\\d+(?:th|st|nd|rd) century|(?:early |late )?\\d{4}s'):
            return weak(18,'period')
        if prev('in front|in back|on (?:the )?(?:right|left)|to the (?:left|right)'):
            return cue(25,'reference')
        if prev('made up|consists?|consisting|consisted|composed'):
            return cue(17,'composition')
        if h in ('out','rid','deprive','relieve','rob') or h=='strip' and hp=='verb' or prev(r'(?:rob|rid|deprive|relieve|strip) (?:\w+ ){0,2}\w+'):
            return weak(21,'separation')
        if h in _BOTANY and (geo or obj('temperate|tropical|warm|cold|coastal|arctic|desert|moist|dry|marshy|mountain|humid|forest|woodland|sandy|upland|wet|mountainous|shallow|open|rocky')):
            return cue(10,'habitat')
        if h in _NAMED and right[:1].isupper() and not r.startswith('the '):
            return weak(14,'name')
        if h in _AREA and geo:
            return cue(1,'region')
        if h in ('state','condition','quality','trait','feeling','sense') and n not in ('a','an','the','its','their','his','her','someone','something'):
            return weak(23,'specification')
        if obj('great|little|high|no|low|good|small|considerable|equal|importance|interest|value|significance|use|quality|worth|color|same|particular|uncertain|different|similar|special|doubtful|sufficient|unknown|medium|certain|more than|less than|moderate|short|long|large|normal|average|unusual') and (not left or left.endswith((';','(')) or p in ('be','being','is','are','and','or') or re.search(r'\b(?:importance|significance|value|quality|interest|size|age|length|height|color|origin)\b',u[:30])):
            return weak(20,'quality')
        if not left or left.endswith(('(',';')) or p in ('used','said','spoken','applied','especially','as','usually','particularly','chiefly','mainly','often','typically','only','or','and'):
            return weak(19,'domain')
        if re.fullmatch(_NUMBER,p) or p in ('more','less','few','each','much','another','particulars','none','that','those','several','most','some','all','majority'):
            return cue(2,'partitive')
        if re.fullmatch(r'\d+/\d+',p):
            return cue(3,'fraction')
        if gerund and hp=='noun':
            return weak(23,'specification')
        if h in _OF:
            k,why=_OF[h]
            if h in ('body','period','system','activity','action','state','work','layer','point','time','place','purpose','feeling','site','source','means','product','structure','development','practice','position','condition','power','name','head','people','line','part','family','class','mass','term','disease','end','order','value','form','degree','object','subject','area','particular','range','division','expression','group','use','sense','number','quality','function','course','phase','case','origin','stage','way','example','role','level','feature','sign','cause','property','character','material','half','charge','base','period','act','point','section','activity'):
                return weak(k,why)
            return cue(k,why)
        if hp in ('adjective','verb','adverb'):
            return weak(16,'governed')
        if h.endswith(('tion','ment','ance','ing','al')) and hp=='noun':
            return weak(8,'nominalization')
        if h.endswith(('ness','ity','cy','ism','ency','ence','itude','th')) and hp=='noun':
            return weak(6,'attribute')
        if h.endswith(('er','or','ist','ian')) and hp=='noun' and geo:
            return weak(15,'role')
        if geo and not r.startswith(('the ','a ')):
            return weak(10,'origin')
        if obj('wood|steel|metal|iron|silver|gold|copper|cotton|glass|stone|leather|cloth|paper|rubber|plastic|silk|wool|clay|wax|wire|ice|sand|rock|bone|bamboo|marble|concrete|porcelain|linen|fur|brass|bronze'):
            return weak(4,'material')
        if hp=='noun' and n in ('the','a','an','its','their','your','his','her'):
            return weak(1,'possible_part')
        return weak(16,'relational_noun') if hp=='noun' else None
    if w=='to':
        inf=(gp=='verb' and not gerund) or n in ('be','do','have','become')
        if prev('so as|in order') or inf and (h in ('serve','intend','design','devise','train','employ','adapt','invent','construct','build','create','use','seek_out') or prev(r'(?:used|intended|designed|employed|adapted) (?:chiefly|mainly|especially|primarily|formerly|only)')):
            return cue(4,'goal')
        if h in ('relate','pertain','refer','belong','according','subject','respond','prior','apply','oppose','due','response','attention','resistant','object','exposure','respect','regard','resistance','devote','expose','liable','oppose','opposition','contribute','attribute','reaction','addition','access','resort','relevant','specific','sensitive','owing','allude','react','susceptible','lead_to','correspond','reference','adaptation','approach','sensitivity','affinity','loyal','hostile','adherence','resemblance','alternative','limited','objection','conform','conformity','relating','immune','reaction','pertaining','native','admit','loyalty','attachment') or prev('according|as opposed|in addition|related|relating|pertaining|with regard|due|owing|subject'):
            return cue(8,'relation')
        if h in ('equal','equivalent','similar','comparable','identical','proportional','superior','inferior','ratio','compare','parallel','analogous','akin','likeness','similarity','contrast','amount','corresponding','complementary'):
            return cue(6,'comparison')
        if (p in _COLOR and (n in _COLOR or gp=='adjective')) or (p.isdigit() and n.isdigit()) or prev(r'from (?:[\w-]+ ){0,4}[\w-]+') and not inf:
            return weak(5,'span_endpoint')
        if old:
            return archive()
        if inf or n in ('not','further','better','fully','become','cause','form','make','avoid') and tag(index+2)[2]=='verb':
            if prev(r'(?:allow|cause|permit|help|enable|require|persuade|compel|force|lead|encourage|want|believe|consider|expect|induce|make|ask|invite|order|teach|instruct|train)\w* (?:\w+ ){0,4}\w+') or not left or h in ('first','last','effort','willing','enough','easy','impossible','seem','able','unable','appear','seek','fail','claim','disposition','incline','oblige','refuse','say','think','believe','promise','tend','wish','try','ready','prefer','present','mean','choose','offer','duty','difficult','agree','failure','continue','attempt','capacity','ability','tendency','require','permission','allow','power','right','need','obligation','opportunity','necessary','desire','agree','come','begin','likely','possible','intend','bound','expect','determine','entitle','plan','want','cause','force','permit','hold','know','order','direct','hope','treat'):
                return weak(3,'complement')
            if h in ('go','come','act','stop','operate','work','use','purpose','device','tool','instrument','method','machine','means','way','move','function','send','effort','action','attempt','measure','procedure'):
                return weak(4,'goal')
            if hp=='noun' and not prev(r'(?:for|of) (?:a |an |the )?\w+'):
                return weak(4,'purpose_clause')
            return weak(3,'infinitive')
        if h in ('tie','fasten','attach','link','connect','join','fix','stick','glue','bind','secure','anchor','adhere','affix','add','append','attach_to','bond'):
            return weak(13,'attachment')
        if obj('north|south|east|west|left|right|rear|side|front|northeast|northwest|southeast|southwest') or h in ('adjacent','near','close','next','perpendicular','opposite','proximal'):
            return weak(7,'orientation')
        if h in ('convert','reduce','turn','change','transform','bring','restore','return_to_life') or obj('rest|mind|light|life|consciousness|pieces|death|action|ruin|end|state of|point of|boil|completion|attention|original state'):
            return weak(9,'result')
        if h in ('go','come','move','run','flow','travel','fly','return','lead','transport','carry','extend','destination','direct','arrive','entrance','approach','take','pass','route','transfer','migrate','send') or geo and prev(r'from .+|\w+ward|\w+wards'):
            return weak(1,'destination')
        if h in ('give','payment','grant','assign','pay','sell','award','offer','lend','tell','say','present','deliver','supply','convey','teach','transmit','issue','send','speak','pass','communicate','promise') or prev(r'(?:give|gives|given|giving|pay|paid|sell|sold|offer|send|sent|tell|give|convey|assign|transfer|grant|provide|deliver) (?:\w+ ){0,3}\w+'):
            return weak(2,'recipient')
        if h in ('appear','seem','visible','audible','obvious','clear','apparent','taste','sound','feel','pleasing','acceptable'):
            return weak(11,'experiencer')
        if p=='up' or hp=='adjective' and gp=='adjective' and n not in ('a','the','an'):
            return weak(5,'range')
        return weak(8,'relation')
    if w=='in':
        if obj('genus|family|order (?!to)|tribe|subfamily|class of|group of|phylum|team|committee|organization|army|navy') and not obj('order of'):
            return cue(3,'membership')
        if obj('order to|terms of|sense of|respect|relation|particular|regard|reference|comparison|addition to|place of|accordance|response to|contrast|favor of|opposition to|return for|connection with|proportion to|respect to|form of|case of|view of|honor of|charge of'):
            return weak(6,'domain')
        if obj(r'(?:early |late |mid[- ]|last |next |first |second |third |ancient |recent |modern |prehistoric )?(?:\d+(?:st|nd|rd|th) centur(?:y|ies)|\d+ (?:bc|ad|bce|ce)|times|history|past|present|future|period|spring|summer|winter|autumn|fall|morning|daytime|evening|middle ages|war|civil war|world war|january|february|march|april|june|july|august|september|october|november|december|childhood|youth|old age)'):
            return cue(4,'interval')
        if obj(r'(?:[\w-]+ ){0,5}(?:manner|fashion|way)') and n in ('a','an','some','any','this','the','such'):
            return cue(16,'manner')
        if h in ('money','monetary_unit','river','national_park','mountain','lake','settlement','range','county','province','state','island','port','region','area','town','capital','republic','city','district','village','country','park','resort','live','inhabit','situate','locate','native','rise','population','resident','speak') and geo:
            return cue(2,'geography')
        if old:
            return archive()
        if obj('state of|contact|use|effect|existence|operation|progress|motion|circulation|force|action|love|control|charge|search|trouble|danger|need|order|condition|position|bloom|flower|captivity|service|power|common|combination|conflict|relation|association|connection|flight|question|turn|mind|fact|place|balance|sympathy|nature|pain|excess|short supply|opposition|fear|spite|season|debt|equilibrium|suspension|solution|captivity|decay|custody|prison|absence|presence') or h in ('result','culminate','end'):
            return weak(5,'state')
        if obj('groups?|rows?|pairs?|lines?|clusters?|series|order|sequence|layers?|shape of|circle|spiral|succession|bundles?|parallel|ranks?|pattern|array|whorls?|sets?|bunches?|chains?|form of') or h in ('arrange','organize','group','assemble','cluster','divide'):
            return weak(13,'pattern')
        if obj('words|writing|print|prose|verse|english|latin|french|spanish|greek|language|music|ink|letters|symbols|code|cash|numbers|degrees|units|meters|feet|kilograms|dollars') or h in ('write','express','measure','record','say','speak','paint','print','sing','compose','state_in_words'):
            return weak(7,'medium')
        if obj('classifications?|literature|law|medicine|theory|biology|mathematics|science|religion|history|chemistry|art|politics|industry|business|economics|botany|philosophy|psychology|appearance|style|character|amount|value|size|length|quality|quantity|color|shape|kind|effectiveness|intensity|degree|scale|volume|strength|height|number|weight|speed|price|respect|detail|meaning|function|importance|direction|common use|general|part|counting|terms|scope|extent|content|diameter|depth|width') or h in ('expert','specialist','specialize','skilled','belief','interested','interest','confidence','deficient','rich','excel','skill','lack','differ','increase','change','variation','vary','reduce','decrease','grow_in_size','reduction','loss','deficiency','difference','aid','believe','invest','faith','successful','experienced','abundant','low','high','training','work','active','instruction','degree','advance','knowledge','success','similar','proficient'):
            return weak(6,'respect')
        if gerund or h in ('participate','engage','involve','involved','assist','help','take_part','join','compete','play','work','act','employ','serve') or obj('treatment|making|preparation|practice|production|process|game|battle|war|construction|manufacture|study|performance|use of|course of|trade|fighting|cooking|sports|playing|surgery|agriculture|training|doing'):
            return weak(8,'activity')
        if obj('circumstances|emergency|case|event|situation|conditions|absence of|presence of|which case'):
            return weak(15,'circumstance')
        if obj('clothes|uniform|clothing|dress|robes') or h in ('dress','clothe','clad','garb'):
            return weak(11,'clothing')
        if h in ('put','place','insert','install','plant','set','throw','sink','enter','pour','inject','enclose','deposit','embed','immerse','pack','bury','wrap'):
            return weak(14,'entry')
        if n=='which':
            if h in ('time','period','year','day','season','stage','interval','moment','century','era'):
                return cue(4,'time_antecedent')
            if h in ('game','activity','process','event','action','sport','act','contest','play','competition','practice','battle'):
                return weak(8,'activity_antecedent')
            if h in ('condition','state','situation','case','circumstance','way','manner','system'):
                return weak(15,'circumstance_antecedent')
            if h in _AREA|{'place','location','field'}:
                return weak(2,'place_antecedent')
            return weak(6,'relative_domain')
        if geo or obj('regions?|areas?|wild|world|tropics|temperate|warm|desert|wet|southern|northern|western|eastern|forest|mountains|woods|sea|ocean|sky|marshes|country|field|vicinity|neighborhood|city|places?|space|waterways|parts of|valley|front of|vicinity of|middle of|center of'):
            return weak(2,'area')
        if h in ('contain','occur','find','exist','grow','present','live','locate','hole','opening','cavity','dissolve','suspend','inside','hold','borne','form','float','move','flow','store','take_place','situate','enclose','include','occur_in','sit','remain','open','keep','cut','stand','stay','lie','carry','produce') or obj('water|air|liquid|body|mind|blood|cells?|tissue|brain|skin|stomach|chest|lungs?|earth|soil|ground|mouth|eye|heart|head|room|house|plant|organism|humans|man|animals|fruit|flowers|living|leaves|human body|nature|book|space|rock|material|metal|wood|stone|container|vessel'):
            return weak(1,'interior')
        if h=='use' and gp=='noun' and n.endswith('s'):
            return weak(1,'component')
        return weak(6,'field') if h in ('use','apply','important','engage','found','common','rare','especially','as','employ','role','involve','interested','define','used','include','special','part','chiefly') or hp=='adjective' or gp=='noun' else weak(1,'location')
    if w=='with':
        if p in ('along','together'):
            return cue(1,'together')
        if obj('ease|difficulty|great care|care|force|intent|purpose|attention|respect for|help|precision|speed|skill|caution|effort|enthusiasm|intention|violence|haste|accuracy|vigor|confidence|pleasure|delight|grace|reference to the manner|sound|sudden movement|loud noise|little effort|no effort|great force|great speed|great difficulty'):
            return weak(4,'manner')
        if obj('regard to|reference to|respect to|view to|concern for'):
            return cue(8,'topic')
        if old:
            return archive()
        if h in ('shake','tremble','shiver','quiver','flush','pale','glow','burn','sweat','swell','overcome','obsess','blind','suffer') and obj('fear|cold|anger|pain|rage|excitement|emotion|joy|heat|anxiety|desire|shame|delight'):
            return cue(5,'cause')
        if h in ('increase','decrease','change','vary','develop','rise','fall','grow') and obj('time|age|growth|temperature|increase|decrease|development|changes?'):
            return cue(9,'coincidence')
        if h in _WITH:
            k,why=_WITH[h]
            return (weak if k in (1,2,3,4,7) else cue)(k,why)
        if prev(r'(?:supply|cover|provide|fill|furnish|equip|coat|serve|decorate|load|paint|flavor|line) (?:[\w-]+ ){0,3}[\w-]+'):
            return weak(6,'supplied_content')
        if prev(r'(?:mix|blend|combine|dilute|merge|unite) (?:[\w-]+ ){0,4}[\w-]+'):
            return weak(14,'combination')
        if obj('each other|one another|others|another person|other people|someone|somebody|them|whom'):
            return weak(7,'participant')
        if obj('hand|hands|fingers|feet|mouth|teeth|tongue|knife|stick|bat|brush|gun|hammer|sword|foot|needle|tool|instrument|aid of|help of|use of|pointed|sharp instrument|weapon|pen|pencil|machine|fist|blade|ball|whip') or prev(r'(?:hit|strike|beat|cut|catch|push|hold|touch|fasten|tie|secure|attack|grab|write|shoot|pierce|treat|draw|tap|rub|stab|dig|clean|remove) (?:\w+ ){0,3}\w+'):
            return weak(3,'instrument')
        if re.match(r'(?:his|its|their|her|the|both|one.s) (?:\w+ ){1,3}(?:open|closed|raised|bent|out|up|down|held|extended|shut|facing|turned|spread|resting|in|on|at)\b',r):
            return weak(10,'circumstance')
        if not left and n not in ('a','an','the') and gp=='noun':
            return weak(4,'manner')
        if hp=='verb' and not p.endswith(('ed','ing')) and not left.endswith(('who','that')):
            return weak(1,'accompaniment')
        return weak(2,'feature')
    if w=='by':
        if p in ('characterised','characterized','marked','distinguished','identified','typified','indicated','denoted','signaled','evidenced','recognized','symbolized','represented','accompanied') and not gerund:
            return weak(13,'attribute')
        if p in ('caused','induced','triggered','affected','produced','destroyed','formed','generated','transmitted') and obj('action|process|force|heat|pressure|infection|virus|bacteria|disease|wind|sun|water|rain|light|electric|chemical|fungus|bite|lack|loss|presence|absence|deficiency|flow|reaction|exposure|natural|movement|accumulation'):
            return cue(12,'cause')
        if old:
            return archive()
        if h in ('novel','poem','story','book','play','music','work','painting','article','write','compose','song','poetry','opera','composition','symphony','author','film','drama') and geo:
            return cue(11,'author')
        if h in ('multiply','divide','multiplication') or p.isdigit() and n.isdigit():
            return cue(10,'factor')
        if h in ('reduce','exceed','increase','decrease','raise','differ','lower','extend','change') and re.match(_NUMBER,u):
            return cue(6,'difference')
        if h in ('sort','classify','determine','judge','reckon','measure','calculate','govern','regulate','evaluate','rate','group','order','arrange','define','distinguish') and not gerund and not geo:
            return weak(7,'basis')
        if (p and p==n) or obj('hour|dozen|pound|piece|gallon|yard'):
            return weak(8,'unit')
        if obj('night|day|daylight'):
            return cue(9,'period')
        if h in ('near','close','stand','sit','side','lie'):
            return weak(3,'proximity')
        if h in ('pass','go','walk','drive') and n in ('the','a','an'):
            return weak(14,'passing')
        if obj('way of|route|road|path'):
            return weak(5,'route')
        if gerund or n=='which' or obj('use|application|action|method|process|addition|union|chance|accident|force|nature|birth|design|electricity|steam|computer|machinery|mechanical|chemical|pressure|movement|heat|light|hand|foot|radio|mail|dissolution|distillation|fermentation|combination|removal|cutting|heating|means|direct|aid|power|substitution|virtue|reason|word of mouth') or h in ('operate','power','drive','propel','form','obtain','achieve','connect','join','bind','travel','separate','reproduce','make','support','move','draw','produce') and not geo:
            return weak(2,'means')
        if h in ('affect','influence','cause','induce','trigger','destroy','damage','injure','spread','transmit') and not geo:
            return weak(12,'cause')
        if hp=='verb' or p.endswith(('ed','en')) or geo or p in ('followed','given','taken','brought','held','made','found','done','won','known','run','seen','used','spoken','paid','led'):
            return weak(1,'agent')
        return weak(2,'method')
    if w=='for':
        if h in ('noted','note','known','know','value','famous','punish','blame','praise','admire','admiration','responsible','responsibility','thank','reason','cause','reward','remember','renowned','celebrate','arrest','criticize','apologize','respect','prize','appreciate','recognize','remarkable','notable','excuse','basis','condemn','honor','credit','distinguish','award','acknowledge','account','allowance'):
            return weak(5,'grounds')
        if h in ('need','request','desire','ask','hunt','search','wish','look','seek','demand','hope','candidate','wait','aim','long','longing','appetite','preference','strive','quest','desire','appeal','request','call','pray','apply','eager','craving','love','affection','taste','yearn','passion','regard','concern','fondness','liking','compete','competition','fight','struggle','designed_to_search'):
            return weak(16,'goal')
        if h in ('exchange','return','trade','swap','pay','payment','sell','buy','cost','charge','price','compensation','fee','wage','money','compensate') or obj('money|pay|cash|wages|hire'):
            return weak(4,'exchange')
        if old:
            return archive()
        if h in ('trade_name','name','abbreviation','synonym','stand','symbol','word','term','short','notation','designation','expression','label','substitute','replacement','sign','represent','equivalent','act','substitution','shorthand','euphemism','nickname','title','slang','alternative','code'):
            return cue(9,'representation')
        if h in ('vote','support','advocate','campaign','favor','argue','argument','advocacy'):
            return weak(8,'support')
        if obj(r'(?:\w+ ){0,2}(?:miles?|kilometers?|feet|meters?|yards?)'):
            return weak(12,'distance')
        if obj(r'(?:\w+ ){0,2}(?:years?|days?|weeks?|period|time|life|hours?|minutes?|seconds?|months?|centuries|generations|duration|ever)') and not obj('first time|use'):
            return weak(3,'duration')
        if re.match(r'(?:[\w-]+ ){1,4}to (?:be |have |do |take |make |use |go |receive |get |perform |act |obtain |pass |see )',r):
            return weak(13,'participant')
        if h in ('leave','head','bound','depart','set_out','departure'):
            return weak(7,'destination')
        if h in ('fit','suitable','suited','appropriate','adequate','qualified','ready','prepared','available','required','necessary','essential','important','useful','good','bad','safe','apt','capacity','potential','ability','qualification','eligible','ideal','proper','sufficient','enough'):
            return weak(15,'suitability')
        if obj('children|women|men|people|adults|persons|students|young|boys|girls|patients|public|passengers|animals|horses|infants|babies|soldiers|musicians|beginners|poor|those|another person|recipient|blind|sick|orchestra|piano|voice|violin') or h in ('intended','write','compose','reserve','message','gift','letter'):
            return weak(6,'recipient')
        if h in ('care','provide','work','act','arrange','provide_for','provision','protection','service','do') or obj('benefit|others|him|her|them|someone|somebody|me|you|his own|one another'):
            return weak(2,'beneficiary')
        if obj('occasion|wedding|ceremony|funeral|christmas|holiday|sale|festival') and h in ('wear','dress','prepare','design','preparation','decorate'):
            return weak(17,'occasion')
        if gerund or h in ('use','intend','prepare','purpose','function','device','design','plan','means','reserve','set_aside','cultivate','grow','raise','adapt','place','room','tool','machine','instrument','system','method','shelter','equipment','training','train','employ','build','construct','preparation'):
            return cue(1,'purpose')
        return weak(1,'function')
    if w=='from':
        if prev(r'(?:prevent|keep|prohibit|stop|deter|discourage|bar|restrain|exclude|protect|avoid|save|inhibit|ban)\w*(?: [\w-]+){0,4}') and (gerund or n in ('being','having')):
            return cue(7,'prevention')
        if h in ('distinguish','distinguishable','different','differ','distinct','difference','differentiate','deviate','discriminate','diverge','departure','variation') or prev(r'(?:distinguish|differentiate)\w* (?:\w+ ){0,3}\w+'):
            return cue(6,'contrast')
        if old:
            return archive()
        if obj('birth|death|childhood|beginning|start|time|early|age of|ancient times|dawn|morning|noon|midnight|then|now|first|moment|date|earliest|day') or re.match(r'\d+ (?:bc|ad|bce|ce)',r):
            return weak(2,'time')
        if h in ('range','vary','extend','stretch','change','convert','transition','transfer','move','pass','go','turn','lead','flow','run') and re.match(r'(?:[\w-]+ ){1,6}to ',r) or r.startswith(('one ','a lower ','a higher ')) and ' to ' in r:
            return weak(9,'range')
        if h in ('distance','mile','foot','meter','kilometer','yard','away_from_home','inch') or prev('far away'):
            return cue(11,'distance')
        if h in ('separate','separation','remove','free','freedom','release','withdraw','protect','protection','save','escape','avoid','flee','abstain','absent','refrain','rescue','recover','relief','apart','away','independent','exempt','exemption','cut','detach','split','disconnect','isolate','exclude','hide','banish','exclude','apart','departure','depart','leave','take','extract','seize','stop','clear','defend','shield','distant','strip','prevent','eliminate','keep','lack','relieve','safe','immune','steal','liberate','exile','discharge','resign','remove_from_office') or prev(r'(?:take|remove|cut|free|withdraw|separate|protect|detach|release|prevent|save|extract|exclude)\w*(?: [\w-]+){0,5}'):
            return weak(3,'separation')
        if h in ('obtain','learn','infer','information','conclude','deduce','evidence','knowledge','quote','derive','hear','tell','read','translate','message','letter','borrow','copy','report','news','adapt','statement','citation','passage') and not geo:
            return weak(8,'source')
        if h in ('form','distil','distill','manufacture','create','make','build','brew','prepare','construct','fabricate','convert','produce','weave','synthesize','manufacture','carve','extract','ferment','fashion','assemble') and not geo:
            return weak(5,'material')
        if h in ('suffer','arise','result','develop','stem','die','death','loss','damage','profit','benefit','gain','spring','originate','cause','pain','injury','follow') and not geo:
            return weak(4,'cause')
        if h in ('view','see','observe','look','judge','visible','read') or obj('standpoint|viewpoint|perspective|point of view'):
            return weak(10,'viewpoint')
        return weak(1,'origin')
    if w=='on':
        if h in ('depend','rely','reliance','dependence','dependent','based','base','focus','concentrate','insist','rest_on','count','condition','contingent') or obj('basis|evidence|assumption|behalf|grounds|principle|authority|scale'):
            return cue(6,'basis')
        if h in ('live','feed','prey','subsist','parasitic','survive','thrive','graze','feast','parasite','browse') and not obj('island|land|earth|coast|bank|surface|shore'):
            return weak(14,'resource')
        if old:
            return archive()
        if obj(r'(?:[\w-]+ ){0,3}(?:river|coast|shore|ocean|sea|lake|gulf|bay|strait|border|bank|boundary|estuary|canal|peninsula|side of|atlantic|pacific|mediterranean|mississippi|rhine|beach|frontier)') or geo and re.search(r'\b(?:city|town|port|village|country|republic|island|region|capital|state)\b',left):
            return weak(11,'border')
        if obj('train|ship|plane|airplane|aircraft|boat|bus|board a|vessel|spacecraft'):
            return weak(15,'aboard')
        if gerund or obj('arrival|completion|contact with|receipt|entering|heating|death|reaching|coming|exposure'):
            return weak(10,'succession')
        if obj('day|eve|monday|tuesday|wednesday|thursday|friday|saturday|sunday|date|occasion|morning|night|evening|christmas|holiday|january|february|march|april|june|july|august|september|october|november|december'):
            return cue(4,'date')
        if obj('radio|television|internet|web|computer|screen|telephone|film|record|tape|tv|network|stage'):
            return weak(8,'channel')
        if obj('board|committee|staff|jury|team|council|panel|faculty'):
            return weak(9,'member')
        if obj('fire|foot|sale|trial|duty|display|loan|hand|order|business|horseback|leave|guard|strike|purpose|demand|account|occasion|vacation|exhibit|watch|behalf|alert|average|credit|march|schedule|call|way|move|run'):
            return weak(5,'state')
        if h in ('report','essay','subject','information','book','work','research','text','study','write','opinion','comment','lecture','speak','article','advice','discussion','statement','views','treatise','debate','authority','expert','theory','emphasis','focus','agreement'):
            return weak(3,'topic')
        if h in ('tax','attack','action','act','effect','affect','influence','impact','pressure','force','impose','restriction','limit','burden','ban','assault','operate','concentrate','work','spend','inflict','levy','call','agree','play','perform','experiment','bearing','demand','attention','charge','wear_down') or prev(r'(?:impose|exert|inflict|have an effect|bring to bear) (?:\w+ ){0,4}\w+'):
            return weak(7,'target')
        if h in ('stand','rest','mount','balance','sit','lie','walk','carry','ride','support','hang','build','lean','perch','place','sleep','sit_down','borne','suspend','run','set'):
            return weak(2,'support')
        if not n and h in ('go','carry','move','continue','pass','keep'):
            return weak(12,'continuation')
        if not n and h in ('switch','turn'):
            return weak(13,'operating')
        return weak(1,'surface')
    if w=='at':
        if obj(r'(?:[\w-]+ ){0,3}(?:angle|rate|temperature|pressure|price|level|distance|speed|cost|altitude|height|depth|velocity|point of boiling|degrees|frequency|intervals?|wavelength|discount|intensity|value|right angles|average|minimum|maximum)') or n.isdigit() or n=='which' and h in ('level','temperature','speed','pressure','rate','price','angle','distance','height'):
            return weak(4,'scale')
        if old:
            return archive()
        if obj(r'(?:[\w-]+ ){0,3}(?:time|moment|age|date|period|night|dawn|dusk|noon|sunrise|sunset|midnight|birth|death|maturity|start of the|present|intervals|christmas|stage|hour|day|times)') or n=='which' and h in ('time','point_in_time','age','moment','date'):
            return weak(2,'time')
        if obj('battle|wedding|conference|meeting|party|ceremony|gathering|festival|funeral|dinner|concert|event|feast|banquet|trial|performance|auction|reception|meal') or h in ('guest','attend'):
            return weak(8,'occasion')
        if obj('work|play|war|risk|stake|issue|rest|peace|ease|attention|school|college|table|sea|liberty|leisure'):
            return weak(5,'activity')
        if h in ('laugh','wonder','surprise','annoy','anger','shock','delight','amaze','astonish','fear','disgust','alarm','amused','angry','pleased','rejoice'):
            return weak(6,'stimulus')
        if h in ('aim','fire','throw','shoot','look','point','direct','strike','attack','glance','stare','attempt','try','yell','shout','gaze','hit','guess','smile','laugh','wave','pick','peer','kick','swing','grab','snap','tear','bite') or prev(r'(?:throw|fire|direct|aim|point|hurl|shoot) (?:\w+ ){0,3}\w+'):
            return weak(3,'target')
        return weak(1,'location')
    if w=='into':
        if h in ('cut','split','divide','subdivide','classify','separate','division','group','partition','break_up','break_down','sort','organize') and not obj('body|skin|ground|water|surface|flesh|wood|earth|side') or obj('parts|pieces|sections|groups|classes|categories|segments|slices|strips|fragments|portions|sections|units|components|halves|two or more|smaller|subfamilies'):
            return weak(3,'division')
        if old:
            return archive()
        if h in ('inquiry','investigation','research','look','investigate','inquire','insight','probe','delve','examination'):
            return cue(5,'inquiry')
        if h in ('admit','elect','initiate','induct','admission','recruit','accept','enroll'):
            return weak(6,'membership')
        if obj('night|winter|morning|evening|future|past|century'):
            return weak(7,'time')
        if h in ('crash','bump','collide','slam','smash'):
            return cue(4,'impact')
        if h in ('convert','turn','transform','change','conversion','develop','translate','make','grow','become','shape','form','melt','harden','evolve','combine','merge','fuse','unite','organize','reduce','grind','break','fold','bring','come','put','build','pass','force','fall','throw','lead') and not geo and not obj('body|air|water|mouth|skin|blood|ground|hole|river|sea|ocean|space|container|stomach|room|lake|vessel|vein|lungs|house|building|earth|tissue|opening|surface|it|place|which|something') or obj('state|effect|operation|position|being|existence|focus|action|form|shape|contact|liquid|solid|gas|one|single|new|smaller|different|powder|another form|use|power'):
            return weak(2,'result')
        return weak(1,'entry')
    if w=='as':
        if p=='such':
            return cue(6,'example')
        if p=='so' and n=='to':
            return cue(9,'result')
        if n in ('if','though'):
            return cue(11,'hypothetical')
        if old:
            return archive()
        if prev(r'so (?:\w+ ){0,3}\w+') and n=='to':
            return cue(9,'result')
        if prev(r'as (?:\w+ ){0,2}\w+|(?:the )?same(?: \w+){0,3}') or re.match(r'(?:\w+ ){1,2}as\b',r) and gp in ('adjective','adverb') or n in ('possible','much','many','well','far','soon','long','early','late','often','quickly'):
            return weak(2,'comparison')
        if h in ('accept','represent','regard','recognize','consider','identify','classify','know','name','designate','view','see','treat','define','express','describe','judge','perceive','count','choose','elect','take','interpret','establish','select','label','rank','characterize','refer','think','specify','recognise','conceive','class','recognition','appoint','portray','depict','depiction','pass','present','regarded','considered','recognised') or prev(r'(?:regard|consider|treat|recognize|identify|see|perceive|describe|classify|represent)\w* (?:\w+ ){0,4}\w+'):
            return weak(8,'classification')
        if n in ('distinguished','contrasted','opposed','distinct','in','of','by','for','when','with','on','from','at','after','through','between','e.g','among','under','into','about','before') or left.endswith(('(',',',';')) or p in ('especially','particularly','such'):
            return weak(6,'illustration')
        if n in ('it','they','he','she','we','you','one','pressure','temperature','time') or re.search(r'\b(?:increases|decreases|rises|falls|grows|changes|passes|moves|flows|gets)\b',r[:35]):
            if re.search(r'\b(?:increase|decrease|rise|fall|grow|change|vary|varies)\w*\b',left):
                return weak(10,'covariation')
            return weak(4,'time')
        if n in ('specified','indicated','required','described','seen','shown','measured','follows','determined','expected','stated','defined','above','below','given','used','found','before','does','do','did','would','is','are','was','were','said','needed','directed','prescribed','to','compared') or gp=='verb':
            return weak(3,'manner')
        return weak(1,'role')
