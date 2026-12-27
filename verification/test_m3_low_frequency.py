import unittest

import m3_low_frequency as lf
import m3_tuning as previous


class LowFrequencyTests(unittest.TestCase):
    def test_limits_and_overlap(self):
        config = lf.fixture()
        result = lf.solve(config, [])
        lf.validate_result(config, result)
        prior = previous.solve(previous.fixture(), [])
        self.assertEqual(len(result["cases"]), 6)
        for name, case in result["cases"].items():
            self.assertEqual(case["tuning_hz"], prior["cases"][name]["tuning_hz"])
            self.assertEqual(len(case["rows"]), 441)
            for old, new in zip(prior["cases"][name]["rows"], case["rows"][40:]):
                for key in ("hz", "pressure_pa", "cone_peak_m", "radiator_peak_m", "max_pa"):
                    self.assertAlmostEqual(old[key], new[key], places=11)
            probes = case["probes"]
            self.assertEqual(probes["tuning"]["limit"], "radiator")
            self.assertLess(probes["radiator_max"]["hz"], case["tuning_hz"])
            self.assertGreater(probes["radiator_max"]["radiator_peak_m"],
                               probes["tuning"]["radiator_peak_m"])
            for row in [*case["rows"], *probes.values()]:
                self.assertTrue(10 <= row["hz"] <= 120)
                self.assertTrue(0 < row["max_v_rms"] <= 10)
                motion = max(row["cone_peak_m"], row["radiator_peak_m"])
                self.assertLessEqual(motion * row["max_v_rms"]/10, 0.004000000001)
        case["rows"].pop()
        with self.assertRaises(ValueError):
            lf.validate_result(config, result)

    def test_band_and_grid(self):
        cfg = lf.fixture()["cases"]["6.5/25"]
        cfg["driver"]["valid_hz"] = [20, 120]
        with self.assertRaises(ValueError):
            lf.model.validate(cfg)
        cfg["driver"]["valid_hz"] = [10, 120]
        cfg["grid_hz"].pop(12)
        with self.assertRaises(ValueError):
            lf.model.validate(cfg)

    def test_no_bracket(self):
        config = lf.fixture()
        cfg = config["cases"]["8/60"]
        cfg["radiator_mass_kg"] = 30
        with self.assertRaises(ValueError):
            lf.extrema(cfg, lf.model.validate(cfg)["si"], config, [])
