"""python3 test_compare.py"""
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import compare

TOOL = Path(__file__).with_name("compare.py")


def run(rows, *flags):
    with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
        f.write("old,new\n" + "".join(f"{a},{b}\n" for a, b in rows))
        f.flush()
        r = subprocess.run([sys.executable, TOOL, f.name, "--a", "old", "--b", "new", *flags], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


class CompareTest(unittest.TestCase):
    def test_exact_p_values(self):
        rng = random.Random(0)
        self.assertEqual(compare.p_value([0] * 5, [1, 2, 3, 4, 5], True, rng), (2 / 32, 2 / 32))
        self.assertEqual(compare.p_value([1, 2, 3], [4, 5, 6], False, rng), (2 / 20, 2 / 20))

    def test_pairing_finds_what_pooling_misses(self):
        rng = random.Random(1)
        rows = [(x := rng.gauss(0, 10), x + 1 + rng.gauss(0, 0.5)) for _ in range(20)]
        self.assertIn("leaves out 0", run(rows, "--paired")[1])
        self.assertIn("includes 0", run(rows)[1])

    def test_false_alarms_stay_near_five_percent(self):
        rng, hits = random.Random(2), 0
        for _ in range(400):
            a, b = ([rng.gauss(0, 1) for _ in range(7)] for _ in "ab")
            hits += compare.p_value(a, b, True, rng)[0] <= 0.05
        self.assertLess(hits / 400, 0.08)
        self.assertGreater(hits / 400, 0.02)

    def test_planned_runs_find_the_effect_about_80_percent_of_the_time(self):
        rng = random.Random(3)
        n = compare.needed([rng.gauss(0, 1) for _ in range(4000)], [rng.gauss(0, 1) for _ in range(4000)], True, 1)
        found = 0
        for _ in range(60):
            a, b = [rng.gauss(0, 1) for _ in range(n)], [rng.gauss(1, 1) for _ in range(n)]
            found += compare.p_value(a, b, True, rng)[0] <= 0.05
        self.assertTrue(14 <= n <= 18, n)
        self.assertGreater(found / 60, 0.6)

    def test_too_few_runs_is_said(self):
        out = run([(1, 2), (1, 3), (1, 2.5)], "--paired", "--worth", "0.5")[1]
        self.assertIn("p cannot go below 0.25", out)
        self.assertIn("runs to plan for 0.5", out)

    def test_bad_input_stops(self):
        for rows, flags in (([(1, 2), (3, "")], ["--paired"]), ([(1, "x"), (2, 3)], []), ([(1, "nan"), (2, 3)], []), ([(1, 2)], [])):
            self.assertNotEqual(run(rows, *flags)[0], 0, rows)


if __name__ == "__main__":
    unittest.main()
