import unittest

import m3_radiators as study


class RadiatorTests(unittest.TestCase):
    def test_equivalent_and_limits(self):
        config = study.fixture()
        results = study.solve(config, [])
        study.validate_result(config, results)
        self.assertEqual(len(results["cases"]), 24)
        for key, base, area, count in study.variants(config):
            case = results["cases"][key]
            cfg = case["equivalent"]
            self.assertEqual(cfg["driver"], base["driver"])
            self.assertEqual(cfg["air_m3"], base["air_m3"])
            self.assertAlmostEqual(cfg["radiator_mass_kg"], count*0.31)
            self.assertAlmostEqual(cfg["radiator_compliance_m_N"], 0.001/count)
            self.assertAlmostEqual(cfg["radiator_loss_N_s_m"], count*2)
            self.assertAlmostEqual(cfg["radiator_area_m2"], count*area)
            self.assertLess(abs(case["tuning_hz"]-case["reference_hz"]), 1e-7)
            for row in case["rows"]:
                self.assertTrue(0 < row["max_v_rms"] <= 10)
                stroke = max(row["cone_peak_m"], row["radiator_peak_m"])
                self.assertLessEqual(stroke*row["max_v_rms"]/10, 0.004000000001)
        case["rows"].pop()
        with self.assertRaises(ValueError):
            study.validate_result(config, results)

    def test_reject_bad_inputs(self):
        config = study.fixture()
        base = config["cases"]["8/25"]
        for area, count in ((0, 1), (float("nan"), 2), (0.025, 0), (0.025, 1.5)):
            with self.assertRaises(ValueError):
                study.equivalent(base, area, count)
        config["radiators"]["counts"].pop()
        with self.assertRaises(ValueError):
            study.solve(config, [])
