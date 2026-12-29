"""The oracle below operates by set saturation and does not call the solver."""
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

import lexicon as lx

FIXTURE = Path(__file__).parent / "fixtures" / "toy.jsonl"


def oracle(opts):
    for size in range(len(opts) + 1):
        for given in combinations(opts, size):
            known = set(given)
            while True:
                new = {v for v, choices in opts.items() if any(req <= known for req in choices.values())}
                if new <= known:
                    break
                known.update(new)
            if len(known) == len(opts):
                return size


class Structure(unittest.TestCase):
    def test_originals_are_never_erased(self):
        reports = [lx.analyze(FIXTURE, mode=m) for m in lx.MODES]
        self.assertEqual([r["bounds"]["upper"] for r in reports], [2, 2, 1])
        self.assertEqual(reports[0]["original_graph"], reports[-1]["original_graph"])
        self.assertEqual(reports[0]["original_graph"]["cyclic_senses"], 4)
        self.assertEqual(reports[0]["original_graph"]["senses_on_cycles_after_lemma_merge"], 5)
        self.assertEqual(reports[0]["inventory"]["target_senses"], 5)
        self.assertEqual(reports[0]["inventory"]["support_senses"], 1)
        self.assertNotIn("g2", {x["key"] for x in reports[-1]["order"]})
        self.assertEqual(lx.analyze(FIXTURE), reports[0])

    def test_mutations_fail_closed(self):
        for field, value in (("links", []), ("links", ["?"]), ("links", ["@ghost"]),
                             ("links", ["unlisted"]), ("status", "draft"), ("source", "")):
            with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as temp:
                lines = FIXTURE.read_text().splitlines()
                first = json.loads(lines[0])
                first["glosses"][0][field] = value
                lines[0] = json.dumps(first)
                file = Path(temp) / "input"
                file.write_text("\n".join(lines))
                with self.assertRaises(ValueError):
                    lx.analyze(file)

    def test_duplicate_and_unreviewed(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "input"
            p.write_text(FIXTURE.read_text() * 2)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                lx.analyze(p)
            p.write_text(FIXTURE.read_text().replace("fixture/mock-decision", ""))
            with self.assertRaisesRegex(ValueError, "review"):
                lx.analyze(p, mode="reviewed")

    def test_grammar_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "input"
            p.write_text(FIXTURE.read_text().replace('"links": ["v02"]', '"links": ["@g"]', 1))
            grammar = Path(temp) / "grammar.json"
            grammar.write_text('{"g":"toy rule"}')
            report = lx.analyze(p, grammar)
            self.assertEqual(report["used_grammar"], ["@g"])
            self.assertEqual(report["inventory"]["grammar_assumptions"], {"g": "toy rule"})

    def test_disjoint_closed_groups_without_mandatory_edges(self):
        opts = {s: {"A": frozenset([a]), "B": frozenset([b])}
                for s, a, b in (("a","b","c"), ("b","c","a"), ("c","a","b"))}
        self.assertEqual(lx.disjoint_obstructions(opts), [["a", "b", "c"]])
        self.assertEqual(lx.solve(opts, 3, 5)[2], 1)

    def test_bad_certificate(self):
        opts = {"s": {"0": frozenset(["s"])}}
        with self.assertRaises(ValueError):
            lx.verify(opts, [{"id":"s","depth":1,"key":"0"}], [])
        with self.assertRaises(ValueError):
            lx.verify(opts, [{"id":"s","depth":0,"key":None}], [["s"], ["s"]])
        with self.assertRaises(ValueError):
            lx.verify(opts, [], [])

    def test_against_300_small_independent_exhaustive_searches(self):
        rng = random.Random(2361)
        for trial in range(300):
            vertices = [str(x) for x in range(rng.randint(1,8))]
            opts = {v: {str(i): frozenset(rng.sample(vertices, rng.randint(0, min(4,len(vertices)))))
                        for i in range(rng.randint(1,3))} for v in vertices}
            ref = oracle(opts)
            for cutoff in (0, 10):
                order, groups, lb, _ = lx.solve(opts, trial, cutoff)
                ub = len(lx.verify(opts, order, groups))
                self.assertLessEqual(lb, ref)
                self.assertLessEqual(ref, ub)
                if cutoff:
                    self.assertEqual((lb,ub), (ref,ref))

    def test_twenty_thousand_senses_iterative(self):
        n = 20000
        opts = {str(i): {"original": frozenset([str(max(i-1,0))])} for i in range(n)}
        order, groups, lb, _ = lx.solve(opts, 0, 14)
        self.assertEqual(lx.verify(opts, order, groups), ["0"])
        self.assertEqual(lb, 1)
        self.assertEqual(order[-1]["depth"], n-1)

    def test_report_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "out.json"
            cmd = [sys.executable, lx.__file__, str(FIXTURE), "--out", str(p)]
            subprocess.run(cmd, check=True)
            before = p.read_bytes()
            result = subprocess.run(cmd+["--mode", "reviewed"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, p.read_bytes())


if __name__ == "__main__":
    unittest.main()
