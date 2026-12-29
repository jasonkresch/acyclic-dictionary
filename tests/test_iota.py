import unittest
from formal.iota import parse, head, probe


class Combinators(unittest.TestCase):
    def test_identity_and_constant(self):
        for program, args in [("*ii", ["z"]), ("*i*i*ii", ["z", "y"])]:
            r = probe(program, *args)
            self.assertEqual((r["head"], r["unforced_arguments"]), ("z", 0))

    def test_substitution(self):
        t = parse("*i*i*i*ii")
        name, rest, steps = head((((t, "f"), "g"), "x"))
        self.assertEqual((name, rest), ("f", ("x", ("g", "x"))))
        self.assertGreater(steps, 0)

    def test_grammar_and_budget(self):
        for s in ("i i", "*", "K", "", "ii", "*i", "**ii"):
            with self.assertRaises(ValueError):
                parse(s)
        with self.assertRaises(TimeoutError):
            head(parse("*ii"), limit=0)

    def test_long_syntax(self):
        parse("*i"*10000 + "i")
