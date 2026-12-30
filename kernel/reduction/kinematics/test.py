"""Local structural checks and executable examples for the physical readings."""
from fractions import Fraction as Q
from math import atan2, cos, dist, hypot, isclose, pi, sin, sqrt
from pathlib import Path
import unittest

header, *rows = Path(__file__).with_name("defs.tsv").read_text(encoding="utf-8").splitlines()
data = {r[0]: r for r in (line.split("\t") for line in rows)}
external = {"ampere_s2", "kelvin_s1", "candela_s1", "mole_s1"}


class PhysicalExamples(unittest.TestCase):
    def test_DAG(self):
        self.assertEqual(header.split(), "label level group inputs assumptions formula note".split())
        self.assertEqual(len(rows), len(data))
        packages = set("math frame time region fields gravity dynamics stats bonds constants si convention context life design signal".split())
        done = set(external)
        def visit(label, stack):
            if label in done:
                return
            self.assertNotIn(label, stack)
            name, level, group, inputs, assumptions, formula, note = data[label]
            self.assertIn(level, ("model", "partial"))
            self.assertTrue(group and assumptions and formula and note)
            self.assertLessEqual(set(assumptions.split()), packages)
            self.assertFalse(";" in note or ":" in note)
            for dep in inputs.split():
                visit(dep, stack | {label})
            done.add(label)
        for label in data:
            visit(label, set())

    def test_mass_units(self):
        self.assertIn("0.45359237", data["pound_s1"][5])
        lb = Q("0.45359237")
        grain = lb / 7000
        self.assertEqual(grain * 10**6, Q("64.79891"))
        self.assertEqual(480 * grain, Q("0.0311034768"))
        self.assertNotEqual(480 * grain, lb / 16)
        self.assertEqual(lb / 16, Q("0.028349523125"))

    def test_capacity(self):
        self.assertIn("2150.42", data["quart_s3"][5])
        self.assertIn("231", data["gallon_s1"][5])
        self.assertIn("4.54609", data["gallon_s2"][5])
        inch_cm = Q("91.44") / 3 / 12
        liquid = 231 * inch_cm**3 / 8
        dry = Q("2150.42") * inch_cm**3 / 64
        imperial = Q("4.54609") * 1000 / 8
        self.assertEqual(liquid, Q("473.176473"))
        self.assertEqual(dry, Q("550.6104713575"))
        self.assertEqual(imperial / 20 / 8, Q("3.5516328125"))
        self.assertTrue(liquid < dry < imperial)

    def test_frustum(self):
        self.assertIn("0 < h < 1", data["frustum_s1"][5])
        def trapezoid(base, apex, h):
            if not 0 < h < 1:
                raise ValueError
            return [(1-h)*b+h*apex for b in base]
        self.assertEqual(trapezoid([-4, 4], 2, 0.5), [-1, 3])
        for h in [0, 1, 1.1]:
            with self.assertRaises(ValueError):
                trapezoid([-4,4], 2, h)

    def test_motion(self):
        self.assertIn("d(p(s),p(t))", data["move_s6"][5])
        def direct(path):
            steps = [dist(x,y) for x,y in zip(path,path[1:])]
            return min(steps) > 0 and isclose(sum(steps),dist(path[0],path[-1]))
        self.assertTrue(direct([(0,0), (1,1), (3,3)]))
        self.assertFalse(direct([(0,0), (1,0), (1,1)]))
        self.assertFalse(direct([(0,0), (1,0), (0,0)]))
        self.assertFalse(direct([(0,0), (0,0), (1,1)]))

    def test_bearings(self):
        self.assertIn("atan2", data["bearing_s2"][5])
        def direction(east, north):
            if not hypot(east,north):
                raise ValueError
            return atan2(east,north) % (2*pi)
        def nne(theta):
            return cos(theta-pi/8) >= cos(pi/16)
        self.assertTrue(nne(direction(sin(pi/8),cos(pi/8))))
        self.assertFalse(nne(direction(-sin(pi/8),cos(pi/8))))
        self.assertFalse(nne(direction(0,1)))
        self.assertAlmostEqual(direction(1,0),pi/2)
        with self.assertRaises(ValueError):
            direction(0,0)

    def test_contact(self):
        self.assertIn("int(A)",data["abut_s1"][5])
        def abut(a,b):
            # Axis-aligned unit cubes parameterized by lower corner.
            return max(abs(x-y) for x,y in zip(a,b)) == 1
        self.assertTrue(abut((0,0,0),(1,1,1)))
        self.assertFalse(abut((0,0,0),(.5,0,0)))
        self.assertFalse(abut((0,0,0),(0,0,1.01)))

    def test_resonance(self):
        self.assertIn("F₀/k", data["resonance_s2"][5])
        def resonant(omega,b):
            k, m, f = 4, 1, .01
            amplitude = f / hypot(k-m*omega**2, b*omega)
            return abs(omega-sqrt(k/m)) <= .1 and amplitude >= 10*f/k
        self.assertTrue(resonant(2,.05))
        self.assertFalse(resonant(0,.05))
        self.assertFalse(resonant(2,2))

    def test_gravity_and_load(self):
        self.assertIn("c′·W > 0", data["fall_s13"][5])
        def fall(v, nongrav):
            return v * (-9.81) > 0 and sum(map(abs, nongrav)) == 0
        self.assertTrue(fall(-3,[]))
        self.assertFalse(fall(3,[]))
        self.assertFalse(fall(-3,[4,-4]))
        self.assertIn("−F·n",data["pressure_s1"][5])
        def pressure(force, normal, area):
            return -sum(x*y for x,y in zip(force,normal))/area
        self.assertEqual(pressure((4,-10),(0,1),2),5)
        self.assertEqual(pressure((4,0),(0,1),2),0)


if __name__ == "__main__":
    unittest.main()
