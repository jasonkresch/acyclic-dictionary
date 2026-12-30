"""Independent checks of local recursion and illustrative special cases."""
from pathlib import Path
from math import isclose, sqrt
import unittest

raw = Path(__file__).with_name("defs.tsv").read_text(encoding="utf-8").splitlines()
rows = [row.split("\t") for row in raw[1:]]
defs = {row[0]: row for row in rows}


class Checks(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(raw[0].split("\t"), "label level group inputs assumptions formula note".split())
        self.assertEqual(len(defs), len(rows))
        seen = set()
        def depth(key, trail):
            if key in trail:
                self.fail("cycle involving " + key)
            if key not in defs:
                return 0
            seen.add(key)
            return 1 + max((depth(i, trail | {key}) for i in defs[key][3].split()), default=0)
        for label, level, group, deps, packages, formula, note in rows:
            self.assertIn(level, ["partial", "model"])
            self.assertTrue(group and packages and formula and note)
            self.assertNotIn(label, deps.split())
            self.assertGreater(depth(label, set()), 0)
        self.assertEqual(seen, set(defs))
        self.assertGreaterEqual(depth("epicyclic_train_s1",set()), 6)
        self.assertGreaterEqual(depth("pulmonary_vein_s1",set()), 7)

    def test_carrier_mesh(self):
        self.assertIn("ωᵢ−Ω",defs["epicyclic_train_s1"][6])
        def mesh(a,b,carrier):
            return isclose(20*(a-carrier)+40*(b-carrier),0,abs_tol=1e-9)
        self.assertTrue(mesh(6,-3,0))
        self.assertTrue(mesh(8,-1,2))
        self.assertFalse(mesh(8,-4,2))

    def test_bound_orbit(self):
        self.assertIn("μ", defs["orbit_s1"][5])
        def bound(v_rad,v_tan):
            return (v_rad**2 + v_tan**2)/2 < 1 and v_tan != 0
        self.assertTrue(bound(0,1))
        self.assertFalse(bound(.5,0))
        self.assertFalse(bound(0,1.5))

    def test_resonance(self):
        self.assertIn("ζ",defs["resonance_s2"][5])
        def gain(r,z):
            return 1/sqrt((1-r*r)**2+4*z*z*r*r)
        self.assertAlmostEqual(gain(1,.01),50)
        self.assertLess(gain(2,.01),1)
        self.assertLess(gain(1,.9),1)

    def test_return(self):
        self.assertIn("cΔ/2",defs["radar_s1"][5])
        def distance(t):
            return 3e8*t/2 if t > 0 else None
        self.assertEqual(distance(2e-6),300)
        self.assertIsNone(distance(-1))
        self.assertNotEqual(distance(2e-6),600)

    def test_dashes(self):
        alphabet = defs["morse_code_s1"][5].split("(")[-1].rstrip(")").split(", ")
        self.assertEqual(len(set(alphabet)),26)
        code = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",alphabet))
        self.assertEqual([code[c] for c in "SOS"],["...","−−−","..."])
        self.assertNotEqual(code["I"],code["E"])
        self.assertTrue(all(set(m) <= set(".−") for m in alphabet))

    def test_capacity(self):
        self.assertIn("V_residual",defs["vital_capacity_s1"][5])
        volumes = [6,4.5,3.2,1.2]
        out = [a-b for a,b in zip(volumes,volumes[1:])]
        self.assertTrue(all(flow >= 0 for flow in out))
        self.assertAlmostEqual(sum(out),4.8)
        self.assertLess(sum(out),volumes[0])
        self.assertFalse(all(flow >= 0 for flow in [1,-.5,3]))
        
if __name__ == "__main__":
    unittest.main()
