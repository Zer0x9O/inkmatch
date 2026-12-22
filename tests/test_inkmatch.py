import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from inkmatch import AUTHORS, benchmark, compare, profile, render


class StyleTests(unittest.TestCase):
    def test_rates(self):
        size, rates = profile("THE, the! It’s it's.")
        self.assertEqual(size, 4)
        self.assertEqual(rates["the"], 500)
        self.assertEqual(rates["it"], 0)

    def test_empty(self):
        for value in ("", "123!", "xyz"):
            with self.assertRaises(ValueError):
                profile(value)

    def test_length_invariance(self):
        self.assertEqual(profile("we go")[1], profile("we go " * 30)[1])

    def test_distance(self):
        refs = {"A": profile("we sing"), "B": profile("they sing")}
        ranking = compare("x", "they walk", refs)["ranking"]
        self.assertEqual([x["distance"] for x in ranking], [0, 1000])
        self.assertEqual(ranking[0]["author"], "B")

    def test_tie(self):
        refs = {name: profile("they sing") for name in ("B", "A")}
        self.assertEqual(compare("x", "we go", refs)["ranking"][0]["author"], "A")

    def test_too_few_references(self):
        with self.assertRaises(ValueError):
            compare("x", "we go", {})

    def test_report_escapes_markup(self):
        page = render([{"sample": "</script><script>alert(1)</script>"}])
        self.assertNotIn("<script>alert", page)

    def test_labels_do_not_control_predictions(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "book.zip"
            prefix = "additional_book_files/ch11/"
            with ZipFile(path, "w") as z:
                for i, stem in enumerate(AUTHORS.values(), 1):
                    z.writestr(prefix + "known_authors/" + stem + ".txt",
                               "intro " * 1000 + "they " * i + "walk")
                    z.writestr(prefix + f"unknown{i}.txt", "intro " * 1000 + "they walk")
            results = benchmark(path)
            self.assertEqual(len(results), 4)
            self.assertTrue(all(r["ranking"][0]["distance"] == 0 for r in results))
            self.assertNotEqual(results[-1]["expected"], results[-1]["ranking"][0]["author"])

    def test_command_line(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            refs = root / "refs"
            refs.mkdir()
            (refs / "A.txt").write_text("they sing")
            (refs / "B.txt").write_text("we sing")
            sample = root / "sample.txt"
            sample.write_text("we go")
            report = root / "report.html"
            cmd = [sys.executable, "inkmatch.py", "--refs", refs, "--sample", sample,
                   "--json", "--html", report]
            result = subprocess.check_output(cmd)
            self.assertEqual(json.loads(result)[0]["ranking"][0]["author"], "B")
            self.assertNotIn("__DATA__", report.read_text(encoding="utf-8"))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
