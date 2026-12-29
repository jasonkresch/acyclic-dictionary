import tempfile
from pathlib import Path
import unittest

from compare import compare, digest

TOY = Path(__file__).parent / "fixtures/toy.jsonl"


class Compare(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "first"
            a = compare(TOY, out, seeds=3)
            b = compare(TOY, out.parent / "second", seeds=3)
            self.assertEqual(a["modes"], b["modes"])
            self.assertEqual(a["modes"]["original"]["lower"], 2)
            self.assertEqual(a["modes"]["reviewed"]["upper"], 1)
            for record in a["modes"].values():
                for item in record["reports"]:
                    self.assertEqual(item["sha256"], digest(out / item["file"]))
            with self.assertRaises(FileExistsError):
                compare(TOY, out)

    def test_no_false_completion(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "bad"
            bad = Path(folder) / "invalid.jsonl"
            bad.write_text(TOY.read_text().replace('"links": ["v02"]', '"links": ["missing"]'))
            with self.assertRaises(ValueError):
                compare(bad, out)
            self.assertTrue((out / "started.json").is_file())
            self.assertFalse((out / "summary.json").exists())
