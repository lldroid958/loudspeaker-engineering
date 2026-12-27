import unittest

import m3_tuning as tuning


class TuningTests(unittest.TestCase):
    def test_reference_and_validity(self):
        config = tuning.fixture()
        result = tuning.solve(config, [])
        tuning.validate_result(config, result)
        self.assertEqual(len(result["cases"]), 6)
        for name, case in result["cases"].items():
            expected = {"25": 19.238135, "40": 16.185106, "60": 14.208283}[name.split("/")[1]]
            self.assertAlmostEqual(case["tuning_hz"], expected, places=5)
            self.assertLess(case["damped_gain_peak_hz"], case["tuning_hz"])
            self.assertFalse(case["in_driver_band"])
            self.assertEqual(case["rows"][0]["hz"], 20)
        case["passive_rows"].pop()
        with self.assertRaises(ValueError):
            tuning.validate_result(config, result)

    def test_failed_solve(self):
        settings = tuning.fixture()
        cfg = settings["cases"]["8/40"]
        for change in (dict(iterations=1), dict(passive_band_hz=[20, 30])):
            with self.assertRaises(ValueError):
                tuning.passive(cfg, dict(settings, **change), [])
        with self.assertRaises(ValueError):
            tuning.passive(dict(cfg, radiator_loss_N_s_m=100), settings, [])
        cfg["grid_hz"].pop()
        with self.assertRaises(ValueError):
            tuning.solve(settings, [])
