import unittest

import m3_pairs as pairs
import m3_compare as acoustics


class PairTests(unittest.TestCase):
    def test_layout(self):
        conflicts = []
        for size in pairs.SIZES:
            for volume in (25, 40, 60):
                cfg = pairs.fixture(size, volume)
                fit = pairs.packaging(cfg)
                self.assertEqual(set(fit), set(acoustics.LOADS))
                for load, data in fit.items():
                    self.assertAlmostEqual(data["gross_internal_m3"] - sum(data["solid_m3"].values()),
                                           volume/1000)
                    if data["status"] == "conflict":
                        conflicts.append((size, volume, load))
        self.assertEqual(len(conflicts), 11)
        self.assertIn(("8", 40, "vented"), conflicts)
        self.assertIn(("6.5", 25, "passive_radiator"), conflicts)
        self.assertIn(("8", 60, "tapered_line"), conflicts)
        self.assertNotIn(("6.5", 60, "tapered_line"), conflicts)

    def test_invalid_geometry(self):
        cfg = pairs.fixture("8", 25)
        cfg["layout"]["drivers"]["8"]["cutout_mm"] = 100
        with self.assertRaises(ValueError):
            pairs.solve(cfg, [])
        cfg = pairs.fixture("6.5", 40)
        cfg["layout"]["wall_mm"] = float("nan")
        with self.assertRaises(ValueError):
            pairs.solve(cfg, [])

    def test_pair_limits(self):
        cfg = pairs.fixture("8", 25)
        result = pairs.solve(cfg, [])
        pairs.validate_result(cfg, result)
        self.assertAlmostEqual(result["imported"]["si"]["Sd"], 0.022)
        for rows in result["loads"].values():
            for row in rows:
                stroke = max(row["cone_peak_m"], row["radiator_peak_m"] or 0)
                self.assertLessEqual(stroke * row["max_v_rms"]/10, 0.004000000001)
                self.assertTrue(0 < row["max_v_rms"] <= 10)
        self.assertTrue(all(r["limit"] == "voltage" for r in result["loads"]["sealed"]))
        result["packaging"]["sealed"]["status"] = "conflict"
        with self.assertRaises(ValueError):
            pairs.validate_result(cfg, result)
