import math
import unittest

import numpy as np

import m3_survivors as sweep


class SurvivorTests(unittest.TestCase):
    def test_known_delay_and_flat_level(self):
        for step in (32, 64):
            f = np.arange(10*step, 120*step+1)/step
            p = 2*np.exp(-1j*math.tau*f*0.023)
            motion = np.ones_like(f)
            np.testing.assert_allclose(sweep.metrics(p, motion, motion, step),
                                       [1, 1, 100, 0, 23, 23], atol=1e-9)

    def test_geometry_and_failures(self):
        c = sweep.fixture()
        for size in ("6.5", "8"):
            self.assertLess(sweep.fit(c, size, 25, 4)["clearance_margin_mm"], 0)
        for litres in (40, 60):
            fit = sweep.fit(c, "8", litres, 6)
            self.assertGreater(fit["clearance_margin_mm"], 0)
            inside = np.array(fit["outer_mm"])-36
            self.assertAlmostEqual(np.prod(inside)/1e6-5.4, litres)
        c["screen"]["cutout_mm"] = 205
        with self.assertRaises(ValueError):
            sweep.fit(c, "8", 40, 6)
        c["screen"]["fraction"] = float("nan")
        with self.assertRaises(ValueError):
            list(sweep.trials(c["screen"]))

    def test_survivors(self):
        c = sweep.fixture()
        result = sweep.solve(c, [])
        cases = result["cases"]
        self.assertEqual(len(cases), 80)
        accepted = [x["summary"] for x in cases.values() if x["summary"]["status"] == "conditional"]
        self.assertEqual(len(accepted), 34)
        for x in accepted:
            self.assertGreaterEqual(x["clearance_margin_mm"], 0)
            self.assertLessEqual(x["upper_woofer_mm"], 4)
            self.assertLessEqual(x["upper_radiator_mm"], x["minimum_pr_mm"])
        next(iter(cases.values()))["samples"][0]["trace"] = ""
        with self.assertRaises(ValueError):
            sweep.validate_result(c, result)
