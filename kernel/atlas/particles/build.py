"""A model-relative supplement for particle and interaction senses."""
import json
import sys
from fractions import Fraction

RULES = {}


def add(code, family, formula, note, spin=None, charge=None, mass=None, *,
        anchors="", math="", partial=False):
    key = "n"+code
    if key in RULES:
        raise ValueError("Repeated concept " + key)
    modules = "identity logic sets relations arithmetic " + math
    refs = "particle law convention " + anchors
    if mass is not None:
        refs += " constants convention"
    row = dict(family=family, formula=formula, note=note,
               modules=list(dict.fromkeys(modules.split())),
               anchors=list(dict.fromkeys(refs.split())),
               level="partial" if partial else "model")
    for name, value in (("spin",spin),("charge",charge),("mass",mass)):
        if value is not None:
            row[name] = value
    RULES[key] = row


# g is mass rank within a fixed color and electric charge sector.
# The rank is independent of the rounded mass text displayed to readers.
LEPTONS = [
    ("09271904","09397896","≈0.511 MeV/c²",
     "The lightest negative color-singlet fermion. Rank g separates it from the heavier muon and tau.",
     "Lightest positive color-singlet fermion. Annihilation with an electron can yield two photons."),
    ("09363214","09199581","≈105.66 MeV/c²",
     "Dominant free decay μ⁻ → e⁻ + ν̄ₑ + νμ. The roughly 2.2 μs mean life differs from the half-life.",
     "Conjugate charged lepton. Its dominant free decay is μ⁺ → e⁺ + νₑ + ν̄μ."),
    ("09455206","09200419","≈1777 MeV/c²",
     "Heaviest negative charged lepton in the three-family model. Both leptonic and hadronic decay channels exist.",
     "Heaviest positive antilepton in the three-family model.")
]

QUARKS = [
    ("09467043","u","2/3",1,"≈2.16 MeV/c², MS-bar at 2 GeV",
     "Lightest positive-charge quark. Confinement precludes an isolated stable-particle mass reading."),
    ("09269573","d","-1/3",1,"≈4.70 MeV/c², MS-bar at 2 GeV",
     "Lightest negative-charge quark. Bound-state weak transitions can change this flavor."),
    ("09242232","c","2/3",2,"≈1.27 GeV/c², MS-bar at own mass",
     "Middle up-type mass eigenfield. Charm quantum number +1."),
    ("09447917","s","-1/3",2,"≈93.5 MeV/c², MS-bar at 2 GeV",
     "Middle down-type mass eigenfield with strangeness −1. The squark alias here has no supersymmetric interpretation."),
    ("09459812","t","2/3",3,"≈172 GeV/c², pole from cross sections",
     "Heaviest up-type mass eigenfield. The hypothetical wording is obsolete. The very short lifetime matters for hadron formation."),
    ("09227530","b","-1/3",3,"≈4.18 GeV/c², MS-bar at own mass",
     "Heaviest down-type mass eigenfield. The stated mass is a running parameter, distinct from a constituent mass.")
]
Q = {symbol: Fraction(charge) for _,symbol,charge,*_ in QUARKS}


def valence_charge(word):
    sign = 1
    total = Fraction(0)
    for letter in word:
        if letter == "~":
            sign = -1
        else:
            total += sign * Q[letter]
            sign = 1
    return total


def show(word):
    return "".join(c+"̄" if j and word[j-1]=="~" else c
                   for j,c in enumerate(word) if c != "~")


def elementary():
    add("09272085","Elementary fields","x ∈ ℱ,  (j,R) ∈ {(0,1),(½,1),(½,3),(½,3̄),(1,1),(1,8)}",
        "One excitation of a basic field in the specified Standard Model spectrum. Composites such as the neutron are excluded.", math="geometry")
    add("09386422","Point approximation","0 < m < ∞,  r/ℓ < ε",
        "Object radius r is small at resolution ℓ with chosen tolerance ε. The test misses internal structure and excludes massless particles.",
        math="order geometry",anchors="context scale",partial=True)
    add("09226997","Exchange statistics","∀i ≠ j,  Pᵢⱼ Ψ = Ψ",
        "For each allowed state Ψ, exchange P of two identical particles including spin leaves Ψ unchanged in three spatial dimensions. Multiple occupancy is allowed.",math="geometry")
    add("09279161","Exchange statistics","∀i ≠ j,  Pᵢⱼ Ψ = −Ψ",
        "For each allowed state Ψ, exchange P of two identical particles including spin reverses its sign in three spatial dimensions. A repeated mode gives zero.",math="geometry")
    add("05886939","Exchange statistics","∀a,  nₐ ∈ {0,1}",
        "Occupation numbers of complete one-particle modes of one identical fermion species. Opposite spin states are distinct modes.")
    add("09199904","Conjugation","(m,j,R,F,D) ↦ (m,j,R*,−F,D*)",
        "Pair a species with its conjugate in a CPT-invariant spectrum. Reverse additive charges and conjugate the internal state. A self-conjugate species can map to itself.",
        math="geometry")
    for rank,(minus,plus,mass,n1,n2) in enumerate(LEPTONS,1):
        for code,charge,note in ((minus,"-1",n1),(plus,"1",n2)):
            q = charge.replace("-", "−")
            add(code,"Charged lepton",f"x ∈ ℱ,  (j,R,Q,g) = (½,1,{q},{rank})",
                note,"1/2",charge,mass,math="order geometry",anchors="time si" if rank==2 else "")
    for code,sign,charged in [("09338013","1","−1"),("09199341","−1","1")]:
        add(code,"Lepton sector",f"x ∈ ℱ,  (j,R,L) = (½,1,{sign}),  Q ∈ {{0,{charged}}}",
            "Matter or conjugate sector selected by signed lepton number in a three-family Dirac extension. Fundamental color singlet, including neutral weak partners.",
            "1/2", math="geometry")
    for code,anti in [("09369412",False),("09199728",True)]:
        state = "ν̄" if anti else "ν"
        coefficient = "Uαᵢ" if anti else "Uαᵢ*"
        add(code,"Neutral lepton",f"(j,R,Q) = (½,1,0),  |{state}α⟩ = Σᵢ {coefficient}|{state}ᵢ⟩",
            "Active charged-current flavor state in the relativistic three-state mixing model. No single flavor mass. The Dirac versus Majorana question remains open.",
            "1/2","0","Mass components m₁, m₂, m₃ in eV/c²",math="geometry",anchors="motion")
    add("09401834","Quark sector","x ∈ ℱ,  (j,R,B) = (½,3,⅓),  Q ∈ {⅔,−⅓}",
        "Fundamental color triplets come in three mass ranks for each charge. This selects six flavors separately from their conjugates.",
        "1/2",math="geometry order")
    add("09200317","Quark sector","x ∈ ℱ,  (j,R,B) = (½,3̄,−⅓),  Q ∈ {−⅔,⅓}",
        "Conjugate color representation and reversed additive charges. The corresponding quark retains the same mass parameter.",
        "1/2",math="geometry")
    for code,symbol,charge,rank,mass,note in QUARKS:
        q = {"2/3":"⅔","-1/3":"−⅓"}[charge]
        add(code,"Quark flavor",f"x ∈ ℱ,  (j,R,Q,g) = (½,3,{q},{rank})",
            note,"1/2",charge,mass,math="order geometry")
    for code,expr,desc in [
        ("05844282","(Q,g) ∈ {⅔,−⅓} × {1,2,3}","In the color-triplet quark sector, mass eigenfield and charge fix flavor independently of color."),
        ("05844433","(Q,g) = (⅔,2)","Flavor within the triplet quark sector. The corresponding additive charge counts c minus c̄."),
        ("05844545","(Q,g) = (−⅓,2)","Flavor within the triplet quark sector. Signed strangeness instead counts s̄ minus s.")]:
        add(code,"Flavor index",expr,desc,math="order")
    add("05844663","Color representation","ψ ∈ ℂ³,  ψ ↦ Uψ,  U†U = 1,  det U = 1",
        "A quark color amplitude transforms under local SU(3). The three basis directions are conventional, and a basis component is gauge dependent.",
        math="geometry")
    add("09447806","Strangeness","S = N(s̄) − N(s) ≠ 0",
        "For states of definite flavor only net strangeness counts. A pure s s̄ configuration has S = 0. Weak interactions can change S.")


def hadrons():
    for code,condition,note in [
        ("09300674","(n,n̄) ∈ {(3,0),(0,3),(1,1)}","Conventional color-singlet quark compounds, including resonances. The restricted valence model omits exotic combinations."),
        ("09215023","(n,n̄,B) = (3,0,1)","Conventional three-quark states in the valence model. A mass threshold alone also admits heavy mesons."),
        ("09199219","(n,n̄,B) = (0,3,−1)","Conventional three-antiquark states. Neutral members still carry negative baryon number."),
        ("09352282","(n,n̄,B) = (1,1,0)","Conventional quark–antiquark states. Zero baryon number alone would also admit a photon.")]:
        add(code,"Valence class","x ∈ ℋ,  R = 1,  "+condition,note,math="geometry")
    add("09199498","Meson conjugation","(qᵢ q̄ⱼ, D) ↦ (qⱼ q̄ᵢ, D*)",
        "Exchange the two constituent flavors and reverse their charges, keeping mass and spin. Act linearly on flavor superpositions. Some neutral states are self-conjugate.",
        math="geometry")
    add("13599114","Additive charge","B = (Nq − Nq̄)/3",
        "Count quarks minus antiquarks, including all constituents. Pair additions cancel. Perturbative Standard Model reactions conserve B. No universal conservation is assumed.")
    for code,word,mass,note in [
        ("09400037","uud","≈938.27 MeV/c²","The lightest ordinary baryon has no observed decay. The spin-3/2 Δ⁺ shares its valence content."),
        ("09369520","udd","≈939.57 MeV/c²","Neutral baryon with B = 1. Its free weak decay need not be energetically open inside a nucleus."),
        ("09200193","~u~u~d","≈938.27 MeV/c²","B = −1. Annihilation with matter is distinct from spontaneous instability in vacuum."),
        ("09199817","~u~d~d","≈939.57 MeV/c²","Neutral antibaryon. Electric charge, spin and mass coincide with the neutron’s, but B = −1."),
        ("09334266","uds","≈1115.68 MeV/c²","Λ has isospin zero. The gloss assigns one, which would instead fit the neutral Σ with the same valence flavors.")]:
        iso = "0" if word=="uds" else "½"
        add(code,"Ground baryon",f"x ∈ ℋ₀,  (V,j,I) = ({show(word)},½,{iso})",note,
            "1/2",str(valence_charge(word)),mass,math="geometry order")
    add("09374886","Nucleon doublet","x ∈ ℋ₀,  V ∈ {uud,udd},  (j,I) = (½,½)",
        "Lowest conventional proton and neutron doublet. Nuclear binding is an environment, and free members also qualify.",
        "1/2",mass="≈938–940 MeV/c²",math="geometry order")
    add("09308242","Strange baryon","x ∈ ℋ,  B = 1,  S < 0,  V ∈ {u,d,s}³",
        "Ordinary strange baryons in the light-flavor model. The gloss extends to all other baryons, which also admits nonstrange resonances.",math="geometry order",partial=True)
    for code,expr,note,mass in [
        ("09392656","V ∈ {ud̄,dū,(uū−dd̄)/√2}",
         "Pseudoscalar isotriplet in the isospin limit. The neutral state is a coherent combination. Exchange contributes to long-range nuclear binding.",
         "≈139.57 charged or 134.98 neutral MeV/c²"),
        ("09323660","V ∈ {us̄,ds̄,sū,sd̄}",
         "Pseudoscalar states in the strong flavor basis. Neutral short- and long-lived states are weak mixtures of the two neutral flavors.",
         "≈493.68 charged or 497.61 neutral MeV/c²"),
        ("09224828","V ∈ {ub̄,db̄,bū,bd̄}",
         "Use the light nonstrange B doublet and its conjugates. Wider usage can include strange and charmed B species.",
         "≈5.28 GeV/c²")]:
        add(code,"Ground meson","x ∈ ℋ₀,  (j,P) = (0,−1),  "+expr,note,"0",mass=mass,math="geometry order")
    add("09322349","Ground meson","x ∈ ℋ₀,  (V,j,P,C) = (cc̄,1,−1,−1)",
        "Lowest vector charmonium state. The same valence pair in a spin singlet gives a different meson. Higher radial excitations are excluded.",
        "1","0","≈3096.9 MeV/c²",math="geometry order")


def interactions():
    add("09287415","Gauge quantum","x ∈ ℱ,  j = 1,  R ∈ {1,8}",
        "In the broken Standard Model these vector modes arise from the gauge connections. A spin-one bound state lies outside ℱ.",
        "1",math="geometry")
    add("09391223","Electromagnetic quantum","x ∈ ℱ,  (j,R,Q,m) = (1,1,0,0),  λ ∈ {−1,1}",
        "A single transverse quantum of the unbroken electromagnetic field. Self-conjugate. The gluon has a different color representation.",
        "1","0","0 eV/c² in the model",math="geometry")
    add("09289802","Color gauge quantum","x ∈ ℱ,  (j,R,Q,m) = (1,8,0,0)",
        "One of eight adjoint SU(3) gauge modes coupling to color. The zero mass parameter does not imply a freely propagating isolated particle.",
        "1","0","0 eV/c² in QCD",math="geometry")
    add("09314128","Weak gauge quantum","x ∈ ℱ,  (j,R) = (1,1),  m > 0,  Q ∈ {−1,0,1}",
        "Charged W modes and the neutral Z in the broken electroweak theory. The mass condition excludes the photon.",
        "1",mass="≈80.4 charged or 91.2 neutral GeV/c²",math="geometry order")
    add("09291633","Linearized gravity","k·k = 0,  λ ∈ {−2,2},  kᵘ hᵤᵥ = 0,  tr(h) = 0",
        "Hypothetical quantum of a transverse traceless metric perturbation in flat spacetime, coupled to stress-energy. A model prediction outside the Standard Model.",
        "2","0","0 eV/c² in this hypothesis",math="geometry analysis",anchors="frame")
    add("11516113","Gauge interaction","Dᵤ = ∂ᵤ + i Σₐ gₐ Aᵤᵃ Tₐ",
        "Local gauge coupling through a connection and its generators describes the three Standard Model gauge interactions. Gravity and other couplings are omitted.",
        math="geometry analysis",partial=True)
    add("11516439","Electromagnetic interaction","Dᵤ = ∂ᵤ + i e Q Aᵤ",
        "U(1) coupling on a field of charge eQ. The vector potential A is the photon field, and this term alone vanishes on a neutral field.",
        math="geometry analysis",anchors="constants")
    add("11516819","Strong interaction","Dᵤ = ∂ᵤ + i gₛ Σₐ₌₁⁸ Gᵤᵃ Tₐ",
        "Local SU(3) color coupling. The eight gluon fields act through color generators. The force between color-singlet nucleons is residual.",
        math="geometry analysis")
    add("06112681","Color gauge theory","ℒ = −¼Σₐ Gᵃᵤᵥ Gᵃᵘᵛ + Σf ψ̄f(i γᵘ Dᵤ − mf)ψf",
        "QCD with six quark flavors and the SU(3) field strength. Use the gauge-invariant classical action as the starting point for quantization.",
        math="geometry analysis",anchors="frame")
    add("11517210","Weak interaction","Dᵤʷ − ∂ᵤ = i g[ (Wᵤ⁺T₊ + Wᵤ⁻T₋)/√2 + Zᵤ(T₃ − Q sin²θ)/cos θ ]",
        "Weak part alone of the fermion coupling after electroweak breaking. Charged currents mix flavors and neutral currents also occur.",
        math="geometry analysis")
    add("06105314","Parity conservation","ΠHΠ⁻¹ = H,  Π² = 1",
        "Spatial inversion Π flips positions and momenta. A time-independent symmetry of the Hamiltonian H conserves parity. Weak processes can violate this condition.",
        math="geometry",anchors="frame time")
    add("14582535","Conjugate matter","N(p) = N(n) = N(e⁻) = 0,  N(p̄)+N(n̄)+N(e⁺) > 0",
        "Restricted to ordinary atomic constituents and their conjugates. Counts characterize a pure sample. Mixed matter and more general species are omitted.",
        math="order",anchors="matter",partial=True)


def atomic():
    common = dict(anchors="matter", math="order geometry")
    for code,z,n,j,mass,note in [
        ("09194052",2,2,0,"≈3727.38 MeV/c²","Bare helium-4 nucleus in its ground state. Helium-3 has the same charge and different neutron count."),
        ("09266287",1,1,1,"≈1875.61 MeV/c²","Bound proton–neutron ground state. A separated pair has the same counts and lacks binding."),
        ("09307719",1,0,"1/2","≈938.27 MeV/c²","Bare ordinary hydrogen nucleus in the protium reading. Other isotopes and solution complexes are outside this convention.")]:
        add(code,"Nuclear species",f"x ∈ 𝒩₀,  (Z,N,j) = ({z},{n},{j})",note,str(j),str(z),mass,**common)
    add("09375085","Atomic nucleus","Z ≥ 1,  N ≥ 0,  A = Z+N,  (A = 1 ∨ E < Eₛ)",
        "Localized system of protons and neutrons with no orbital electrons in the subsystem. A single proton or a bound state below all strong breakup thresholds Eₛ.",
        **common)
    add("14619225","Neutral atom","r = 1,  Z ≥ 1,  Nₑ = Z,  E < Eᵢ",
        "In an isolated bound system one nucleus with proton count Z retains Z electrons below its ionization threshold Eᵢ. Chemical behavior requires further dynamics.",
        charge="0",**common)
    for code,test in [("09315159","≠"),("09197815","<"),("09238294",">")]:
        add(code,"Atomic charge",f"r ≥ 1,  Q = Σᵢ Zᵢ − Nₑ,  Q {test} 0",
            "One atomic or molecular unit of r nuclei with bound electrons counted by Nₑ. Bare nuclear ions are allowed. A lone electron has r = 0.",**common)
    add("11481824","Nuclear binding","Δm = Z mₚ + N mₙ − M",
        "Subtract bare nuclear mass M from the sum of free nucleon masses. A neutral atom’s mass would include electrons and electronic binding.",anchors="matter constants")
    add("09219592","Beta emission","Q(ℓ) = ±1,  (Z,A) → (Z−Q(ℓ),A) + ℓ + ν′",
        "ℓ is the emitted first-family charged lepton of charge Q in nuclear beta decay. ν′ is ν̄ₑ for an electron and νₑ for a positron. Speed varies continuously.",
        "1/2",mass="≈0.511 MeV/c²",anchors="matter time")
    add("13438521","Beta decay","(Z,A) → (Z+1,A) + e⁻ + ν̄ₑ  ∨  (Z,A) → (Z−1,A) + e⁺ + νₑ",
        "Nuclear weak decay with one emitted charged lepton in the leading channel. The transition must be energetically allowed. Electron capture is a different reading.",
        anchors="matter time",math="order")
    add("09391089","Photoionization","γ + X → X⁺ + e⁻,  hν = Eᵢ + Kₑ + Kᵣ",
        "One photon ionizes a stationary neutral atom or molecule X. Eᵢ includes the residual state. Kₑ and Kᵣ are electron and recoil kinetic energies.",
        "1/2","-1","≈0.511 MeV/c²",anchors="matter frame motion",math="order")
    add("09285648","Unbound electron","x ∈ ℱ,  (j,R,Q,g) = (½,1,−1,1),  E > 0",
        "Electron in the scattering continuum of an isolated short-range binding potential, with energy measured from its threshold. A conducting solid requires a different description.",
        "1/2","-1","≈0.511 MeV/c²",anchors="matter frame",math="geometry order")
    add("09468447","Valence shell","Q = −1,  n = max{nᵢ ∣ Nᵢ > 0}",
        "Electron in the outermost occupied shell of an independent-electron atom. A closed shell need not bond, and inner d electrons can participate in bonding.",
        "1/2","-1","≈0.511 MeV/c²",anchors="matter",math="order",partial=True)
    add("13531435","Pair production","γ + X → e⁻ + e⁺ + X,  Eγ ≥ 2mₑc²(1 + mₑ/M)",
        "One photon converts in the field of an initially stationary nucleus X of mass M that recoils without excitation. In empty space the two-body final state alone is forbidden.",
        anchors="matter frame motion constants",math="order geometry")


def rules():
    if not RULES:
        for populate in (elementary,hadrons,interactions,atomic):
            populate()
    return RULES


def records(path):
    mapping = rules()
    seen = set()
    rows = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            code = obj["concept"]
            if code not in mapping:
                continue
            label = obj["label"]
            if obj["pos"] != "noun" or label in rows:
                raise ValueError("Unexpected part of speech or duplicate label " + label)
            rows[label] = dict(label=label, **mapping[code])
            seen.add(code)
    if seen != set(mapping):
        raise ValueError("Missing expected concepts " + str(sorted(set(mapping)-seen)))
    return [rows[label] for label in sorted(rows)]


def generate(src,dest):
    rows = records(src)
    with open(dest,"w",encoding="utf-8",newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+"\n")


if __name__ == "__main__":
    generate(*sys.argv[1:])
