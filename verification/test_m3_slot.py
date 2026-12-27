import math
import unittest

import numpy as np

import m3_compare as model
import m3_sensitivity as sensitivity
import m3_slot as slot


class SlotTests(unittest.TestCase):
    def test_matched_geometry(self):
        config = sensitivity.fixture()
        for base in config["cases"].values():
            variants = dict(slot.variants(config, base))
            self.assertEqual(len(variants), 3)
            for pair in variants.values():
                circle, rectangle = pair["circle"], pair["slot"]
                self.assertEqual(circle, dict(rectangle, slot_width_m=0, radiation_factor=2,
                                              end_correction_radii=0.85))
                model.validate(rectangle)
            checks = []
            slot.radiation_checks(rectangle, checks)
            self.assertEqual(len(checks), 3)

    def test_rotation_and_long_wavelength(self):
        config = sensitivity.fixture()
        _, pair = next(slot.variants(config, config["cases"]["8/25"]))
        cfg = pair["slot"]
        omega = math.tau*np.array([0.01, 33, 120])
        z = model.outlet_impedance(cfg, omega)
        rotated = dict(cfg, slot_width_m=cfg["outlet_m2"]/cfg["slot_width_m"])
        np.testing.assert_allclose(z, model.outlet_impedance(rotated, omega), rtol=1e-10)
        expected = cfg["density_kg_m3"]*omega[0]**2/(2*math.pi*cfg["c_m_s"])
        self.assertAlmostEqual(z[0].real/expected, 1, places=8)
        self.assertTrue(np.all(z.imag > 0))

    def test_rejections(self):
        config = sensitivity.fixture()
        _, pair = next(slot.variants(config, config["cases"]["8/25"]))
        for change in (dict(slot_width_m=-1), dict(slot_width_m=float("nan")),
                       dict(slot_width_m=1), dict(radiation_factor=1), dict(end_correction_radii=1)):
            with self.assertRaises(ValueError):
                model.validate(dict(pair["slot"], **change))
        config["cases"].pop("8/25")
        with self.assertRaises(ValueError):
            slot.solve(config, [])
