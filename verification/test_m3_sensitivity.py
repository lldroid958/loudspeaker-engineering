import math
import unittest

import numpy as np

import m3_compare as model
import m3_sensitivity as sensitivity


class SensitivityTests(unittest.TestCase):
    def test_matched_inputs(self):
        config = sensitivity.fixture()
        for base in config["cases"].values():
            reference = base["acoustics"]
            scenarios = list(sensitivity.scenarios(config, base))
            self.assertEqual(len(scenarios), 12)
            for outlet, variant, cfg in scenarios:
                self.assertEqual(cfg["driver"], reference["driver"])
                self.assertEqual(cfg["air_m3"], reference["air_m3"])
                self.assertEqual(cfg["line_length_m"], 1.6)
                self.assertEqual(cfg["radiation_factor"],
                                 config["sensitivity"]["outlet_loads"][outlet]["radiation_factor"])
                if variant == "straight":
                    self.assertFalse(cfg["bends"])
                    self.assertEqual(cfg["bend_resistance"], 0)
                model.validate(cfg)

    def test_passive_boundary(self):
        config = sensitivity.fixture()
        base = config["cases"]["8/25"]
        _, _, cfg = list(sensitivity.scenarios(config, base))[-1]
        omega = math.tau*np.array(cfg["grid_hz"])
        z = model.outlet_impedance(cfg, omega)
        area = cfg["outlet_m2"]
        radius = math.sqrt(area/math.pi)
        ka = omega*radius/cfg["c_m_s"]
        normalized = z*area/(cfg["density_kg_m3"]*cfg["c_m_s"])
        np.testing.assert_allclose(normalized.real, ka**2/2)
        np.testing.assert_allclose(normalized.imag, 0.85*ka)
        # Inlet power must exceed the power radiated by the loaded outlet.
        p, u = model.line_boundary(cfg, omega, 256)
        self.assertTrue(np.all((p*u.conj()).real > z.real))
        lossless = dict(cfg, bend_resistance=0)
        p, u = model.line_boundary(lossless, omega, 256)
        np.testing.assert_allclose((p*u.conj()).real, z.real, rtol=1e-9)

    def test_rejections(self):
        config = sensitivity.fixture()
        base = config["cases"].pop("6.5/25")
        with self.assertRaises(ValueError):
            sensitivity.solve(config, [])
        _, _, cfg = next(sensitivity.scenarios(config, base))
        for change in (dict(bend_resistance=0.02), dict(radiation_factor=-1),
                       dict(end_correction_radii=float("nan")), dict(radiation_factor=1, c_m_s=1)):
            with self.assertRaises(ValueError):
                model.validate(dict(cfg, **change))
