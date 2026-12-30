"""Regression examples for selected readings. Only local defs.tsv is read."""
import math
import re
import unittest
from pathlib import Path

lines = Path(__file__).with_name("defs.tsv").read_text(encoding="utf-8").splitlines()
table = [s.split("\t") for s in lines[1:]]
rows = {r[0]: r for r in table}

def formula(label):
    return rows[label][5]

def count_baryons(nq, nqbar):
    return (nq - nqbar) / 3

def column(z):
    ends = [0, 2, 10, 18, 36, 54, 86, 118]
    if not 1 <= z <= 118:
        raise ValueError("outside the stipulated table")
    r = next(i for i, b in enumerate(ends) if b >= z)
    n = [0, 1, 6, 6, 16, 16, 0, 0][r]
    shift = [0, 30, 24, 24, 14, 14, 0, 0][r] if z > ends[r] - n else 0
    return (r, z - ends[r-1] + shift)

class Tests(unittest.TestCase):
    def test_graph(self):
        self.assertEqual(lines[0].split("\t"), "label level group inputs assumptions formula note".split())
        self.assertEqual(len(rows), len(table))
        done = set()
        def visit(k, trail):
            self.assertNotIn(k, trail)
            if k in done or k not in rows:
                return
            r = rows[k]
            self.assertEqual(len(r), 7)
            self.assertIn(r[1], {"model", "partial"})
            self.assertTrue(r[4] and r[5] and r[6])
            for dep in r[3].split():
                visit(dep, trail | {k})
            done.add(k)
        for k in rows:
            visit(k, set())

    def test_charge_and_baryon_signs(self):
        self.assertIn("Nq − Nq̄", formula("baryon_number_s1"))
        self.assertEqual(count_baryons(3, 0), 1)
        self.assertEqual(count_baryons(0, 3), -1)
        self.assertEqual(count_baryons(1, 1), 0)
        self.assertEqual(count_baryons(4, 1), 1)
        self.assertIn("Q < 0", formula("negative_charge_s1"))
        for np, ne, negative in [(5,6,True),(6,6,False),(6,5,False)]:
            self.assertEqual(np-ne < 0, negative)

    def test_table_placement(self):
        self.assertIn("54,86,118", formula("periodic_table_s1"))
        self.assertEqual(len({column(z) for z in range(1,119)}), 118)
        self.assertEqual(column(2), (1,32))
        self.assertEqual(column(21), (4,17))
        self.assertEqual(column(57), (6,3))
        self.assertEqual(column(71), (6,17))
        self.assertEqual(column(118), (7,32))
        self.assertRaises(ValueError, column, 119)
        self.assertRaises(ValueError, column, 0)

    def test_units(self):
        self.assertIn("10⁻⁴ T", formula("gauss_s1"))
        self.assertIn("(10⁻² m)²", formula("maxwell_s1"))
        self.assertAlmostEqual(1e-4 * 0.01**2, 1e-8, places=15)
        self.assertIn("lm/(10⁻² m)²", formula("phot_s1"))
        self.assertEqual(1/0.01**2, 10000)
        self.assertNotEqual(1/0.01**2, 1/10000)
        self.assertIn("10/4π", formula("gilbert_s1"))
        self.assertAlmostEqual(10/(4*math.pi), 0.7958, places=4)

    def test_capillary_sign(self):
        self.assertIn("cos θ", formula("capillary_action_s1"))
        def height(angle, r):
            return 2*0.072*math.cos(math.radians(angle))/(1000*9.81*r)
        self.assertGreater(height(45,.001), 0)
        self.assertLess(height(135,.001), 0)
        self.assertAlmostEqual(height(90,.001), 0)
        self.assertAlmostEqual(height(45,.001), 2*height(45,.002))

    def test_equal_beams(self):
        self.assertIn("cos δ", formula("fringe_s3"))
        intensity = lambda n: 2 + 2*math.cos(n*math.pi)
        self.assertAlmostEqual(intensity(2), 4)
        self.assertAlmostEqual(intensity(3), 0)
        self.assertAlmostEqual(intensity(.5), 2)

    def test_hydrates(self):
        gypsum = formula("gypsum_s1").split(" ∧")[0]
        plaster = formula("plaster_of_paris_s1").split(",")[0]
        self.assertEqual(gypsum, "CaSO₄·2H₂O")
        self.assertEqual(plaster, "CaSO₄·½H₂O")
        self.assertNotEqual(gypsum, plaster)
        self.assertIn("= 9", formula("aragonite_s1"))
        self.assertIn("= 6", formula("calcite_s1"))

    def test_stereochemistry(self):
        def pattern(label):
            return re.findall(r"[RL]", formula(label).split(" = ")[-1])
        a,b = map(pattern, ["glucose_s1","galactose_s1"])
        self.assertEqual(a,list("RLRR"))
        self.assertEqual([i for i,(x,y) in enumerate(zip(a,b),2) if x!=y], [4])
        self.assertIn("1→4", formula("lactose_s1"))
        self.assertIn("1↔2", formula("sucrose_s1"))

    def test_dilution_and_ph(self):
        self.assertIn("−log", formula("ph_s1"))
        self.assertIn("V′ > V", formula("diluted_s1"))
        def ph(c):
            if c <= 0:
                raise ValueError("positive concentration required")
            return -math.log10(c)
        self.assertRaises(ValueError,ph,0)
        self.assertEqual(ph(.001),3)
        self.assertEqual(ph(.001 / 10),4)

if __name__ == "__main__":
    unittest.main()
