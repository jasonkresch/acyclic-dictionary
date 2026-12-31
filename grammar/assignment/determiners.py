"""Contextual readings of articles and coordinators in dictionary glosses."""
import re

_SMALL = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
_NUMBERS = {n: i for i, n in enumerate(_SMALL)}
_NUM = r'(?:\d+(?:\.\d+)?|' + '|'.join(_SMALL) + r'|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion)'
_UNIT = r'(?:second|minute|hour|day|week|fortnight|month|year|decade|century|mile|kilomet(?:er|re)|met(?:er|re)|inch|foot|yard|pound|gram|ounce|liter|litre|gallon|dollar|degree|dozen|score|cent|ton|quart|pint|acre)'
_RATE = re.compile(r'\b(?:'+_NUM+r'|once|twice|thrice|times|miles|kilomet(?:er|re)s|feet|yards|revolutions|beats|dollars|days|hours|weeks|months|minutes|seconds|cents|percent|%) $')
_UNIT_START = re.compile(_UNIT+r'\b')
_PARTS = re.compile(r'(?:part|top|bottom|side|surface|edge|head|end|tail|tip|base|center|middle|front|back|body|interior|exterior|wall|organ|portion|component|section|shape|size|structure|function|color|length|weight|height|diameter|width|form|appearance|outline|name|sound|skin|wings|legs|leaves|roots|flowers|fruit|contents|members|parts|sides|properties) of $')
_MEMBER = re.compile(r'\b(?:as in|like|resembl(?:e|es|ing)|similar to|typical of|characteristic of|shaped like|peculiar to|suggestive of|found in|consisting of|native to) $')
_BE = re.compile(r'\b(?:am|is|are|was|were|be|been|being|becom(?:e|es|ing)|became|remain(?:s|ed|ing)?|constitut(?:e|es|ing)|serv(?:e|es|ed|ing) as|classified as|considered|regarded as|called) $')
_GENERIC = re.compile(r"(?:[\w'-]+ ){1,3}(?:(?:normally|typically|usually|generally|often|always) (?!having|being|consisting|containing|found)|(?:can|may|must|will|does|is|has) )")
_IRREGULAR = set('people men women children teeth feet geese mice oxen fungi bacteria nuclei phenomena criteria genera leaves halves lives vertebrae formulae algae larvae brethren cattle police young elderly poor rich dead blind sick unemployed'.split())
_COLLECTIVE = set('islands states mountains alps andes himalayas philippines netherlands indies americas balkans tropics british dutch french english spanish chinese japanese irish welsh swedish swiss portuguese'.split())
_SINGULAR = set('us usa ussr united_states united_kingdom soviet_union middle_ages united_nations diabetes physics mathematics news politics economics measles mumps rabies congress species series genus nucleus axis basis analysis virus nucleus mass gas status process class cross'.split())
_ORDER = re.compile(r'(?:first|last|only|sole|unique|main|principal|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|next|best|worst|most|least|\d+(?:st|nd|rd|th)|(?:larg|small|great|high|low|near|old|young|earli|lat|long|short|bigg|outermo|innermo|wid|deep|tall|strong|fast)est)\b')
_DEFINITE = re.compile(r'(?:act|action|state|quality|property|trait|condition|process|practice|art|science|study|use|ability|power|absence|presence|lack|amount|number|value|result|effect|capital|name|meaning|cause|purpose|position|point|time|period|part|branch|form|type|sum|difference|product|ratio|distance|direction|location|base|beginning|end|surface|origin|middle|center|centre|side|top|bottom|size|extent|weight|length|height|degree|total|shape|color) (?:of|to|at which|in which|between|where|when)\b')
_COMP = r'(?:more|less|better|worse|fewer|greater|faster|warmer|earlier|later|higher|lower|slower|longer|shorter|closer|farther|further|deeper|harder|easier|larger|smaller|hotter|colder|stronger|weaker|bigger|nearer)'
_GROUP = re.compile(r'\b(?:between|connect(?:s|ed|ing)?|link(?:s|ed|ing)?|join(?:s|ed|ing)?|unit(?:e|es|ing)|mix(?:es|ed|ing)?|combin(?:e|es|ing)|bring(?:ing)? together|separat(?:e|es|ing)|involving both|(?:union|pair|mixture|combination|blend|alloy|compound|collection|confluence|junction|intersection|product|ratio|difference|group|set|fusion|cross|team|couple) of|(?:composed|consist(?:s|ing)?) of) (?:[\w\'-]+[ ,]+){1,6}$')
_PAIR = re.compile(r'\b(?:either (?!of |side |end |half |bank )|whether |choose |select |choice of |one of )(?:[\w\'-]+ ){1,5}$')
_OPPOSITES = set('male/female male/feminine masculine/feminine left/right right/left positive/negative negative/positive true/false alive/dead dead/alive black/white open/closed closed/open good/bad upper/lower north/south east/west presence/absence absence/presence before/after greater/less increase/decrease'.split())


def _noun(text, spans, i, labels, pos):
    """Return likely head with its lemma. Stop at the first syntactic boundary."""
    for start, end, refs, *_ in spans[i+1:i+6]:
        raw = text[start:end].lower()
        if raw in ('of', 'to', 'in', 'and', 'or', 'with', 'for', 'that', 'which', 'who'):
            break
        if len(refs) == 1:
            idx = refs[0]
            if pos[idx] == 'noun':
                return raw, labels[idx].rsplit('_s', 1)[0]
            if pos[idx] == 'verb' and not raw.endswith(('ed', 'ing')):
                break
    return '', ''


def choose(text, spans, index, labels, pos, old):
    start, end, _, kind, *_ = spans[index]
    raw = text[start:end]
    w = raw.lower()
    if kind != 3 or w not in ('a', 'an', 'and', 'or', 'the'):
        return None
    left = text[max(0,start-165):start].lower()
    right = text[end:end+145].lstrip()
    after = right.lower()
    if not after or (left.endswith(('“', '‘', '"', "'", '`')) and after.startswith(('"', "'", '’', '”'))):
        return None
    if not re.search(r'\w', after) or (w in ('and','or') and after.startswith(')')):
        return None
    def tag(k, reason, tier='cue'):
        value = f'{w}_g{k}'
        if value == old and tier == 'cue':
            return old, 'cue', 'archive'
        return value, tier, reason

    def fallback(k, reason):
        return (old, 'cue', 'archive') if old else tag(k, reason, 'tentative')

    if w in ('a','an'):
        if w == 'a' and (text[end:end+1] in ('.','-','/','+','=') or
                raw == 'A' and re.search(r'\b(?:vitamin|type|hepatitis|class|group|factor|grade|letter|point|blood|chromosome|protein) $', left)):
            return None
        if _UNIT_START.match(after):
            if _RATE.search(left) and not left.endswith(('of one ', 'of two ')):
                return tag(5, 'per_unit')
            if re.search(r'\b(?:for|in|within|about|than|half|during|every|wait|after|before|lasts?|takes?|of|to) $',left) or re.match(_UNIT+r' (?:of|long|ago|later|before|after|apart|or two)\b', after):
                return tag(4,'one_unit')
        if re.match(r'(?:hundred|thousand|million|billion|dozen|half|quarter|third)\b', after) and not after.startswith(('half-', 'half ', 'third ')):
            return tag(4,'count')
        initial = not left or re.fullmatch(r'\([^()]+\)\s*',left)
        if initial:
            # A finite predicate immediately after a simple subject is evidence
            # against the more usual defining noun phrase at the left edge.
            if index+2 < len(spans):
                _, _, first_refs, *_ = spans[index+1]
                va, vb, verb_refs, *_ = spans[index+2]
                verb = text[va:vb].lower()
                if (len(first_refs)==len(verb_refs)==1 and pos[first_refs[0]]=='noun'
                        and pos[verb_refs[0]]=='verb'):
                    if verb.endswith('s') and not verb.endswith('ss'):
                        return tag(2,'habitual_subject','tentative')
                    if verb.endswith('ed') and not text[vb:].strip(' .'):
                        return tag(1,'event_subject','tentative')
            m = _GENERIC.match(after)
            if m and not re.search(r'\b(?:that|who|where|when|whose|which|of|in|for|to|from|with|as)\b', m.group()):
                return tag(2,'generic_subject','tentative')
            return tag(3,'gloss_head')
        if _BE.search(left):
            return tag(3, 'class_predicate')
        if left.endswith('; ') and re.match(r'^(?:\([^()]+\) )?an? ',text.lower()):
            return tag(3,'second_class','tentative')
        if left.endswith(('such as ', 'as if ', 'as though ')):
            return tag(1, 'example')
        if _PARTS.search(left) or _MEMBER.search(left) or left.endswith('(of '):
            return tag(2, 'representative_kind', 'tentative')
        if re.search(r'\b(?:which|that|where|when|if|what|as) $',left) and _GENERIC.match(after):
            return tag(2,'generic_subject','tentative')
        if re.match(r'(?:particular|certain|single|specified|specific|given|new|different|separate)\b', after):
            return tag(1,'individual')
        if re.search(r'\b(?:with|without|having|containing|including|holding|carrying|possessing|producing|creating|making) $',left):
            return tag(1,'introduced_member')
        return fallback(1,'indefinite_member')

    if w == 'the':
        if re.match(_COMP+r' ', after) and (re.search(r', the '+_COMP+r'\b',after) or re.search(r'\bthe '+_COMP+r'\b[^;]*, $',left)):
            return tag(5,'paired_degree')
        if old and old in ('the_g2','the_g5'):
            return old, 'cue', 'archive'
        noun, lemma = _noun(text, spans, index, labels, pos)
        head = noun.split()[-1] if noun else ''
        if re.match(r'(?:united states|netherlands|united nations|soviet union|united kingdom|middle ages|us|u\.s\.|ussr|universe|solar system|world|sun|earth|moon|equator|globe|sky|horizon)\b', after):
            return tag(1,'unique_name')
        if re.match(r'(?:same|former|latter|aforementioned|above-mentioned|preceding|previously mentioned)\b',after) and re.search(r'\b(?:a|an|the|one) ',left):
            return tag(2,'contextual_reference','tentative')
        if noun and len(head)>2 and re.search(r"\b(?:a|an|this|that|the) (?:[\w'-]+ ){0,2}"+re.escape(noun)+r'\b',left) and not _DEFINITE.match(after):
            return tag(2,'repeated_head','tentative')
        if (head in _IRREGULAR or head in _COLLECTIVE or
                (len(head)>2 and head.endswith('s') and lemma not in _SINGULAR and
                 lemma and not lemma.endswith('s') and head.startswith(lemma.split('_')[-1][:2]))):
            return tag(3,'plural_head')
        if re.match(r'(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|several|many|few|both)\b',after):
            return tag(3,'bounded_set')
        if re.match(r'(?:whole|entire|rest|remainder|majority|bulk|totality)\b',after):
            return tag(3,'whole_quantity')
        if _ORDER.match(after) or _DEFINITE.match(after):
            return tag(1, 'specified_referent')
        if re.match(r'(?:genus|species|family|order|class|phylum|suborder|subfamily) [A-Z]',right) or re.search(r'\b(?:species of|variety of|breed of|subspecies of|hybrid of|related to|similar to|resembling|akin to) $',left) and noun:
            return tag(4,'taxon_or_prototype','tentative')
        if re.match(r'(?:[\w-]+ ){1,3}(?:is extinct|became extinct|is native to|is found in|is a species)\b',after):
            return tag(4,'kind_predicate','tentative')
        if re.match(r'(?:north|south|east|west|left|right|front|back|rear|upper|lower|middle|center|centre|ground|present|past|future)\b',after) or re.match(r'\d+(?:st|nd|rd|th) century',after):
            return tag(1,'situated_reference')
        return fallback(1,'contextual_unique')

    prev = re.search(r"([\w'-]+)[ ,(]*$",left)
    following = re.match(r"([\w'-]+)",after)
    p = prev.group(1) if prev else ''
    n = following.group(1) if following else ''
    if w == 'and':
        if n in ('thus','hence','thereby','therefore','consequently','accordingly') or re.match(r'(?:so (?!on\b|forth\b|called\b)|as a result\b)', after):
            return tag(4,'result_marker')
        if re.search(r'\b(?:broke|burst|collapsed|failed|exploded|ruptured) $',left) and re.match(r'(?:the |a |an )?\w+ (?:flooded|collapsed|fell|died|sank|broke|stopped|crashed)\b',after):
            return tag(4,'result_event','tentative')
        if re.search(r'\b(?:stood|sat|rose|went|got|came|took|picked|opened|closed|entered|removed|heated|boiled|cut|dried|washed|peeled|cooked)(?: up| out| down| off)? $',left) and (n.endswith('ed') or n in ('went','took','put','left','began','cut','brought','sat','stood','ate')):
            return tag(3,'successive_actions','tentative')
        if n in ('then','later','afterwards','subsequently','finally','thereafter','afterward','eventually'):
            return tag(3,'time_marker')
        if (re.search(r'\b(?:sum|total) of (?:[\w-]+ ){1,4}$',left) or
            re.fullmatch(_NUM,p) and (re.match(r'(?:a |one )?(?:half|quarter|third)\b',after) or re.match(_NUM+r' (?:make|makes|equal|equals)\b',after))):
            return tag(5,'summation')
        if _GROUP.search(left) or re.match(r"(?:[\w'-]+ ){1,4}(?:together|each other|one another|jointly|combined)\b",after):
            return tag(2,'joint_arguments','tentative')
        if n in ('is','was','has','are','were','having','with','without','also','whose','which','who','that','usually','often','sometimes'):
            return tag(1,'joint_descriptions')
        return fallback(1,'coordination')
    if 'but not both' in after or re.match(r'(?:[\w-]+ ){0,4}[\w-]+, just one\b',after):
        return tag(2,'explicit_exclusion')
    if n in ('namely','equivalently','rather') or re.match(r'(?:in other words|more precisely|more accurately|otherwise known as|also called|also known as)\b',after):
        return tag(3,'renaming')
    if left.endswith(', ') and ',' not in left[:-2] and re.match(r"(?:[\w'-]+ ){0,2}[\w'-]+,",after) and not after.startswith(('as ', 'as if ')):
        return tag(3,'appositive','tentative')
    if n=='else' and p not in ('someone','something','anything','anyone') or re.match(r'(?:we|you|they|it) (?:will|shall|might)\b',after):
        return tag(5,'otherwise','tentative')
    if n=='both' or after.startswith(('possibly both','perhaps both')):
        return tag(1,'both_possible')
    if n=='so' and re.search(r'\b'+_NUM+r'(?: \w+)? $',left):
        return tag(4,'approximate_number')
    v1 = int(p) if p.isdecimal() and len(p)<4 else _NUMBERS.get(p)
    v2 = int(n) if n.isdecimal() and len(n)<4 else _NUMBERS.get(n)
    if v1 is not None and v2==v1+1 and re.match(_NUM+r' (?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|feet|miles?|inches|times)\b',after):
        return tag(4,'nearby_amounts','tentative')
    if _PAIR.search(left) or p+'/'+n in _OPPOSITES:
        return tag(2,'contrasting_choice','tentative')
    if re.match(r'(?:relating to|pertaining to|characteristic of|associated with|involving|having|containing|including|resembling|characterized by|causing|showing|consisting of)\b',after):
        return tag(1,'compatible_properties')
    return fallback(1,'alternative')
