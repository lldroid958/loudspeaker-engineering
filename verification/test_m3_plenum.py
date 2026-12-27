import math
import unittest

import numpy as np

import m3_compare as model
import m3_plenum as plenum


class PlenumTests(unittest.TestCase):
    def test_layout_and_budget(self):
        cases = plenum.fixture()["cases"]
        self.assertEqual(set(cases), {"6.5/25", "6.5/40", "8/25", "8/40", "8/60"})
        for base in cases.values():
            variants = plenum.layouts(base)
            original, fit = variants["original"]
            self.assertEqual(fit["status"], "conflict")
            for name in ("fixed_length", "fixed_areas"):
                cfg, fit = variants[name]
                self.assertEqual(fit["status"], "conditional")
                self.assertEqual(cfg["driver"], original["driver"])
                self.assertEqual(cfg["air_m3"], original["air_m3"])
                width, height, depth = fit["chamber_internal_m"]
                chamber = width*height*depth - sum(fit["solid_m3"].values())
                duct = width*cfg["line_length_m"]*(fit["throat_height_m"] + fit["outlet_height_m"])/2
                self.assertAlmostEqual(chamber + duct, original["air_m3"], places=12)
                self.assertAlmostEqual(chamber, cfg["plenum_m3"], places=12)
                if name == "fixed_length":
                    self.assertEqual(cfg["line_length_m"], original["line_length_m"])
                else:
                    self.assertEqual(cfg["inlet_m2"], original["inlet_m2"])
                    self.assertEqual(cfg["outlet_m2"], original["outlet_m2"])

    def test_flow_balance(self):
        base = plenum.fixture()["cases"]["8/25"]
        cfg, _ = plenum.layouts(base)["fixed_length"]
        omega = math.tau * np.array(cfg["grid_hz"])
        driver = model.validate(cfg)["si"]
        # Refine the near-null bins for this pointwise check.
        values = model.response(cfg, driver, omega, plenum.LINE, 4096)
        # Integrate the duct alone, then independently balance chamber compression.
        p, u = model.line_boundary(dict(cfg, plenum_m3=0), omega, 1024, True)
        outlet = values["secondary_m3_s"]
        stored = 1j * omega * cfg["plenum_m3"] * values["rear_pa"] / (
            cfg["density_kg_m3"] * cfg["c_m_s"]**2)
        np.testing.assert_allclose(values["front_m3_s"], outlet*u + stored, rtol=1e-4)
        np.testing.assert_allclose(values["rear_pa"], outlet*p, rtol=1e-4)

    def test_invalid(self):
        config = plenum.fixture()
        base = config["cases"].pop("8/25")
        with self.assertRaises(ValueError):
            plenum.solve(config, [])
        cfg, _ = plenum.layouts(base)["fixed_areas"]
        for value in (-1, float("nan"), 0):
            with self.assertRaises(ValueError):
                model.validate(dict(cfg, plenum_m3=value))
