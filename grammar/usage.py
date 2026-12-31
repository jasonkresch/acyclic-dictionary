"""Suggest readings of recorded grammar spans in dictionary definitions.

This is a set of sufficient local cues, not a parser. Predictions are hypotheses.
A single available reading is reported separately from a contextual match.
No spelling-frequency prior, corpus ordering or example sentences are used.
"""

import re


_AMBIGUOUS = ('', 'ambiguous')
_BE = frozenset('am is are be being been was were'.split())
_HAVE = frozenset('has have having had'.split())
_MODAL = frozenset('can could shall should may might must will would'.split())
_PRONOUN = frozenset('i we you he she it they us him her them'.split())
_TIME = frozenset('day night year century week month time season moment hour period decade '
                  'morning afternoon evening noon midnight spring summer autumn winter '
                  'january february march april may june july august september october november '
                  'december monday tuesday wednesday thursday friday saturday sunday'.split())
_UNIT = frozenset('second minute hour day week month year decade century mile kilometer '
                  'meter inch foot yard pound gram ounce liter gallon dollar degree'.split())
_NUM = frozenset('one two three four five six seven eight nine ten eleven twelve thirteen '
                 'fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty '
                 'fifty sixty seventy eighty ninety hundred thousand million billion'.split())
_IRREGULAR = frozenset('been done had made given caught taken seen known shown brought put set '
                       'born borne grown written sent built found held cut used drawn said sung '
                       'taught thought kept worn sold told led lost meant broken spread paid '
                       'left spoken named begun gone come read thrown become won run laid struck '
                       'bound spent driven understood gotten become eaten chosen fed heard '
                       'seen shot felt bought hit hung'.split())
_PREP = frozenset('of in on at with from for by to under after during over about into '
                  'within through against among between upon before without'.split())
_QUESTION = frozenset('ask wonder inquire question determine decide know ascertain find discover '
                      'learn indicate tell explain reveal specify'.split())
_GEO = re.compile(r'(?:(?:the|modern(?:-day)?|southern|northern|central|eastern|western|'
                  r'north(?:east|west)ern|south(?:east|west)ern|tropical|temperate) )*'
                  r'(?:[A-Z][a-z]+(?:ern)?\b|USA?\b)')
_DATE = re.compile(r'(?:the )?(?:(?:early|late|mid)[ -]?)?(?:[12]\d{3}s?\b|\d{1,2}(?:st|nd|rd|th) centur)')
_RANGE = re.compile(r'\bfrom (?:[\w-]+ ){1,5}$')
_ORDINAL = re.compile(r'(?:first|last|only|sole|unique|largest|smallest|greatest|highest|lowest|'
                      r'oldest|youngest|earliest|latest|longest|shortest|biggest|second|third|'
                      r'fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+(?:st|nd|rd|th))\b')


def _groups(*rules):
    """Index unambiguous left-hand lexical sense cues by their actual labels."""
    result = {}
    for number, reason, labels in rules:
        for label in labels.split():
            if label in result:
                raise ValueError(label)
            result[label] = (number, reason)
    return result


# A sense label is much more specific here than a surface noun. For example
# property_s1 refers to owned things, property_s2 to an attribute.
_OF = _groups(
    (1, 'part', 'part_s1 branch_s1 piece_s1 surface_s2 end_s1 edge_s1 center_s1 top_s1 '
                'half_s1 coast_s1 flesh_s1 root_s1 tip_s1 wall_s1 fruit_s1 leaf_s1 '
                'head_s1 portion_s1 section_s1 component_s1 segment_s1'),
    (2, 'member', 'member_s1 type_genus_s1'),
    (3, 'quantity', 'amount_s3 quantity_s1 sum_s1 pair_s1 number_s1 cupful_s1 handful_s1'),
    (5, 'owner', 'property_s1 possession_s1'),
    (6, 'attribute', 'color_s1 shape_s1 size_s1 weight_s1 nature_s1 meaning_s1 '
                     'position_s1 direction_s1 height_s1 width_s1 length_s1'),
    (8, 'object', 'use_s1 removal_s1 treatment_s1 formation_s6 production_s1'),
    (9, 'topic', 'study_s6 study_s1 knowledge_s1 picture_s1 portrait_s1 representation_s1 '
                 'description_s1 image_s1 photograph_s1'),
    (11, 'class', 'kind_s1 form_s2 type_s1 breed_s1 species_s1 variety_s1 class_s1 '
                  'method_s1 manner_s1 instance_s1'),
    (12, 'cause', 'effect_s1 result_s1 consequence_s1'),
    (15, 'relation', 'son_s1 wife_s1 husband_s1 daughter_s1 mother_s1 father_s1 '
                     'brother_s1 sister_s1 king_s1 leader_s1 pupil_s1 student_s1 '
                     'head_s4 founder_s2 president_s1'),
    (16, 'complement', 'capable_s1 incapable_s2 worthy_s2 suggestive_s1 characteristic_s5 '
                       'full_s5 lack_s1 absence_s1 presence_s1'),
    (17, 'composition', 'group_s1 cluster_s1 series_s1 raceme_s1 panicle_s1 spike_s4 '
                        'set_s1 collection_s1 mixture_s1 family_s6 genus_s2 order_s12 '
                        'head_s12 list_s1 sequence_s1'),
    (21, 'removal', 'deprive_s2'),
    (24, 'dimension', 'unit_s1 metric_unit_s1'),
)
_TO = _groups(
    (6, 'comparison', 'equal_s5 similar_s1 identical_s1 equivalent_s1 proportional_s1'),
    (8, 'target', 'relate_s2 pertain_s1 related_s2 refer_s1 native_s4'),
    (13, 'attachment', 'attach_s2'),
)
_FOR = _groups(
    (1, 'purpose', 'use_s8 design_s9 device_s1 measuring_instrument_s1'),
    (5, 'reason', 'note_s10 remember_s1 famous_s1 known_s1 best-known_s1 value_s7'),
    (15, 'suitability', 'suitable_s1'),
)
_WITH = _groups(
    (2, 'feature', 'herb_s1 tree_s1 plant_s2 shrub_s1 flower_s2 fruit_s1 fungus_s1 '
                   'leaf_s1 fern_s1 bird_s1 fish_s1 person_s1 stem_s2 vine_s1 '
                   'orchid_s1 fabric_s1 mammal_s1 grass_s1 root_s1 insect_s1 '
                   'animal_s1 bark_s1 foliage_s1'),
    (6, 'content', 'cover_s11 fill_s3 tinge_s4 make_s17'),
    (8, 'topic', 'deal_s10 concern_s6'),
)
_FROM = _groups(
    (1, 'source', 'obtain_s1 derive_s2 derive_s3 derive_s4 originate_s1'),
    (3, 'separation', 'free_s13 away_s4 independence_s1 remove_s2'),
    (4, 'cause', 'result_s7 arise_s1 suffer_s1'),
    (5, 'material', 'make_s17 make_s8'),
    (6, 'distinction', 'distinguish_s1'),
)
_INTO = _groups(
    (1, 'entry', 'empty_s2 flow_s8 insert_s5 put_s3 throw_s6 move_s6'),
    (2, 'change', 'convert_s3 make_s20 develop_s1'),
    (3, 'division', 'divide_s3'),
)


def classify(text, spans, index, labels, pos, inventory):
    """Return (sense ID or '', cue) for one indexed span, using character offsets.

    labels and pos are sequences indexed by lexical ID. inventory maps lowercase
    forms to lists of grammar IDs. IDs, not their positions in lists, select
    readings. Absent forms and unrecognized contexts remain unassigned.
    """
    a, b, _, kind, *_ = spans[index]
    word = text[a:b].lower()
    choices = inventory.get(word)
    if kind != 3 or not choices:
        return '', 'unlisted'
    # A mention of a spelling, or a label such as vitamin A, is not evidence
    # for any use of the article, pronoun, preposition, etc.
    if (text[a-1:a] in ('`', "'", '"', '“', '‘') and
            text[b:b+1] in ("'", '"', '”', '’')):
        return _AMBIGUOUS
    if word in ('a', 'i') and (re.search(r'\b(?:vitamin|type|letter|grade|group|class|point|'
                                         r'factor|blood|hepatitis|chromosome|war) $', text[max(0,a-20):a].lower())
                              or text[b:b+1] in ('.', '-', '=', '+', '/')):
        return _AMBIGUOUS
    if len(choices) == 1:
        return choices[0], 'single'

    rule = _RULES.get(word)
    if rule is None:
        return _AMBIGUOUS

    def tag(j):
        if not 0 <= j < len(spans):
            return '', '', ''
        start, stop, refs, *_ = spans[j]
        gap = text[stop:a] if j < index else text[b:start]
        if gap.strip():
            return '', '', ''
        literal = text[start:stop].lower()
        if len(refs) == 1:
            return literal, labels[refs[0]], pos[refs[0]]
        return literal, '', ''

    p, pl, pp = tag(index - 1)
    n, nl, np = tag(index + 1)
    left = text[max(0, a-70):a].lower()
    right = text[b:b+90].lstrip()
    after = right.lower()
    lemma = pl.rsplit('_s', 1)[0] if pl else p
    following = nl.rsplit('_s', 1)[0] if nl else n
    reading = rule((word, p, pl, pp, n, nl, np, lemma, following, left, right, after))
    if reading:
        number, reason = reading
        sid = ('ones' if word == "one's" else word) + '_g' + str(number)
        if sid in choices:
            return sid, reason
    return _AMBIGUOUS


# Each rule returns (reading number, evidence) or None. In the local context,
# w is the tagged spelling. p/n are the adjacent span texts, pl/nl their sense
# labels and pp/np their parts of speech. prev/nxt are the corresponding lemmas
# when available. left/after are lowercase snippets. right preserves case.
def _articles(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    # The left edge of a glossary fragment is special. "A device that …"
    # normally supplies a defining class. Guard a few common full clauses.
    if w in ('a', 'an'):
        if n in ('few', 'little', 'lot', 'number', 'couple', 'bit', 'great many'):
            return
        if nxt in _UNIT and (p.isdigit() or p in _NUM or p in ('once', 'twice', 'times')):
            return 5, 'per'
        if n in ('hundred', 'thousand', 'million', 'billion'):
            return 4, 'numeral'
        if np not in ('noun', 'adjective', 'adverb'):
            return
        head = not left or re.fullmatch(r'\([^()]+\)\s*', left)
        if head and not re.search(r'^[^;,.]*?\b(?:is|was|has|can|will)\b',
                                  re.split(r'\b(?:that|who|whose|which)\b', after, 1)[0]):
            return 3, 'defining_class'
        if p in _BE or prev in ('become', 'remain', 'constitute') or (
                p == 'as' and not left.endswith('such as ')):
            return 3, 'predication'
        if nxt in _UNIT and (p in ('for', 'within', 'per', 'in', 'about', 'than') or
                            after.startswith(n + ' of ')):
            return 4, 'measure'
        if prev in ('contain', 'have', 'include', 'possess', 'require', 'lack') or p in ('with', 'without'):
            return 1, 'instance'
    if w == 'the':
        if _ORDINAL.match(after):
            return 1, 'unique'
        if re.match(r'(?:capital|center|centre|middle|tip|top|bottom|end|beginning|origin|surface|'
                    r'basic unit of money|highest point|sum|ratio|diameter|radius|name|type genus|'
                    r'capital city|mouth|apex|base|total number) of ', after):
            return 1, 'definite_relation'
        if re.match(r'(?:United States|United Kingdom|Netherlands|Soviet Union|Earth|Sun|Moon|'
                    r'New Testament|Old Testament|Middle Ages|Bible|Roman Empire|Pacific Ocean|'
                    r'Atlantic Ocean|Indian Ocean|equator|solar system|universe)\b', right):
            return 1, 'unique_name'
        if re.match(r'(?:more|less|better|worse|fewer|greater)\b', after) and (
                re.search(r'\bthe (?:more|less|better|worse|fewer|greater)\b', left) or
                re.search(r', the (?:more|less|better|worse|fewer|greater)\b', after)):
            return 5, 'covariation'
        if p == 'all' or re.match(r'(?:two|three|four|five|six|seven|eight|nine|ten|remaining|other) \w+s\b', after):
            return 3, 'maximal'
        if np == 'noun' and n.endswith('s') and not nxt.endswith('s') and n.startswith(nxt[:3]):
            return 3, 'plural'
        if np == 'noun' and len(n) > 2 and re.search(r'\b(?:a|an|this|that) '+re.escape(n)+r'\b', left):
            return 2, 'antecedent'


def _of(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if (not left or left.endswith(('; ', ') ', ' or '))) and after.startswith(('or relat', 'or pertain', 'or characteristic')):
        return 19, 'domain'
    if p in ('one', 'some', 'each', 'either', 'none', 'neither', 'any', 'many', 'most', 'few', 'both',
            'several', 'all'):
        return 2, 'subset'
    if p in ('because', 'virtue', 'died', 'dying'):
        return 12, 'cause'
    if pl in ('act_s2', 'process_s1', 'activity_s1', 'state_s2', 'quality_s1', 'property_s2',
              'trait_s1', 'condition_s1') and (n == 'being' or np == 'verb' and n.endswith('ing')):
        return 23, 'specification'
    if p in ('north', 'south', 'east', 'west', 'northwest', 'southwest', 'northeast', 'southeast'):
        return 25, 'orientation'
    if p in ('height', 'length', 'depth', 'width', 'weight', 'degree', 'rate', 'diameter', 'value') and (
            n.isdigit() or n in _NUM):
        return 13, 'measure'
    if _DATE.match(after) and prev not in ('number', 'amount', 'quantity', 'value', 'sum', 'height', 'weight'):
        return 18, 'period'
    if pl in ('quality_s1', 'property_s2', 'trait_s1', 'state_s2', 'condition_s1') and np == 'noun':
        return 6, 'attribute'
    if p == 'made' or p in ('constructed', 'built', 'fashioned', 'manufactured'):
        return 4, 'material'
    if pl in ('compose_s1', 'consist_s4'):
        return 17, 'composition'
    if pl in ('city_s1', 'island_s1', 'state_s1', 'month_s1') and right[:1].isupper() and not after.startswith('the '):
        return 14, 'naming'
    if prev in ('cup', 'glass', 'bottle', 'spoonful', 'plate', 'bowl', 'bucket', 'jar') and n not in ('a', 'an', 'the'):
        return 3, 'contents'
    if prev in ('plant', 'tree', 'shrub', 'herb', 'fern', 'grass', 'native', 'resident', 'inhabitant',
            'orchid', 'vine', 'bird', 'fish') and _GEO.match(right):
        return 10, 'origin'
    return _OF.get(pl)


def _to(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if left.endswith(('in order ', 'so as ')):
        return 4, 'purpose'
    if (np == 'verb' and not n.endswith('ing')) or n in ('be', 'have', 'do'):
        if p in _HAVE or p in ('ought', 'is', 'was', 'are', 'were'):
            return 14, 'obligation'
        if p in ('used', 'designed', 'intended', 'devised', 'adapted', 'employed', 'built', 'constructed',
                'made', 'created', 'invented', 'trained', 'meant'):
            return 4, 'purpose'
        if prev in ('cause', 'try', 'tend', 'able', 'unable', 'ability', 'inability', 'attempt', 'allow',
                'permit', 'want', 'intend', 'need', 'require', 'wish', 'decide', 'seem', 'fail', 'begin',
                'continue', 'learn', 'refuse', 'seek', 'choose', 'enable', 'force', 'consider', 'believe',
                'know', 'assume', 'expect', 'likely', 'unlikely', 'possible', 'necessary', 'power',
                'capacity', 'difficult', 'easy', 'right', 'tendency', 'desire', 'said'):
            return 3, 'infinitive'
    if p in ('relating', 'pertaining', 'related', 'relative', 'reference', 'relation', 'referring'):
        return 8, 'target'
    if p in ('attached', 'joined', 'connected', 'fastened', 'tied', 'bound', 'linked'):
        return 13, 'attachment'
    if _RANGE.search(left) and (p.isdigit() and n.isdigit() or _GEO.match(right) or n in _NUM):
        return 5, 'range'
    if p == 'up' and (n.isdigit() or n in _NUM):
        return 5, 'limit'
    if after.startswith(('the extent', 'the point of ', 'a degree', 'a greater extent', 'a lesser extent')):
        return 12, 'extent'
    if re.match(r'the (?:north|south|east|west|northwest|northeast|southwest|southeast|right|left) of ', after):
        return 7, 'orientation'
    if n in ('death', 'pieces', 'dust', 'ruins', 'ashes', 'extinction'):
        return 9, 'result'
    if prev in ('give', 'grant', 'offer', 'award', 'sell', 'lend', 'pay', 'donate') and np != 'verb':
        return 2, 'recipient'
    if prev in ('go', 'travel', 'return', 'move', 'come', 'journey', 'migrate') and _GEO.match(right):
        return 1, 'destination'
    return _TO.get(pl)


def _in(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if _DATE.match(after) or nxt in _TIME or re.match(
            r'the (?:early |late )?(?:past|future|present|morning|evening|spring|summer|autumn|'
            r'winter|year|month|night|afternoon)\b', after):
        return 4, 'time'
    if pl in ('city_s1', 'town_s1', 'island_s1', 'republic_s2', 'village_s1', 'country_s1', 'province_s1') and n != 'which':
        return 2, 'geography'
    if _GEO.match(right) and (p in ('born', 'naturalized', 'located', 'situated', 'native', 'found', 'lives',
            'living', 'occurs', 'common', 'cultivated', 'spoken', 'distributed', 'especially', 'growing') or
            re.match(r'(?:the )?(?:North America|South America|United States|Europe|Africa|Asia|Australia|'
                     r'England|France|Germany|Italy|China|India|Japan|Canada)\b', right)):
        return 2, 'geography'
    if re.match(r'(?:a state of|danger|trouble|pain|doubt|love with|power|force|existence|motion|progress|debt|operation)\b', after):
        return 5, 'state'
    if re.match(r'(?:a|an|some) (?:[\w-]+ ){0,4}(?:way|manner|fashion)\b|(?:secret|public|person)\b', after):
        return 16, 'manner'
    if n in ('writing', 'words', 'cash', 'ink', 'pencil', 'english', 'french', 'german', 'latin'):
        return 7, 'medium'
    if p in _NUM and n in _NUM:
        return 12, 'proportion'
    if re.match(r'(?:size|shape|form|color|appearance|character|quality|nature|number|degree|amount|'
                r'length|diameter|height|width|weight|value|relation to|respect to|terms of)\b', after):
        return 6, 'respect'
    if prev in ('engage', 'participate', 'involve',
            'join') or np == 'verb' and n.endswith('ing') and prev in ('use', 'assist', 'help'):
        return 8, 'activity'
    if after.startswith(('a row', 'rows', 'pairs', 'groups', 'a circle', 'a line', 'a series', 'clusters')):
        return 13, 'arrangement'
    if prev in ('contain', 'enclose', 'embed', 'immerse', 'wrap', 'envelop', 'encase') and n not in ('or', 'which'):
        return 1, 'interior'


def _means(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'by':
        if pl in ('characterize_s1', 'mark_s18') or p in ('characterized', 'characterised', 'marked', 'distinguished'):
            return 13, 'attribute'
        if prev in ('cause', 'induce', 'trigger') or n == 'virtue':
            return 12, 'cause'
        if n == 'means' or np == 'verb' and n.endswith('ing') or n in ('hand', 'force', 'radio', 'telephone',
                'mail', 'rail', 'train', 'air', 'sea', 'boat'):
            return 2, 'means'
        if n in ('definition', 'law', 'convention', 'tradition', 'custom', 'agreement'):
            return 7, 'standard'
        if n in ('themselves', 'itself', 'himself', 'herself', 'oneself', 'yourself'):
            return 15, 'independent'
        if p == n and n in _TIME | _NUM:
            return 8, 'grouping'
        if _DATE.match(after) or after.startswith('the end of '):
            return 4, 'deadline'
        if p in ('written', 'composed', 'painted', 'authored') and right[:1].isupper():
            return 11, 'authorship'
        if p in ('spoken', 'worn', 'used', 'elected', 'ruled', 'invented', 'discovered', 'founded', 'built',
                'killed', 'created', 'performed', 'introduced', 'occupied', 'owned', 'adopted', 'published',
                'appointed', 'captured', 'governed', 'inhabited', 'practiced', 'controlled', 'issued',
                'named', 'held', 'seized', 'conquered', 'led', 'directed', 'attacked', 'established',
                'fought', 'produced', 'secreted', 'administered') and n not in ('or', 'and'):
            return 1, 'agent'
    if w == 'with':
        if prev in ('compare', 'contrast', 'identical', 'coextensive'):
            return 13, 'comparison'
        if n in ('respect', 'regard', 'reference') and after.startswith(n+' to '):
            return 8, 'topic'
        if prev in ('agree', 'concur', 'accord', 'comply'):
            return 11, 'agreement'
        if prev in ('part', 'dispense') and pp == 'verb':
            return 12, 'separation'
        if prev in ('collaborate', 'cooperate', 'interact', 'communicate', 'converse', 'compete', 'negotiate'):
            return 7, 'partner'
        if p in ('together', 'along'):
            return 1, 'accompaniment'
        if n in ('ease', 'difficulty', 'care', 'precision', 'caution', 'speed', 'skill', 'enthusiasm'):
            return 4, 'manner'
        if re.match(r'(?:a |an |the )?(?:knife|hammer|needle|sword|brush|stick|pencil|pen|tool|instrument|scissors|gun|axe)\b', after) and pp == 'verb':
            return 3, 'instrument'
        if not left and (np == 'adjective' or n in ('a', 'an', 'two', 'three')):
            return 2, 'feature'
        return _WITH.get(pl)
    if w == 'for':
        if nxt in _TIME or re.match(r'(?:(?:a|an|one|two|three|many|several|\d+) )?(?:long |short |brief )?'
                                    r'(?:time|period|years?|days?|months?|weeks?|hours?|minutes?|seconds?)\b', after):
            return 3, 'duration'
        if re.match(r'(?:him|her|it|them|someone|somebody|something|you|us|one|a person) to ', after):
            return 13, 'participant'
        if prev in ('pay', 'sell', 'buy', 'exchange') and (n == 'money' or n.isdigit() or right.startswith('$')):
            return 4, 'exchange'
        if prev in ('search', 'ask', 'look', 'seek', 'wait', 'hope', 'wish', 'long', 'demand'):
            return 16, 'sought'
        if prev in ('term', 'name', 'word', 'synonym', 'abbreviation', 'symbol', 'short', 'substitute', 'stand'):
            return 9, 'representation'
        if prev in ('grow', 'cultivate', 'raise') and n in ('its', 'their', 'food', 'forage', 'hay',
                'ornament', 'wood', 'wool'):
            return 1, 'purpose'
        if np == 'verb' and n.endswith('ing') and (pp == 'noun' or prev in ('intend', 'adapt', 'use', 'design')):
            return 1, 'purpose'
        if after.startswith(('use in ', 'use as ', 'use by ', 'the purpose of ')):
            return 1, 'purpose'
        return _FOR.get(pl)


def _location(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'from':
        if prev in ('hear', 'learn', 'quote', 'report', 'borrow') and n not in _TIME:
            return 8, 'information'
        if after.startswith(('the perspective of ', 'the point of view of ', 'a point of view ', 'a position of ')):
            return 10, 'viewpoint'
        if prev in ('distance', 'far'):
            return 11, 'distance'
        if _DATE.match(after) or nxt in _TIME:
            return 2, 'time'
        if prev in ('prevent', 'protect', 'keep', 'stop', 'prohibit', 'deter', 'bar') and np == 'verb':
            return 7, 'prevention'
        if prev in ('differ', 'different', 'distinct', 'distinguish'):
            return 6, 'distinction'
        if re.match(r'(?:[\w-]+ ){1,4}to ', after) and (prev in ('range', 'extend', 'vary', 'stretch') or _GEO.match(right)):
            return 9, 'range'
        if p == 'made':
            return 5, 'material'
        return _FROM.get(pl)
    if w == 'into':
        if n in ('existence', 'being', 'use', 'effect', 'action', 'operation', 'power', 'practice', 'pieces'):
            return 2, 'change'
        if prev in ('look', 'inquire', 'inquiry', 'investigation'):
            return 5, 'inquiry'
        if prev in ('crash', 'collide', 'bump'):
            return 4, 'collision'
        if prev in ('split', 'divide', 'partition', 'subdivide', 'classify', 'separate'):
            return 3, 'division'
        return _INTO.get(pl)
    if w == 'on':
        if pl == 'base_s21' or p == 'based':
            return 6, 'basis'
        if pl == 'feed_s7' or p == 'parasitic':
            return 14, 'dependence'
        if after.startswith(('the surface', 'top of ', 'the top of ', 'the outside of ', 'the underside of ')):
            return 1, 'surface'
        if prev in ('book', 'treatise', 'lecture', 'report', 'essay', 'comment', 'write', 'article'):
            return 3, 'topic'
        if after.startswith(('the coast', 'the shore', 'the bank', 'the river', 'the border')) or prev in ('city', 'town', 'port') and n == 'the':
            return 11, 'location'
        if nxt in _TIME and right[:1].isupper() or after.startswith(('the day', 'the eve')):
            return 4, 'time'
        if n in ('radio', 'television', 'tv'):
            return 8, 'medium'
        if after.startswith(('duty', 'fire', 'trial', 'sale', 'display', 'foot', 'horseback')):
            return 5, 'state'
    if w == 'at':
        if nxt in _TIME or n in ('birth', 'maturity', 'death', 'once', 'first',
                'last') or after.startswith(('the time', 'the beginning', 'the end of the year', 'the age')):
            return 2, 'time'
        if prev in ('look', 'aim', 'shoot', 'direct', 'throw', 'stare', 'point', 'glance'):
            return 3, 'target'
        if prev in ('skilled', 'good', 'excellent', 'adept', 'bad', 'clever', 'expert'):
            return 7, 'respect'
        if re.match(r'(?:a |the )?(?:high |low |constant )?(?:rate|speed|price|temperature|pressure|level|angle)\b', after):
            return 4, 'level'
        if prev in ('situate', 'locate') or after.startswith(('home', 'sea', 'the edge', 'the center',
                'the top', 'the bottom', 'the base')):
            return 1, 'location'


def _roles(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'as':
        if p == 'such':
            return 6, 'example'
        if p == 'so' and n == 'to':
            return 9, 'result'
        if n in ('if', 'though'):
            return 11, 'hypothetical'
        if prev in ('consider', 'think', 'regard', 'view', 'describe', 'identify', 'classify', 'recognize',
                'known', 'know', 'define', 'see', 'refer'):
            return 8, 'judgment'
        if prev in ('use', 'serve', 'function', 'act', 'employ', 'grow', 'cultivate', 'work', 'value',
                'treat', 'occur', 'operate') or left.endswith(('used primarily ', 'used especially ')):
            return 1, 'role'
        if re.match(r'\w+ as ', after) and np in ('adjective', 'adverb') or re.search(r'\bas \w+ $',
                left) and pp in ('adjective', 'adverb'):
            return 2, 'degree'
    if w == 'without':
        if np == 'verb' and n.endswith('ing') or n in ('delay', 'warning', 'permission', 'notice'):
            return 4, 'circumstance'
        if n in _PRONOUN or n in ('company', 'companions'):
            return 2, 'accompaniment'
        if n in ('leaves', 'flowers', 'wings', 'legs', 'hair', 'seeds', 'teeth',
                'bones') or after.startswith(('a tail', 'a stem', 'a nucleus', 'a head', 'any ', 'the presence of ')):
            return 1, 'absence'


def _clauses(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'that':
        if p == 'so' and re.match(r'\w+ (?:could|may|might|can) ', after):
            return 7, 'purpose'
        if re.search(r'\bso \w+ $', left) or re.search(r'\bsuch (?:a|an) (?:\w+ ){1,3}$', left):
            return 6, 'result_clause'
        if left.endswith('in order '):
            return 7, 'purpose'
        if n == 'of':
            return 4, 'substitute'
        if prev in ('believe', 'claim', 'assert', 'say', 'know', 'assume', 'think', 'suggest', 'state',
                'declare', 'belief', 'theory', 'doctrine', 'fact', 'principle', 'idea', 'opinion', 'notion',
                'view', 'hypothesis', 'proposition', 'assumption', 'conviction', 'possibility', 'recognition',
                'statement', 'assertion', 'evidence') and (np == 'noun' or n in _PRONOUN or n in ('a', 'an',
                'the', 'there', 'all', 'no', 'something')):
            return 2, 'proposition'
        if (pp == 'noun' or p in ('something', 'anything', 'everything', 'one', 'those',
                'someone')) and (np == 'verb' or n in _MODAL | _BE | _HAVE or n in ('do', 'does', 'did')):
            return 1, 'relative'
        if p in _PREP and np == 'noun' and p not in ('in', 'except'):
            return 3, 'demonstrative'
    if w in ('who', 'which', 'whom', 'whose', 'where', 'when', 'what'):
        if prev in _QUESTION and pp == 'verb' or not left and '?' in after:
            return (2 if w in ('whose', 'when', 'where', 'what') else 3), 'question'
        if w in ('who', 'which', 'whom', 'whose') and re.search(r', (?:\w+ )?$', left) and (not p or p in _PREP):
            return (3 if w == 'whose' else 2), 'supplement'
        if left.endswith('regardless of '):
            return
        if w in ('who', 'which', 'whom', 'whose') and (pp == 'noun' or p in ('one', 'those', 'anyone',
                'someone', 'person', 'people', 'that', 'something') or p in _PREP and len(left.split()) > 1):
            return 1, 'relative'
        if w == 'where' and pp == 'noun' or w == 'when' and (prev in _TIME or prev in ('point', 'occasion',
                'instant', 'stage', 'date')):
            return 1, 'relative'
        if w == 'when' and (n == 'used' or p == 'especially' or np == 'adjective'):
            return 3, 'condition'
        if w == 'what' and (p in _PREP or prev in ('include', 'refer', 'mean', 'describe')):
            return 1, 'fused'


def _auxiliaries(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w in _BE:
        if p == 'there':
            return 3, 'existence'
        if n in ('a', 'an') or np == 'adjective' and not n.endswith(('ed', 'en', 'ing')):
            return 1, 'predication'
        if n == 'being' or np == 'verb' and n.endswith('ing') and n not in _IRREGULAR:
            return 5, 'progressive'
        if np == 'verb' and (n.endswith(('ed', 'en', 'wn', 'nt', 'lt', 'pt')) or n in _IRREGULAR):
            return 4, 'passive'
        if n in ('at', 'in', 'on') and _GEO.match(right[len(n)+1:]):
            return 7, 'location'
        if n == 'to':
            return 6, 'prospect'
    if w in _HAVE:
        if n == 'been' or np == 'verb' and (n.endswith(('ed', 'en')) or n in _IRREGULAR):
            return 2, 'perfect'
        if n == 'to':
            return 3, 'obligation'
    if w in ('do', 'does', 'did'):
        if n == 'not' or after.startswith("n't"):
            return 1, 'support'
        if n == 'so':
            return 2, 'substitute'
    if w in ('can', 'could', 'may', 'might'):
        if n == 'be' or np == 'verb' and nxt in ('occur', 'happen', 'result', 'arise', 'cause', 'exist',
                'become', 'appear', 'vary'):
            return (2 if w in ('can', 'could') else 1), 'possibility'
        if w in ('can', 'could') and (p in ('who', 'someone', 'person') or n in ('speak', 'walk', 'run',
                'read', 'write', 'swim', 'fly')):
            return 1, 'ability'


def _coordination(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'and':
        if n in ('then', 'afterwards', 'subsequently', 'later'):
            return 3, 'sequence'
        if n in ('consequently', 'therefore', 'thus', 'hence'):
            return 4, 'consequence'
        if (n in _NUM or n.isdigit()) and (p in _NUM or p.isdigit()):
            if re.search(r'\bsum of \w+ $', left):
                return 5, 'addition'
            return
        if re.search(r'\b(?:between|combination of|mixture of|pair of|group of|union of|'
                     r'involving|combine|mix|join|both of|consisting of) (?:[\w-]+ ){1,4}$', left):
            return
        if pp == np and pp in ('adjective', 'adverb'):
            return 1, 'joint_properties'
        if pp == 'noun' and np in ('noun', 'adjective') and n not in _NUM:
            if ' together' in after or ' each other' in after:
                return 2, 'group'
            if not re.search(r'\b(?:connect|connects|link|links|separate|separates|uniting|joining|'
                             r'joined|cross|from|with) (?:[\w-]+ ){1,3}$', left):
                return 1, 'conjoined_nouns'
        if n in ('who', 'whose', 'which', 'that') and re.search(r'\b'+n+r'\b', left):
            return 1, 'joint_properties'
    if w == 'or':
        if n == 'both' or after.startswith(('possibly both', 'perhaps both')):
            return 1, 'both_allowed'
        if 'but not both' in after:
            return 2, 'exclusive'
        if n in ('rather', 'namely', 'equivalently') or after.startswith(('in other words', 'more precisely')):
            return 3, 'restatement'
        if n == 'else' and not p in ('something', 'someone', 'anyone', 'anything'):
            return 5, 'otherwise'
        if re.match(r'(?:relating|related|pertaining) to\b|characteristic of\b|resembling\b', after) and p in ('of', 'to', 'or'):
            return 1, 'overlapping'
        if prev == 'native' and nxt in ('inhabitant', 'resident'):
            return 1, 'overlapping'
        if (n.isdecimal() and p.isdecimal() and len(n) < 3 and len(p) < 3 and int(n) == int(p) + 1
                and re.match(r'\d+ (?:weeks?|days?|hours?|minutes?|seconds?|years?|months?)\b', after)):
            return 4, 'approximation'
    if w == 'but':
        if p in ('anything', 'everyone', 'all', 'everything', 'none', 'nothing'):
            return 2, 'exception'
        if re.search(r'\bnot (?!only )(?:\w+ ){1,4}$', left) and n not in ('also', 'rather'):
            return 4, 'correction'
        if p in _BE and n in ('one', 'a', 'an'):
            return 3, 'restriction'
        if pp == np and pp in ('adjective', 'adverb', 'verb') or n in ('not', 'also', 'usually', 'sometimes',
                'often', 'rarely', 'now'):
            return 1, 'contrast'
    if w == 'either':
        if n in ('side', 'bank', 'end') and p in ('on', 'at'):
            return 2, 'each_side'
        if n == 'of' or ' or ' in after:
            return 1, 'choice'


def _connectives(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'if':
        if p == 'as':
            return 4, 'comparison'
        if prev in _QUESTION and pp == 'verb':
            return 2, 'question'
        if p == 'even':
            return 3, 'concession'
        if not left and ' would ' in after and re.search(r'\b(?:were|had)\b', after):
            return 5, 'counterfactual'
        if n in _PRONOUN or n in ('a', 'an', 'the', 'one', 'any', 'there', 'necessary', 'possible', 'not'):
            return 1, 'condition'
    if w == 'so':
        if n == 'as' and after.startswith('as to '):
            return 2, 'purpose'
        if np in ('adjective', 'adverb') and n != 'that' or n in ('many', 'much'):
            return 3, 'degree'
        if prev in ('do', 'think', 'believe', 'hope'):
            return 4, 'substitute'
        if re.match(r'(?:that )?\w+ (?:could|may|might|can) ', after):
            return 2, 'purpose'
    if w == 'because':
        if n == 'of':
            return 1, 'cause'
    if w == 'though':
        if not right or right[0] in '.;':
            return 2, 'afterthought'
        if n in _PRONOUN or p == 'even':
            return 1, 'concession'
    if w == 'whether':
        if prev in _QUESTION:
            return 1, 'question'
        if not left and ' or ' in after:
            return 2, 'irrespective'


def _amount(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'any':
        if n in ('more', 'less', 'longer', 'further', 'better', 'worse'):
            return 3, 'degree'
        if p in ('without', 'if', 'hardly', 'not', 'nor') or re.search(r'\bnot \w+ $', left):
            return 1, 'polarity'
        if not left or n == 'of' and p in ('to', 'or', 'as', 'for'):
            return 2, 'free_choice'
    if w == 'no':
        if n in ('more', 'less', 'longer', 'better', 'worse', 'greater', 'further'):
            return 3, 'degree'
        if np in ('adjective', 'noun') or n in ('one', 'other'):
            return 1, 'negative'
    if w == 'each':
        if n == 'other':
            return 2, 'reciprocal'
        if n == 'of' or np in ('noun', 'adjective', 'verb') or n in _BE:
            return 1, 'distribute'
    if w == 'every':
        if n.isdigit() or n in _NUM - {'one'} or nxt in _TIME or n == 'other':
            return 2, 'recurrence'
        if np in ('noun', 'adjective') or n == 'one':
            return 1, 'universal'
    if w == 'some':
        if n.isdigit() or n in _NUM - {'one'}:
            return 3, 'approximation'
        if n == 'of' or np == 'noun' and n.endswith('s') and not nxt.endswith('s'):
            return 1, 'existential'
        if nxt in ('kind', 'type', 'form', 'person', 'way', 'place', 'point', 'part', 'thing', 'sense',
                'degree', 'manner', 'country', 'area', 'species', 'sort', 'reason', 'object', 'event', 'action'):
            return 2, 'unspecified'
    if w == 'all':
        if n in ('day', 'night', 'year', 'week', 'morning') or after.startswith(('the time', 'of it', 'the way')):
            return 2, 'whole'
        if np == 'noun' and n.endswith('s') or n in ('members', 'those', 'people'):
            return 1, 'universal'
    if w in ('more', 'less', 'much'):
        if np in ('adjective', 'adverb'):
            return 2, 'degree'
        if np == 'noun' or n in ('of',
                'than') or w == 'more' and p == 'or' and re.search(r'\b(?:one|two|three|four|five|\d+) or $', left):
            return 1, 'amount'
    if w in ('few', 'little'):
        if p == 'a':
            return 2, 'positive'
        if np == 'noun':
            return 1, 'small_amount'
    if w == 'most':
        if n == 'of' or np == 'noun' and n.endswith('s'):
            return 1, 'majority'
        if np in ('adjective', 'adverb') and p == 'the':
            return 2, 'superlative'
    if w == 'another':
        if p in ('one', 'from') or re.search(r'\bone (?:\w+ ){0,3}(?:to|or|and|from|with|for|into) $', left):
            return 2, 'different'
        if p in ('add', 'adding', 'plus', 'yet', 'still'):
            return 1, 'additional'
    if w in ('other', 'others'):
        if p == 'the':
            return 2, 'remaining'
        if p == 'each' and w == 'other':
            return 3, 'reciprocal'
        if p in ('from', 'like', 'unlike', 'than', 'or', 'among', 'with') or n == 'than':
            return 1, 'different'


def _reference(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'something':
        if after.startswith(('of a ', 'of an ')):
            return 2, 'approximate'
        if n != 'of' and (p in _PREP or pp == 'verb' or n in ('that', 'which', 'or',
                'else') or not left or np in ('verb', 'adjective')):
            return 1, 'unspecified'
    if w == 'anything':
        if p in ('without', 'not', 'hardly', 'if'):
            return 1, 'polarity'
        if not left or n == 'that':
            return 2, 'free_choice'
    if w == 'her':
        if np in ('noun', 'adjective') or n in ('own', 'first', 'last'):
            return 2, 'possessive'
        if p in _PREP or pp == 'verb':
            return 1, 'object'
    if w in ('their', 'them', 'they'):
        if re.search(r'\b(?:someone|somebody|anyone|everybody|each person|a person)\b[^,;.]{0,40}$', left):
            return 2, 'singular'
        if re.search(r'\b(?:people|children|women|men|individuals|plants|members|animals|persons|things|parts|'
                     r'objects|those|others|trees|birds|leaves|flowers|groups|species of plants)\b[^,;.]{0,40}$', left):
            return 1, 'plural'
    if w == 'it':
        if re.match(r'(?:is|was|seems) (?:\w+ ){1,3}(?:to|that) ', after):
            return 3, 'anticipated'
        if p in _PREP or pp == 'verb' and n not in ('a', 'an', 'the') and np != 'adjective':
            return 1, 'object'
    if w == 'those' and n in ('who', 'that', 'which', 'of', 'with', 'in'):
        return 2, 'identified'
    if w in ('this', 'these'):
        if n in ('case', 'cases', 'means', 'is', 'was', 'are', 'were') or (
                np == 'noun' and n and re.search(r'\b'+re.escape(n)+r'\b', left)):
            return 2, 'discourse'
    if w in ('your', 'you') and (p in ('when', 'that', 'which', 'if', 'where', 'what', 'as', 'allow',
            'allows') or w == 'your' and np in ('noun', 'adjective') and 'you ' in left):
        return 2, 'generic'
    if w in ('oneself', 'yourself', 'himself', 'herself', 'itself', 'themselves'):
        if pp == 'verb' or p in _PREP - {'by'}:
            return 1, 'reflexive'
        if p in _PRONOUN or pp == 'noun':
            return 2, 'emphasis'


def _comparison(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    # Less frequent comparisons and relations. A bare conjunction, a capital
    # letter, or a following noun alone often fails to distinguish readings.
    if w == 'such':
        if n == 'as':
            return 2, 'example'
        if p == 'as':
            return 4, 'role'
        if after.startswith(('a way', 'a manner')):
            return 1, 'kind'
        if re.match(r'(?:a |an )?\w+ \w+ that\b', after):
            return 3, 'degree'
    if w == 'than':
        if p in ('rather', 'other'):
            return 2, 'alternative'
        if (p in ('more', 'less', 'fewer', 'better', 'worse', 'further', 'farther') or
                p.endswith('er') and pp in ('adjective', 'adverb') or
                re.search(r'\b(?:more|less) \w+ $', left)):
            return 1, 'comparison'
    if w == 'like':
        if left.endswith('-') or prev in ('look', 'feel', 'sound', 'smell', 'taste', 'shape', 'something'):
            return 1, 'similarity'
    if w == 'how':
        if n in ('many', 'much', 'long', 'often', 'far', 'well', 'old', 'fast'):
            return 2, 'degree'
        if n == 'to':
            return 3, 'manner'


def _time(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'while':
        if n in ('awake', 'asleep', 'alive', 'young', 'still') or np == 'verb' and n.endswith('ing'):
            return 1, 'overlap'
        if after.startswith(('the other', 'others ')):
            return 2, 'contrast'
    if w in ('before', 'after'):
        if w == 'after' and prev in ('name', 'model', 'pattern'):
            return 4, 'namesake'
        if w == 'before' and re.match(r'(?:a |the )?(?:court|judge|jury|tribunal)\b', after):
            return 5, 'presence'
        if p in ('immediately', 'just') and (n in _NUM or nxt in ('letter', 'word')):
            return 2, 'order'
        if (_DATE.match(after) or nxt in _TIME or n in _PRONOUN and ' ' in after or
                n in ('birth', 'death', 'completion', 'maturity', 'puberty', 'being', 'having', 'sunset', 'sunrise') or
                np == 'verb' and n.endswith('ing') or
                re.match(r'(?:his|her|their|its|the) (?:death|birth|end|beginning|war|time|fall|battle|age|completion)\b', after)):
            return 1, 'time'
    if w == 'during':
        if re.match(r'(?:the )?(?:whole|entire)\b', after):
            return 2, 'throughout'
        if n == 'which' or _DATE.match(after) or nxt in _TIME or prev in ('occur', 'happen', 'take_place',
                'die', 'kill', 'born', 'bear'):
            return 1, 'time'
    if w == 'since':
        if _DATE.match(after) or n in ('then', 'birth', 'childhood') or p == 'ever':
            return 1, 'time'


def _interval(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'between':
        if prev in ('difference', 'distinction', 'contrast', 'distinguish', 'differentiate',
                    'choose', 'choice', 'compare', 'comparison', 'discriminate', 'conflict_of_interest'):
            return 5, 'comparison'
        if prev in ('relationship', 'relation', 'interaction', 'contact', 'agreement', 'communication',
                    'alliance', 'battle', 'war', 'treaty', 'conflict', 'marriage', 'fight', 'competition',
                    'transaction', 'struggle', 'connection', 'dispute', 'trade', 'exchange', 'match'):
            return 4, 'interaction'
        if _DATE.match(after) or nxt in _TIME or prev in _TIME or prev in ('age', 'life', 'interval'):
            return 2, 'time'
        if re.match(r'\d+ and \d+ (?:feet|meters|degrees|inches|cm|percent)\b', after) or prev in ('value',
                'number', 'temperature'):
            return 3, 'scalar'
        if prev in ('river', 'border', 'boundary', 'mountain', 'space', 'area', 'region', 'gap',
                    'locate', 'situate', 'position', 'place', 'pass', 'insert', 'stretch'):
            return 1, 'space'
    if w in ('between', 'among') and prev in ('divide', 'share', 'distribute', 'distribution', 'apportion'):
        return (6 if w == 'between' else 3), 'distribution'
    if w == 'among' and (prev in ('include', 'count', 'rank') or p == 'one'):
        return 2, 'membership'
    if w == 'through':
        if _RANGE.search(left) and (n.isdigit() or nxt in _TIME):
            return 4, 'endpoint'
        if nxt in _TIME or after.startswith(('the night', 'the day', 'the winter', 'the year')):
            return 2, 'duration'
        if prev in ('flow', 'move', 'travel', 'pass', 'run', 'extend', 'penetrate', 'cut',
                    'hole', 'tunnel', 'passage', 'open', 'pump', 'circulate', 'drill', 'spread'):
            return 1, 'path'
        if prev in ('achieve', 'accomplish', 'attain', 'obtain', 'acquire', 'communicate') or after.startswith('the use of '):
            return 3, 'means'
    if w in ('about', 'around', 'near'):
        if n.isdigit() or n in _NUM - {'one'} or _DATE.match(after):
            return (3 if w == 'near' else 2), 'approximate'
        if w == 'about':
            if n == 'to' and p in _BE:
                return 4, 'imminent'
            if prev in ('information', 'book', 'story', 'novel', 'knowledge', 'opinion', 'belief',
                        'idea', 'think', 'feeling', 'concern', 'worry', 'talk', 'speak', 'write',
                        'statement', 'question', 'attitude', 'fact', 'learn', 'know', 'doubt',
                        'complain', 'ask', 'conversation', 'discussion', 'report', 'tell', 'argue'):
                return 1, 'topic'
        if w == 'around':
            if prev in ('wrap', 'wind', 'tie', 'circle', 'band', 'ring', 'coil', 'border', 'layer'):
                return 1, 'surround'
            if prev in ('rotate', 'revolve', 'turn', 'orbit', 'rotation', 'revolution'):
                return 4, 'circuit'
        if w == 'near':
            if nxt in _TIME:
                return 2, 'time'
            if _GEO.match(right) or prev in ('town', 'city', 'village', 'locate'):
                return 1, 'proximity'


def _height(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w in ('above', 'below', 'over', 'under'):
        if n.isdigit() or n in _NUM or n in ('zero', 'average', 'normal', 'freezing'):
            return (2 if w in ('above', 'below') else 4), 'threshold'
        if w in ('above', 'below'):
            if prev in ('mention', 'state', 'discuss', 'describe', 'note', 'refer', 'indicate'):
                return 3, 'text'
            if after.startswith(('the surface', 'the ground', 'the head', 'sea level', 'the horizon', 'the level', 'the earth')):
                return 1, 'vertical'
        if w == 'under':
            if re.match(r'(?:(?:the|his|her|their|whose) )?(?:rule|control|command|leadership|authority|'
                        r'direction|supervision|influence|power|management|protection)\b', after):
                return 2, 'authority'
            if re.match(r'(?:(?:the|certain|specified|normal|high|low|great) )?(?:conditions?|circumstances|stress|pressure|constraint|strain)\b', after):
                return 3, 'condition'
            if prev in ('classify', 'group', 'include', 'list') or after.startswith(('the name', 'the heading')):
                return 5, 'classification'
            if n in ('construction', 'consideration', 'discussion', 'investigation', 'development', 'review'):
                return 7, 'progress'
            if prev in ('lie', 'wear', 'place', 'grow') and n in ('a', 'an', 'the'):
                return 1, 'vertical'
        if w == 'over':
            if prev in ('control', 'rule', 'authority', 'power', 'dominion', 'govern', 'jurisdiction'):
                return 6, 'authority'
            if prev in ('dispute', 'argument', 'controversy', 'disagree', 'argue', 'quarrel', 'debate'):
                return 7, 'topic'
            if nxt in _TIME or re.match(r'(?:a|an|the) (?:long |short |extended )?(?:time|period|years)\b', after):
                return 5, 'duration'
            if prev in ('drape', 'lay', 'stretch', 'cover', 'wear', 'fit'):
                return 2, 'covering'
            if p == 'all':
                return 10, 'distribution'


def _direction(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'against':
        if prev in ('protect', 'defense', 'protection', 'guard', 'insure', 'insurance', 'vaccine', 'immunity'):
            return 3, 'protection'
        if prev == 'compete':
            return 8, 'competition'
        if prev in ('fight', 'war', 'rebel', 'revolt', 'protest', 'struggle', 'campaign',
                    'rebellion', 'battle', 'opposition', 'attack', 'vote', 'resistance'):
            return 1, 'opposition'
        if prev in ('press', 'lean', 'push', 'rub', 'strike', 'hit', 'crash', 'rest'):
            return 2, 'contact'
        if re.match(r'(?:a |the )?background\b', after):
            return 4, 'background'
    if w == 'within':
        if re.match(r'(?:a|an|the|one|two|three|four|\d+) (?:week|month|day|year|hour|minute|second|short time|period)', after):
            return 2, 'time'
        if n in ('range', 'limits', 'reach', 'bounds'):
            return 4, 'limit'
        if re.match(r'(?:a|an|the) (?:cell|body|nucleus|uterus|skull|brain|wall|cavity|heart|organ|earth|area)\b', after):
            return 1, 'interior'
    if w in ('toward', 'towards'):
        if prev in ('attitude', 'feeling', 'hostility', 'behavior', 'act', 'conduct', 'sympathy'):
            return 2, 'target'
        if prev in ('move', 'go', 'turn', 'face', 'point', 'travel', 'direct', 'extend', 'lean', 'flow'):
            return 1, 'direction'
    if w == 'along':
        if n == 'with':
            return 3, 'accompaniment'
        if prev in ('move', 'go', 'walk', 'travel', 'extend', 'run', 'flow'):
            return 1, 'length'
    if w == 'across':
        if prev in ('move', 'go', 'walk', 'travel', 'swim', 'pass'):
            return 1, 'crossing'
        if prev in ('spread', 'distribute', 'scatter'):
            return 2, 'distribution'
    if w == 'off':
        if re.match(r'(?:the )?(?:(?:north|east|south|west)(?:ern)? )?(?:coast|shore)\b', after):
            return 3, 'coast'
        if prev in ('break', 'cut', 'split', 'tear', 'pull', 'fall'):
            return 1, 'detachment'
    if w == 'up':
        if n == 'to' and re.match(r'to \d', after):
            return 6, 'limit'
        if prev in ('rise', 'climb', 'lift', 'raise', 'hold'):
            return 1, 'upward'
    if w == 'out':
        if n == 'of' and (p.isdigit() or p in _NUM):
            return 9, 'proportion'
        if prev in ('move', 'go', 'come', 'flow', 'walk', 'run', 'step'):
            return 1, 'outward'


def _other_relations(context):
    w, p, pl, pp, n, nl, np, prev, nxt, left, right, after = context
    if w == 'especially':
        if prev in ('design', 'intend', 'construct', 'create', 'make', 'reserve') and n == 'for':
            return 3, 'purpose'
        if left.endswith((' (', ', ', '; ')) and (np == 'noun' or n in _PREP or
                                                   n in ('a', 'an', 'the', 'those', 'one')):
            return 2, 'example'
        if np == 'adjective' and not left.endswith((' (', ', ', '; ')):
            return 1, 'degree'
    if w == 'until':
        if re.search(r'\b(?:not|never) (?:\w+ ){0,3}$', left):
            return 2, 'earliest'
        if _DATE.match(after) or nxt in _TIME or prev in ('last', 'stay', 'remain', 'wait', 'continue'):
            return 1, 'time'
    if w == 'except':
        if n in ('if', 'when', 'where', 'while'):
            return 2, 'condition'
        if n == 'that':
            return 3, 'qualification'
        if n == 'for' or p in ('all', 'any', 'everyone', 'anything', 'everything') or np == 'noun':
            return 1, 'exception'
    if w == 'per':
        if nxt in _UNIT or nxt in _TIME or n in ('person', 'capita', 'unit', 'square', 'cubic'):
            return 1, 'rate'
    if w == 'throughout':
        if nxt in _TIME or re.match(r'(?:the|his|her|its|their) (?:life|war|year|day|winter|summer|period)\b', after):
            return 1, 'duration'
        if _GEO.match(right) or after.startswith(('the world', 'the body', 'the country', 'the area')):
            return 2, 'area'
    if w == 'upon':
        if prev in ('depend', 'rely', 'dependent', 'contingent', 'base'):
            return 3, 'dependence'
        if np == 'verb' and n.endswith('ing') or n in ('arrival', 'death', 'completion', 'receipt'):
            return 2, 'succession'
        if prev in ('act', 'impose', 'inflict', 'bestow', 'confer'):
            return 4, 'target'
    if w == 'beyond':
        if nxt in _TIME or _DATE.match(after):
            return 2, 'time'
        if n in ('control', 'belief', 'doubt', 'measure', 'repair', 'reach', 'reason', 'description'):
            return 3, 'excess'
    if w == 'onto':
        if prev in ('look', 'open'):
            return 3, 'outlook'
        if prev in ('put', 'pour', 'place', 'move', 'throw', 'fall', 'step', 'project', 'land'):
            return 1, 'surface'
    if w == 'via':
        if _GEO.match(right):
            return 1, 'route'
        if n in ('telephone', 'radio', 'mail', 'satellite', 'television'):
            return 2, 'medium'
    if w in ('inside', 'outside', 'behind', 'beside', 'beneath', 'underneath'):
        if re.match(r'(?:a|an|the|its) (?:body|cell|skin|surface|earth|ground|wall|shell|ear|eye|'
                    r'head|nose|mouth|cavity|organ|skull|building|house|vehicle|city|room|door)\b', after):
            return 1, 'location'
    if w == 'would' and re.search(r'\bif\b', left):
        return 5, 'conditional'
    if w == 'will' and re.search(r'\b(?:tomorrow|later|next year|in the future)\b', after):
        return 1, 'future'
    if w in ('should', 'must', 'ought') and p in ('who', 'you', 'person') and n != 'be':
        return 1, 'obligation'
    if w == 'must' and n == 'have' and ' been ' in after:
        return 2, 'inference'


_RULES = {}
for _forms, _rule in (
    ('a an the', _articles),
    ('of', _of),
    ('to', _to),
    ('in', _in),
    ('by with for', _means),
    ('from into on at', _location),
    ('as without', _roles),
    ('that who which whom whose where when what', _clauses),
    ('are is be been being was were have has had having do does did can could may might', _auxiliaries),
    ('and or but either', _coordination),
    ('if so because though whether', _connectives),
    ('any no each every some all more less much few little most another other others', _amount),
    ('something anything her their them they it those this these your you oneself yourself himself herself itself themselves', _reference),
    ('such than like how', _comparison),
    ('while before after during since', _time),
    ('between among through about around near', _interval),
    ('above below over under', _height),
    ('against within toward towards along across off up out', _direction),
    ('especially until except per throughout upon beyond onto via inside outside behind beside '
     'beneath underneath would will should must ought', _other_relations),
):
    for _form in _forms.split():
        _RULES[_form] = _rule
