"""Run with python3 build/test_build.py all.jsonl."""
import json
import math
from pathlib import Path
import sys
import unittest

import build


def rows(filename):
    with open(filename, encoding='utf-8') as stream:
        yield from map(json.loads, stream)


def closed_interior(box, point):
    return all(a < x < b for (a, b), x in zip(box, point))


def external_contact(a, b):
    gaps = [max(l, m)-min(r, n) for (l, r), (m, n) in zip(a, b)]
    return max(gaps) == 0


def under(a, b):
    return a[2][1] < b[2][0] and all(
        max(l, m) <= min(r, n) for (l, r), (m, n) in zip(a[:2], b[:2]))


def winding(path):
    # About the origin. The example segments miss the origin.
    assert path[0] == path[-1]
    total = sum(math.atan2(x*v-y*u, x*u+y*v)
                for (x, y), (u, v) in zip(path, path[1:]))
    return total/(2*math.pi)


def surround(sites):
    # For nonzero planar sites, a gap of at least pi leaves an empty open half-plane.
    angle = sorted(math.atan2(y, x) for x, y in sites)
    return max(b-a for a, b in zip(angle, angle[1:]+[angle[0]+2*math.pi])) < math.pi


class SpatialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build.records(source)
        cls.index = {r['label']: r for r in cls.result}
        cls.original = {r['label']: r for r in rows(source) if r['label'] in cls.index}

    def test_inventory(self):
        self.assertEqual(self.result, build.records(source))
        self.assertEqual(len(self.index), len(self.result))
        self.assertEqual(self.index.keys(), self.original.keys())
        self.assertEqual(sorted(self.index), list(self.index))
        self.assertEqual({x['concept'] for x in self.original.values()}, set(build.RULES))
        for item in self.result+list(build.EXTRA.values()):
            self.assertTrue(set(item['anchors']) <= set(build.ANCHORS))
            self.assertTrue(set(item['modules']) <= set(build.MODULES))
            self.assertTrue(item['modules'] and item['anchors'] and item['note'])
            self.assertIn(item['level'], ('model', 'partial'))
            self.assertNotIn(';', item['note'])
            self.assertNotIn(':', item['note'])
            self.assertTrue(item['formula'].strip())

    def test_separate_supplement(self):
        s = Path(__file__).with_name('supplement.jsonl')
        self.assertEqual(list(rows(s)), [build.EXTRA[k] for k in sorted(build.EXTRA)])
        self.assertFalse(set(build.EXTRA) & self.index.keys())
        for key, item in build.EXTRA.items():
            self.assertTrue(key.startswith('prep_'))
            self.assertTrue(item['english'] and item['spelling'])
        for word in ['in', 'above', 'below', 'under', 'around']:
            self.assertEqual(build.EXTRA[f'prep_{word}_locative']['spelling'], word)

    def test_polysemy(self):
        for key in ('above_s4', 'below_s1', 'in_s7', 'around_s1', 'around_s2',
                    'around_s4', 'around_s6', 'around_s8', 'around_s9', 'under_s1',
                    'under_s8', 'under_s9', 'near_s8', 'surround_s2', 'rotate_s1'):
            self.assertIn(key, self.index)
        for key in ('above_s2', 'below_s3', 'in_s6', 'around_s5', 'around_s10',
                    'under_s2', 'under_s5', 'under_s7', 'under_s10', 'near_s9'):
            self.assertNotIn(key, self.index)
        self.assertIn('sd(', self.index['in_s7']['formula'])
        self.assertIn('int(B)', build.EXTRA['prep_in_locative']['formula'])
        self.assertEqual(self.original['in_s7']['pos'], 'adverb')

    def test_vertical(self):
        self.assertIn('h(x) > h(y)', self.index['above_s4']['formula'])
        self.assertIn('h(x) < h(y)', self.index['below_s1']['formula'])
        self.assertIn('P(A) ∩ P(B)', build.EXTRA['prep_under_locative']['formula'])
        a = ((0,1),(0,1),(0,1))
        b = ((0,1),(0,1),(2,3))
        c = ((5,6),(0,1),(2,3))
        self.assertTrue(under(a,b))
        self.assertFalse(under(b,a))
        self.assertLess(a[2][1],c[2][0])
        self.assertFalse(under(a,c))
        self.assertFalse(under(a,((0,1),(0,1),(1,2))))

    def test_boundary(self):
        self.assertIn('int(A) ∩ int(B) = ∅', self.index['abut_s1']['formula'])
        a = ((0,1),(0,1))
        self.assertFalse(closed_interior(a,(1,0.5)))
        self.assertTrue(closed_interior(a,(0.999,0.5)))
        self.assertTrue(external_contact(a,((1,2),(1,2))))
        self.assertFalse(external_contact(a,((0.9,2),(0,1))))
        self.assertFalse(external_contact(a,((1.1,2),(0,1))))

    def test_around(self):
        self.assertIn('conv(A)', self.index['around_s8']['formula'])
        self.assertIn('2π', build.EXTRA['prep_around_path']['formula'])
        sites = [(1,0),(0,1),(-1,0),(0,-1)]
        self.assertTrue(surround(sites))
        self.assertFalse(surround(sites[:-1]))
        loop = sites+[sites[0]]
        self.assertAlmostEqual(winding(loop),1)
        self.assertAlmostEqual(winding(loop[::-1]),-1)
        self.assertAlmostEqual(winding(loop+loop[::-1][1:]),0)
        self.assertNotEqual(loop[0],loop[1])
        self.assertEqual(loop[0],loop[-1])

    def test_motion_and_arrival(self):
        # For B = [0,4] the signed distance to the boundary has this simple form.
        def sd(x):
            return min(x,4-x)
        self.assertIn('sd(p₁,B) > sd(p₀,B)', self.index['in_s7']['formula'])
        self.assertIn('p₁ ∈ int(B)', self.index['enter_s1']['formula'])
        self.assertGreater(sd(-1),sd(-2))
        self.assertLess(sd(-1),0)
        self.assertEqual(sd(0),0)
        self.assertGreater(sd(1),0)
        self.assertLess(sd(3),sd(2))
        self.assertGreater(sd(3),0)
        # A continuous round trip moves without net displacement.
        self.assertIn('p(s) ≠ p(t)', self.index['move_s6']['formula'])
        self.assertIn('Xᵢ(t) = Xᵢ(0)', self.index['rest_s8']['formula'])
        path = [1, 2, 1]
        self.assertEqual(path[0],path[-1])
        self.assertTrue(any(x != path[0] for x in path))

    def test_direction(self):
        self.assertEqual(len(set(build.rose)),32)
        for i, key in enumerate(build.rose):
            self.assertEqual(build.RULES[key]['formula'], f'v = b({11.25*i:g}°)')
        for word, angle in [('north_s3',0),('east_s1',90),('south_s3',180),('west_s2',270),
                            ('north_northeast_s1',22.5),('north_northwest_s1',337.5)]:
            self.assertIn(f'b({angle}°)',self.index[word]['formula'])
        self.assertIn('−b(0°)',self.index['northerly_s3']['formula'])
        self.assertNotIn('−b(0°)',self.index['northbound_s1']['formula'])


if __name__ == '__main__':
    source = sys.argv.pop(1)
    unittest.main()
