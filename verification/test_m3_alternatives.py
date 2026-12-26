import unittest

import m3_alternatives as alternatives
import m3_compare as model


class AlternativeTests(unittest.TestCase):
    def test_conflicts_and_air(self):
        cases = alternatives.fixture()["cases"]
        self.assertEqual(len(cases), 11)
        for name, case in cases.items():
            with self.subTest(name=name):
                cfg, fit = alternatives.alternative(**case)
                base = case["base"]["acoustics"]
                self.assertEqual(cfg["driver"], base["driver"])
                self.assertEqual(cfg["air_m3"], base["air_m3"])
                self.assertEqual(fit["status"], "conditional")
                self.assertEqual(fit["before"]["status"], "conflict")
                width, height, depth = fit["internal_m"]
                solid = sum(fit["solid_m3"].values())
                if case["load"] == "vented":
                    solid -= fit["solid_m3"]["vent_wall"]
                    air = width*height*depth - solid + cfg["duct_length_m"]*cfg["duct_area_m2"]
                    self.assertAlmostEqual(fit["details"]["projection_m"], 0.232)
                elif case["load"] == "tapered_line":
                    entrance = fit["details"]["entrance_physical_m"]
                    air = width*height*entrance - solid
                    air += (depth-entrance)*(width*height + cfg["outlet_m2"])/2
                else:
                    air = width*height*depth - solid
                self.assertAlmostEqual(air, base["air_m3"], places=12)

    def test_reject_incomplete_or_invalid(self):
        config = alternatives.fixture()
        case = config["cases"].pop("8/25/tapered_line")
        with self.assertRaises(ValueError):
            alternatives.solve(config, [])
        cfg, _ = alternatives.alternative(**case)
        cfg["entrance_m"] = 0
        with self.assertRaises(ValueError):
            model.validate(cfg)
        cfg, _ = alternatives.alternative(**case)
        cfg["sections"] = [32, 64, 128, 256]
        with self.assertRaisesRegex(ValueError, "Unconverged"):
            model.solve(cfg, [], ("tapered_line",))

    def test_fixed_loads(self):
        for case in alternatives.fixture()["cases"].values():
            load = case["load"]
            if load != "tapered_line":
                cfg, _ = alternatives.alternative(**case)
                self.assertEqual(cfg, case["base"]["acoustics"])
