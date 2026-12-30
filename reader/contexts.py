"""Precision-oriented local readings of recurring constructions.

These choices are specific to the labels in the 9ce8482 reader. Restrict
automatic changes to inferred links. Editorial records override these rules.
"""
import re
def reading(old,t,a,b,head):
    v=t[a:b].lower()
    l=t[:a].lower().rstrip()
    r=t[b:].lower().lstrip()
    start=lambda expr: re.match('(?:'+expr+r')\b',r)
    end=lambda expr: re.search(r'\b(?:'+expr+')$',l)
    contains=lambda expr: re.search(r'\b(?:'+expr+r')\b',t,re.I)
    if old=='act_s1' and v in ('act','acts'):
        if start('passed|promulgated|enacted|of (?:the )?(?:parliament|congress|legislature)') or t[a:b].istitle():return
        if start('of|or process of|or instance of') and not end('to|can|will|must|not|may|should'):return 'act_s2','An action described by what someone does.'
        if end('an|a deliberate|an? (?:illegal|evil|hostile|violent|criminal|wrongful|intentional|unlawful|tactless|foolish|grotesque|sexual|savage|reprehensible)|any|some') and not contains('legislature|parliament|congress|enacted|statute|bill|enactment|stage|theater|theatre|circus|vaudeville|comedy|performer|magic'):
            return 'act_s2','A deed or action.'
    if old=='consist_s1' and start('of'):return 'consist_s4','Consist of specifies composition.'
    if old=='result_s5' and start('from'):return 'result_s7','Result from introduces the cause.'
    if old=='bear_s3' and v=='born' and (start('in|on|at|of|during|before|after|[0-9]+') or end('was|were|being|is|be')) and not start('of (?:a|the|an) (?:belief|need|desire)'):
        return 'born_s2','Born denotes coming into existence.'
    if old=='grow_s1':
        plant=contains('plants?|flowers?|fruits?|leaves|seeds?|shrub|trees?|ornamental|bulbs?|berries|grains?|tuber|cereals?|edible|stems?|vine|annual|perennial|herbs?|foliage|grasses|grass|vegetables?|gardens?|cultivated|crops?|wood|ferns?')
        if v=='grown' and start('(?:especially |mainly |widely |chiefly |primarily |commercially |extensively |largely |sometimes |often )?(?:for|as)') and plant:return 'grow_s7','A plant cultivated for a purpose.'
        if v in ('grows','growing','grow') and start('in|on|from|along|wild|under|near') and plant:return 'grow_s3','Organic growth of a plant.'
        if start('up') and contains('child|children|person|girl|boy|infant'):return 'grow_s5','Maturing.'
    if old=='follow_s1' and v=='followed' and start('by'):
        if end('flowers?|blossoms?|flowering|bloom|leaves|fruit|seizure|attack') or contains('flowers?|berries|petals?|pods?|fruits?|blooming|fever|symptoms?'):
            return 'follow_s2','A later stage of development or illness.'
        if start("by (?:an? )?(?:[“‘'\x60]|infinitive|noun|consonant|vowel|verb|adjective|adverb|pronoun|preposition|gerund|syllable|clause|object|plural|comparative|word|phrase|letter)") or contains('grammar|grammatical|phonetics|linguistics'):
            return 'follow_s8','Position in a linguistic sequence.'
    if old=='order_s1':
        if end('counting|alphabetical|numerical|ascending|descending|chronological|sequential|reverse|listed|temporal|spatial|increasing|decreasing|time or|in a particular|in a fixed|in a certain|in a specified'):
            return 'order_s4','An ordering of elements.'
        if end('working|good working|perfect working'):return 'order_s5','Proper working condition.'
    if old=='time_s1' and v=='time' and (end('in|passage of|length of|periods? of|span of|units? of|intervals? of|amount of|duration of|over') or start('or space|and space|or order|dimension|interval|period|elapsed')):
        if not start('for|to|of (?:war|peace|day|year|life)') and not end('just in|arrive in|done in|musical|play in|keeps? in'):
            return 'time_s5','Time as a continuum or measurable duration.'
    if old=='common_s2':
        if start('in|throughout|along|among|on|around|during|near|to the region') and not end('in') and not contains('ownership|property|rights|shared|feature common|features common|characteristic common|property common'):
            return 'common_s5','Frequently encountered in the stated setting.'
        if (start('north american|european|eurasian|african|asian|australian|tropical|wild|garden|deciduous|evergreen|songbird|perennial|annual') or end('very|quite|more|most|extremely|fairly')) and contains('trees?|leaves|flower[s]?|plant|herb|shrub|fish|bird[s]?|species|mammal|animal|growing|found|insect|fungus|fruit|wing[s]?|native|cultivated|seed[s]?|feathers?|grass|spider|frog|lizard|snake|genus'):
            return 'common_s5','Common describes prevalence of this organism.'
        if start('ancestor|ancestry|descent|origin|feature|characteristic|attribute|property|purpose|interest|characteristics|goal|source|factor|denominator|language|parent|boundary|cause|center|name for all') and not end('the most|most|more|very'):
            return 'common_s4','Shared by multiple parties.'
    if old=='northern_s2' and not start('united states|us |u.s.|states|usa|american civil war|union') and (start('africa|atlantic|pacific|europe|asia|eurasia|australia|england|scotland|ireland|mexico|california|canada|russia|france|italy|germany|spain|india|china|japan|austria|alaska|brazil|new zealand|korea|hemisphere|north america|south america|egypt|greece|atlantic ocean|oceans?|islands?|portions?|part|end|tip|regions?|coast|territory|parts|limit|side|boundary|edge|border|tip|afghanistan|african|european|latitudes?|seas?|mountains|waters?|slope|south|central|iraq|iran|belgium|arizona|peru|european|britain|portugal|eastern|pakistan|norway|ireland|africa|asia minor|england|europe|baltic|siberia|turkey|african|scandinavia|southwest|ethiopia|sudan|korea|vietnam|atlantic|indian ocean|indonesia|mediterranean|south america|poland|canada|gulf|chile|thailand|israel|alps|italian|sweden|new england|mexican|british|arabia|south american|caribbean|russian|temperate|tropical|climates?|woods|mainland|shore|portion|district') or end('in the far')):
        return 'northern_s3','Relative geographic north.'
    if old=='roman_s1':
        if start('catholic|catholics|catholicism'):return 'roman_s7','Roman Catholic affiliation.'
        if start('empire|mythology|republic|emperor|gods?|goddess|deity|numerals?|poet|writer|general|army|times|province|history|senate|law|architecture|statesman|legions?|orator|calendar|consul|ruler|soldier|historian|pantheon|world|governor|conquest|politician|philosopher|province'):return 'roman_s5','Of historical Rome.'
        if v=='romans' and contains('ancient|conquered|emperor|empire|greeks|bc|bce'):return 'roman_s2','Inhabitants of ancient Rome.'
    if old=='high_s8' and end('feet|foot|ft|inches|metres?|meters?|centimetres?|centimeters?|kilometers?|kilometres?|miles|yards?|cm|mm'):return 'high_s9','Specified physical height.'
    if old=='member_s1' and (start('of (?:the |a |an )?(?:genus|species|class of (?:chemical|compounds|substances|animals|drugs)|family (?:of (?:plants|animals|fish|birds|chemical)|hominidae)|set of|group of (?:chemical|plants|elements|animals|minerals))') or end('extinct|living or extinct') or (v=='members' and contains('taxonomic|genus|genera|species|subfamilies|organisms|subspecies') and not contains('tribe|ethnic|society|peoples|language|community|church'))):
        return 'member_s2','Membership in a class, set or biological taxon.'
    if old=='power_s1':
        if (start('to (?:see|hear|feel|absorb|resist|move|discern|perceive|think|understand|recognize|remember|reason|attract|speak|produce|cause|make|act|distinguish|affect|create|influence|express|perform|do something|bring|hold|change|determine|reproduce|evoke|imagine|communicate)') or start('of (?:speech|locomotion|sight|reasoning|movement|memory|vision|perception|self-control|imagination|hearing|thought|concentration|reason|action|judgment)')) and not contains('authority|political|rights?|official|legal|government|court|laws?|rule'):return 'power_s3','An ability or faculty.'
        if end('electric|electrical|mechanical|horsepower|unit of|amount of|rate of') and contains('watts?|motor|engine|energy|electric|electrical|physics|volt|work|joules?'):return 'power_s2','Physical rate of work.'
        if end('raised to the (?:second|third|fourth|nth|first)|third|second|fourth|nth') and contains('number|mathematics|exponent|raised|product|base|square|quantity'):return 'power_s6','Mathematical exponent.'
    if old=='amount_s1' and (start('of|or degree|or quantity|or extent|of a substance') or end('in|in large|in great|in small|a small|a large|a considerable|the relative|the maximum')) and not contains('money|price|pay|cost|bills?|fee|debt|cash|paid|tax|taxes|financial|payable|coin[s]?|expenses?|currency|profit|wages?|deposit|credit|compensation|rent|payment|interest|account|sale|premium|sum|value|income|due|earn|bank|charge|salary|pension|funds?|loan|economic|capital|insurance|debit|spent|purchased|discount|dollars?|decrease in value|return|profits?|earnings|loss|revenue|treasury|owed|deducted|budget|invested|prices?|risk|penalty|pounds? sterling|rates?|bet|wager'):
        return 'amount_s3','A nonmonetary quantity.'
    if old=='charge_s1' and (end('positive|negative|electric|electrical|ionic|elementary|net|opposite|unit of electric') or contains('electron[s]?|proton[s]?|ions?|charged particle|particle physics|coulomb[s]?|neutron[s]?|electricity|electrostatic|voltage|capacitor|antiparticle|quark[s]?')):
        return 'charge_s4','Electric charge.'
    if old=='hard_s1' and (start('wood|timber|shell|outer|surface|substance|rock|stone|bone|material|tissue|covering|skin|seed|coat|crust|solid|mineral|metal|layer|exterior|enamel|brittle|resin|rubber|glossy|dense|white|yellow|brown|durable|shelled') or end('very|extremely|heavy|dense|solid')) and contains('wood|shell|timber|metal|substance|material|stone|surface|bone|rock|outer|skin|brittle|covering|seed[s]?|fruit|tree|body|enamel|mineral|coat|resin|shells?|crust|nut|crystal|layer|tissue|steel|teeth|glossy'):
        return 'hard_s3','Resistance to pressure in a material.'
    if old=='involve_s1' and v in ('involving','involves','involve') and not start('a person|someone|somebody|oneself|yourself|him|her|people|others|them|participants') and not contains('crime|criminal|suspect|guilt|blame|investigation|implicate|scandal|trouble|participation'):
        return 'involve_s5','The gloss includes the named component or process.'
    if old=='involve_s1' and v=='involved' and start('in|with') and not contains('crime|criminal|suspect|scandal|blame|trouble|guilt'):return 'involved_s1','Connected by participation or association.'
    if old=='do_s4' and v in ('do','does','did') and start('not|n.t') and not start('not(?:hing)? (?:a |the |any |something|much|all)'):return 'GRAMMAR','Do-support before negation.'
    if old=='accord_s5' and v=='according' and start('to'):return 'GRAMMAR','According to introduces a source or criterion.'
    if old=='be_s2' and v in ('be','is','are','being','was','were','been','am') and start('(?:used|made|composed|caused|produced|characterized|followed|carried|obtained|employed|built|added|introduced|established|found|known|divided|called|defined|regarded|designated|considered|created|expressed|performed|formed|described|represented|referred|measured|constructed|determined|intended|appointed|classified|discovered|invented|held|elected|written|adopted|founded|given|named|translated|accompanied|transmitted|surrounded|separated|covered|distinguished|treated|recognized|calculated|generated|absorbed|arranged|marked|placed|met|deposited|sent|released|prepared|directed|taken|operated|awarded|driven|distributed|published|replaced|derived|spoken|said|seen|destroyed|worn|spelled|stated|depicted|achieved|killed|removed|pronounced|designed|located|manufactured|influenced|developed|coined|displaced|issued|joined|conducted|inhabited|protected|taught|fixed|delivered|associated|kept|supplied|sold|shaped|selected) by'):
        return 'GRAMMAR','Passive auxiliary before a participle and by-phrase.'
    if old=='play_s18':
        if start('(?:a |an |the )?(?:guitar|bassoon|piano|musical instrument|violin|drums?|flute|organ|clarinet|banjo|cello|saxophone|trumpet|trombone|harp|mandolin|accordion|double bass|bagpipes|oboe|horn|ukulele|guitars|viola|fiddle|harpsichord|cornet|tuba|lute|percussion)'):return 'play_s24','Playing a musical instrument.'
        if start('(?:a |the |an )?(?:part|role) (?:in|of)') and contains('actor|actress|movies?|play|stage|film|drama|theatrical|theater'):return 'play_s21','Portraying a role.'
