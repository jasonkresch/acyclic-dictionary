"""Physical quantity senses. No network or metadata lookup beyond the supplied inventory."""
import json
import sys
from fractions import Fraction as Q

RULES = {}
SCALES = {}


def put(ids, family, formula, note, anchors="si convention", extra="", level="model"):
    for code in ids.split():
        key = "n" + code
        if key in RULES:
            raise ValueError(key)
        modules = list(dict.fromkeys(("identity arithmetic " + extra).split()))
        RULES[key] = dict(family=family, formula=formula, level=level, modules=modules,
                          anchors=anchors.split(), note=note)


def number(x):
    """Exact finite decimals when short, otherwise fractions."""
    n, d = x.numerator, x.denominator
    powers = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    if x <= Q(1,1000) or x >= 1000000:
        e = len(str(n)) - len(str(d))
        if x < Q(10)**e:
            e -= 1
        m = x/Q(10)**e
        return ("" if m == 1 else number(m) + " × ") + "10" + str(e).translate(powers)
    for i in range(23):
        k, r = divmod(n * 10**i, d)
        if r == 0:
            a = str(k).zfill(i + 1)
            return a[:-i] + "." + a[-i:] if i else a
    return f"({n}/{d})"


def unit(ids, kind, base, factor, note, anchors="si convention"):
    factor = Q(factor)
    if factor <= 0:
        raise ValueError(ids)
    for code in ids.split():
        SCALES["n" + code] = factor, base
    coefficient = "" if factor == 1 else number(factor) + " "
    put(ids, kind + " unit", "u = " + coefficient + base, note, anchors)


def series(kind, base, ref, rows, note):
    for code, factor in rows.items():
        unit(code, kind, base, Q(ref) * Q(factor), note)


# Invert each SI fixing equation in dependency order. The physical references
# are independent inputs. Their assigned numerical values are exact.
def define_si():
    for code, kind, formula, note in [
        ("15235126", "Time", "1 s = 9192631770 / ΔνCs", "Use the unperturbed ground-state hyperfine transition frequency of caesium-133."),
        ("13659162", "Length", "1 m = c · (1 s) / 299792458", "Vacuum propagation over 1/299792458 of the caesium-defined second fixes the length."),
        ("13724582", "Mass", "1 kg = h · s / (6.62607015 × 10⁻³⁴ m²)", "Use the physical Planck constant h with the second and metre fixed first."),
        ("13637376", "Current", "1 A = e / (1.602176634 × 10⁻¹⁹ s)", "Use the positive elementary charge e and the SI second."),
        ("13714756", "Temperature", "1 K = (1.380649 × 10⁻²³ J) / k", "Use Boltzmann’s constant k with J = kg m² s⁻²."),
        ("13724081", "Amount", "1 mol = (6.02214076 × 10²³) / Nₐ", "Nₐ is the Avogadro constant. Specify the kind of entity counted. The historical gram relation is approximate."),
        ("13641534", "Luminous intensity", "1 cd = Kcd · W / (683 sr)", "Kcd is luminous efficacy at 540 × 10¹² Hz. Use directional intensity and the modern SI in place of the older blackbody reference.")]:
        put(code, kind + " unit", formula, note, "constants si")
    for code, formula, note in [
        ("15284285", "c = 299792458 m s⁻¹", "Vacuum light speed has this assigned value in SI. Light in a medium can be slower."),
        ("13591123", "h = 6.62607015 × 10⁻³⁴ kg m² s⁻¹", "The SI fixes this coefficient of photon energy per ordinary frequency. Angular frequency uses h/(2π)."),
        ("13585997", "k = 1.380649 × 10⁻²³ kg m² s⁻² K⁻¹", "Exact SI coefficient relating temperature to a thermal energy scale."),
        ("13585819", "Nₐ · (1 mol) = 6.02214076 × 10²³", "Dimensionless count in one mole of specified entities. This exact SI count supersedes the gloss estimate."),
        ("13590079", "R = Nₐ k = 8.31446261815324 J mol⁻¹ K⁻¹", "Exact SI product. In the ideal gas law pV = nRT the amount n matters."),
        ("13590327", "G ≈ 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻²", "Empirical Newtonian coupling. CODATA 2022 gives standard uncertainty 0.00015 × 10⁻¹¹ in the same units.")]:
        put(code, "Physical constant", formula, note, "si constants")
    put("13593438", "Unit conversion", "k = u/v,  x u = (kx) v",
        "Given positive reference magnitudes u and v of the same kind, multiply the old reading x by k. Affine scale origins need offsets.", "scale convention", "order")
    put("13583724 13584646", "Measurement standard", "u ∈ S,  u > 0,  x(q) = q/u",
        "S is the externally accepted set of standards for a ratio scale. x is the numerical reading of quantity q. Exchange practices are omitted.", "scale convention", "sets order relations", "partial")
    for code, base, kind in [
        ("13603305 13599469","m","length"), ("13600822","m³","volume"),
        ("13603065","kg m s⁻²","force"), ("13607985","kg m⁻¹ s⁻²","pressure"),
        ("13609214","kg","mass"), ("13609507","kg m² s⁻²","energy transfer"),
        ("13608598","K","temperature interval"), ("13599982","m s⁻²","acceleration"),
        ("15154774","s","duration"), ("13632961","A s","charge"),
        ("13633375","A","current"), ("13635108","kg m² s⁻³","electric power"),
        ("13634784","kg m² s⁻³ A⁻¹","potential difference"), ("13635336","s⁻¹","radioactive decay rate"),
        ("13640050","cd","luminous intensity"), ("13639647","cd sr m⁻²","illuminance"),
        ("13639808","cd m⁻²","luminance"), ("13633704","A m⁻¹","magnetic field strength"),
        ("13633851","kg s⁻² A⁻¹","magnetic flux density"), ("13632744","kg⁻¹ m⁻² s⁴ A²","capacitance"),
        ("13634205","kg m² s⁻² A⁻²","inductance"), ("13633229","kg⁻¹ m⁻² s³ A²","conductance")]:
        put(code, "Unit class", "u = a " + base + ",  a > 0",
            "An accepted reference for " + kind + ". The convention supplies admissible factors a and the physical kind, since dimensions can coincide.", "si scale convention", "order")


def customary():
    inch, pound = Q("0.0254"), Q("0.45359237")
    foot, yard = 12*inch, 36*inch
    grain, gravity = pound/7000, Q("9.80665")
    force = pound*gravity
    series("Length", "m", inch, {"13649791":1, "13650045":12, "13650447":36,
        "13650921":198,"13651072":7920,"13651218":63360, "13651804":31680,
        "13651931":15840,"13653154":792,"13653261":1200,"13654093":4,
        "13655089":"1/1000","13660178":72,"13660619":72960,"13660868":72000},
        "Use the international inch of 0.0254 m, including for the foot counts in historical readings.")
    unit("13656345","Length","m",5280*Q(1200,3937),"Historical US survey foot of 1200/3937 m. The international foot is shorter.")
    acre = 4840*yard**2
    series("Area","m²",inch**2,{"13612943":1,"13613060":144,"13613177":1296,"13613408":63360**2,
        "13614679":198**2,"13613742":4840*1296}, "Square the international length factor. The acre contains 4840 square yards.")
    series("Area","m²",acre,{"13613504":640,"13613592":160}, "Nominal land division in international acres. Actual surveyed tracts can differ.")
    series("Volume","m³",inch**3,{"13601370":1,"13601483":12**3,"13618076":36**3},
        "Cube the edge length in international inches.")
    unit("13602401","Volume","m³",128*foot**3,"Stacked wood including gaps, using 128 cubic feet.")
    unit("13617835","Volume","m³",foot**2*inch,"Nominal lumber volume of one square foot times one inch.")
    series("Volume","m³",acre*inch,{"13617468":12,"13617630":1},"One international acre times the indicated water depth.")
    gallon = 231*inch**3
    series("US liquid","m³",gallon,{"13618508":"1/61440","13618629":"1/1024","13618849":"1/128",
        "13619028":"1/32","13619168":"1/16","13619307":"1/8","13619475":"1/5","13619592":"1/4","13619764":1},
        "US liquid measure from 231 cubic inches per gallon and 128 fluid ounces per gallon. The cup is customary.")
    bushel = Q("2150.42")*inch**3
    series("US dry","m³",bushel,{"13620404":"1/64","13620549":"1/32","13620713":"1/4","13620871":1},
        "US dry measure from 2150.42 cubic inches per bushel. The inventory’s 2152.42 conflicts with its peck relation.")
    series("Imperial capacity","m³","0.00454609",{"13621011":"1/76800","13621190":"1/1280","13621418":"1/160",
        "13621660":"1/32","13621850":"1/8","13622035":"1/4","13622209":1,"13622451":2,"13622591":8},
        "Imperial gallon of 4.54609 litres and 160 imperial fluid ounces. Older decimal approximations vary.")
    series("Mass","kg",pound,{"13719808":"1/256","13719922":"1/16","13720096":1,"13720405":"1/2",
        "13720501":"1/4","13720600":14,"13720852":25,"13623054":28,"13721003":112,"13721177":100,
        "13721387":2240,"13721529":2000}, "Avoirdupois mass from 0.45359237 kg per pound. Short and long hundredweights use 100 and 112 pounds respectively.")
    series("Mass","kg",grain,{"13719683 13721893":1,"13722060":20,"13722198":24,"13722340":60,
        "13722522":480,"13722757 13720302":5760}, "A grain is 1/7000 of an avoirdupois pound. Troy and apothecaries’ ounces contain 480 grains each.")
    put("13715921","Mass system","(lb, oz, dr, gr) = 0.45359237 kg · (1, 1/16, 1/256, 1/7000)",
        "Core avoirdupois pound, ounce, dram and grain, using the international pound.",extra="sets")
    put("13716490","Mass system","(lbₜ, ozₜ, dwt, gr) = 0.00006479891 kg · (5760, 480, 24, 1)",
        "Troy pound, ounce, pennyweight and grain. A troy pound has twelve troy ounces.",extra="sets")
    unit("13647997","Force","kg m s⁻²",pound*foot,"Avoirdupois mass of one pound accelerating at one international foot per second squared.")
    unit("13648184","Force","kg m s⁻²",force,"Standard gravity 9.80665 m s⁻² replaces the rounded 32 ft s⁻².")
    unit("13719102","Mass","kg",force/foot,"One pound-force divided by one foot per second squared.")
    unit("13711570","Pressure","kg m⁻¹ s⁻²",force/inch**2,"Use pound-force at standard gravity per square international inch.")
    series("Energy","kg m² s⁻²",force*foot,{"13727683":1,"13727841":2240,"13728074":550*3600},
        "Work in foot-pounds-force. Use standard gravity, a long ton of 2240 pounds, and 550 foot-pounds-force per second for mechanical horsepower.")
    unit("13727931","Energy","kg m² s⁻²",pound*foot**2,"One poundal acting along one foot of displacement.")
    unit("13728203","Energy","kg m² s⁻²",gravity,"A kilogram-force moves along its line of action through one metre at standard gravity.")
    unit("13645010","Power","kg m² s⁻³",force*foot*550,"Mechanical horsepower of 550 foot-pounds-force per second. The gloss rounds to 746 W, also a distinct electrical convention.")
    unit("13640371","Illuminance","cd sr m⁻²",1/foot**2,"One lumen incident per square international foot.")
    unit("15280346","Speed","m s⁻¹",5280*foot/3600,"Multiply the mean speed reading in international miles per hour by this unit.")
    unit("15279767","Speed","m s⁻¹",Q(1000,3600),"Multiply the mean speed reading in kilometres per hour by this unit.")


def metric():
    for kind, base, entries, note in [
        ("Length","m",{"13657691":-15,"13657849":-12,"13658027":-10,"13658278":-9,"13658496":-6,
                       "13658657":-3,"13658828":-2,"13658998":-1,"13659419":1,"13659604":2,"13659760":3,"13659943":4},
         "Decimal length relative to the SI metre. Historical aliases use their listed powers of ten."),
        ("Area","m²",{"13613294":0,"13613862":2,"13613985":4,"13614256":-28},"Scale a square metre, with the exponent applying to area."),
        ("Volume","m³",{"13623455":-9,"13623636":-6,"13623856":-5,"13624026":-4,"13624190":-3,
                        "13624509":-2,"13624705":-1,"13624873":0,"13625063":9},
         "Scale a cubic metre. The modern litre is exactly a cubic decimetre."),
        ("Mass","kg",{"13722929":-9,"13723061":-6,"13723189":-12,"13723470":-4,"13723712":-3,
                      "13724350":-2,"13724474":-1,"13725271 13725457":2,"13725588":3},
         "Mass relative to the SI kilogram. Gram prefixes begin from 0.001 kg."),
        ("Duration","s",{"15235540":-18,"15235687":-15,"15235853":-12,"15236015":-9,"15236176":-6,"15236338":-3},
         "Fraction of the SI second."),
        ("Frequency","s⁻¹",{"15279104":0,"15279596":3,"15279957":6,"15278691":9,"15280108":12},
         "Count complete cycles per second. Angular frequency includes an extra factor of 2π."),
        ("Force","kg m s⁻²",{"13647498":-5,"13647667":0,"13647888":3},"Mass times acceleration. One dyne accelerates one gram at one centimetre per second squared."),
        ("Energy","kg m² s⁻²",{"13725726":-7,"13726074":0},"Mechanical work and electrical energy share this dimension. One joule is one watt-second."),
        ("Pressure","kg m⁻¹ s⁻²",{"13711303":0,"13711663":2,"13711855":5,"13712120":-1},"Normal force per area. One dyne per square centimetre equals 0.1 Pa."),
        ("Dynamic viscosity","kg m⁻¹ s⁻¹",{"13715240":-1},"One dyne-second per square centimetre."),
        ("Power","kg m² s⁻³",{"13644165":-7,"13644379":-3,"13644522":0,"13644761":3,"13644894":6},"Rate of energy transfer. One watt is one joule per second."),
        ("Capacitance","kg⁻¹ m⁻² s⁴ A²",{"13635854":-12,"13635985":-6,"13636135":-3,"13636286":0,"13636529":9},
         "Stored charge per potential difference. One farad is one coulomb per volt."),
        ("Current","A",{"13637613":-3,"13637722":1},"Current relative to the SI ampere."),
        ("Charge","A s",{"13636648":0,"13636866":1},"Integrated electric current. One coulomb equals one ampere-second."),
        ("Conductance","kg⁻¹ m⁻² s³ A²",{"13637240":0},"One ampere per volt."),
        ("Resistance","kg m² s⁻³ A⁻²",{"13646694":-9,"13646816":0,"13647097":6},"Potential difference per current. One ohm equals one volt per ampere."),
        ("Potential","kg m² s⁻³ A⁻¹",{"13642464":-8,"13642596":-3,"13642729":-6,"13642856":-9,"13642982":-12,"13643276":0,"13643770":3},
         "Electrical energy per charge. One volt equals one joule per coulomb."),
        ("Magnetic flux","kg m² s⁻² A⁻¹",{"13638375":-8,"13638577":0},"One weber equals one volt-second. One maxwell equals a gauss times a square centimetre."),
        ("Flux density","kg s⁻² A⁻¹",{"13638706":-10,"13638847":-4,"13639009":0},"Magnetic flux per normal area. One tesla equals one weber per square metre."),
        ("Inductance","kg m² s⁻² A⁻²",{"13639147":-9,"13639274":-3,"13639405":0},"One henry equals one weber per ampere."),
        ("Luminous flux","cd sr",{"13641299":0},"One candela radiating uniformly into one steradian."),
        ("Illuminance","cd sr m⁻²",{"13640716":0},"One lumen incident per square metre."),
        ("Luminance","cd m⁻²",{"13641023":0},"One candela per projected square metre."),
        ("Absorbed dose","m² s⁻²",{"13645812":0,"13646557":-2},"Radiation energy absorbed per mass. A gray equals one joule per kilogram."),
        ("Acceleration","m s⁻²",{"13648793":-2},"One centimetre per second squared.")]:
        for ids, exp in entries.items():
            series(kind,base,Q(10)**exp,{ids:1},note)
    for code, kind, base, factor, note in [
        ("13643109","Potential","kg m² s⁻³ A⁻¹","1e-15","The femto prefix scales volts. The time comparison in the gloss is dimensionally invalid."),
        ("13640866","Illuminance","cd sr m⁻²",10000,"One lumen per square centimetre is 10000 lux. The final comparison in the gloss reverses the ratio."),

        ("13645331","AC power","kg m² s⁻³",1000,"One thousand volt-amperes of apparent power. The power factor matters for real power."),
        ("13642122","Magnetomotive force","A",1,"One turn carrying one ampere. Turn count is dimensionless."),
        ("13637988","Elastance","kg m² s⁻⁴ A⁻²",1,"Reciprocal of one farad."),
        ("13645465","Activity","s⁻¹","3.7e7","Mean nuclear transformations per second at one thousandth of a curie."),
        ("13645599","Activity","s⁻¹","3.7e10","Mean nuclear transformations per second under the conventional curie definition."),
        ("13646031","Exposure","A s kg⁻¹","0.000258","Ionization charge of one sign per mass of air."),
        ("13647215","Energy","kg m² s⁻²","4.184e12","Conventional TNT energy equivalent of one thousand tons. A power would require a time interval."),
        ("13647353","Energy","kg m² s⁻²","4.184e15","Conventional TNT energy equivalent of one million tons."),
        ("13711060","Pressure","kg m⁻¹ s⁻²",101325,"Standard atmosphere, independent of the local weather."),
        ("13711416","Pressure","kg m⁻¹ s⁻²",Q(101325,760),"Torr convention of 1/760 atmosphere. A conventional millimetre of mercury differs slightly."),
        ("13723304","Mass","kg","0.00005","A metric grain is one quarter of a metric carat."),
        ("13723577","Mass","kg","0.0002","Gem mass at 200 milligrams per metric carat."),
        ("13725108","Mass","kg",50,"Select the regional 50 kg reading specified here."),
        ("13725902","Energy","kg m² s⁻²","1.602176634e-19","Elementary charge times one volt under modern SI."),
        ("13726296","Energy","kg m² s⁻²","4.184","Thermochemical convention. Heating water by one degree has a temperature-dependent cost."),
        ("13726562","Energy","kg m² s⁻²",4184,"One thousand thermochemical calories. The international steam table convention differs."),
        ("13726947","Energy","kg m² s⁻²","1055.05585262","International steam table Btu. Other reference temperatures give different values."),
        ("13727209","Energy","kg m² s⁻²","105505585.262","Use 100000 international steam table Btu as the gloss specifies by ratio. US and EC billing conventions differ."),
        ("13727333","Energy","kg m² s⁻²",3600,"One watt maintained for 3600 seconds."),
        ("13727478","Energy","kg m² s⁻²",3600000,"One kilowatt maintained for 3600 seconds. The punctuation distinguishes an older trade abbreviation here."),
        ("13636989","Charge","A s",60,"One ampere maintained for a minute."),
        ("13637124","Charge","A s",3600,"One ampere maintained for an hour."),
        ("13657244","Length","m",149597870700,"Modern astronomical unit. Actual Earth–Sun distance varies."),
        ("13660337","Length","m",1852,"International nautical length. The speed reading of knot adds division by one hour."),
        ("13584918","Optical power","m⁻¹",1,"Reciprocal focal length in the thin lens convention, with sign determined by convergence."),
        ("15234764","Duration","s",60,"Fixed minute, independent of civil clock adjustments."),
        ("15228267 15234942","Duration","s",900,"Fifteen fixed minutes."),
        ("15228162","Duration","s",1800,"Thirty fixed minutes."),
        ("15227846","Duration","s",3600,"Sixty fixed minutes."),
        ("15155220","Duration","s",86400,"Conventional 24-hour day. Solar transit intervals vary and a rotation relative to stars is shorter.")]:
        unit(code,kind,base,factor,note)
    put("13645132","AC power unit","u = kg m² s⁻³","Apparent power uses rms voltage times rms current. The var alias denotes reactive power. The dimension alone does not distinguish them.","si convention","","partial")
    for code, factor in [("13657080",1),("13656913",60),("13656749",3600),("13656520",31557600)]:
        put(code,"Length unit",f"u = c · ({factor} s)","Vacuum propagation over the stated duration. A light-year uses a Julian year of 365.25 fixed days.", "si constants convention")
    for code,kind,value,note in [
        ("13657489","Length","(648000/π) · 149597870700 m","IAU parsec convention using the reciprocal radian value of one arcsecond."),
        ("13642000","Magnetomotive force","(10/(4π)) A","Conventional cgs to SI translation with a dimensionless turn count."),
        ("13638244","Field strength","(1000/(4π)) A m⁻¹","Conventional cgs magnetic field strength translated to SI."),
        ("13640520","Luminance","(10000/π) cd m⁻²","Perfectly diffuse emitter with one lumen per square centimetre of exitance."),
        ("13641175","Luminance","1/(π · 0.3048²) cd m⁻²","Perfectly diffuse emitter with one lumen per square foot of exitance.")]:
        put(code,kind+" unit","u = "+value,note,extra="geometry")
    put("13600097","Unit class","u = a rad,  a > 0","Accepted positive reference for plane angle. The angular convention fixes the allowed factors a.", "scale convention si","geometry order")
    for code, angle in [("13611082","π/3200"),("13611207","π/180"),("13611395","π/648000"),
                         ("13611567","π/10800"),("13611740","10⁻⁶"),("13611884","10⁻³"),
                         ("13612319","π/200"),("13612427","π/4"),("13612550","π/3")]:
        put(code, "Angle unit", "u = ("+angle+") rad", "One full turn spans 2π radians. Use the subdivision specified in this sense.",extra="geometry")
    put("13612042","Angle unit","θ/(1 rad) = ℓ/r,  ℓ = r > 0","A circular arc of length ℓ equal to radius r gives the unit central angle.",extra="geometry order")
    put("13612791","Solid angle unit","Ω/(1 sr) = A/r²,  A = r² > 0","Area A on the sphere of radius r fixes the angle at its centre.",extra="geometry order")
    for code,scale in [("13713521","1"),("13713633","10")]:
        put(code,"Sound intensity level","L = "+scale+" log₁₀(I/I₀)", "L is the reading for positive intensity I against positive reference intensity I₀. Amplitudes need a different multiplier.", "scale convention", "order analysis")


def space_and_time():
    geo = "sets order geometry analysis"
    put("05129201","Physical extent","L = max{(x−y)·u ∣ x,y ∈ B, u ∈ D}",
        "For a compact nonempty object B take its greatest span along the finite set D of principal unit axes. A box diagonal can exceed its length.",
        "region frame context",geo)
    for code, symbol, direction in [
        ("05136150","w","side-to-side axis"),
        ("05137165","h","vertical from base to top"),
        ("05134547","d","downward, inward or backward axis from the opening"),
        ("05103072","b","normal through the two broad faces of a slab"),
        ("05002352","h","vertical from the standing person’s feet to the top of the head")]:
        put(code,"Physical extent",symbol+" = max{x·u ∣ x∈B} − min{x·u ∣ x∈B}",
            "Project compact nonempty body B onto unit direction u along the "+direction+". A curved path can be longer.",
            "region frame context",geo)
    put("05084201 05129565","Spatial separation","d = min{‖x−y‖ ∣ x∈A, y∈B}",
        "Use nonempty compact regions A and B in one Euclidean frame, possibly singletons. Touching regions have zero gap. Route length may differ.",
        "frame region",geo)
    put("05131647","Altitude","h = (x−x₀)·u","Use position x, local sea or terrain reference x₀ and unit upward direction u. Planar local approximation.", "frame context","geometry")
    put("05128519","Surface area","A = ∬(D) ‖∂ᵤx × ∂ᵥx‖ du dv",
        "A smooth patch x(u,v) covers the bounded surface once over parameter domain D. Sum disjoint patches for a larger surface.",
        "region frame","geometry sets analysis")
    put("13779032","Occupied volume","V = ∭(B) 1 dx dy dz",
        "B is a measurable occupied region at one time in Cartesian coordinates. Treatment of internal voids depends on the chosen boundary.",
        "region frame time","geometry sets analysis")
    put("13779374","Capacity","V = ∭(B) 1 dx dy dz",
        "B is the fillable interior up to the chosen fill line of a rigid container, excluding walls.", "region frame context","geometry sets analysis")
    put("15135822","Time coordinate","(x,y,z,t) ↦ t", "Select the temporal coordinate of an event in the chosen spacetime chart.", "frame time", "geometry sets relations")
    put("11453860","Spacetime event","(x,y,z,t) ∈ ℝ³ × ℝ", "Single physical occurrence represented by its coordinates in a fixed chart. Spatially extended processes need a region.", "frame time", "geometry sets")
    put("00028270","Time continuum","((−∞,t₀), {t₀}, (t₀,∞))","Past, present and future relative to now t₀ in one frame. The ordered line leaves subjective passage unexplained.", "time frame context","logic order sets","partial")
    put("15180528 15244650","Instant","{t} ⊂ ℝ", "An instant occupies a single coordinate t on the chosen time axis.", "time frame","sets")
    put("15269513 15113229 15133621","Time interval","I = {t ∈ ℝ ∣ a ≤ t < b},  a < b",
        "Use a half-open interval from initial instant a to final boundary b. For an enduring object the boundaries mark its onset and end.","time context","sets order logic")
    put("05051249 15133488 15172212","Duration","Δt = b − a,  a ≤ b", "Elapsed time between ordered boundaries a and b in one frame.", "time frame","order")
    put("15140405","Lifetime","I = [b,d),  b < d","In a single uninterrupted life, b is birth or first operation and d is death or final cessation.", "time context","order sets")
    put("15270431","Available time","b − a ≥ τ,  τ > 0","An available interval [a,b) suffices for a task requiring duration τ. Control and competing demands are left external.", "time context","order sets","partial")
    put("15129927 15228378","Clock reading","x = ((t−t₀)/(1 s)) mod 86400","Seconds displayed since midnight on an ideal fixed 24-hour clock. t₀ is a reference midnight. Leap seconds and offset changes need separate rules.", "time convention si","order")
    put("15168185","Clock boundary","t = t₀ + k · 86400 s,  k ∈ ℤ","Uniform 24-hour civil clock. t₀ is the boundary beginning a reference date. Local clock changes are excluded.", "time convention si","sets")
    put("15227593","Nautical clock","tᵢ = t₀ + i · 1800 s,  i ∈ {1,…,8}","For a four-hour watch starting at t₀, sound i strokes at tᵢ. Short watches can differ.", "time convention si","sets relations")
    put("15289779","Cycle duration","T = min{u > 0 ∣ ∀t, x(t+u) = x(t)}",
        "Use a periodic signal x with a least positive period. A constant signal has no such minimum.", "time motion","logic order sets relations analysis")
    put("15290132","Cycle phase","φ(t) = 2π((t−t₀)/T mod 1) rad",
        "Uniform cycle of period T > 0, measured from zero phase at t₀. The remainder is in [0,1).", "time motion convention","geometry order relations")
    put("15275094","Half-life","τ = ln(2)/λ","Positive decay rate λ in a continuous exponential model x(t) = x(0) exp(−λt) with x(0)>0. Individual lifetimes vary.", "time law","analysis relations order")
    put("15275315 15269996","Relaxation time","x(τ) − b = (x(0) − b)/exp(1)",
        "Single exponential approach to b from a different initial value. The positive time τ marks about 63% of the change.", "time law","analysis relations order")
    put("15278281","Event frequency","N = |{i ∣ a ≤ tᵢ < b}|","Count distinct events indexed by i during [a,b). Divide by b−a for a rate.", "time context","sets order logic")
    put("15286249","Rate","r = Δq/Δt,  Δt > 0","Amount q accumulated or changed per elapsed time. A finite interval gives an average.", "time scale","order")
    put("05058140","Pace","r = Δq/Δt,  Δt > 0","Rate of progress q over elapsed time. The connotation of unusual rapidity depends on context.", "time scale context","order","partial")
    for code, kind in [("15281870","motor revolutions"),("15285180","detector counts"),
                       ("15286042","musical beats"),("15285910","words produced"),("15280695","heartbeats"),("15281653","breaths")]:
        put(code,"Count rate","r = N · (60 s)/Δt,  Δt > 0","Reading per minute from N "+kind+" over time Δt. A short sample can misrepresent a varying rate.", "time si context","order")
    put("15282032 15285279","Sampling rate","f = 1/Δt,  Δt > 0","Assume uniform time spacing Δt between successive signal samples.", "time convention","order")
    put("15280497 15282696","Mean speed","v = (∫ₐᵇ ‖dx/dt‖ dt)/(b−a),  b > a",
        "Path x in a fixed frame. The gloss uses scalar distance even under the velocity alias. A round trip can have positive speed and zero net displacement.",
        "motion frame time","analysis geometry order relations")
    put("15275851","Acceleration","a(t) = d²x/dt²","A twice differentiable trajectory x(t) in a fixed inertial frame. Direction can change at constant speed.",
        "motion frame time","analysis geometry relations")
    for code, ref in [("15283433","local air"),("15283675","ground")]:
        put(code,"Relative speed","s = ‖v − u‖","Galilean aircraft velocity v and "+ref+" velocity u in the same frame.", "motion frame","geometry")
    put("15284158","Radial velocity","vᵣ = (v − u)·(x−y)/‖x−y‖",
        "Source position x and velocity v, observer position y and velocity u. Distinct positions and positive recession.", "motion frame convention","geometry order")
    put("11469265","Rotation","ω = dθ/dt","Angle θ is unwrapped around a fixed oriented axis.", "motion frame time","geometry analysis relations")
    put("11469108","Rotation","α = d²θ/dt²","Differentiate unwrapped angle θ twice about a fixed oriented axis.", "motion frame time","geometry analysis relations")
    put("05086269","Wavelength","λ = v/f","Monochromatic travelling wave with phase speed v and positive ordinary frequency f.", "motion time frame","order")
    put("13644047","Spatial frequency","σ = 1/λ","Reciprocal of positive wavelength λ in cycles per length. Angular wavenumber is 2π/λ.", "motion scale","order")


def calendar():
    def cal(ids, formula, note, extra=""):
        put(ids,"Civil calendar",formula,note,"time convention context","order sets relations "+extra)
    for a, b, code in [("d−1","d","15156187"),("d","d+1","15156001"),("d+1","d+2","15155891")]:
        cal(code,f"I = [B({a}), B({b}))",
            "B(d) is the local midnight starting the day containing now. Integer day shifts respect local clock changes.")
    for index, code in enumerate("15163797 15163979 15164105 15164233 15164354 15164463 15164570".split()):
        cal(code,f"d mod 7 = {index}", "Count civil days d from a reference Sunday. The date class is independent of local work or worship practices.")
    cal("15163005","w = d mod 7","Day of week w from a Sunday origin, using civil day index d and residues 0 to 6.")
    cal("15163157","d mod 7 ∈ {1,2,3,4,5}","Count from Sunday. This five-day convention excludes Saturday. A six-day variant adds residue 6.")
    cal("15136147","I = [B(7k), B(7k+7))","B maps integer day indices to local day boundaries from a Sunday origin. k is an integer.")
    for code,n in [("15169873",7),("15170331",14)]:
        cal(code,f"I = [B(d), B(d+{n}))","B maps consecutive civil day indices to local day boundaries. Start on any day d.")
    leap = "4 ∣ y ∧ (100 ∤ y ∨ 400 ∣ y)"
    cal("15202230",leap,"Gregorian year y. The exception restores years divisible by 400. The gloss omits part of the rule.","logic")
    cal("15202131","¬("+leap+")","Common Gregorian year y has 365 civil days.","logic")
    cal("15202634 15203791 15204201","I = [B(y,1,1), B(y+1,1,1))","Gregorian date boundary B(year,month,day). The interval has 365 or 366 civil days.")
    cal("15206004","1901 ≤ y ≤ 2000","Gregorian calendar year y in the common era.")
    cal("15209413","I = [M(i), M(i+1))","M maps consecutive Gregorian month indices to their first local day boundaries. Months vary in length.")
    for i,code in enumerate("15210045 15210486 15210870 15211189 15211484 15211806 15212167 15212455 15212739 15213115 15213406 15213774".split()):
        cal(code,f"i mod 12 = {i}","Count consecutive Gregorian months i from a reference January. Month membership uses calendar boundaries.")
    for code, count, scale in [("15204485",6,"month"),("15204609",2,"month"),("15206590",3,"month"),
            ("15204907 15205799",5,"year"),("15205719",4,"year"),("15204983",10,"year"),
            ("15206195",25,"year"),("15206097",50,"year"),("15205532",100,"year"),("15141213",1000,"year")]:
        cal(code,f"I = [B(i), B(i+{count}))","B maps consecutive Gregorian "+scale+" indices to local start times. Use whole calendar periods.")


def mechanics():
    def mech(ids, formula, note, extra="", plus="", level="model"):
        put(ids,"Mechanics",formula,note,"frame motion matter law "+plus,"geometry "+extra,level)
    mech("05024254 05025520","m = ‖Fᵍ‖/‖g‖,  ‖g‖ > 0",
         "Passive gravitational mass from independently measured attraction Fᵍ and calibrated uniform gravitational field g. Apparent scale weight can vanish in free fall.","order","scale")
    mech("05025693","m = (F·a)/(a·a),  a ≠ 0",
         "Constant inertial mass under a calibrated net nongravitational force F parallel to the measured acceleration a.","logic","scale")
    mech("05026843","W = m g","Gravitational force vector in a locally uniform field g. A moving scale may read a different support force.")
    mech("05027135","W = m ‖g‖","Magnitude of gravitational force on a person of mass m in a uniform local field g.",plus="context")
    mech("05028348","x = m/(0.45359237 kg)","Avoirdupois reading of a mass m, assuming ordinary weighing in pounds.",plus="si convention")
    mech("05029137","p = m v","Classical linear momentum of a point mass m with vector velocity v.")
    mech("05029327","L = r × p","Orbital angular momentum from displacement r relative to a specified origin and linear momentum p. Parallel vectors give zero.")
    mech("11519702","τ = r × F","Moment of a force F applied at displacement r from a specified origin.")
    mech("11468973","I = Σᵢ mᵢ rᵢ²","Rigid discrete body. Each rᵢ is perpendicular distance of mass mᵢ to a fixed axis.","sets")
    mech("11458624 05886039","Fₙₑₜ = dp/dt = m d²x/dt²","Net external force for fixed mass m in an inertial frame with p = m dx/dt. Opposing forces can cancel.","analysis relations","time")
    mech("11468763 05885822","(∀t ∈ I, Fₙₑₜ(t) = 0) ⇒ (∀t ∈ I, v(t) = v(t₀))",
         "An inertial frame and fixed positive mass are assumed throughout time interval I containing t₀. Zero net force permits motion.","logic sets relations","time")
    mech("05886266","F₁₂(t) = −F₂₁(t)","Classical simultaneous pair interaction. The first index identifies the body acted upon. Fields can carry momentum.","relations","time")
    mech("05885622","L ∈ {Fₙₑₜ = 0 ⇒ v(t) = v(t₀), Fₙₑₜ = dp/dt, F₁₂ = −F₂₁}",
         "Choose one classical law in an inertial frame. The first applies over a force-balanced interval and the last concerns mutual forces on distinct bodies.","logic sets relations analysis","time")
    mech("05881867 05990089 11464143","F₁₂ = G m₁ m₂ (x₂−x₁)/‖x₂−x₁‖³",
         "Newtonian attraction on point mass 1 toward 2 at distinct positions x₁ and x₂. The vector numerator leaves inverse-square magnitude.","logic","constants")
    mech("11464027","g(x) = −G M x/‖x‖³,  x ≠ 0","Newtonian field of a point mass M at the origin, also valid outside a spherical mass distribution.","logic relations","constants")
    mech("15283554","v = √(2GM/r)","Minimum launch speed for escape from radius r > 0 around an isolated point mass M without drag or further thrust.","order","constants")
    mech("05880187","T²/a³ = 4π²/(GM)","Keplerian orbit of a test particle about mass M. T is period and a is semimajor axis. Comparable masses require their sum.",plus="constants")
    mech("15289944","T = 2π√(a³/(G(M+m)))","Newtonian two-body bound orbit of masses M and m with relative semimajor axis a.",plus="constants time")
    mech("11434747","F = −m v² r̂/r","For circular motion, r̂ points outward, r is the positive radius and v is speed. This is the inward component of net force.","order")
    mech("11434594","F = −m ω × (ω × r)","Apparent force in a frame rotating with angular velocity ω, using displacement r from its fixed origin.")
    mech("11440123","F = −2m (ω × v)","Apparent force with Earth’s angular velocity vector ω and object velocity v relative to the rotating frame.")
    mech("11482013","E = m ‖v‖²/2 + U(x)","Nonrelativistic point mass m at position x with velocity v in a conservative potential U. Internal and thermal terms are excluded.","relations")
    mech("11470492","K = m ‖v‖²/2","Translational kinetic energy of a point mass m at nonrelativistic velocity v.")
    mech("11453420","W = ∫ₐᵇ F(t)·(dx/dt) dt","Work by force F along trajectory x from times a to b. Perpendicular force transfers zero work.","analysis relations","time")
    mech("11453016","P = F·v = dW/dt","Instantaneous mechanical power at the force application point with velocity v and accumulated work W.","analysis relations","time")
    mech("11494472","U(x) − U(x₀) = −∫ₓ₀ˣ F·dr","Conservative force F along any connecting path from reference x₀ to x. The choice of additive constant is external.","analysis relations","context")
    mech("11448835","U = κ x²/2","Ideal linear spring of stiffness κ, displaced x from its relaxed position. Choose zero energy there.")
    mech("11473138","Fₒ/Fᵢ = rᵢ/rₒ","Ideal lever in equilibrium. Positive input and output force magnitudes F have perpendicular moment arms r.","order")
    mech("11495041","p = Fₙ/A,  A > 0","Mean compressive pressure from total normal force Fₙ over planar area A. The cgs unit requires dynes per square centimetre.","order","region")
    mech("11429458","p(z) = ∫[z,∞) ρ(h) g(h) dh","Static atmospheric column above altitude z. Air mass density ρ and gravitational acceleration magnitude g vary with altitude h. Assume zero top pressure.","analysis relations","region")
    mech("05886613","Δp(x) = Δp(y),  ΔFₙ = A Δp",
         "Any two interior points x and y of a confined static incompressible fluid. Uniform pressure increment gives normal force change on a planar patch of area A.","relations","region")
    for code, formula, note in [
        ("05024931","m₀ = √(E² − ‖p‖² c²)/c²","Invariant mass from total energy E and momentum p in one inertial frame. A massive system has a rest frame."),
        ("05025129","mᵣ = m₀/√(1−‖v‖²/c²)","Historical relativistic mass convention for rest mass m₀ moving slower than c. Invariant mass stays fixed."),
        ("05026171 11453210","E₀ = m₀ c²","Special relativity. Rest energy of a system with invariant mass m₀ excludes overall motion.")]:
        mech(code,formula,note,"order","constants")
    for code,value,restriction in [
        ("06104372","q","charge with no charge crossing the boundary"),
        ("06104844","m","mass in a classical model with neither matter exchange nor mass conversion"),
        ("06105107","p","vector momentum with no net external force or mass exchange"),
        ("06104578","E","energy including internal and interaction energies in an isolated system")]:
        mech(code,"Σᵢ "+value+"ᵢ(t) = Σᵢ "+value+"ᵢ(t₀)",
             "Conservation of "+restriction+". Sum over all contributions at t and reference time t₀.","sets relations","time")


def thermal():
    unit("13714491","Temperature interval","K",1,"Celsius increment. Absolute readings require subtracting 273.15 from the kelvin reading.")
    unit("13714641","Temperature interval","K",Q(5,9),"Fahrenheit increment. The scale places 32 °F at 273.15 K.")
    unit("13714905","Temperature interval","K",Q(5,9),"Rankine increment. The scale has its origin at absolute zero.")
    put("13714376","Temperature interval","u = D/1000","D is the increment corresponding to one degree of the selected temperature scale.", "scale convention")
    for code,rhs in [("13852600","T/K − 273.15"),("13852820","(9/5)(T/K − 273.15) + 32"),
                     ("13853002","T/K"),("13853198","(9/5)(T/K)")]:
        put(code,"Temperature scale","x = "+rhs,"Numerical reading x for thermodynamic temperature T. Water phase points vary with pressure and purity.", "scale si convention")
    put("05013204","Temperature","T = 0 K","Origin of thermodynamic temperature. Quantum zero-point motion can persist.","si law")
    put("13715124","Temperature","T = 273.15 K","Select the zero Celsius reference specified in this sense. Standard conditions can vary by application.")
    put("05011790","Temperature","T = pV/(Nk)", "Equilibrium ideal gas thermometer. Pressure p, volume V and positive particle count N fix temperature via Boltzmann’s constant k.", "law matter constants","order")
    put("11452218","Thermodynamic energy","ΔU = Q − W",
        "Closed system at rest. Heat Q enters and work W leaves. The balance gives internal energy changes only. Free energy and available work need extra conditions.", "matter law","", "partial")
    put("11466043","Heat transfer","Q = ∫ₐᵇ H (Tₑ(t) − T(t)) dt",
        "Heat into a uniform body in a linear heat transfer model from a to b. H is positive thermal conductance, Tₑ the external temperature and T the body temperature.", "law matter time","analysis relations order")
    put("11472352","Specific heat","cₚ = (1/m)(∂H/∂T)ₚ","Enthalpy H per mass m differentiated in temperature T at fixed pressure. Other constraints give different heat capacities.", "law matter","analysis relations")
    put("05012585","Entropy","S₂ − S₁ = ∫₁² δQᵣₑᵥ/T","Integrate reversible heat increments along an equilibrium path at positive absolute temperature. Entropy has units of energy per temperature.", "matter law","analysis relations order")
    put("05883035","Second law","ΔS ≥ 0","Total entropy change in an isolated system. Equality in a reversible process. An open subsystem can lose entropy.", "matter law","order")
    put("05883296","Third law","lim(T→0⁺) S(T) = 0","Perfect crystal with a unique ground state at equilibrium. Residual disorder can leave positive entropy.", "matter law","analysis order relations")
    put("05883473","Zeroth law","(T₁ = T₃ ∧ T₂ = T₃) ⇒ T₁ = T₂","Temperature equality represents thermal equilibrium for these three systems. That interpretation is a physical assumption.", "matter law scale","logic")
    put("11471097","Phase change","Q = m (h₂ − h₁)","At constant pressure and temperature with only expansion work, hᵢ is specific enthalpy of phase i and m the mass converted.", "matter law")
    for code,transition in [("11471359","gas to liquid"),("11471578","solid to liquid"),("11471828","liquid to solid"),
                            ("11471977","solid to gas"),("11472131","liquid to gas")]:
        put(code,"Specific latent heat","L = |h₂ − h₁|","Magnitude of energy per mass for "+transition+" at equilibrium. Use specific enthalpies h₁ and h₂ at the same pressure.", "matter law","order")
    put("05887365","Quantum energy","E = n h ν,  n ∈ {0,1,2,…}","Energy exchanged by n photons of common frequency ν, using Planck’s constant h.", "constants particle law","sets")
    put("05887712 11429661","Blackbody spectrum","B(ν,T) = 2hν³ / (c²(exp(hν/(kT)) − 1))",
        "Spectral radiance per ordinary frequency ν > 0 per steradian for an ideal blackbody at absolute temperature T > 0. A wavelength density needs a Jacobian.", "constants matter law","analysis order relations")


def fields_and_materials():
    def field(ids, expr, note, extra="", plus="", level="model"):
        put(ids,"Electromagnetism",expr,note,"law matter "+plus,extra,level)
    field("11435028","q = (Nₚ − Nₑ)e","Ordinary matter with proton count Nₚ and electron count Nₑ. The positive elementary charge e sets the scale.", "sets","particle constants")
    field("11443532 11470348","I = dQ/dt","Signed charge Q crossing an oriented section of a conductor up to time t.", "analysis relations geometry","region time")
    field("11493827","V₂ − V₁ = −∫₁² E·dr","Electrostatic electric field E integrated along a path. Voltage is energy per charge. A difference of charges alone has the wrong dimension.","analysis geometry relations","frame")
    field("11523538","ℰ = W/q","Source work W per positive test charge q, measured in volts. Work per time would give power.","order")
    field("11433546","C = Q/V","Linear two-terminal capacitor with plate charge magnitude Q and positive voltage difference V.","order")
    field("11450566","E = ∫ₐᵇ V(t) I(t) dt","Electrical energy absorbed between times a and b. Current I enters the positive voltage terminal of a two-terminal load.","analysis relations","time")
    field("11449419","P(t) = V(t) I(t)","Instantaneous absorbed power. Current I enters the positive voltage terminal.","relations","time")
    field("05886455","I = V/R","Linear resistor at fixed conditions with constant positive resistance R, applied voltage V and resulting current I.","order")
    field("05880432","Σᵢ Iᵢ = 0 ∧ Σⱼ ΔVⱼ = 0","Signed incoming currents at each junction and potential changes around each closed loop, for a steady lumped circuit.","logic sets","convention")
    field("11503968","R = V/I,  I ≠ 0","DC ohmic resistance from voltage V and current I. The grouped aliases resistivity and AC impedance have wider or different meanings.","logic","","partial")
    field("11503813","G = I/V,  V ≠ 0","Linear two-terminal device with current I and applied voltage V. This is a device property.","logic")
    field("13587525","ℰ = −L dI/dt","Self-induced emf ℰ opposes the change in current I. Infer constant inductance L during a nonzero ramp.","analysis relations order","time")
    field("13587236","ℰ₂ = −M dI₁/dt","Fixed linear coupled circuits. Infer mutual inductance M from induced emf in circuit 2 and a nonzero current ramp in circuit 1. Sign depends on orientation.","analysis relations order","time convention")
    field("11449658","E(x) = F(x)/q","Force on a stationary nonzero test charge q small enough to leave the field unchanged.","geometry relations order","frame particle")
    field("11435541","E = −∇V","Spatial gradient of the time-independent electrostatic potential V with reversed sign.","geometry analysis relations","frame")
    field("11477384","F(v) − F(0) = q v × B","Infer the local vector B from Lorentz forces on a fixed nonzero test charge q at several independent velocities v in the same frame. B is distinct from integrated flux.","geometry relations","frame particle motion")
    field("11457392","dx/ds = B(x)/‖B(x)‖","Field line parametrized by arc length s in a smooth magnetic field B away from its zeros.","geometry analysis relations order","frame")
    field("13599730","Φ = ∫ₛ B·n dA","Magnetic field B integrated against the chosen unit normal n over surface S. Reversing orientation changes the sign.","geometry analysis sets relations","frame region")
    field("11483580","μ = I A n","Planar current loop with current I, enclosed area A and unit normal n oriented by the right-hand rule.","geometry","frame convention")
    field("11483829","τ = μ × B","Infer dipole moment μ from torques τ in multiple nonparallel uniform fields B. One field fails to determine the parallel component.","geometry","frame")
    field("11523736","ℱ = N I","Ideal coil with N turns carrying the same current I.","sets","convention")
    put("15277358","Absorbed dose rate","r = (1/m) dE/dt","Absorbed radiation energy E accumulating in a fixed positive mass m. A spatial average can conceal local differences.","matter time law","analysis relations order")
    put("15287351","Radiant power","P = dE/dt","Total electromagnetic energy E transported through a specified boundary up to time t.","time region law","analysis relations")
    put("15287486","Luminous flux","Φ = Kcd ∫ P(λ) V(λ) dλ","Weight spectral power per wavelength P by the photopic response V normalized at the SI reference frequency. Integrate over positive wavelengths.","scale constants convention","analysis relations order")
    put("11473954","Visible radiation","∫ S(λ) V(λ) dλ > 0",
        "Weight nonnegative spectral power S by an external daylight sensitivity function V over positive wavelengths λ. Detection thresholds and observer differences remain open.", "matter scale context","order analysis relations","partial")
    put("05018103","Luminance","L = d²Φ/(dA cos θ dΩ)",
        "Directional photometric model. Luminous flux Φ per projected area and solid angle Ω at angle θ from the surface normal with cos θ > 0. Perceived brightness can differ.", "frame region scale convention","geometry analysis order relations","partial")
    for code,letter,which in [("13588819","R","reflected"),("13589003","T","transmitted")]:
        put(code,"Radiant energy fraction",letter+" = E₁/E₀","Use "+which+" energy E₁ and positive incident energy E₀ over matched time and spectral bands.", "matter scale time","order")
    put("05089367","Absorbance","A = −log₁₀(P/P₀)","Positive transmitted and incident powers P and P₀ in the same narrow band. Scattering can contribute to attenuation.", "matter scale convention","analysis order")
    put("13588233","Bulk modulus","K = −V dp/dV","Pressure p versus volume V under a specified thermodynamic constraint. Compression normally increases pressure.", "matter law context","analysis relations")
    put("13588497","Young modulus","E = (F/A)/(Δℓ/ℓ₀)","Positive axial force F stretches a uniform wire of original area A and length ℓ₀ by Δℓ in its linear elastic regime.", "matter law region","geometry order")
    put("13588381","Shear modulus","G = (F/A)/(Δx/h)","Small simple shear of a slab of thickness h. Tangential force F over area A produces nonzero lateral displacement Δx.", "matter law region","geometry order")
    put("13587963","Elastic modulus","M = dσ/dε","Local slope of stress σ versus matching strain ε in a specified elastic loading mode.", "matter law context","analysis relations")
    put("13588625","Thermal expansion","α = (1/X)(∂X/∂T)ₚ","At fixed pressure p use positive length, area or volume X and temperature T. The kind of extent matters.", "matter law context","analysis relations order")
    put("13589140","Dynamic viscosity","η = τ/(du/dy)","Simple Newtonian shear flow with shear stress τ, velocity u and nonzero velocity gradient transverse to flow.", "matter motion law frame","analysis geometry relations order")


def rules():
    if not RULES:
        for add in (define_si, customary, metric, space_and_time, calendar, mechanics, thermal, fields_and_materials):
            add()
    return RULES


def records(path):
    mapping = rules()
    rows = {}
    seen = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            key, label = obj["concept"], obj["label"]
            if key in mapping:
                if obj["pos"] != "noun" or label in rows:
                    raise ValueError("Unexpected label or part of speech " + label)
                seen.add(key)
                rows[label] = dict(label=label, **mapping[key])
    missing = set(mapping) - seen
    if missing:
        raise ValueError("Missing concepts " + str(sorted(missing)))
    return [rows[k] for k in sorted(rows)]


def generate(src, dest):
    result = records(src)
    with open(dest,"w",encoding="utf-8",newline="\n") as out:
        for obj in result:
            out.write(json.dumps(obj,ensure_ascii=False,sort_keys=True)+"\n")


if __name__ == "__main__":
    generate(*sys.argv[1:])
