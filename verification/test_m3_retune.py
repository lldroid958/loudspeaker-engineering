import unittest

import m3_retune as batch


class RetuneTests(unittest.TestCase):
    def test_target_and_stroke(self):
        config = batch.fixture()
        cases = batch.solve(config, [])["cases"]
        self.assertEqual(len(cases), 12)
        for key, base in config["cases"].items():
            old = cases[key+"/baseline"]
            new = cases[key+"/33Hz"]
            self.assertAlmostEqual(old["equivalent"]["radiator_mass_kg"], 0.62)
            mass = 0.62*(old["tuning_hz"]/33)**2
            self.assertAlmostEqual(new["equivalent"]["radiator_mass_kg"], mass)
            self.assertEqual(new["equivalent"], dict(old["equivalent"],
                             radiator_mass_kg=new["equivalent"]["radiator_mass_kg"]))
            self.assertEqual(new["equivalent"]["driver"], base["driver"])
            self.assertEqual(new["equivalent"]["air_m3"], base["air_m3"])
            self.assertLess(new["limited_cone_33_m"], old["limited_cone_33_m"])
            point = next(row for row in new["rows"] if row["hz"] == 33)
            self.assertEqual(point["max_v_rms"] < 10, key.endswith("/60"))
            if key.endswith("/60"):
                self.assertAlmostEqual(new["limited_radiator_33_m"], 0.004)
        new["tuning_hz"] = 32
        with self.assertRaises(ValueError):
            batch.validate_result(config, dict(reference=batch.study.model.REFERENCE, cases=cases))

    def test_batch_targets(self):
        config = batch.fixture()
        for targets in ([], [33, 33], [float("nan")], [50], [-1]):
            config["retune"]["targets_hz"] = targets
            with self.assertRaises(ValueError):
                list(batch.variants(config))
        config["retune"]["targets_hz"] = [30, 33, 36]
        self.assertEqual(len(set(key for key, *_ in batch.variants(config))), 24)
