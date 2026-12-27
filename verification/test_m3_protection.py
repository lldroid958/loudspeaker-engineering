import math
import unittest

import numpy as np

import m3_protection as sweep


class ProtectionTests(unittest.TestCase):
    def test_complex_filter(self):
        f = np.array([10, 20, 33, 120])
        poles = np.exp(1j*np.pi*np.arange(5, 12, 2)/8)
        s = 1j*f/20
        reference = np.prod(s[:, None]/(s[:, None]-poles), axis=1)
        np.testing.assert_allclose(sweep.highpass(f, 20), reference, rtol=1e-12)
        for bad in (0, -1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                sweep.highpass(f, bad)

    def test_full_matrix(self):
        config = sweep.fixture()
        result = sweep.solve(config, [])
        rows = result["scenarios"]
        self.assertEqual(len(rows), 792)
        self.assertEqual(sum(r["status"] == "feasible" for r in rows), 223)
        for r in rows:
            ok = r["woofer_mm"] <= 4 and r["radiator_mm"] <= r["radiator_limit_mm"]
            self.assertEqual(ok, r["status"] == "feasible")
            self.assertEqual(ok, r["spl_33_db"] is not None)
            self.assertAlmostEqual(r["volts_33_rms"], 10/math.sqrt(1+(r["highpass_hz"]/33)**8))
        rows[0] = rows[-1]
        with self.assertRaises(ValueError):
            sweep.validate_result(config, result)

    def test_unconverged_and_missing_grid(self):
        config = sweep.fixture()
        config["peak_tolerance_mm"] = 0
        with self.assertRaisesRegex(ValueError, "Unconverged"):
            sweep.screen(config, *next(sweep.variants(config)), [])
        config = sweep.fixture()
        next(iter(config["cases"].values()))["grid_hz"].pop()
        with self.assertRaises(ValueError):
            sweep.solve(config, [])
