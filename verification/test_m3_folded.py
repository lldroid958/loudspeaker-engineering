import math
import unittest

import numpy as np

import m3_compare as model
import m3_folded as folded
import m3_plenum as plenum


class FoldTests(unittest.TestCase):
    def test_fit_and_path(self):
        config = folded.fixture()
        self.assertEqual(len(config["cases"]), 5)
        for base in config["cases"].values():
            straight, initial = plenum.layouts(base)["fixed_length"]
            cfg, fit = folded.fold(base, config["design"])
            self.assertEqual(dict(cfg, bends=[]), straight)
            self.assertEqual(fit["status"], "conditional")
            self.assertGreaterEqual(min(fit["margins_m"].values()), 0)
            self.assertLess(fit["envelope_m"][2], initial["envelope_m"][2])
            self.assertAlmostEqual(sum(fit["leg_lengths_m"]) + 2*fit["bend_length_m"], 1.6)
            self.assertAlmostEqual(sum(fit["segment_air_m3"]) + fit["chamber_air_m3"],
                                   straight["air_m3"], places=12)
            self.assertAlmostEqual(fit["section_heights_m"][-1], initial["outlet_height_m"])

    def test_invalid_fold(self):
        config = folded.fixture()
        base = config["cases"]["8/60"]
        for change in (dict(center_radius_mm=60), dict(end_allowance_mm=100),
                       dict(minimum_gap_mm=90), dict(center_radius_mm=float("nan"))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                folded.fold(base, dict(config["design"], **change))
        cfg, _ = folded.fold(base, config["design"])
        cfg["bends"][1]["start_m"] = cfg["bends"][0]["start_m"]
        with self.assertRaises(ValueError):
            model.validate(cfg)

    def test_ideal_split_and_curvature(self):
        config = folded.fixture()
        cfg, fit = folded.fold(config["cases"]["8/60"], config["design"])
        omega = math.tau*np.array(cfg["grid_hz"])
        rho, c = cfg["density_kg_m3"], cfg["c_m_s"]
        width = cfg["bends"][0]["width_m"]
        heights = fit["section_heights_m"]
        lengths = fit["leg_lengths_m"]
        arc = fit["bend_length_m"]
        p, u = np.zeros_like(omega, complex), np.ones_like(omega, complex)
        for i, length in reversed(list(enumerate([lengths[0], arc, lengths[1], arc, lengths[2]]))):
            p, u = model.propagate(omega, 512, True, length, width*heights[i+1],
                                   width*heights[i], rho, c, p, u)
        reference = model.line_boundary(dict(cfg, bends=[], plenum_m3=0), omega, 2048, True)
        np.testing.assert_allclose(p, reference[0], rtol=1e-8, atol=1e-8)
        np.testing.assert_allclose(u, reference[1], rtol=1e-8, atol=1e-8)
        # At low frequency the annular return has smaller inertance than a straight duct.
        curved, _ = model.line_boundary(cfg, np.array([0.01]), 256)
        ideal, _ = model.line_boundary(dict(cfg, bends=[]), np.array([0.01]), 256)
        self.assertLess(abs(curved[0]), abs(ideal[0]))
