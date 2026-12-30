"""Run as a script with the baseline inventory as the only argument."""
import collections
import datetime
import json
import math
import os
import re
import sys
import tempfile
from fractions import Fraction as Q

sys.dont_write_bytecode = True
import build


def dimensions(base):
    powers = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
    out = collections.Counter()
    for token in base.split():
        match = re.fullmatch(r"(kg|m|s|A|K|cd|sr)(-?[0-9]+)?",token.translate(powers))
        assert match, token
        out[match[1]] += int(match[2] or 1)
    return tuple(out[u] for u in ("kg","m","s","A","K","cd","sr"))


def parse_number(text):
    p = text.translate(str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789"))
    if " × 10" in p:
        a, b = p.split(" × 10")
        return Q(a.strip("()"))*Q(10)**int(b)
    if text.startswith("10") and len(text)>2 and text[2] in "⁻¹²³⁴⁵⁶⁷⁸⁹":
        return Q(10)**int(p[2:])
    return Q(p.strip("()") or 1)


def main(path):
    with tempfile.TemporaryDirectory(dir=".") as directory:
        out = os.path.join(directory,"test.jsonl")
        build.generate(path,out)
        with open(out,"rb") as f:
            one = f.read()
        build.generate(path,out)
        with open(out,"rb") as f:
            assert one == f.read()
    rows = [json.loads(line) for line in one.splitlines()]
    index = {r["label"]:r for r in rows}
    assert len(index) == len(rows)
    assert list(index) == sorted(index)
    modules = set("identity logic predicates sets relations arithmetic order analysis geometry".split())
    anchors = set("frame region motion scale context time particle constants si matter law convention".split())
    for row in rows:
        assert row["level"] in ("model","partial")
        assert row["modules"] and set(row["modules"]) <= modules
        assert row["anchors"] and set(row["anchors"]) <= anchors
        assert row["formula"] and row["note"]
        assert not set(";:") & set(row["note"])
    assert index["metre_s1"]["formula"] == index["meter_s1"]["formula"]
    assert index["second_s1"]["family"] != index["second_s6"]["family"]
    assert not {"metre_s2","meter_s2","newton_s1","force_s1","planck_length_s1"} & index.keys()
    scales = {}
    n_start = 0
    with open(path,encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            label, key = obj["label"], obj["concept"]
            if label in index:
                n_start += obj["start"]
                assert obj["pos"] == "noun"
                if key in build.SCALES:
                    q, base = build.SCALES[key]
                    expr = index[label]["formula"]
                    assert expr.endswith(" "+base)
                    assert parse_number(expr[4:-len(base)].strip()) == q
                    scales[label] = q, dimensions(base)

    def scale(name):
        return scales[name][0]

    def relation(a,b,c,sign=1):
        qa,da = scales[a]
        qb,db = scales[b]
        qc,dc = scales[c]
        assert qa == qb*qc**sign, a
        assert da == tuple(x + sign*y for x,y in zip(db,dc)), a

    assert 12*scale("inch_s1") == scale("foot_s2") == Q("0.3048")
    assert scale("survey_mile_s1") > scale("mile_s1")
    assert scale("acre_s1") * 640 == scale("square_mile_s1")
    assert 8*scale("pint_s1") == scale("gallon_s2") == Q("0.00454609")
    assert 8*scale("pint_s3") == scale("gallon_s1") == Q("0.003785411784")
    assert 64*scale("pint_s2") == scale("bushel_s1") == Q("2150.42")*scale("inch_s1")**3
    assert scale("pint_s1") > scale("pint_s2") > scale("pint_s3")
    assert scale("ounce_s1") == 480*scale("grain_s6")
    assert scale("ounce_s2")*16 == scale("pound_s1") == 7000*scale("grain_s5")
    assert scale("kilocalorie_s1") == 1000*scale("small_calorie_s1")
    assert scale("phot_s1") == 10000*scale("lux_s1")
    assert scale("electron_volt_s1") == Q("1.602176634e-19")
    relation("square_foot_s1","foot_s2","foot_s2")
    relation("cubic_foot_s1","square_foot_s1","foot_s2")
    relation("dyne_s1","gram_s1","gal_s2")
    relation("erg_s1","dyne_s1","centimeter_s1")
    relation("pascal_s1","newton_s2","square_metre_s1",-1)
    relation("kilowatt_hour_s1","kilowatt_s1","hour_s1")
    relation("joule_s1","volt_s1","coulomb_s1")
    relation("weber_s1","tesla_s1","square_metre_s1")
    assert scale("maxwell_s1") == scale("gauss_s1")*scale("centimetre_s1")**2
    relation("farad_s1","coulomb_s1","volt_s1",-1)
    relation("lux_s1","lumen_s1","square_metre_s1",-1)
    # Gregorian century exceptions and a Sunday-based weekday origin.
    for year in range(1600,2401):
        leap = year%4 == 0 and (year%100 != 0 or year%400 == 0)
        assert (datetime.date(year,3,1)-datetime.date(year,2,28)).days == 1 + leap
    for offset,day in enumerate(("sunday","monday","tuesday","wednesday","thursday","friday","saturday")):
        assert index[day+"_s1"]["formula"] == f"d mod 7 = {offset}"
    # SI and Planck scales, using physical constants as independent inputs.
    c, h, gravity = 299792458, 6.62607015e-34, 6.67430e-11
    lp = math.sqrt(h*gravity/(2*math.pi*c**3))
    assert abs(lp - 1.616255e-35) < 0.000018e-35
    assert math.isclose(c*31557600,9460730472580800)
    assert Q("6.02214076e23")*Q("1.380649e-23") == Q("8.31446261815324")
    # The greatest span on a box axis differs from the Euclidean diameter.
    corners = [(0,0),(3,0),(0,4),(3,4)]
    span = max((x[axis]-y[axis]) for x in corners for y in corners for axis in (0,1))
    assert span == 4 and math.dist(corners[0],corners[-1]) == 5
    # Out and back. Distance is positive although displacement vanishes.
    x = [0,3,0]
    assert sum(abs(u-v) for u,v in zip(x,x[1:]))/2 == 3 and x[-1]-x[0] == 0
    print(len(rows),"labels,",len(build.rules()),"concepts,",n_start,"starting labels,",len(scales),"checked scale expressions")


if __name__ == "__main__":
    main(sys.argv[1])
