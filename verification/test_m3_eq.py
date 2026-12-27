import unittest

import numpy as np

import m3_eq as eq


class EqualizerTests(unittest.TestCase):
    def test_complex_reference(self):
        f = np.arange(10, 121)
        s = 1j*f/33
        for q in (0.5, 1, 3):
            # Independent pole product plus a direct path.
            poles = np.roots([1, 1/q, 1])
            self.assertTrue(np.all(poles.real < 0))
            for cut in (0, 12, 18):
                a = 10**(-cut/20)
                reference = a+(1-a)*s/q/np.prod(s[:, None]-poles, axis=1)
                h = eq.transfer(f, 33, cut, q)
                np.testing.assert_allclose(h, reference, rtol=1e-12)
                self.assertAlmostEqual(h[23], 1)
                self.assertLessEqual(abs(h).max(), 1+1e-14)

    def test_known_inverse(self):
        f = np.arange(33, 101)
        plan = eq.fixture()["eq"]
        levels = -20*np.log10(abs(eq.transfer(f, 33, 10, 2)))
        score, cut, q = eq.select(f, levels[None, :], plan, [])
        self.assertLess(score, 1e-10)
        self.assertEqual((cut, q), (10, 2))

    def test_failure_paths(self):
        for cut, q in ((-1, 1), (1, 0), (float("nan"), 2)):
            with self.assertRaises(ValueError):
                eq.transfer(np.array([33]), 33, cut, q)
        config = eq.fixture()
        config["eq"]["ratings_mm"].popitem()
        with self.assertRaises(ValueError):
            eq.solve(config, [])

    def test_full_set(self):
        config = eq.fixture()
        result = eq.solve(config, [])
        self.assertEqual(len(result["cases"]), 34)
        for case in result["cases"].values():
            row = case["summary"]
            self.assertTrue(row["feasible"])
            self.assertLessEqual(row["peak_v_rms"], 10)
            for a, b in zip(case["before"], case["after"]):
                self.assertAlmostEqual(a["spl33_db"], b["spl33_db"])
                self.assertLessEqual(b["woofer_mm"], 4)
                self.assertLessEqual(b["radiator_mm"], row["rating_mm"])
                self.assertLess(b["ripple_db"], a["ripple_db"])
                self.assertGreater(b["delay33_ms"], a["delay33_ms"])
        case["after"][0]["trace"] = ""
        with self.assertRaises(ValueError):
            eq.validate_result(config, result)
