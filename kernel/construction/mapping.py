"""Hand-authored sense map. Multiple labels share a construction only when the stated gloss permits it."""
from kernel import parse
models={}
def put(labels,basis,category,code,note,*anchors):
    from sorts import check
    for label in labels.split():
        if label in models:raise ValueError(label)
        formula,requires=parse(code,anchors)
        check(code,anchors)
        assert basis not in ('primitive','derived') or not anchors
        assert basis!='anchored' or anchors
        models[label]=dict(status={'primitive':'exact','derived':'exact','anchored':'conditional','partial':'partial'}[basis],
            formula=formula,requires=requires,anchors=list(anchors),reason=note,review='formula',category=category,syntax=code,basis=basis)

def e(label,code,note,b='derived'):put(label,b,category,code,note)
def c(labels,code,note,*anchors):put(labels,'anchored',category,code,note,*anchors)
def p(labels,code,note,*anchors):put(labels,'partial',category,code,note,*anchors)

category='Logic and identity'
e('same_s3','x:U y:U | x==y','Direct interpretation by identity. This charges equality as a primitive and makes no reduction to simpler terms.','primitive')
e('be_s2','x:U P:Pred | P(x)','The copula applies the supplied predicate to its subject. Predication itself is a charged primitive. This covers the predicative use only.','primitive')
e('predicate_s1','a:Clause P:Pred | EX(x,U,a==atom(x,P))','Extracts the second slot of a subject–predicate clause. The clause constructor records a predication even when its truth value is false.')
e('contrary_s3','p:Prop q:Prop | ALL(w,W,not (p(w) and q(w))) and EX(v,W,not p(v) and not q(v))','No common valuation makes both true. At least one makes both false. Possibility ranges over the shared space of admissible valuations.')
p('contradictory_s1','p:Prop q:Prop | ALL(w,W,iff(p(w),not q(w)))','Conventional contradictories partition the valuations. The gloss uses “or”, which read literally permits a weaker condition. This candidate adopts the stronger reading.')
p('negation_s1','p:Prop q:Prop | ALL(w,W,iff(q(w),not p(w)))','Models denial by truth reversal only. A refusal as a speech act has additional content.')
p('not_s1','p:B | not p','Truth reversal models propositional scope. Word and phrase negation also requires a syntactic analysis and an interpretation of scope.')
c('other_s1','x:U | x not in D','Excludes all the salient referents, including implied ones. Resolving the discourse is external.','D:S — items previously mentioned or implied in the discourse')
c('property_s2','P:Pred A:S | Essential(P,A) and ALL(x,A,P(x))','Checks that every member has the attribute. Being basic or essential requires a separate judgement.','Essential:Pred>S>B — attribute qualifies as basic or essential to the class')
p('valid_s1','p:Prop | ALL(w,W,p(w))','Logical validity of a proposition in a model space only. Legal force and general evidential grounding are outside this test.')
p('quantifier_s1','q:Quant | ALL(P,Pred,iff(q(P),ALL(x,U,P(x)))) or ALL(V,Pred,iff(q(V),EX(y,U,V(y)))) or ALL(H,Pred,iff(q(H),not EX(z,U,H(z))))','Tests whether q behaves like all, some or no. Does not identify binding words in a language or other possible quantifiers.')
category='Numbers and operations'
e('rational_number_s1','x:R | EX(a,Z,EX(b,Z,b!=0 and b*x==a))','Integer ratios with a nonzero denominator, including every integer by taking denominator one.')
e('real_number_s1','C:QS | EX(u,C,u==u) and EX(v,Q,v not in C) and ALL(x,C,ALL(y,Q,imp(y<x,y in C)) and EX(z,C,x<z))','Dedekind representation. A nonempty proper lower set of rationals without a greatest element represents exactly one real. Rational endpoints and irrational cuts both qualify.')
e('difference_s5','m:R s:R d:R | d+s==m','d is the unique result that restores the minuend m upon adding the subtrahend s.')
e('reciprocal_s2','x:R y:R | x*y==1','The product constraint defines y uniquely whenever x is nonzero and admits no reciprocal for zero.')
e('division_s11','a:R b:R q:R | b!=0 and b*q==a','The quotient q solves the inverse multiplication equation. The divisor must be nonzero, including when the dividend is zero.')
e('multiplication_s3','a:R b:R z:R | (b==0 and z==0) or (b!=0 and z/b==a)','Product as the inverse of division in the second argument, with the zero case supplied separately. Division is charged as arithmetic.')
for label,op,pos,desc in [('augend_s1','plus','x,y','first operand of an addition'),('multiplier_s1','times','y,x','second operand of a multiplication'),('subtrahend_s1','minus','y,x','second operand of a subtraction')]:
    e(label,'a:Expr x:R | EX(y,R,a=='+op+'('+pos+'))','x occupies the '+desc+'. Quoted arithmetic syntax preserves the operand order even when the operation is commutative.')
e('parity_s2','a:Z b:Z | EX(k,Z,a-b==2*k)','The relation tests sameness of parity by an even difference. Its complement on integer pairs gives opposite parity, also for negative inputs.')
e('fixed_s1','f:Val | ALL(i,U,ALL(j,U,f(i)==f(j)))','A numerical value indexed by all admissible cases is constant precisely when every pair of values agrees. U is nonempty.')
e('fourth_s1','i:Seq | size(KEEP(j,Seq,j<i))==3','Seq ranges over positions in a finite or countably infinite sequence. Exactly three positions precede the fourth, even when entries repeat.')
p('number_s1','A:S n:Z | n==size(A)','Cardinality of a finite collection captures definite counts. The wording also permits indefinite quantities.')
p('mantissa_s1','x:R m:R | x>0 and m==log(x)-floor(log(x))','Common-log fractional part. At exact powers of ten it is zero, which the word “positive” may exclude. The numerical example uses rounded input.')
p('order_of_magnitude_s2 magnitude_s2','a:R b:R | a>0 and b>0 and abs(log(a/b))<1','Symmetric factor-of-ten comparison only. The gloss leaves open how to round a ratio to an integral number of orders.')
p('parity_s3','n:Z b:Z t:Z | n>=0 and (b==0 or b==1) and (t==0 or t==1) and EX(k,Z,n+b==2*k+t)','n counts original ones. b is the extra bit, t the target parity. This gives the encoding rule alone, without a transmission or error detection procedure.')
category='Functions and calculus'
e('function_s1','G:Rel A:S D:S | sub(G,cart(A,D)) and ALL(x,A,ONE(y,D,G(x,y))) and ALL(z,D,EX(u,A,G(u,z)))','G is a graph with domain A. It has exactly one output per input. D denotes the actual range here, so every element of D occurs. If read as a codomain, the final clause would be omitted.')
e('differentiation_s2','f:Fun g:Fun | ALL(x,J,LIM(h,0,(f(x+h)-f(x))/h)==g(x))','Operator graph on a common open real interval J. g is the derivative output of f. A missing or infinite limit makes the test fail.')
e('integral_s1','f:Fun F:Fun | ALL(x,J,LIM(h,0,(F(x+h)-F(x))/h)==f(x))','Indefinite integral as specified by the gloss. F is any antiderivative on an open real interval J, allowing the full family of additive constants.')
p('correlation_s2 correlation_coefficient_s1','r:R | -1<=r and r<=1','Necessary range only. Co-variation and the choice of statistic are missing. Assuming a particular estimator would narrow the gloss.')
category='Geometry'
e('straight_line_s1','L:Shape | EX(a,E,EX(v,E,norm(v)>0 and ALL(x,E,iff(x in L,EX(t,R,x==a+t*v)))))','The full affine trace in a nonzero direction has constant velocity and zero curvature. A point, ray or finite segment does not qualify.')
e('point_s1','A:Shape | ONE(x,E,x in A)','In a point-set model a geometric element with a location and no extent is a singleton. The empty set has no location.')
e('right_angle_s1','o:E a:E b:E | a!=o and b!=o and dot(a-o,b-o)==0','The common vertex o and two distinct-from-vertex points specify intersecting directions. Zero inner product of nonzero directions is equivalent to a quarter turn.')
e('parallel_s7','A:Shape D:Shape | EX(u,A,u==u) and EX(v,D,v==v) and EX(r,R,r>0 and ALL(x,A,dist(x,D)==r) and ALL(y,D,dist(y,A)==r))','Two nonempty loci have the same positive point-to-other-set distance everywhere in both directions. The condition also admits concentric circles of different radii.')
e('circular_s2','C:Plan | EX(o,E2,EX(r,R,r>0 and ALL(x,E2,iff(x in C,dist(x,o)==r))))','Ideal planar outline represented by the entire circle of positive radius. The input is the outline itself, so a circular disk is tested by its rim.')
p('cylindrical_s1','A:Solid r:R h:R | r>0 and h>0 and ALL(x,R,ALL(y,R,ALL(z,R,iff(vec(x,y,z) in A,x*x+y*y<=r*r and 0<=z and z<=h))))','A solid right circular cylinder in aligned coordinates. Other cross-sections, hollow surfaces and oblique cylinders require different conditions.')
p('toroidal_s1','A:Solid r:R a:R | a>r and r>0 and ALL(x,R,ALL(y,R,ALL(z,R,iff(vec(x,y,z) in A,((x*x+y*y)**0.5-a)**2+z*z<=r*r))))','Aligned solid ring torus only. The broader relational sense and noncircular profiles are omitted.')
p('angle_s1','o:E a:E b:E c:R | a!=o and b!=o and c==dot(a-o,b-o)/(norm(a-o)*norm(b-o))','Produces a cosine for two intersecting directed rays. This leaves line and plane conventions and angular units unresolved.')
p('frustum_s1','A:Solid r:R s:R h:R | r>s and s>0 and h>0 and ALL(x,R,ALL(y,R,ALL(z,R,iff(vec(x,y,z) in A,0<=z and z<=h and x*x+y*y<=(r+(s-r)*z/h)**2))))','Models the right circular conical case in aligned coordinates. Oblique cones and pyramids remain open.')
p('surface_s2','A:Solid D:Solid | D==edge(A)','Topological boundary alone does not ensure two-dimensionality or exclude internal cavities.')
p('area_s6','a:R b:R v:R | a>0 and b>0 and v==a*b','Rectangular area for side lengths a and b. Arbitrary bounded surfaces require a measure and domain.')
p('dimension_s1','A:Shape v:E s:R | norm(v)==1 and s==sup(KEEP(t,R,EX(x,A,t==dot(x,v))))-inf(KEEP(u,R,EX(y,A,u==dot(y,v))))','Projected width of a nonempty bounded Euclidean set. The more general choice of extent and object representation is external.')
p('length_s1','a:E b:E s:R | s==dist(a,b)','End-to-end distance only. The longest dimension and the measurement of objects with curved axes are unresolved.')
p('center_s1','x:E a:E b:E | 2*x==a+b','Exact midpoint of a segment only. The gloss allows approximate central areas in much more general regions.')
category='Measures and conversions'
def unit(labels,body,note,*refs,part=False):
    (p if part else c)(labels,'u:R | '+body,note,*(k+':R — '+v for k,v in (h.split('=',1) for h in refs)))
unit('are_s1','u==100*m**2','One unit of surface area in a coherent measurement system.','m=length of one metre')
unit('cubic_centimeter_s1','1000*u==L','Volume conversion within the metric system.','L=volume of one metric litre')
unit('foot_s2','u==12*inch and 3*u==yd','Both length conversions must agree. The second reference must be supplied independently if the yard row is also used.','inch=length of one inch','yd=length of one yard')
unit('yard_s1','u==3*ft and u==91.44*cm','Converts length but leaves the historical stride convention unmodelled.','ft=length of one foot','cm=length of one centimetre',part=True)
unit('ounce_s1','u==480*gr and 12*u==lb','Both equalities use the apothecary system throughout.','gr=weight of one apothecary grain','lb=weight of one apothecary pound')
unit('ounce_s2','16*u==lb and u==16*dr','Two weight identities. The decimal gram figure in the gloss may be rounded and is left out.','lb=weight of one avoirdupois pound','dr=weight of one avoirdupois dram',part=True)
unit('grain_s6','7000*u==lb and u==tg','The pound and troy-grain anchors set the weight. Decimal milligrams may be rounded.','lb=weight of one avoirdupois pound','tg=weight of one troy grain',part=True)
unit('fluid_dram_s1','u==60*mn','Imperial volume conversion only. The decimal cubic centimetre conversion may be rounded.','mn=volume of one British imperial minim for liquid or dry measure',part=True)
unit('pint_s1','u==4*gi','Imperial volume identity. The decimal cubic centimetre figure is left out as potentially rounded.','gi=volume of one imperial gill for liquid or dry measure',part=True)
unit('pint_s2','2*u==qt','US dry measure. The decimal cubic inch conversion may be rounded.','qt=volume of one US dry quart',part=True)
unit('pint_s3','u==16*fl and 2*u==qt','Both identities use US liquid volumes.','fl=volume of one US fluid ounce','qt=volume of one US liquid quart')
unit('quart_s1','u==32*fl and 4*u==gal','Both identities use US liquid volumes.','fl=volume of one US fluid ounce','gal=volume of one US liquid gallon')
unit('hertz_s1','u*s==1','Frequency as cycles per unit time. The anchor fixes the cycle period.','s=duration of one second')
unit('gilbert_s1','u==0.7958*At','Literal conversion at the stated precision. The implied accuracy of the decimal constant is unspecified.','At=magnetomotive force of one ampere-turn',part=True)
unit('gray_s5','u*kg==J and u==100*rad','Absorbed-dose identities in SI and the rad scale.','J=one joule of absorbed ionizing radiation energy','kg=one SI kilogram of absorbing matter','rad=absorbed dose of one rad')
unit('maxwell_s1','u==G*cm**2','Uniform normal magnetic field over the stated area.','G=normal magnetic flux density of one gauss in cgs','cm=length of one centimetre in cgs')
unit('ohm_s1','u*A==V','Resistance under the stated potential and current on the conductor.','V=one volt between the two points','A=one ampere of resulting current through the conductor')
unit('volt_s1','u*A==Watt and u==Ohm*A','Power and resistance constraints for the same conducting path, in coherent electrical units.','Watt=one watt dissipated between the points','A=one ampere of conductor current','Ohm=one ohm between the points')
unit('phot_s1','u*cm**2==lm','Uses the first illuminance equality alone. The lux conversion warrants separate checking before combining the two.','lm=luminous flux of one lumen','cm=length of one centimetre',part=True)
for label,scale,unitname,kind in [('kilogram_s1',1000,'gram','mass'),('second_s1',60,'minute','time')]:
    c(label,'u:R | '+('u==1000*gram' if scale==1000 else '60*u==minute')+' and Base(u)','Checks the numerical ratio and the externally specified SI status separately.',unitname+':R — one '+unitname+' in the common '+kind+' scale','Base:R>B — designated SI base unit of '+kind)
p('ream_s2','u:Z | (u==480 or u==500) and u==20*q','Sheet count in either paper convention. The appropriate quire size must be supplied. The two possible values are left unresolved.','q:Z — sheets per quire in the selected paper convention')
p('avoirdupois_s1','u:R | u==16*oz and u==7000*gr','Weight of the reference pound. This does not describe the rest of the system.','oz:R — weight of the system’s ounce','gr:R — weight of a grain')
p('semester_hour_s1','u:R | u==weeks*h','Total scheduled time only. The weekly distribution and academic credit policy are outside the formula.','weeks:R — number of instructional weeks in one semester','h:R — duration of one hour')
category='Monetary scales'
for label,desc in [
 ('fils_s1','one Yemeni rial'), ('haler_s1','one Slovak koruna'),
 ('penni_s1','one Finnish markka in the former Finnish currency system'),
 ('pfennig_s1','one Deutsche Mark in the former German currency system'),
 ('tanga_s1','one Tajikistani ruble'), ('tiyin_s1','one Uzbek som'),
 ('sente_s1','one Lesotho loti')]:
    unit(label,'100*u==major','A denomination on the named currency scale. No present legal status is inferred.','major='+desc)
c('pound_s2','u:R | u==100*pence and Base(u)','The geographic currency system fixes both the penny and the basic-unit convention.','pence:R — value of one penny in the stated British monetary system','Base:R>B — basic monetary denomination in Great Britain and Northern Ireland')
for label,opts in [('sen_s1','Japan/yen, Indonesia/rupiah or Cambodia/riel'),('ore_s2','Denmark, Norway or Sweden with the corresponding krona as named in the gloss')]:
    c(label,'u:R k:U | k in K and 100*u==major(k)','Select exactly one national currency system k. The scales are independent.','K:S — currency systems of '+opts,'major:Val — value of one corresponding major denomination in its local units')
category='Physical quantities'
p('bmi_s1','x:U b:R | H(x)>0 and b==k*M(x)/(H(x)**2)','The source lacks the numerical multiplier. k stays unresolved. Reported thresholds are left in the unchanged text.','M:Val — weight in pounds','H:Val — height in inches','k:R — omitted scale multiplier')
p('ph_s1','x:U a:R | C(x)>0 and a==log(1/C(x))','Base-ten reading of the concentration formula only. Scale bounds and classification labels are omitted.','C:Val — positive hydrogen-ion concentration in the stated gram atoms per litre')
p('pressure_s1','x:U v:R | A(x)>0 and v==F(x)/A(x)','Average normal force per area only. Unit conventions and variable local pressure are outside the model.','F:Val — total applied normal force','A:Val — area of the corresponding surface')
p('resolution_s7','x:U r:R | A(x)>0 and r==N(x)/A(x)','Pixel density as given. The claim about picture quality needs independent support.','N:Val — display pixel count','A:Val — display area in square inches')
p('electric_potential_s1','x:U y:U d:R | d==Q(x)-Q(y)','Literal charge difference only. The gloss gives no mapping from a charge difference to volts.','Q:Val — electric charge at a circuit point')
c('baryon_number_s1','x:U n:Z | n==Bary(x)-Anti(x) and ALL(a,U,ALL(b,U,imp(Step(a,b),Bary(a)-Anti(a)==Bary(b)-Anti(b))))','Compute the difference on a structure and require conservation across every admissible interaction. The interaction domain and particle counts remain empirical.','Bary:U>Z — baryon count in a subatomic structure','Anti:U>Z — antibaryon count in that structure','Step:Rel — before and after states of particle interactions')
p('negative_charge_s1','x:U | N(x)>Neutral(x)','Electron surplus only. A comparison of electric potentials requires a reference and physical setup.','N:Val — actual electron count','Neutral:Val — electron count for neutral matter of the same composition')
p('tritium_s1','x:U | mass(x)==3*H','Literal mass-ratio approximation only. Identity as a radioactive hydrogen isotope is not established.','mass:Val — atomic mass','H:R — atomic mass of ordinary hydrogen')
p('lanthanide_series_s1','x:U | 57<=Znum(x) and Znum(x)<=71','Atomic-number interval only. The qualitative similarity and rare-earth descriptions are omitted.','Znum:U>Z — atomic number of a chemical element')
p('speed_s2','n:R t:R v:R | t>0 and v==n/t','Average rate only. A measure of what happens, time scale and a standard for rapidity remain open.')
category='Calendar and time'
for label,left,right in [('march_s1','February','April'),('april_s1','March','May'),('june_s1','May','July'),('august_s1','July','September'),('october_s1','September','November')]:
    c(label,'m:U | Next(lo,m) and Next(m,hi)','Immediate neighbours in a cyclic calendar. Both named months are externally supplied, including when other entries mention them.','Next:Rel — cyclic immediate successor relation on calendar months, earlier argument first','lo:U — '+left+' in this calendar','hi:U — '+right+' in this calendar')
c('yesterday_s1','d:U | d in Days and index(d)+1==index(today)','The day index increases by one per local calendar day. No fixed duration in seconds is assumed.','Days:S — local calendar days','index:U>Z — consecutive day ordinal in this calendar','today:U — local day of utterance')
c('week_s3','D:S | EX(a,D,Sun(a) and ALL(d,U,iff(d in D,d in Days and index(a)<=index(d) and index(d)<index(a)+7)))','Requires a complete sequence of local calendar days with dense integer numbering. Sunday begins the range explicitly.','Sun:Pred — Sunday in the selected calendar','Days:S — local calendar days','index:U>Z — bijection from calendar days to consecutive integer day ordinals')
p('saturday_s1','d:U | weekday(d)==7','Captures the ordinal in a Sunday-first seven-day week. Religious observance is omitted.','weekday:U>Z — day of week numbered from Sunday as one')
c('day_s1','a:U b:U t:R | a in T and b in T and phase(b)-phase(a)==1 and t==time(b)-time(a)','One full turn on a strictly increasing, unwrapped rotation scale. The external reference frame matters.','T:S — instants in the observation period','phase:Val — unwrapped axial rotation of Earth in turns against a fixed reference','time:Val — increasing physical time coordinate of an instant')
c('later_s3','x:U | event(x) and time(x)>ref','Compares the time of occurrence with the supplied reference.','event:Pred — happening in the temporal comparison','time:Val — time of occurrence on one scale','ref:R — reference time on that scale')
c('precede_s1','x:U y:U | time(x)<time(y)','Both items must have assigned dates on the same chronology.','time:Val — time assigned to a dated item in the context')
c('past_s4','x:U | end(x)<now','The final relevant instant falls strictly before the present. For an instantaneous event the end is its occurrence.','end:Val — final instant of occurrence or currency','now:R — present reference time')
c('interval_s1','a:U b:U t:R | a in T and b in T and time(a)<time(b) and t==time(b)-time(a)','Duration t between distinct ordered instants in a linear time model.','T:S — instants of time','time:Val — increasing duration-calibrated time coordinate')
p('point_in_time_s1','A:S | sub(A,T) and ONE(t,A,t==t)','Singleton time support. The external time domain already supplies its instants, so this is a representation only.','T:S — instants on the time axis')
p('present_s17','x:U | start(x)<=now and now<=end(x)','Current occurrence or existence in a closed interval. The separate sense of being under consideration is omitted.','start:Val — initial time','end:Val — final time','now:R — present reference time')
p('early_s1','x:U | time(x)<expected(x)','The before-expectation branch only. Nearness to the beginning of a period remains unspecified.','time:Val — observed occurrence time','expected:Val — usual or expected occurrence time')
p('middle_ages_s1','t:R | ancient<t and t<renaiss','Open interval for a periodization. Geographic scope and the treatment of boundary years vary.','ancient:R — selected end of classical antiquity','renaiss:R — selected beginning of the Italian Renaissance')
category='Comparison and order'
c('less_s1','x:U y:U | amount(x)<amount(y)','Compares values of the same amount or degree. The measure and any mass-noun interpretation are supplied by context.','amount:Val — relevant amount or degree on a shared increasing scale')
c('large_s2','x:U | measure(x)>avg','Comparison to an externally chosen average on one of the stated scales.','measure:Val — relevant size, count, quantity, magnitude or extent','avg:R — average of the reference population on this scale')
c('little_s2 small_s3','x:U | measure(x)<=low or measure(x)<avg','Allows a contextually limited amount as well as one below average.','measure:Val — relevant count, quantity, magnitude or extent','low:R — inclusive upper limit for a limited amount','avg:R — reference average on this scale')
c('too_s1','x:U | degree(x)>limit','The selected norm or standard is context dependent.','degree:Val — relevant degree on a common scale','limit:R — applicable maximum normal or proper degree')
c('farther_s4','x:U y:U | distance(x)>distance(y)','Both distances use a common origin in either time or space. The usage frequency note is linguistic commentary.','distance:Val — spatial or temporal distance from the reference point')
c('furthest_s2','x:U | x in A and ALL(y,A,level(y)<=level(x))','Maximum on the relevant scale. Ties are possible. The usage frequency note is linguistic commentary.','A:S — comparable alternatives','level:Val — contextual degree, extent or stage of advancement')
c('topmost_s1','x:U | x in A and ALL(y,A,gap(x)<=gap(y))','Minimum distance, including zero at the top.','A:S — contextual alternatives','gap:Val — nonnegative distance from the relevant top')
c('best_s5','x:U | x in A and ALL(y,A,size(good(y))<=size(good(x)))','Takes “most” as a count of distinct positive qualities among alternatives, permitting ties.','A:S — comparison group','good:U>S — finite set of positive qualities assigned to each candidate')
c('uniform_s3','A:S | EX(x,A,x==x) and ALL(y,A,ALL(z,A,form(y)==form(z)))','Nonempty collection of occurrences with the same salient form or character throughout.','form:Map — selected form or character of each occurrence')
c('unvarying_s1','x:U | ALL(i,C,ALL(j,C,nature(x,i)==nature(x,j)))','Compares the same item across a nonempty collection of cases.','C:S — nonempty set of relevant cases or times','nature:U>U>U — relevant character of an item in a case')
c('stay_s6 remain_s1','x:U | ALL(i,T,state(x,i)==state(x,t))','The period must include the reference instant and later times. The supplied state description fixes which changes count.','T:S — full nondegenerate period under comparison','t:U — first instant of that period','state:U>U>U — relevant state of an item at an instant')
c('average_s7','x:U | abs(value(x)-normref)<=eps','Approximates the selected reference value within an agreed tolerance.','value:Val — measured attribute','normref:R — applicable statistical norm, mean or expectation','eps:R — nonnegative contextual tolerance')
p('about_s2','x:R y:R | abs(x-y)<=eps','Closeness only. Imprecision of a report is different from the actual error.','eps:R — positive contextual tolerance')
p('near_s8 close_s21','x:U y:U | distance(x,y)<=eps','A threshold model for a pair. The appropriate metric, grouping interpretation and scale vary by use.','distance:U>U>R — relevant distance','eps:R — nonnegative nearness threshold')
p('same_s4 similar_s1','x:U y:U | distance(x,y)<=eps','Models graded similarity only in domains admitting the selected distance. Resemblance can also depend on structural correspondence.','distance:U>U>R — distance in the selected feature space','eps:R — acceptable difference')
p('equilibrium_s3','A:S | ALL(x,A,ALL(y,A,share(x)==share(y)))','Equal allocation among recipients. Other readings of “distribution” may require equality of distributions instead.','share:Val — nonnegative share received in an allocation')
p('unsymmetrical_s2','x:U | EX(i,D,EX(j,D,measure(x,i)!=measure(x,j)))','Unequal measurements branch only. Equality of dimensions would not imply symmetrical parts.','D:S — comparable dimensions','measure:U>U>R — measured value of an item along a dimension')
category='Rank and succession'
rank='rank:Val — strictly increasing score of the rank held in the selected hierarchy'
for label,scope,lo,hi in [
 ('admiral_s1','supreme commanders of fleets','vice admiral','fleet admiral'),
 ('vice_admiral_s1','admirals','rear admiral','full admiral'),
 ('lieutenant_colonel_s1','commissioned officers in the US Army, Air Force or Marines','major','colonel'),
 ('lieutenant_commander_s1','commissioned naval officers in the stated Navy','lieutenant','commander'),
 ('lieutenant_s4','US Navy or US Coast Guard officers holding commissioned rank','lieutenant junior grade','lieutenant commander'),
 ('major-general_s1','general officers','brigadier general','lieutenant general'),
 ('viscount_s2','British peers','baron','earl'),
 ('squadron_s2','air force units','flight','group')]:
    squad=label=='squadron_s2'
    c(label,'x:U | x in Pool and lo<rank(x) and rank(x)<hi','Open interval in the hierarchy specified by the wording. The selected ranking must distinguish the two reference levels.','Pool:S — '+scope,'rank:Val — size level in the air force hierarchy' if squad else rank,'lo:R — level of '+lo,'hi:R — level of '+hi)
c('general_officer_s1','x:U | x in Pool and rank(x)>level','Strict comparison in the specified service hierarchy.','Pool:S — officers in the Army, Air Force or Marines',rank,'level:R — level of colonel')
c('successor_s1','x:U y:U | x in People and y in People and before(y,x) and not EX(z,People,before(y,z) and before(z,x))','x immediately follows y in a strict total order of people.','People:S — people in the succession','before:Rel — strict order in this succession')
c('predecessor_s1','x:U | x in People and time(x)<time(you)','Earlier in the relevant succession. The gloss does not explicitly require immediacy.','People:S — people in the relevant succession','time:Val — time of occupying the relevant position','you:U — addressee in the same succession')
c('trump_s2','x:U | x in Suits and ALL(y,Suits,imp(y!=x,above(x,y)))','Strict maximum of the declared suit ranking for a given hand.','Suits:S — suits in play','above:Rel — declared higher rank for the duration of the hand')
category='Language and word forms'
spell='spell:Map — spelling of a word in a specified language and orthography'
sound='sound:Map — pronunciation of a word in a specified speech variety'
sense='sense:Map — contextual lexical meaning of a word'
words='Words:S — lexical items in the language under comparison'
for label,rule,refs in [
 ('heteronym_s1','spell(x)==spell(y) and sound(x)!=sound(y)',[spell,sound]),
 ('homograph_s1','spell(x)==spell(y) and sense(x)!=sense(y)',[spell,sense]),
 ('homophone_s1','sound(x)==sound(y) and (sense(x)!=sense(y) or spell(x)!=spell(y))',[sound,sense,spell]),
 ('homonym_s1','(spell(x)==spell(y) or sound(x)==sound(y)) and sense(x)!=sense(y)',[spell,sound,sense])]:
    c(label,'x:U y:U | x in Words and y in Words and '+rule,'A relation between lexical items with one selected value per feature. Variation requires a choice of readings before evaluation.',words,*refs)
c('antonym_s1','x:U y:U | x in Words and y in Words and opposite(sense(x),sense(y))','Opposition applies to the selected meanings. It is assumed symmetric.',words,sense,'opposite:Rel — symmetric opposition relation between meanings')
c('given_name_s1','x:U | x in Names and pos(x)<pos(surname)','An ordered personal name in the convention described by the source.','Names:S — name components of the same person','pos:U>Z — position in the stated name order','surname:U — surname in that name')
c('small_s8','x:U | x in Letters and lower(x)==x and upper(x)!=x','Fixed by lowercasing and changed by uppercasing in a two-case script.','Letters:S — cased letters with paired forms in the chosen script','lower:Map — lowercase normalization in that script','upper:Map — uppercase normalization in that script')
category='Family relations'
parent='parent:Rel — immediate biological parent relation, parent first'
people='People:S — people in the family domain'
c('progenitor_s1','x:U y:U | closure(parent,x,y)','One or more parent-to-child steps in the direct line, excluding collateral relatives.',parent)
c('family_s4','A:S | sub(A,People) and size(A)>=2 and EX(a,People,ALL(x,A,closure(parent,a,x)))','A group of at least two people with a strict common ancestor. Uses the descent sense only.',people,parent)
c('offspring_s1','A:S y:U | y in People and ALL(x,U,iff(x in A,parent(y,x)))','All immediate descendants of the given person. Only single edges count.',people,parent)
p('father_s1','x:U y:U | male(x) and parent(x,y)','Male parent relation. The term of address and nonbiological uses remain unmodelled.','male:Pred — male individual',parent)
p('mother_s1','x:U | woman(x) and EX(y,U,birth(x,y))','Birth-based reading. The term of address remains unmodelled.','woman:Pred — woman','birth:Rel — first argument gave birth to the second')
c('uncle_s1','x:U y:U | EX(z,U,parent(z,y) and brother(x,z)) or EX(a,U,aunt(a,y) and husband(x,a))','Union of the parent’s brother and the aunt’s husband paths under the named kinship conventions.','parent:Rel — father or mother of another person','brother:Rel — brother of another person','aunt:Rel — aunt of another person','husband:Rel — husband of another person')
c('relationship_s4','x:U y:U | blood(x,y) or marriage(x,y) or adoption(x,y)','Combines three externally supplied connection relations. Each must include any indirect ties intended by its convention.','blood:Rel — consanguineous connection','marriage:Rel — connection through marriage','adoption:Rel — connection through adoption')
category='Parts and participation'
c('whole_s1','x:U A:S | ALL(y,U,iff(y in A,part(y,x)))','The representation A contains all and only the components of x, with the part relation fixed externally.','part:Rel — component of an object, component first')
p('whole_s3','x:U A:S | ALL(y,U,imp(part(y,x),y in A))','No missing components. Unity, undivided amounts and full duration require additional structure.','part:Rel — component of an object, component first')
p('part_s1','A:S D:S | sub(A,D) and A!=D and EX(x,A,x==x)','Proper nonempty subset model only. Component relations are not generally subset inclusion.')
p('undivided_s4','A:S | size(A)==1','Represents one block of a partition by a one-element family. A mapping to parts or shares is required.')
p('subtraction_s2','A:S D:S C:S | sub(D,A) and C==diff(A,D)','Removal of a subset from a set gives the remainder. An act of taking away needs an event interpretation.')
c('tetramerous_s1','x:U | size(parts(x))==4 and ALL(y,parts(x),ALL(z,parts(x),similar(y,z)))','Requires four distinct parts and pairwise similarity under a reflexive similarity relation.','parts:U>S — relevant constituent parts of the object','similar:Rel — reflexive symmetric resemblance relation on these parts')
c('member_s1','x:U g:U | person(x) and group(g) and x in roster(g)','Checks participation as a constituent of a particular social group. Joining and active participation are typical qualifications in the gloss.','person:Pred — person','group:Pred — social group','roster:U>S — people constituting a given group')
c('share_s6','x:U y:U | EX(z,U,has(x,z) and has(y,z))','At least one common possession, property or other relevant object. The intended relation is supplied by context.','has:Rel — relation of having in the selected sense')
category='Accounts and quantities'
c('profit_s1','t:U p:R | revenue(t)>outlay(t) and p==revenue(t)-outlay(t)','Literal positive excess over like-period costs. Zero profit and losses are outside this reading.','revenue:Val — revenue for a reporting period','outlay:Val — same-period costs including depreciation and other non-cash expenses')
c('fixed_charge_s1','x:U | periodic(x) and ALL(i,V,ALL(j,V,charge(x,i)==charge(x,j)))','Independence from business volume, with other conditions held fixed.','periodic:Pred — periodic business charge','V:S — admissible business volumes','charge:U>U>R — amount charged at a specified volume')
category='Representation and inference'
e('floating-point_representation_system_s1','r:Z m:Z p:Z e:Z x:R | r>=2 and p>0 and abs(m)<r**p and x==(m/(r**p))*(r**e)','Radix r, signed integer significand digits m with width p, and signed exponent e. The point begins before those p digits, then shifts by e places. The example has r=10, m=12, p=2, e=−2. No hardware encoding or normalization is assumed.')
p('conclusion_s5','p:Prop q:Prop c:Prop | ALL(w,W,imp(p(w) and q(w),c(w)))','Deductive consequence from two premises as in the example. Semantic entailment does not establish that someone actually reached this conclusion.')
p('prove_s4','p:Prop q:Prop | ALL(w,W,imp(p(w),q(w)))','Semantic consequence of p is only a proxy for formal derivability. Neither a proof calculus nor a derivation is specified.')
p('true_statement_s1','p:Prop | p(actual)','Truth at a designated valuation. The wording is circular and does not provide a truth test or a mapping from utterances to propositions.','actual:W — selected actual valuation')
p('abstraction_s6','A:S P:Pred | ALL(x,A,P(x))','A feature common to all the examples. Extracting a concept and deciding which features matter are outside this condition.')
c('form_s2 kind_s1','A:S | EX(x,A,x==x) and EX(P,Pred,salient(P) and ALL(y,U,iff(y in A,P(y))))','Defines a nonempty category by a shared distinguishing feature. Admissibility must be specified externally to exclude arbitrary features.','salient:Pred>B — admissible distinguishing characteristic or quality within the chosen domain')
c('substitution_class_s1','A:S s:U | s in Slots and ALL(x,U,iff(x in A,fits(x,s)))','The class includes exactly the acceptable substitutions in one fixed sentence slot. The applicable grammar determines acceptability.','Slots:S — slots in grammatical sentence frames','fits:Rel — substituting the item in the slot gives a grammatical sentence')
p('classification_s1','A:S B:S f:Map | ALL(x,A,f(x) in B)','Assignment to a class per input. It omits the act, type criterion and possible multiple classification.')
p('series_s1','A:S Rho:Rel | ALL(x,A,not Rho(x,x) and ALL(y,A,imp(x!=y,similar(x,y) and (Rho(x,y) or Rho(y,x))) and ALL(z,A,imp(Rho(x,y) and Rho(y,z),Rho(x,z)))))','Pairwise resemblance and a strict total order. The condition alone does not require a discrete succession or distinguish temporal from imposed order.','similar:Rel — contextual resemblance')
p('list_s1','f:Map n:Z | n>=0 and size(positions)==n and ALL(j,positions,f(j) in items)','Indexed array component of a list. The database structure and criteria for identifying entries are omitted.','positions:S — finite set of consecutive array indices','items:S — possible names or topics')
category='Shapes and directions'
for lab,deg in [('north-northeast_s1','1'),('north-northwest_s1','15')]:
    c(lab,'x:U | 16*bearing(x)=='+deg,'The exact named compass direction in a sixteen-point compass convention. Interpret the argument as the direction of location or travel.','bearing:Val — clockwise bearing measured from north in turns in the interval [0,1)')
c('zenith_s1','z:E | z in Sky and z+nadir==2*observer','Antipode of the nadir on the local celestial sphere.','Sky:Shape — imaginary celestial sphere centred at the observer','nadir:E — downward point on this sphere','observer:E — position of the observer')
p('longitude_s1','x:U a:R | a<=0.5 and (a==abs(angle(x)-green) or a==1-abs(angle(x)-green))','Shortest angular distance in turns. Pole conventions and east–west orientation remain unresolved.','angle:Val — angular position of the meridian in turns in [0,1)','green:R — Greenwich meridian position in the same coordinates')
p('azimuth_s1','x:U c:R | c==dot(normal(x),meridian)','Gives the cosine of the angle between oriented planes. A full orientation convention is still required.','normal:U>E — chosen unit normal of the vertical plane through the celestial object','meridian:E — chosen unit normal of the meridian plane')
p('right_ascension_s1','x:U t:R | 0<=t and t<24 and EX(k,Z,t==24*(crossing(x)-eq+k))','Eastward coordinate in hours modulo one turn. Other coordinate metadata and reporting conventions remain external.','crossing:Val — hour-circle crossing on the celestial equator, in eastward turns','eq:R — vernal equinox position on that scale')
c('sphere_s2','x:U | artifact(x) and EX(o,E3,EX(r,R,r>0 and ALL(y,E3,iff(y in skin(x),dist(y,o)==r))))','Ideal spherical outer form, with artefact status and the exterior surface supplied separately.','artifact:Pred — human-made artefact','skin:U>Solid — external shape represented by its set of surface points in three dimensions')
p('cone_s1','x:U | artifact(x) and EX(r,R,EX(h,R,r>0 and h>0 and ALL(a,R,ALL(b,R,ALL(z,R,iff(vec(a,b,z) in shape(x),0<=z and z<=h and a*a+b*b<=(r*(1-z/h))**2))))) )','Solid right circular case only, in coordinates aligned to the object.','artifact:Pred — human-made artefact','shape:U>Solid — occupied region in aligned coordinates')
p('disjoint_s3','A:S D:S | not EX(x,A,x in D)','Only the final disjointness of sets. Physical disconnection and the action of undoing a join are missing.')
p('abut_s1','A:Solid D:Solid | EX(x,edge(A),x in edge(D))','Common boundary point only. This also allows overlaps and omits adjacency without a common boundary.')
p('space_s1','A:Shape | ALL(r,R,EX(x,A,norm(x)>r))','Unbounded extent only. The set need not contain everything or even be connected.')
category='Calendar and time'
p('gregorian_calendar_s1','y:Z | EX(n,Z,y==100*n) and EX(k,Z,y==400*k)','Selects centenary years admitted by the divisibility rule. Noncentenary years, the calendar reform and adoption history are outside this condition.')
p('bell_s4','i:Z m:R | 1<=i and i<=8 and m==30*i','Minute offset within a watch. The signalling rules, naval convention and civil clock alignments remain external.')
category='Participation and classification'
c('competition_s2','x:U | event(x) and size(players(x))>=2 and EX(y,players(x),wins(y,x))','The event must select at least one of the entrants as a winner.','event:Pred — occasion','players:U>S — contestants in the occasion','wins:Rel — selected as winner at the occasion')
p('species_s1','A:S | ALL(x,A,ALL(y,A,imp(x!=y,breed(x,y))))','An all-pairs interbreeding test is too strong in some populations. The taxonomic convention and biological constraints remain outside the model.','breed:Rel — ability of a pair to interbreed')
for label,rankname,refname in [('order_myricales_s1','order','family Myricaceae'),('order_ophioglossales_s1','order','family Ophioglossaceae'),('order_polygonales_s1','order','family Polygonaceae'),('order_proteales_s1','order','family Proteaceae'),('sparganiaceae_s1','family','genus Sparganium'),('family_cactaceae_s1','family','order Opuntiales')]:
    c(label,'x:U | x in Rank and ALL(y,U,iff(y in ext(x),y in Ref))','Matches rank and extension in a fixed classification. It does not equate two taxa of different ranks or derive the taxonomy.','Rank:S — taxa at the rank of '+rankname+' in the chosen classification','ext:U>S — organisms assigned to a taxon by this classification','Ref:S — extension of the '+refname+' in this classification')
category='Comparison and order'
c('wholly_s1','x:U | degree(x)==limit','Complete extent is defined relative to a scale with an attained maximum.','degree:Val — extent or degree reached in the relevant context','limit:R — maximum possible extent on the same scale')
p('rhythmic_s1','T:RS | EX(t,T,EX(u,T,t!=u)) and EX(a,R,EX(h,R,h>0 and ALL(t,T,EX(k,Z,t==a+k*h))))','Times lie on a regular grid. Missing beats and slight irregularities require a richer account.')
p('slight_s3','x:U | amount(x)>=0 and amount(x)<=cut','The low amount branch alone. “At least some” and article-dependent readings need separate handling.','amount:Val — relevant amount or degree','cut:R — contextual upper threshold for smallness')
p('add_s2','x:U | after(x)>before(x)','Increase along one scale only. Joining, combining and improvements in kind need separate representations.','before:Val — measure of the original item','after:Val — measure after the event')
category='Language and word forms'
c('clause_s1','x:U | expression(x) and EX(a,U,subject(a,x)) and EX(b,U,predicate(b,x)) and not complete(x)','Requires both grammatical components and excludes a complete sentence, following this specific gloss.','expression:Pred — grammatical expression','subject:Rel — first item is a subject in the expression','predicate:Rel — first item is a grammatical predicate in the expression','complete:Pred — complete grammatical sentence')
category='Accounts and quantities'
p('share_s2','x:U | x in Parts and ALL(y,Parts,value(x)==value(y))','Equal portions of capital only. Certification of ownership remains unrepresented.','Parts:S — portions of one corporation’s capital stock','value:Val — nominal amount of a portion')
category='Participation and classification'
for label,rankname,refname in [('order_diapensiales_s1','order','family Diapensiaceae'),('rynchopidae_s1','family','genus Rynchops, the skimmers'),('isoetaceae_s1','family','genus Isoetes, the quillworts'),('order_taxales_s1','order','family Taxaceae, the yews')]:
    c(label,'x:U | x in Rank and ALL(y,U,iff(y in ext(x),y in Ref))','Relative to a classification recognizing the stated coextension. Distinct taxonomic ranks remain distinct.','Rank:S — taxa at the rank of '+rankname+' in the selected classification','ext:U>S — organisms assigned to a taxon in this classification','Ref:S — extension of the '+refname)
category='Shapes and directions'
p('arctic_circle_s1','x:U | x in L and winter(x) and summer(x) and ALL(y,L,imp(winter(y),latitude(y)<=latitude(x))) and ALL(z,L,imp(summer(z),latitude(z)>=latitude(x)))','Extremal solar visibility criteria only. Pole proximity, geographic representation and the exact horizon conventions remain external.','L:S — lines of latitude in the comparison','latitude:Val — signed latitude increasing northward','winter:Pred — sun visible at the northern winter solstice','summer:Pred — midnight sun visible at the northern summer solstice')
