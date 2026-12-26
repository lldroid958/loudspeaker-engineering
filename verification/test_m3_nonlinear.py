import math
import unittest

import numpy as np

import m3_nonlinear as nonlinear


class NonlinearTests(unittest.TestCase):
    def test_single_tone_reference(self):
        # A resistive source obeys 2q + 3q² = 10 at the voltage ceiling.
        omega = np.array([200.])
        driver = dict(drive=10, Xmax=0.004)
        network = dict(voltage=(2+0j, 1+0j), cone=(0.01, 0))
        values, _ = nonlinear.balance(network, omega, driver, 0, 3, 1e-10, 64)
        expected = (math.sqrt(124)-2)/6
        self.assertAlmostEqual(values["flow"][0].real, expected, places=8)
        network["cone"] = (1, 0)
        values, _ = nonlinear.balance(network, omega, driver, 0, 3, 1e-10, 64)
        self.assertAlmostEqual(abs(values["flow"][0]), 0.8/math.sqrt(2), places=8)
        self.assertLess(abs(values["voltage"][0]), 10)

    def test_quadratic_projection(self):
        # The first cosine coefficient of v|v| is 8/(3π) times the squared peak.
        phase = np.arange(4096)*math.tau/4096
        for peak in (2, 5, 8):
            velocity = peak*np.cos(phase)
            pressure = velocity*abs(velocity)*3*math.pi/8
            fundamental = 2*np.mean(pressure*np.cos(phase))
            self.assertAlmostEqual(fundamental/peak, peak, places=8)

    def test_failures(self):
        network = dict(voltage=(2+0j, 1+0j), cone=(1, 0))
        for slope, iterations in ((-1, 64), (float("nan"), 64), (3, 1)):
            with self.assertRaises(ValueError):
                nonlinear.balance(network, np.array([200.]), dict(drive=10, Xmax=0.004),
                                  0, slope, 1e-10, iterations)
        config = nonlinear.fixture()
        config["cases"].pop("8/25")
        with self.assertRaises(ValueError):
            nonlinear.solve(config, [])
