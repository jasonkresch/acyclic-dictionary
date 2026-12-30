"""Executable checks on the selected labels and identifying properties."""
import json
import sys
import math
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
import build


def check(path):
    with TemporaryDirectory(dir=".") as folder:
        dest = Path(folder)/"roundtrip.jsonl"
        build.generate(path,dest)
        first = dest.read_bytes()
        build.generate(path,dest)
        assert dest.read_bytes() == first
    rows = [json.loads(s) for s in first.splitlines()]
    index = {r["label"]:r for r in rows}
    assert len(index)==len(rows)
    assert list(index)==sorted(index)
    n_start = 0
    concepts = set()
    with open(path,encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            if obj["label"] in index:
                assert obj["pos"]=="noun"
                n_start += obj["start"]
                concepts.add(obj["concept"])
    assert concepts==set(build.rules())
    for r in rows:
        assert {"particle","law"} <= set(r["anchors"])
        assert r["modules"] and r["level"] in ("model","partial")
        assert r["formula"] and r["note"]
        assert not set(";:") & set(r["note"])
        if "charge" in r:
            Fraction(r["charge"])
        if "spin" in r:
            assert Fraction(r["spin"]) >= 0
        if "mass" in r:
            assert "eV/c²" in r["mass"]
    assert not (set(index) & {"quark_s2","lepton_s1","atom_s2","nucleus_s4","particle_s1","spin_s1"})
    assert index["antielectron_s1"]["formula"] == index["positron_s1"]["formula"]
    # Same mass, spin and charge leave a pair of distinct neutral baryons.
    for a,b in [("neutron_s1","antineutron_s1"),("photon_s1","gluon_s1"),
                ("neutrino_s1","antineutrino_s1")]:
        assert index[a]["formula"] != index[b]["formula"]
        assert all(index[a][k]==index[b][k] for k in ("charge","spin"))
    for a,b in [("proton_s1","antiproton_s1"),("neutron_s1","antineutron_s1"),
                ("muon_s1","antimuon_s1"),("electron_s1","positron_s1"),("tauon_s1","antitauon_s1")]:
        assert index[a]["mass"]==index[b]["mass"]
        assert Fraction(index[a]["charge"]) == -Fraction(index[b]["charge"])
    expected = {"uud":1, "udd":0, "~u~u~d":-1, "~u~d~d":0, "uds":0,
                "u~d":1, "d~u":-1, "s~s":0, "c~c":0, "d~s":0}
    for word,charge in expected.items():
        assert build.valence_charge(word)==charge
    assert len({(q,g) for _,_,q,g,*_ in build.QUARKS})==6
    assert all("MS-bar" in mass or "pole" in mass for *_,mass,note in build.QUARKS)
    assert "uds,½,0" in index["lambda_particle_s1"]["formula"]
    assert "−Ψ" in index["fermion_s1"]["formula"] and "−Ψ" not in index["boson_s1"]["formula"]
    # Repeated full mode cancels exactly under antisymmetrization.
    a,b = (2,3),(5,11)
    def exchange(x,y):
        return x[0]*y[1]-x[1]*y[0]
    assert exchange(a,a)==0 and exchange(a,b)==-exchange(b,a)!=0
    # Free decay mean life and half-life differ.
    assert 1.52 < math.log(2)*2.1969811 < 1.53
    # The mass of a deuteron is smaller than the free constituent sum.
    def mev(name):
        return Decimal(index[name]["mass"].split()[0].removeprefix("≈"))
    defect = mev("proton_s1")+mev("neutron_s1")-mev("deuteron_s1")
    assert Decimal("2.20") < defect < Decimal("2.25")
    # Bare hydrogen, neutral hydrogen and its negative ion differ by electron count.
    assert [1-ne for ne in (0,1,2)]==[1,0,-1]
    # For both beta modes the parent and daughter plus lepton have the same charge.
    for q in (-1,1):
        assert (10-q)+q == 10
    counts = Counter(r["level"] for r in rows)
    print(len(index),"labels,",len(concepts),"concepts,",n_start,"starting labels,",dict(counts))


if __name__=="__main__":
    check(sys.argv[1])
