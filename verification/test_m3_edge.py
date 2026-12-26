import math
import unittest

import numpy as np

import m3_compare as model
import m3_edge as edge


class EdgeTests(unittest.TestCase):
    def test_profile_normalization_and_peak(self):
        y = np.linspace(0, 1, 10001)
        for a in (0, 1, -0.5):
            velocity = 1 + a*(6*y*(1-y)-1)
            self.assertAlmostEqual(np.trapezoid(velocity, y), 1, places=7)
            self.assertAlmostEqual(edge.peak_factor(a), math.sqrt(2)*max(velocity))
            offset = np.array([0, 0.2, 0.5, 1])
            reference = [np.trapezoid(velocity[:len(y)-i]*velocity[i:], y[i:])
                         for i in (0, 2000, 5000, 10000)]
            np.testing.assert_allclose(model.slot_overlap(offset, a), reference, atol=1e-7)

    def test_radiation_and_loss(self):
        cfg = edge.fixture()
        variants = dict(edge.scenarios(cfg, cfg["cases"]["8/25"]))
        self.assertEqual(len(variants), 9)
        omega = math.tau*np.array([0.01, 33, 120])
        for profile in ("uniform", "center", "edge"):
            baseline = variants[profile+"/0"]
            loaded = variants[profile+"/0.08"]
            z = model.outlet_impedance(baseline, omega)
            np.testing.assert_allclose(z.real[0], baseline["density_kg_m3"]*omega[0]**2/
                                       (2*math.pi*baseline["c_m_s"]), rtol=1e-8)
            delta = model.outlet_impedance(loaded, omega) - z
            np.testing.assert_allclose(delta, 0.08*loaded["density_kg_m3"]*loaded["c_m_s"]/loaded["outlet_m2"])
        self.assertGreater(model.outlet_impedance(variants["center/0"], omega)[1].imag,
                           model.outlet_impedance(variants["uniform/0"], omega)[1].imag)

    def test_invalid(self):
        cfg = edge.fixture()
        item = dict(edge.scenarios(cfg, cfg["cases"]["6.5/25"]))["center/0.02"]
        for changes in (dict(slot_width_m=0), dict(slot_profile=2), dict(edge_resistance=-1),
                        dict(slot_profile=float("nan")), dict(edge_resistance=float("inf"))):
            with self.assertRaises(ValueError):
                model.validate(dict(item, **changes))
        cfg["cases"].pop("8/60")
        with self.assertRaises(ValueError):
            edge.solve(cfg, [])
