"""A construction lexicon keyed by source concept. See README.md for the notation."""
import json
import sys

RULES = {}
EXTRA = {}
MODULES = 'identity logic predicates sets relations arithmetic order analysis geometry'.split()
ANCHORS = 'frame region motion scale context time convention'.split()


def rule(ids, family, formula, note, assumptions='', level='model', math=''):
    # Costs include the domains of the variables, even when a formula is short.
    keys = 'fc' + assumptions
    anchors = dict(zip('frmsctk', ANCHORS))
    used = {anchors[k] for k in keys}
    if 'motion' in used:
        used.add('time')
    needs = {'identity', 'logic', 'predicates', 'sets', 'arithmetic', 'order', 'geometry'}
    if 'm' in keys or 'r' in keys or 'r' in math or '∀' in formula or '∃' in formula:
        needs.add('relations')
    analytic = ('sin', 'cos', 'atan', '∫', 'θ', '′', '∂', 'int(', 'sd(', 'L(',
                'μ(', 'conv(', 'γ(', 'σ(', 'Rᵤ(')
    if 'a' in math or 'm' in keys or any(t in formula for t in analytic):
        needs.add('analysis')
    for cid in ids.split():
        if cid in RULES:
            raise ValueError(cid)
        RULES[cid] = dict(family=family, formula=formula, level=level,
                          modules=[x for x in MODULES if x in needs],
                          anchors=[x for x in ANCHORS if x in used], note=note)


def supplement(label, spelling, english, source=None, *, data=None):
    if not label.startswith('prep_') or label in EXTRA:
        raise ValueError(label)
    if source is not None:
        row = RULES[source]
    else:
        rule(label, *data)
        row = RULES.pop(label)
    EXTRA[label] = dict(label=label, spelling=spelling, english=english, **row)


def regions(ids, formula, note, extra='', level='model'):
    rule(ids, 'Spatial regions', formula, note, 'r'+extra, level)


regions('n08621598 n08630039', '{p ∈ E ∣ ∃i ∈ I, Xᵢ = p}',
        'I indexes the material points of the object at a fixed instant. Xᵢ is the coordinate of point i. A hollow object can leave an empty cavity.')
regions('n08664443', 'p ∈ S ∧ (p−a, p−b, p−c) = L',
        'S is the terrain surface. Surveyed landmarks a,b,c and displacement data L locate a consistent point relative to those features.')
regions('n08660934', '{Xᵢ ∣ i ∈ J}',
        'J indexes the part marked for impact. Geometry supplies the area once the intended target has been selected.', '', 'partial')
regions('v02690708', 'x ∈ B', 'The specified site B contains the location x. Posture is immaterial.')
regions('n08588294', 'int(B)', 'Use the enclosed volume B for a container. Its material shell alone would select the wall instead of the cavity.')
regions('n08613593', 'E ∖ B', 'B is a closed envelope, so this exterior excludes its boundary.')
regions('n08588152', '∂C ∩ A', 'C is the designated cavity and A the surrounding material. An open mouth of C has no wall there.')
regions('n08613472 n08660339', '∂B', 'Outer skin of a solid with enclosed voids filled in B. An interior cavity wall is excluded. Use a regular smooth or piecewise smooth solid.')
regions('n08565701 n08512736 n08512259', '∂B', 'Take the boundary relative to the ambient space E. Use a planar patch for an edge or border and a solid for a separating surface.')
regions('r00110815 a00951831', 'x ∈ int(B)', 'Strict interior point reading. A point of the rim fails. B can denote the usable cavity of a container.')
regions('a01693799 a00950272', 'x ∈ int(B) ∨ ‖x−c‖ < ‖y−c‖', 'Select containment or comparison to the other side y around center c according to the construction.', '', 'partial')
regions('a00950592', 'x ∈ B ∧ d(x,∂B) > ε', 'A margin ε excludes the rim and its immediate vicinity.', 's')
regions('a00950002 a01692969', 'd(x,∂B) ≤ ε', 'A band on either side of an outer rim. Direction toward the rim and loose associations need further context.', 's', 'partial')
regions('r00110919', 'x ∈ ∂B', 'Exterior finish reading, as in a box painted black outside. Free space beyond the box is a different use.')
regions('a00951163 a00952653 a00948514', 'x ∈ E ∖ B', 'Spatially external to a bounded domain. For an origin use the source point. Organizational membership is omitted.', '', 'partial')
regions('r00110533 a00953213 a00952867', 'x ∈ int(B)', 'B is the enclosed space of a building, supplied separately. Suitability for indoor use is outside the formula.', '', 'partial')
regions('r00110659', 'x ∉ ⋃ᵢ Bᵢ', 'Bᵢ are the closed building envelopes in the scene. Covered porches depend on the envelope chosen.')
regions('v02700867', 'A ⊆ B', 'B is usable storage volume including its wall-contact boundary. Requires full containment of A. A protruding spoon can still be said to be in a cup.')
regions('v02701210', '∃Q ∈ SO(3), t ∈ E, {Qp+t ∣ p ∈ A} ⊆ B',
        'Static fit of a rigid item A in cavity B, allowing rotation and translation. A narrow bottleneck can prevent loading despite a fit.', '', 'partial')
regions('v02688794', 'int(A) ∩ int(B) ≠ ∅ ∧ B ⊈ A', 'Projected footprints overlap across a patch but part of B remains clear. A single shared edge fails.')
regions('v02685665', 'max{u·p ∣ p ∈ A} = u·y', 'The outer extent of A in direction u reaches the level of marker y. Lateral alignment with that marker is a separate issue.')
regions('v02713372', 'max{u·p ∣ p ∈ A} > u·y', 'A projects past a reference plane through y with outward normal u.')
regions('v02685390 v02685951', 'min{u·p ∣ p ∈ A} ≤ u·x < u·y ≤ max{u·p ∣ p ∈ A}',
        'A connected object spans the projected range from x to y. It need not fill the entire intervening region. Temporal uses are omitted.', '', 'partial')
regions('v02649493', 'μ(A) = q ∧ q > 0', 'The occupied region has q units of space. Use length, area or volume in the chosen dimension. Temporal uses are omitted.', '', 'partial')
regions('n08523483', '{p ∈ B ∣ ‖p−c‖ ≤ ε}, c = (∫_B p dp)/μ(B)', 'Use the volume centroid of a positive-volume region B. A ring-shaped town can have an empty geometric center.', 's')
regions('a00329831 a00949115', 'x ∈ B ∧ ‖x−c‖ ≤ ε', 'c is the volume centroid in this convex-region reading. A socially prominent location can be off center.', 's')
regions('a00949883 n08568978', 'x ∈ B ∧ ‖x−c‖ = max{‖p−c‖ ∣ p ∈ B}', 'All farthest points from center c count. A disk has a whole rim of such points.')
regions('a00950465', 'x ∈ B ∧ d(x,∂B) = max{d(p,∂B) ∣ p ∈ B}', 'Greatest inward clearance from the boundary. In a long room multiple points can tie.')
regions('n08489497', 'H ⊆ E ∧ s ∈ H', 'The referent is the contextual local area H occupied by speaker s. Its extent can range from this seat to this city.')
regions('n08489627', 'T ⊆ E ∧ T ≠ ∅ ∧ T ≠ H', 'The referent T is a demonstrated or previously identified site distinct from the current place H.')
regions('a01847242 r00108479', 's ∈ H ∧ x ∈ H', 'At utterance time, speaker s and referent x occupy the same contextual area H. H can be large.', 't')
regions('r00109151', 'x ∈ T', 'T is a pointed-out or previously identified place. Its identification requires discourse context.')
regions('r00082308', 'x ∈ T', 'T is singled out by indication. Distance is typical but optional. Archaic register is outside the spatial test.')
regions('a00446758', '‖x−s‖ ≥ R ∧ [s,x] ∩ O = ∅', 'Distant x has a clear sightline from s avoiding opaque obstacles O. Acuity, lighting and dialect are omitted.', 's', 'partial')

CONTACT = 'A ∩ B ≠ ∅ ∧ int(A) ∩ int(B) = ∅'
regions('v01205696 n05085991 a00566342 v01466978 v02710673 a00447472', CONTACT,
        'External contact of closed full-dimensional regions. A common corner qualifies. Some map conventions demand a shared segment. Overlapping interiors fail.')
regions('v01206218 n00046522 n00124880 n07339329 n07409592', 'A₀ ∩ B₀ = ∅ ∧ A₁ ∩ B₁ ≠ ∅ ∧ int(A₁) ∩ int(B₁) = ∅',
        'An onset of external contact between nonpenetrating bodies. For bodily touch let B denote the body. Existing sustained contact alone does not supply an onset.', 'm')
regions('r00193194', 'A₀ ∩ B₀ ≠ ∅ ∧ A₁ ∩ B₁ = ∅',
        'Loss of physical contact. A dangling tether can preserve attachment.', 'm', 'partial')
regions('v01587062', 'A ∩ B = ∅ ∧ ∀γ, (γ(0) ∈ B ∧ γ(1) ∉ D) ⇒ γ([0,1]) ∩ A ≠ ∅',
        'D is a closed ball containing A and B strictly inside. Every continuous escape path from B meets barrier A. A fence with an open gate fails.')
regions('v01467370 r00071840', 'y ∈ int(conv(A)) ∧ y ∉ A',
        'Plan view with symbols or footprints A around landmark point y. Every direction has some A on its positive side. Gaps are allowed, as with scattered trees. Three widely spaced trees can pass.')
regions('r00226677 r00198039 r00057626', '∀C ∈ Π, C ∩ A ≠ ∅', 'Every cell of a chosen partition Π of the target region meets the affected set A. Coarse coverage allows small holes. Nonspatial uses are omitted.', 's', 'partial')

def distance(ids, formula, note, extra='s', level='model'):
    rule(ids, 'Spatial distance', formula, note, extra, level)


distance('n05084201 n05089947 n05129565', '‖x−y‖', 'Straight-line separation of two sites, in the chosen metric units. Road travel may be longer.', '')
distance('n05085165 a00442917 a00445548 a01434717 r00101051 r00305683', '‖x−y‖ ≥ R', 'x is the place, source or destination in focus. R is a contextual long-distance cutoff relative to y.')
distance('a00442361 a00445937', '‖x−y‖ ≥ R', 'A high distance threshold in space. Other scales such as time or degree are omitted.', 's', 'partial')
distance('n05085572 n05085867 a00444984 a00445169 r00071321 r00071165', '‖x−y‖ ≤ ε', 'Use the short-distance threshold ε appropriate to this scene. Contact is allowed. Nearby stars and nearby chairs invite different thresholds.')
distance('a00444519 a00446921 r00409709', '‖x−y‖ ≤ ε', 'Spatial pair reading with scale-dependent cutoff. Temporal, social and degree readings are omitted.', 's', 'partial')
distance('r00181075 r00234389 r00235254', '‖x−y‖ = q ∧ q > 0', 'q is a specified positive separation or a value in the contextual range for distinct sites. Temporal uses are omitted.', 's', 'partial')
distance('r00116791', 'd(A,B) ≤ ε', 'Minimum separation of compact footprints. Contact gives zero even when centers are far apart.', 'rs')
distance('r00116994', '∀i ∈ I, xᵢ ∈ H', 'The members indexed by I are assembled at one designated site H. A shared country is too coarse for many contexts.', 'r')
distance('n08641113 n08642517 n08642037 n08642632', '{x ∈ E ∣ ‖x−y‖ ≤ ε}', 'Local neighborhood of site y. Use a small ε for immediate proximity. Real boundaries can follow streets or barriers.')
distance('n08556386', '{x ∈ E ∣ ‖x−y‖ ≥ R}', 'The distant zone relative to y in the domain of discourse.')
distance('r00407802', '‖x−y‖ < ‖z−y‖', 'The candidate x is nearer to reference y than comparator z. Equality fails.', '')
distance('r00029639 a00443490', '‖x−y‖ > ‖z−y‖', 'The candidate x is farther from y than comparator z. Temporal readings omitted.', '', 'partial')
distance('r00408021', 'x ∈ C ∧ ∀z ∈ C, ‖x−y‖ ≤ ‖z−y‖', 'C is the nonempty comparison set. Equidistant winners tie.', 'r')
distance('r00030654 a00443618', 'x ∈ C ∧ ∀z ∈ C, ‖x−y‖ ≥ ‖z−y‖', 'C is the nonempty comparison set. Ties are allowed. This covers the spatial superlative.', 'r', 'partial')
distance('r00250898', 'y ≠ z ∧ ∃t ∈ (0,1), x = (1−t)y + tz', 'Strict betweenness on a straight segment. A slightly offset tree can count in ordinary use even when this test fails.', '')
distance('a00330506 a01014838 r00255415', 'y ≠ z ∧ x = (y+z)/2', 'Straight route with endpoints y,z. Merely equidistant points off the route fail.', '')
distance('a01014251', 'u·y < u·x < u·z', 'Strict order along the selected axis u. No temporal or figurative order included.', '', 'partial')
distance('r00045897', '(x−y)·(y−s) > 0', 'Beyond the plane through marker y perpendicular to the viewing direction from observer s. The view need not be unobstructed.', '')
distance('r00045704', 'u·x > u·y', 'Farther along axis u than marker y. Uses of time and degree are omitted.', '', 'partial')


def axes(ids, formula, note, assumptions='', level='model'):
    rule(ids, 'Relative position', formula, note, assumptions, level)


axes('a01206318 r00080169 a02472563', 'h(x) > h(y)', 'x is the location, destination or source indicated by the construction. y is the reference site. A sideways offset is allowed.')
axes('a01207546 r00080039 r00486157', 'h(x) < h(y)', 'Lower site or destination x relative to y. A common vertical line is optional.')
axes('r00487408', 'h(x) < h(y) ∧ ‖P(x−y)‖ ≤ ε', 'A narrow horizontal tolerance selects directly beneath. Some speakers also accept larger offsets.', 's')
axes('r00249447 r00249641', 'h(x) > h(y) ∧ ‖P(x−y)‖ ≤ κ(h(x)−h(y))',
     'Upward cone from head y with contextual aperture κ. A plane far to one side and merely higher fails.', 's')
axes('a02471264', 'h(x) ≥ g(Px)', 'g gives ground height by horizontal location. Includes points on the ground.', 'r')
axes('a02471984 r00486917', 'h(x) < g(Px)', 'Local ground height g bounds the subsurface. This terrain model excludes overhangs.', 'r')
axes('r00486223', 'U·v < 0', 'v is the unit sightline to the celestial body. Use the ideal local horizon, ignoring terrain and refraction.')
axes('a02493951 r00094545', 'k(x) > k(y)', 'k is the integer floor index increasing by elevation in one building. It need not match posted numbers.', 'rk')
axes('a02494092 r00094396', 'k(x) < k(y)', 'Compare ordered floor indices within one building. A step down on the same floor fails.', 'rk')
axes('a02439949 a02440461 r00490579 v02691722', 'x ∈ C ∧ h(x) = max{h(p) ∣ p ∈ C}', 'Compare the locations or designated endpoints C by elevation. Several can tie.', 'r')
axes('a02440617', 'C = {x,y} ∧ h(x) > h(y)', 'Strictly higher of the two positions under consideration.', 'r')
axes('a02440691 a02440881', 'x ∈ C ∧ h(x) = min{h(p) ∣ p ∈ C}', 'Minimum elevation among the candidate points C. Several can tie.', 'r')
axes('n08511970', '{x ∈ B ∣ h(x) = min{h(p) ∣ p ∈ B}}', 'The lowest part of a compact object B.', 'r')
axes('n08617963', 'x ∈ B ∧ h(x) = max{h(p) ∣ p ∈ B}', 'A highest point in the selected hill or region B.', 'r')
axes('n08663860', '{x ∈ B ∣ h(x) ≥ max{h(p) ∣ p ∈ B}−ε}', 'Upper cap of a compact object of thickness greater than ε.', 'rs')
axes('n08511241 r00487623', 'x ∈ ∂B ∧ n(x)·U < 0', 'Select patches with a downward-facing outward normal. Sharp edges have no unique normal.', 'r')
axes('n08663354', '{x ∈ ∂B ∣ n(x)·U > 0 ∧ ∀t > 0, x+tU ∉ B}', 'Upward-facing highest patches seen in vertical projection. Sharp edges are ignored.', 'r')
axes('n08573472', '{p ∈ B ∣ F·p = max{F·z ∣ z ∈ B}}', 'Extreme forward face of an ideal box-like object in its intrinsic frame.', 'r')
axes('n08629508', '{p ∈ B ∣ F·p = min{F·z ∣ z ∈ B}}', 'Extreme rear face of an ideal box-like object in its intrinsic frame.', 'r')
axes('n08626080', '{p ∈ B ∣ ‖p−s‖ = d(s,B)}', 'Nearest part of a compact object B to the normal viewer s. This can be just one point.', 'r')
axes('n08625846', '{p ∈ B ∣ ‖p−s‖ = max{‖z−s‖ ∣ z ∈ B}}', 'Farthest part of a compact object B from the normal viewer s.', 'r')
axes('a00198147 r00066781 a00198383', 'F·(x−y) > 0', 'Reference point y and forward axis F determine the front half-space. For an object part use its central plane.')
axes('a00197576 a00197891 r00221985 r00074407', 'F·w < 0', 'Use w = x−y for rear position or a heading for rearward orientation. F is the selected forward axis.')
axes('a00203237 r00074641', 'F·w > 0', 'Use w = x−y for front position or a heading for forward orientation. This divides front and back at the central plane.')
axes('a00201354 a00202250 n08629746', 'F·w < 0', 'w is a nonzero direction vector in the reference frame with front F.')
axes('a02031986 a02032730 r00387828 n08625073 a02032386', '(F×U)·w > 0', 'w points to the site or along the indicated direction. Facing north gives east as right. The vehicle or animal can supply the frame.')
axes('a02032953 a02033323 r00387666 n08625462 a02033556', '(F×U)·w < 0', 'w points to the site or along the indicated direction. Facing north gives west as left.')
axes('a02032850 n04303672', '(F×U)·(x−y) > 0', 'Use vessel or aircraft axes from center y with F toward the bow or nose, even for a passenger facing aft.')
axes('a02033742 n03642928', '(F×U)·(x−y) < 0', 'Port side in the body frame of the vessel or aircraft, independent of passenger orientation.')
axes('a01033081 r00275694', 'F·w > 0', 'Use fore-aft axis F of vessel or aircraft. w points from midship toward a site or in the indicated direction.')
axes('a01033371 r00275409', 'F·w < 0', 'Use the vessel or aircraft axis F. w points from its center toward a site or along the indicated direction.')
axes('r00453580 a02441469 r00386587 r00453939 r00454031', '|w·(F×U)| > |w·F|', 'Horizontal side component dominates the fore-aft component. w gives bearing or heading. An exact diagonal falls on this model’s cutoff.')
axes('a00778958', '(x−c)·L = 0 ∨ ((x−c)·L)(v·L) < 0', 'Body center c fixes the midplane with unit lateral normal L. Either x is on the midplane or v points toward it from x.')
axes('r00275974', '((x−c)·L)((y−c)·L) < 0', 'Leg landmarks x and y are on opposite sides of the central plane through c with lateral normal L. Leg anatomy is supplied.', 'r')
axes('r00276076', '‖x−y‖ ≥ R', 'Leg endpoints x and y are far apart on the body scale. Leg anatomy is supplied.', 'rs')
axes('a02070887 r00044861', 'x ≠ y ∧ f₁ = (y−x)/‖y−x‖ ∧ f₂ = −f₁', 'Strict mutual facing between sites x and y with front vectors f₁ and f₂. Opposite headings alone do not suffice.')
axes('a02071139', 'x ≠ y ∧ f₁ = (x−y)/‖x−y‖ ∧ f₂ = −f₁', 'The facing or travel directions at x and y point directly away from each other.')
axes('n13828905 n13858604', 'v = −u', 'Opposition of unit directions. Logical, social and other forms of opposition are omitted.', '', 'partial')
axes('v02693319 n13827943', 'v = F', 'The outward or viewing direction v is the object’s unit front axis F. A target fixes v by the ray toward it.')
axes('n13827426', 'v = w/‖w‖', 'A nonzero displacement or pointing vector w determines a unit direction. Zero has no direction.')
axes('n13828075 n13828343', 'Qᵢⱼ = eᵢ·bⱼ', 'eᵢ are reference axes and bⱼ body axes, both right-handed orthonormal triples. Columns of Q give body axes in reference coordinates.', 'r')
axes('n05079866', '((xᵢ−c)·eⱼ)ᵢⱼ', 'xᵢ are labeled body landmarks and eⱼ are external axes centered at c. The pose depends on the selected joints and landmarks.', 'r')
axes('v01547001', 'v·U = 0', 'v is the head-to-foot body axis. Horizontal posture alone misses the difference between lying and swimming.', 'r', 'partial')
axes('a01232635 r00358342 n13828681', 'u·U = 0', 'The indicated axis u is perpendicular to up U. For a planar baseline use U normal to the baseline.')
axes('a01233347 a01234030 r00358516 n13828795', '|u·U| = 1', 'Either polarity of the unit vertical axis counts. Direction up alone would exclude hanging objects.')
axes('a01235859 a01237754', 'u = U', 'Directed body axis u from feet to head aligns with up. This idealization excludes stooping.')
axes('a01234167 a01234747 a01144730 r00457171 r00310720', '0 < |u·U| < 1', 'The unit direction u has both a vertical and a horizontal component. A slant need not be 45 degrees.')
axes('a01718867 r00274710', '0 < |u·v| < 1', 'Neither perpendicular nor parallel to the specified reference axis v.')
axes('a01445705 a01445917 r00272844 r00276145', 'u·v = 0', 'u runs across the length axis v. Strict transverse idealization. Use the centerline for a ship.')
axes('a02311190', '∃p, ∃u, ∀x ∈ C, ∃t ∈ ℝ, x = p+tu', 'The landmarks in C are collinear. Unit u fixes the common axis.', 'r')

def size(ids, formula, note, extra=''):
    rule(ids, 'Spatial extent', formula, note, 'r'+extra)


size('n05093581', 'W(B,u) = max{p·u ∣ p ∈ B} − min{p·u ∣ p ∈ B}', 'Projected extent of a compact object B along unit axis u.')
size('n05129201', 'max{W(B,u) ∣ u ∈ D}', 'D is the set of standard length, width and height axes. Maximizing over every direction would give a box diagonal.')
size('n05103072', 'W(B,u)', 'Across the opposed faces, with u normal to the sheet or slab. An irregular slab can have varying local thickness.')
size('n05134547', 'W(B,u)', 'The designated axis u runs from opening to back, top to bottom or surface inward.')
size('n05136150', 'W(B,F×U)', 'Side-to-side extent in the object frame.')
size('n05137165 n05002352', 'W(B,U)', 'Vertical extent of the object or standing body from base to highest point.')
size('n05131283 n05131647', 'h(x)−h(y)', 'Elevation of the point x relative to datum y on the same local vertical. Curvature is ignored.')
size('n05132340', '(h₁+h₂)/2', 'Ideal local mid-tide datum for supplied mean high and low water levels h₁ and h₂. This need not equal the time average over an asymmetric tide cycle.', 'k')
for large, small, axis, name in (
        ('a02385102 a02386125', 'a02386612', 'U', 'vertical'),
        ('a01433493', 'a01436003', 'u', 'length'),
        ('a02560548', 'a02561888', 'F×U', 'lateral'),
        ('a02410393', 'a02412164', 'u', 'through-thickness'),
        ('a00690058 a02561391', 'a00691696', 'u', 'depth')):
    for ids, sign in ((large,'≥ R'), (small,'≤ ε')):
        size(ids, f'W(B,{axis}) {sign}', f'Compare extent along the {name} axis with a cutoff for the comparison class. For an explicit measure q use equality to q.', 's')
size('a01204557 a01205746', 'h(x)−h(y) ≥ R', 'High elevation above datum y. For high as tall use top and base. A stated height q uses equality to q.', 's')
size('a01206474 a01207145 a01207282', 'h(x)−h(y) ≤ ε', 'Low elevation relative to datum y. Use base and top of the object for small stature.', 's')
size('r00305570', 'h(y)−h(x) ≥ R', 'A great depth below reference surface y.', 's')

regions('n00028651', 'E = ℝ³', 'An unbounded Euclidean space for locating idealized objects. This assumes a flat spatial model.')
regions('n00027167', '∅ ≠ B ⊆ E', 'A site is a nonempty spatial subset. A singleton represents a point location.')
regions('v01580467 v01568886', '∂B ⊆ A', 'Covering A coincides with or contains every point of the outer surface of object B. Wrapping actions and manner are missing.', '', 'partial')
regions('v01522716', 'A = {p ∈ ℝ² ∣ ‖p−y‖ = r} ∧ r > 0', 'Exact continuous ring around center y in plan view. A circle of separated people needs a looser notion of coverage.')
regions('r00244918', 'Px ∈ P(B) ∧ h(x) ≤ min{h(z) ∣ z ∈ B, Pz = Px}', 'B is the union of the feet. A floor point right at the sole qualifies.')
regions('r00249878', 'x ∈ B', 'The vehicle’s cabin or deck envelope B is given. This excludes a passenger still on the quay.', '', 'partial')
regions('r00025728', '∀C ∈ Π, A ∩ C ≠ ∅', 'Every cell C of the contextually relevant place partition Π meets the state or activity footprint A.', 's')
regions('r00025559', '∃C ∈ Π, A ∩ C ≠ ∅', 'At least one relevant place in partition Π meets the footprint A. The specific place need not be identified.', 's')
regions('r00025464', '¬∃C ∈ Π, A ∩ C ≠ ∅', 'The state or activity footprint A misses every place cell C under discussion.', 's')
regions('r00025290', '∀C ∈ Π, C ∩ A ≠ ∅', 'Free choice reading. A is the set of possible sites. Every relevant place cell admits a choice. Polarity-sensitive existential uses are omitted.', 's', 'partial')
axes('r00250056', '0 < ‖x−y‖ ≤ ε ∧ (x−y)·F = 0 ∧ h(x) = h(y)', 'A lateral pair with a common forward axis F. Uses exact alignment in a level plane.', 's')
axes('r00219641', 'v = −U', 'The object’s normally upward axis v points straight down.')
axes('a00198610 a01033249', 'x ∈ C ∧ F·x = max{F·p ∣ p ∈ C}', 'Most forward among comparison sites C, toward the bow for a ship.', 'r')
axes('a00197773', 'x ∈ C ∧ F·x = min{F·p ∣ p ∈ C}', 'Farthest toward the rear among comparison sites C.', 'r')
axes('a00778828', '|(x−c)·(F×U)| > ε', 'Body center c and intrinsic axes define the median plane. ε is an anatomical margin.', 's')
axes('r00264027', 'F·w < 0', 'Take F from stage center toward the audience. w gives position relative to center or intended direction.')
axes('r00264179', 'F·w > 0', 'Take F from stage center toward the audience. w gives position relative to center or intended direction.')
distance('a00443274 a00446236', '‖x−y‖ ≥ R', 'Spatial remoteness with a large contextual cutoff. Other meanings of remoteness are omitted.', 's', 'partial')
distance('a00448644 n13762579', '0 ≤ ‖x−y‖ ≤ ε', 'Short separation on a local human scale. A wall can block actual reach.', 's')
distance('r00041232', 'd(x,B) ≥ R', 'B is the ordinary route or collection of usual sites.', 'rs')
size('r00356957', 'h(x)−h(y) ≥ R', 'High above a selected datum y.', 's')


def compass(ids, formula, note, extra=''):
    rule(ids, 'Compass bearing', formula, note, 'k'+extra, math='a')


# One entry at each 11.25 degree division, ordered clockwise from north.
rose = '''
n13831176 n13831310 n13831572 n13831717 n13831843 n13831994 n13832118 n13832236
n13832355 n13832480 n13832599 n13832717 n13832841 n13832993 n13833119 n13833256
n13833375 n13833504 n13833623 n13833760 n13833886 n13834038 n13834162 n13834280
n13834399 n13834524 n13834643 n13834761 n13834885 n13835037 n13835163 n13835308
'''.split()
for k, cid in enumerate(rose):
    compass(cid, f'v = b({k*11.25:g}°)', 'Exact horizontal direction measured clockwise from north. b(α) = cos(α)N + sin(α)Eₑ in the local compass frame.')
compass('n13830305', '{b(k·11.25°) ∣ k ∈ {0,…,31}}', 'The 32-point compass rose. Each direction uses the local north and east axes.')
compass('n13831000', '{b(0°), b(90°), b(180°), b(270°)}', 'The four orthogonal compass directions relative to local north and east.')
compass('n13831441', 'v = Pm/‖Pm‖', 'm is the displacement from pivot to north-seeking end of a settled compass needle with nonzero horizontal projection. Instrument bias is ignored.')
for j, cid in enumerate('n13835427 n13835546 n13835664 n13835781 n13835899 n13836018 n13836136 n13836253'.split()):
    compass(cid, f'v = b({j*45}°)', 'A unit direction in the local horizontal plane, measured clockwise from north.')

# Bearings of locations, destinations or headings. Coming FROM reverses w.
toward = {
    0:'a01600713 a01601297 r00244043', 22.5:'r00411849',
    45:'a01601592 a01601901 r00411661 r00511917',
    90:'a00823350 a00823556 a00823832 a00823971 r00323786 r00324135',
    135:'a01603518 a01603789 r00462016 r00512210', 157.5:'r00462203',
    180:'a01602683 a01603179 r00243938', 202.5:'r00462301',
    225:'a01603869 a01604146 r00462110 r00512379',
    270:'a00824321 a00824509 a00824631 r00323908 r00324022 r00324470',
    315:'a01601981 a01602250 r00411755 r00512086', 337.5:'r00411947'}
origin = {
    0:'a01601069', 45:'a01601763', 90:'a00823665 r00324235', 135:'a01603649',
    180:'a01602966 r00462859', 225:'a01604000', 270:'a00824753 r00324358', 315:'a01602112'}
for angle, ids in toward.items():
    compass(ids, f'Pw ≠ 0 ∧ b({angle}°)·w ≥ ‖Pw‖ cos δ',
            'Use displacement w from the reference to the site, or the indicated heading. δ is the allowed angular deviation. A zero horizontal projection has no bearing.', 's')
for angle, ids in origin.items():
    compass(ids, f'Pw ≠ 0 ∧ −b({angle}°)·w ≥ ‖Pw‖ cos δ',
            'For motion coming from this sector, reverse travel vector w to find the source bearing. A north wind travels south.', 'sm')
for angle, ids in [(0,'a01600333 a01604226'), (180,'a01602330 a01605081')]:
    compass(ids, f'Pw ≠ 0 ∧ b({angle}°)·w ≥ ‖Pw‖ cos δ',
            'w points from the reference to the site or source region, or along the intended heading. For a wind use the reverse of flow. Named cultural regions need separate boundaries.', 's')
for j, cid in enumerate('n08561081 n08561230 n08561351 n08561462 n08561583 n08561714 n08561835 n08561946'.split()):
    compass(cid, f'x ∈ B ∧ P(x−c) ≠ 0 ∧ b({j*45}°)·(x−c) ≥ ‖P(x−c)‖ cos δ',
            'A sector of mapped region B about its local center c. This geometric model omits named districts and irregular political boundaries.', 'rs')
for j, cid in enumerate('a01601462 a00824094 a01603354 a00824876'.split()):
    compass(cid, f'x ∈ B ∧ b({j*90}°)·x = max{{b({j*90}°)·p ∣ p ∈ B}}',
            'Use a local map of compact B. This projected extremum ceases to be reliable over the poles or a longitude wrap.', 'r')
compass('n13893502', 'atan2(v·Eₑ, v·N) mod 2π', 'Observer-to-body unit vector v with nonzero horizontal projection. Use north through east, undefined at zenith and nadir.')
compass('n13836550', 'arcsin(v·U)', 'Signed elevation of the unit sightline v above a level horizon.')
compass('n13836715', '−arcsin(v·U)  for v·U ≤ 0', 'Nonnegative angle of depression to a sightline v below or on a level horizon.')
compass('n08684769', 's + U', 'Point directly upward on a unit celestial sphere centered at observer s.')
compass('n08600760', 's − U', 'Point directly downward on a unit celestial sphere centered at observer s.')
compass('n08595531', 'arcsin(v·Z)', 'Geocentric latitude on a spherical body. v points from center to site. Z is the north polar axis. Oblateness is omitted.')
compass('n08596668', 'atan2(v·(Z×G), v·G)', 'Spherical Earth with north axis Z and equatorial Greenwich direction G. v is the radial unit vector away from the poles. East is positive.')
compass('n08632894', '(180/π) arcsin(v·Z)', 'Declination in degrees from unit direction v and celestial north axis Z of a given epoch.')
compass('n08633191', '(12/π) (atan2(v·(Z×G), v·G) mod 2π)', 'Right ascension in hours. G points to the vernal equinox and Z to celestial north at a supplied epoch. The unit sightline v must be off the poles.')
for ids, formula, description in [
    ('r00094765 a01400237 n13829848','v = w/‖w‖','with the wind'),
    ('r00094893 a01400464 n13829586','v = −w/‖w‖','against the wind'),
    ('r00097108','v = −w/‖w‖','against the current'),
    ('r00097231','v = w/‖w‖','with the current')]:
    compass(ids, formula, f'Direction {description} at a site with nonzero local flow vector w. Flow reversals can differ from geographic usage.', 'm')


def move(ids, formula, note, extra='', level='model'):
    rule(ids, 'Spatial motion', formula, note, 'm'+extra, level, math='a')


def effect(ids, formula, note, extra=''):
    move(ids, formula, note+' The cause or agent remains outside the test.', extra, 'partial')


regions('a00910101', '∀x,y ∈ A, h(x) = h(y)', 'Every point of the exposed surface A is at the same height.')
move('n00279835 n00295701 n07311115 v00124442 v01835496', '∃s,t ∈ [0,1], p(s) ≠ p(t)', 'A tracked point changes location during the interval. A round trip counts. Use a body center to exclude rotation in place. Only literal motion is represented.')
move('v01831531 n00331950', '(∀t, p(t) = p₀) ∧ ∃i,t, Xᵢ(t) ≠ Xᵢ(0)', 'The designated base point stays fixed while a labeled material point moves. A spinning disk qualifies despite its unchanging silhouette.', 'r')
move('n07309781', '∃i,t, Xᵢ(t) ≠ Xᵢ(0)', 'A material point changes position in the chosen frame. An event’s natural origin is not established.', 'r', 'partial')
move('v01545883 a01564315 a01565252', '∀i,t, Xᵢ(t) = Xᵢ(0)', 'All tracked macroscopic points stay fixed throughout the reference interval. A spinning top has a still center but fails.', 'r')
move('v01857392 v02727462', '∀t, p(t) ∈ B', 'Remain within the designated place B. Walking in the room while staying in the room qualifies. Abstract continuance is omitted.', 'r')
move('n07446404 n00330984', '∃w ≠ 0, ∀i,t, Xᵢ(t) = Xᵢ(0)+tw', 'Rigid uniform translation. Every tracked point has the same constant velocity. A rotating body fails.', 'r')
move('v01864230', '∃a ∈ (0,1), (∀t ≤ a, p(t) = p₀) ∧ (∀t > a, p(t) ≠ p₀)', 'Start from rest and depart without returning in the observation window. Agency and figurative uses are omitted.', '', 'partial')
effect('v01850315 n00280586', 'p₁ ≠ p₀', 'The affected object ends at a new location. Abstract changes are omitted.')
effect('v01494310 v02392762 v01987160', 'p₀ ∉ B ∧ p₁ ∈ B', 'The affected object or person reaches the selected site B. Suitability and abstract placements are omitted.', 'r')
effect('v00173338', 'p₀ ∈ B ∧ p₁ ∉ B', 'An item leaves its original physical site B. Other uses are omitted.', 'r')
move('n00048374 v02005948 v02020590 v02022162', 'p₁ ∈ B ∧ ∀t < 1, p(t) ∉ B', 'The event ends at first contact with the closed destination B. Moving closer without reaching B fails. Abstract milestones are omitted.', 'r')
move('n00049003 v02016523 n07370125', 'p₀ ∉ B ∧ p₁ ∈ int(B)', 'Enter a closed region B. Stopping on its boundary fails.', 'r')
move('v02015598 n00058519', 'p₀ ∈ int(B) ∧ p₁ ∉ B', 'Exit a closed region B. Reaching the inside of the door alone fails.', 'r')
move('v02009433 v02008396 v02014165 n00042757 v01848718 r00232936', 'p₀ ∈ B ∧ d(p₁,B) > 0', 'B is the departure site, possibly just a point. The endpoint lies clear of it.', 'r')
regions('r00232862', 'x ∉ H', 'H is the contextual home region. Movement is unnecessary for this state.', 'r')
move('v02004874 n00328015', '∃a ∈ (0,1), p₀ ∈ B ∧ p(a) ∉ B ∧ p₁ ∈ B', 'The interval includes an earlier stay at B, an absence and a return. Nonspatial returns are omitted.', 'r')
effect('v02078294', 'p₀ = p₁ ∧ ∃t, p(t) ≠ p₀', 'The transported object returns exactly to its departure point.')
move('r00075161', 'p₀ ∉ B ∧ d(p₁,B) < d(p₀,B)', 'B was occupied earlier. Distance decreases on the return leg, possibly to zero. The static use takes its endpoint.', 'r')
move('r00108647', 's ∈ H ∧ p₀ ∉ H ∧ p₁ ∈ H', 'Arrival in the speaker’s area H. A merely intended destination is omitted.', 'r')
move('r00109328', 'd(p₁,T) < d(p₀,T) ∧ ‖p₁−s‖ > ‖p₀−s‖', 'Approach a demonstrated place T while moving away from speaker s.', 'r')
move('r00072043', 'p₀ ∉ T ∧ p₁ ∈ T', 'Goal reading with a specified or shared destination T. Invitations and social intent need separate treatment.', 'r')
move('v02053941 v01849221 n00280853', '‖p₁−y‖ < ‖p₀−y‖', 'Net approach to a fixed reference y. No arrival is required. A detour may initially head away.')
move('r00096921', '‖p₁−s‖ < ‖p₀−s‖', 's is the fixed position of the speaker.')
move('v01994442', '‖p₁−y‖ > ‖p₀−y‖ ∨ F·Δ < 0', 'Recede from a landmark y or move backward along the intrinsic front axis F.')
move('v01904120', '‖p₁−y‖ > ‖p₀−y‖ ∧ F·Δ < 0', 'The motion is both backward and away from the landmark y.')
move('v02032415', '‖p₁−q₁‖ > ‖p₀−q₀‖', 'The tracks p,q end farther apart than they began.')
move('v02032634 v02054541', '‖p₀−q₀‖ > ε ∧ ‖p₁−q₁‖ ≤ ε', 'Two moving sites approach to within meeting tolerance ε. No requirement of a literal embrace.', 's')
move('v01998432', '∃a > 0, ∀t ∈ [0,1], p(t) = q(t−a) ∧ F·(q(t)−p(t)) > 0', 'A follower p retraces leader q after delay a on a forward route. q is known back to −a. Parallel lanes or varying delays can also count in ordinary speech.')
move('v01997862', 'F·(q₁−p₁) > max(0,F·(q₀−p₀))', 'The gap to the leader q grows on a common forward axis. Steady trailing and figurative delays are omitted.', '', 'partial')
move('r00222180 v02009200 v02731024', '(∀t, p(t) ∈ B) ∧ q₀ ∈ B ∧ q₁ ∉ B', 'p remains in B as q leaves it. This omits nonspatial uses.', 'r', 'partial')
move('r00501990 a01295143 a01294583 r00258549', 'sd(p₁,B) > sd(p₀,B)', 'Signed clearance increases toward the interior. Stopping short of entry can qualify. For an orientation use a short projected path.', 'r')
move('a01295946 a01295660 r00258677 r00233413', 'sd(p₁,B) < sd(p₀,B)', 'Signed clearance decreases toward the exterior. Actual exit is optional. A projected path represents direction or apparent motion.', 'r')
move('r00067265 r00068368 a01876555 n00282050 n07445265 v01994288 v01992503 v01995549', 'F·Δ > 0', 'Positive net component along a fixed forward axis. A sideways drift alone fails. Only the spatial reading is represented.')
move('v01994846 v01997119 v01997680 n00054483', 'F·Δ < 0', 'Negative longitudinal displacement. A purposeful withdrawal can also use a different route.')
move('v01997376', 'F·Δ < 0 ∧ p₀ ∈ B ∧ p₁ ∉ B', 'Leave the reference space B in reverse.', 'r')
effect('v01993926', 'F·Δ > 0', 'Positive longitudinal displacement of the affected object.')
move('v01968569 v01969216 n00324384 n07445480 a02485488 r00096333 a02490170', 'U·Δ > 0', 'Net rise over the interval or along an oriented extension. A level path fails. Nonspatial uses are omitted.')
move('v01970826 v01985923 n00326440 n07363346 a02486248 r00095320 a02491961', 'U·Δ < 0', 'Net descent over the interval or along an oriented extension. Ground contact is optional. Nonspatial uses are omitted.')
move('a02487108 v01921964 v02037472 r00490410', '∀s < t, h(p(s)) < h(p(t))', 'Strict ascent on a path or slope. A route with a dip can rise overall while failing this stronger model.')
move('a02487414 r00322423', '∀s < t, h(p(s)) > h(p(t))', 'Strict descent on a path or slope. Rest stops are excluded.')
move('v01976841', 'PΔ = 0 ∧ U·Δ < 0 ∧ ∀t, Pp(t) = Pp₀', 'Vertical downward displacement, without modeling gravity or release.', '', 'partial')
effect('v01974062 v01973759', 'U·Δ > 0', 'The lifted object ends higher than it began.')
effect('v01973125', 'U·Δ < 0', 'The lowered object ends below its starting elevation.')
move('v01970348', 'U·v₀ < 0 < U·v₁', 'An apparent celestial direction crosses the local horizon upward. v tracks the center of the body. Refraction is ignored.')
move('v01970646', 'U·v₀ > 0 > U·v₁', 'A celestial direction crosses the ideal horizon downward. Limb size and refraction are omitted.')
move('v01989873', 'h(p₀) ≥ q ∧ h(p₁) < q', 'Cross downward past a flat surface at height q. A sinking ship is represented by one selected point.', 'r')
move('v01990281 v01990694', 'h(p₀) < q ∧ h(p₁) = q', 'Reach a fixed level surface at height q by rising from below.', 'r')
move('n13757249', '‖PΔ‖', 'Horizontal displacement over one designated walking step. Detecting step boundaries requires a gait model.', '', 'partial')
move('n00330160', 'L(p)/T ≥ V', 'The average path speed over physical duration T exceeds or meets contextual threshold V.', 's')
move('v01839690', 'L(p) = q', 'q is the distance covered along the path. A return trip can cover a positive distance with zero net displacement.')
move('r00069164 v01991931', '∀t, d(p(t),K) ≤ ε ∧ σ(p₁) > σ(p₀)', 'Follow a corridor about centerline K. σ gives arc length to the unique nearest point on oriented K. For a row of objects interpolate their ordered positions.', 'rs')
move('r00417787 v02051694 v02049696', 'F·(p₀−q₀) < 0 < F·(p₁−q₁) ∧ ∃t, ‖p(t)−q(t)‖ ≤ ε', 'Progress from behind to ahead, passing within ε of moving or fixed marker q. This excludes passing on a distant parallel street.', 's')
move('r00272951 v01909812 v01912159 v02050132 n00296946', 'u·(p₀−y) ≤ 0 ∧ u·(p₁−y) ≥ a ∧ a > 0', 'Cross an ideal strip of width a measured along its unit normal u from edge point y. A continuous route must visit intervening levels.', 'r')
move('a00760916 r00051848 r00509432', 'p₀ ≠ p₁ ∧ L(p) = ‖Δ‖ ∧ (∀s < t, ‖p(s)−p₀‖ < ‖p(t)−p₀‖)', 'Uninterrupted straight progress. A bent path, retracing or waiting fails, even if the endpoints are unchanged.')
move('a00763013', 'L(p) > ‖Δ‖', 'The path is longer than the chord. A straight out-and-back path also passes.')
move('v01907258 n00350030 n07351612', 'v₀ ≠ v₁', 'Heading or facing direction changes across the turn. Full revolutions ending at the same heading require a shorter window.')
move('v02034511 v01908809 n00346532', 'v₀·u > v₁·u', 'Facing shifts away from the original target direction u. This measures angular change without inferring intent.')
move('r00072201 n07411160 n07447022', 'v₁ = −v₀', 'Opposite final and initial facing or travel directions. A full circle restores the original heading and fails.')
move('v01878949', 'v₁ = −v₀ ∧ T ≤ τ', 'Rapid about-face over a duration T below the contextual limit τ. Figurative reversals are omitted.', 's')
move('r00076193 v01876530 n00327824', '∃a ∈ (0,1), p(a) ≠ p₀ ∧ p₁ = p₀ ∧ L(p) = 2‖p(a)−p₀‖', 'One straight excursion and retracing in full. Swaying and imperfect returns can have less regular paths.')
move('v01878063 v01875684 v01877355', '(F×U)·(p(t)−c) = a sin(2πftT+φ) ∀t, a > 0, fT ≥ 1',
     'Lateral sinusoidal sway around the axis through c with amplitude a and frequency f over duration T. Irregular gait is outside this model.')
move('v01891249', 'p(t) = c + au sin(2πftT+φ) ∀t, a > 0, f ≥ f₀, fT ≥ 2', 'One-axis periodic vibration above frequency cutoff f₀, with amplitude a around c. Irregular shaking can lack a stable period.', 's')
move('v02054989', 'W(A₁,u) > W(A₀,u)', 'The tracked region increases its extent along axis u. This does not establish deliberate unfolding.', 'r', 'partial')
move('v02066304', 'L(p) > ‖Δ‖ ∧ ∃t, d(p(t),[p₀,p₁]) > ε', 'A material detour from a straight route. The intended route could differ from the endpoint chord.', 's', 'partial')
move('r00072649 r00072329 v02102002', '|{C ∈ Π ∣ C ∩ p([0,1]) ≠ ∅}| ≥ k', 'A route visits k or more distinct contextual place cells, k ≥ 2. Directionlessness and purpose are separate readings.', 'rs', 'partial')


regions('v02023396', '∃x, A ∩ B = {x}', 'Exactly one common point. Two paths with a shared stretch fail even if their endpoints differ.')
regions('n14419510', 'd(A,B) ≤ ε ∧ int(A) ∩ int(B) = ∅', 'Physical proximity with a small allowed gap ε. Take ε = 0 for strict touch.', 's')
regions('a01656628', 'A ⊆ int(B)', 'A lies wholly within the interior of a supplied closed envelope B. Mouths and openings require a choice of envelope.')
regions('a01694223', 'S ⊆ A', 'A is the portion reached by covering material on surface S. Uses of incomplete or purely overhead coverage require another model.', '', 'partial')
regions('v02711114', 'A ⊆ B ∧ max{d(p,∂A) ∣ p ∈ ∂B} ≤ ε', 'B is a close envelope enclosing A. Every point on its boundary lies within ε of the object’s boundary. Confinement and figurative darkness are omitted.', 's', 'partial')
regions('v02687916', 'W(A,u) = q', 'A connected region A spans length q along u. Temporal spans are omitted.', '', 'partial')
regions('n13903387', '{x ∈ B ∣ d(x,∂B) ≤ ε}', 'Inner boundary band of thickness ε in a closed region B. Set ε to zero for the boundary alone.', 's')
regions('a00463917', 'x ∈ B ∧ d(x,∂B) ≥ R', 'An inland or interior zone with substantial clearance from the boundary. x can be the indicated origin.', 's')
axes('a02349604', 'h(x) < h(y)', 'The underlying layer has a smaller height in the selected frame.')
axes('a00949548 a00949797', '‖x−c‖ > ‖y−c‖', 'Outer location x compared with inner position y relative to center c. An explicit boundary could license a different comparison.')
axes('a00198757', 'x ≠ y ∧ v₁ = (y−x)/‖y−x‖ ∧ v₂ = −v₁', 'Immediately before the meeting the two front directions align with the line of approach. Actual contact is omitted.', '', 'partial')
move('n07444668', '(∀i,t, Xᵢ(t)−Xᵢ(0) = p(t)−p₀) ∧ p₁ ≠ p₀', 'Pure translation of a body without rotation. Speed may vary as long as all labeled points share a displacement at each time.', 'r')
move('n09387222', 'p([0,1])', 'The image of the trajectory, retaining visited locations but discarding speed and order.')
move('n08507558', 'p₀', 'Spatial beginning of a given trajectory. Nonspatial origins are omitted.', '', 'partial')
move('n08567877', 'p₁', 'End of an intended route p. A traveler can fall short of this site. Intention is an external input.')
move('n08616311', 'p([0,1])', 'The trace of a designated route. Geometry by itself omits the route’s established status.', '', 'partial')
move('r00040882', '∀t, d(p(t),B) > ε', 'Obstacle B stays clear of the specified route p by a margin ε. Other ways of hindering motion are omitted.', 'rs', 'partial')
move('r00245035', '∃t, d(p(t),B) ≤ ε', 'Obstacle B is in the path corridor with clearance ε. Actual interference with progress is omitted.', 'rs', 'partial')
effect('v01206849', '∃a,b ∈ (0,1), 0 < b−a ≤ τ/T ∧ ∀t, (Aₜ ∩ Bₜ ≠ ∅ ⇔ a ≤ t ≤ b)', 'Nonpenetrating bodies touch only for a short interval of duration at most τ within time T.', 'rs')
effect('v00187526', 'A₀ ∩ B = ∅ ∧ A₁ ⊆ B', 'Place an object wholly into cavity B. Partial insertion and nonspatial uses are omitted.', 'r')
effect('n01148614', '∀t, p(t) ∈ B', 'A tracked site stays within the prescribed bounds B.', 'r')


def rotation(ids, formula, note, extra='', level='model'):
    rule(ids, 'Rotation and circuits', formula, note, 'm'+extra, level, math='a')


rotation('a00441781 r00254369', '∀s < t, θ(s) > θ(t)', 'In an oriented picture plane viewed face on, unwrapped angle θ decreases. Turning the clock over reverses the observed sign.', 'k')
rotation('a00442057 r00254059', '∀s < t, θ(s) < θ(t)', 'From the chosen viewing side the continuous unwrapped angle increases, even across the branch cut.', 'k')
rotation('n00342028 v02045043 v02096167 n00345454',
         '(∀i,t, Xᵢ(t) = c + Rᵤ(θ(t))(Xᵢ(0)−c)) ∧ ∃i,t, Xᵢ(t) ≠ Xᵢ(0)',
         'Rigid rotation about the fixed axis through c along u. θ(0) = 0. A complete revolution counts despite identical endpoints.', 'r')
rotation('n00343249 v02046755', '∀t, |θ′(t)| ≥ ΩT ∧ |θ(1)−θ(0)| ≥ 4π', 'A smooth axial spin with at least two turns and minimum angular speed Ω. T is physical duration. A single fast turn may suffice colloquially.', 's')
rotation('v01866192', '‖PΔ‖ > 0 ∧ θ(1) ≠ θ(0)', 'Simultaneous advance and rotation about a transverse body axis. This permits slipping and omits stationary overturning.', '', 'partial')
rotation('v01858910 v02082355 v02044278 r00071741',
         '∀t, ‖p(t)−y‖ = r > 0 ∧ θ(1) ≠ θ(0)', 'Planar path at positive constant radius r about y. Track a rim point for a turning wheel. A circular arc qualifies.')
rotation('v01877620', '∀t, ‖p(t)−y‖ = r > 0 ∧ v₀ ≠ v₁', 'Swing through an arc with different initial and final tangent directions in the chosen plane.')
rotation('r00071601', 'y ∉ p([0,1]) ∧ |θ(1)−θ(0)| ≥ π', 'A planar detour sweeps at least a half turn about obstacle point y. Short bypasses can count in ordinary use. A winding path away from y can pass.', '', 'partial')
CIRCUIT = 'p₀ = p₁ ∧ y ∉ p([0,1]) ∧ |θ(1)−θ(0)| = 2π'
rotation('v01911339 n00295172', CIRCUIT, 'One net winding of a closed planar route about y. A simple circle around a different site fails even with equal path length.')
rotation('v01911232', CIRCUIT, 'A complete planar circuit around y. The formula does not test walking, and ordinary walks can be partial arcs.', '', 'partial')
rotation('v01911526', CIRCUIT, 'One circuit around y in a local plane. Aircraft or ship, navigation and global curvature are omitted.', '', 'partial')
rotation('n07441902 v02043982', CIRCUIT, 'One ideal closed planar orbit about y. The shape need not be circular. Precession, partial observation and unbound trajectories are omitted.')
size('r00071050', 'L(γ)', 'γ traces a closed cross-sectional outline once, without retracing. Use the designated level on a trunk or shoreline on a pond.')
size('r00478730', '2r', 'A circular cross section of radius r is traversed through its center. An off-center chord is shorter.')
effect('n00815320 v01931768', '∀t, p′(t) = ‖p′(t)‖v(t) ∧ ‖p′(t)‖ > 0', 'The positive-speed path follows an externally specified course of unit headings v(t).')
effect('v02045790 v02089984', '∀t, ‖p(t)−c‖ = r > 0 ∧ θ(1) ≠ θ(0)', 'A marker rotates about c in a plane perpendicular to the axis.')
move('n08680888', 'v = p′(t)/‖p′(t)‖', 'Instantaneous unit tangent at a regular point of a path. A stationary point needs a distinct facing axis.')
move('r00096760', '‖p₁−c‖ < ‖p₀−c‖ ∨ N·Δ > 0', 'Choose movement toward a designated center c or northward along N, according to local usage.', 'k')
move('r00095612', '‖p₁−c‖ > ‖p₀−c‖ ∨ N·Δ < 0', 'Choose movement away from center c or southward, according to local usage.', 'k')
move('r00234951', 'v₀ ≠ v₁', 'New direction v₁ differs from a previous or expected direction v₀.')
move('r00226550', '‖x−y‖ > ε', 'Site or goal x lies across a contextual gap from y. The model does not identify which destination the speaker intends.', 's', 'partial')

# These new local constructions do not enter the source-label stream.
def prep(key, word, gloss, formula, note, assumptions='', family='Spatial constructions', level='model'):
    supplement('prep_'+key, word, gloss, data=(family, formula, note, assumptions, level))


prep('in_locative', 'in', 'with the whole figure inside a container or region',
     'A ⊆ B ∧ A ∩ int(B) ≠ ∅', 'Use a closed usable enclosure B, including its inner wall. A resting ball can touch the floor. A point only on the rim fails. A partly immersed spoon calls for a different reading.', 'r')
prep('outside_locative', 'outside', 'beyond the boundary of a closed region',
     'x ∉ B', 'B is closed. Its rim is excluded from this exterior.', 'r')
prep('in_site', 'in', 'located within a geographic or otherwise delimited area',
     'x ∈ B', 'A representative site x can suffice for a town or building. The region B includes its boundary by convention. This does not require every part to be inside.', 'rk')
prep('at_site', 'at', 'coinciding with a site to the local resolution',
     '‖x−y‖ ≤ ε', 'Site y and position x coincide up to location uncertainty ε. A large building can be reduced to one site on a coarse map.', 's')
prep('from_source', 'from', 'leaving a place of origin',
     'p₀ ∈ B ∧ p₁ ∉ B', 'B contains the origin of the indicated leg. Earlier parts of the journey are immaterial.', 'rm')
prep('to_goal', 'to', 'ending a motion at the indicated destination',
     'p₀ ∉ B ∧ p₁ ∈ B', 'Use the completed trip reading. Merely heading toward B is insufficient.', 'rm')
prep('along_path', 'along', 'following the course of a landmark',
     '∀t, d(p(t),K) ≤ ε ∧ σ(p₁) > σ(p₀)', 'Follow a corridor of width 2ε about curve K, oriented in the intended direction. Assume a unique nearest projection to K.', 'rms')
prep('against_contact', 'against', 'in exterior contact with a surface',
     CONTACT, 'Touching closed bodies with disjoint interiors. Leaning, pressure and active opposition are separate issues.', 'r')
prep('above_locative', 'above', 'at a higher elevation than a reference point',
     'U·(x−y) > 0', 'Compare marked points along local up U. Lateral offset is allowed. Two tall objects may overlap in height.')
prep('below_locative', 'below', 'at a lower elevation than a reference point',
     'U·(x−y) < 0', 'Compare marked points along local up U. This is the converse of higher elevation in the same frame. Equal heights fail both tests.')
prep('above_separated', 'above', 'with every part higher than every part of a reference object',
     'min{h(p) ∣ p ∈ A} > max{h(q) ∣ q ∈ B}', 'Completely separated vertical ranges. A raised arm can be above a table even though the whole person fails this test.', 'r')
prep('below_separated', 'below', 'with every part lower than every part of a reference object',
     'max{h(p) ∣ p ∈ A} < min{h(q) ∣ q ∈ B}', 'Completely separated vertical ranges. Projection overlap is optional. Equal extreme heights fail this strict test.', 'r')
prep('under_locative', 'under', 'lower than and at least partly within the vertical projection of something',
     'max{h(p) ∣ p ∈ A} < min{h(q) ∣ q ∈ B} ∧ P(A) ∩ P(B) ≠ ∅',
     'An ideal gap under the overhead part B, such as the tabletop without its legs. Mere lower elevation with no footprint overlap fails. Contact and loose shelter readings require other tests.', 'r')
prep('under_cover', 'under', 'beneath a covering that spans the figure',
     '∀p ∈ A, ∃t ≥ 0, p+tU ∈ B',
     'Each upward ray from A hits covering B. Contact is allowed. For a blanket with holes, exact pointwise coverage can be too strong.', 'r')
prep('around_locative', 'around', 'distributed on all sides of a landmark',
     'y ∈ int(conv(A)) ∧ y ∉ A', 'In plan view, sites A extend to both sides of every line through y. Gaps are allowed. This does not imply a continuous barrier.', 'r')
prep('around_path', 'around', 'following a complete circuit enclosing a landmark',
     CIRCUIT, 'The planar track avoids y and winds once in either direction. A trip out and straight back has zero net winding. Short bypasses use a different construction.', 'm')
prep('around_vicinity', 'around', 'in the vicinity of a site',
     '‖x−y‖ ≤ ε', 'ε is chosen on the scale of the scene. There is no requirement to occupy opposite sides of y.', 's')
prep('around_detour', 'around', 'bypassing an obstacle on the way to the other side',
     'p([0,1]) ∩ B = ∅ ∧ [p₀,p₁] ∩ int(B) ≠ ∅',
     'The direct segment is blocked by the interior of B but the actual route stays clear. A full loop is unnecessary.', 'rm')
prep('over_locative', 'over', 'higher than a landmark with some projected overlap',
     'min{h(p) ∣ p ∈ A} > max{h(q) ∣ q ∈ B} ∧ P(A) ∩ P(B) ≠ ∅',
     'Converse of strict projected under. Contact and covering uses can differ.', 'r')
prep('on_surface', 'on', 'in contact with a surface from above',
     'min{h(p) ∣ p ∈ A} = q ∧ A ∩ S ≠ ∅',
     'The flat horizontal surface S has height q. A point of contact alone does not establish mechanical support. A picture on a wall uses another orientation.', 'r')
prep('through_path', 'through', 'entering and leaving a region along a path',
     'p₀ ∉ B ∧ p₁ ∉ B ∧ ∃t, p(t) ∈ int(B)', 'The path penetrates the region. Grazing a closed boundary fails. Exiting through a different opening is not required in this weak reading.', 'rm')
for key, word, gloss, cid in [
        ('inside_locative','inside','in the strict interior of a region','r00110815'),
        ('beneath_locative','beneath','at a lower level than a landmark','r00080039'),
        ('behind_locative','behind','on the rear side of a landmark','r00221985'),
        ('in_front_of_locative','in front of','on the forward side of a landmark','r00066781'),
        ('beside_locative','beside','next to a landmark on either side','r00250056'),
        ('between_locative','between','on the open segment joining two reference points','r00250898'),
        ('beyond_locative','beyond','on the farther side of a marker as seen from a viewpoint','r00045897'),
        ('near_locative','near','a short spatial distance from a site','a00445169'),
        ('toward_path','toward','moving closer to a goal','v02053941'),
        ('into_path','into','from outside to the interior of a place','v02016523'),
        ('out_of_path','out of','from the interior to the exterior of a place','v02015598'),
        ('across_path','across','from one edge to or past the other edge of a strip','v01912159'),
        ('past_path','past','passing a marker on a route','r00417787')]:
    supplement('prep_'+key, word, gloss, cid)


def records(filename):
    found = {}
    seen = set()
    with open(filename, encoding='utf-8') as stream:
        for line in stream:
            item = json.loads(line)
            cid = item['concept']
            if cid in RULES:
                key = item['label']
                if key in found:
                    raise ValueError('Repeated label '+key)
                found[key] = dict(label=key, **RULES[cid])
                seen.add(cid)
    if missing := RULES.keys()-seen:
        raise ValueError('Missing concepts '+str(sorted(missing)))
    return [found[k] for k in sorted(found)]


def write(filename, rows):
    with open(filename, 'w', encoding='utf-8', newline='\n') as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, sort_keys=True), file=stream)


if __name__ == '__main__':
    source, output = sys.argv[1:]
    if source == '--supplement':
        write(output, [EXTRA[key] for key in sorted(EXTRA)])
    else:
        write(output, records(source))
