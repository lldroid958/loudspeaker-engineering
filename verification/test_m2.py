import json
import math
from pathlib import Path
import tempfile
import unittest

import m1
import m2


class ZmaTests(unittest.TestCase):
    def test_frequency_weighted_rms(self):
        # Squared error is linear in Hz, so the exact mean is the endpoint average.
        for grid in ([1, 2, 9], [1, 3, 5, 7, 9]):
            self.assertAlmostEqual(m2.frequency_weighted_rms(grid, [math.sqrt(f) for f in grid]),
                                   math.sqrt(5))
        for grid, errors in [([1, 2], [1]), ([1, 1], [1, 2]), ([1, 2], [1, math.nan])]:
            with self.assertRaises(ValueError):
                m2.frequency_weighted_rms(grid, errors)

    def test_comments_and_phase(self):
        text = "  * header\r\n; Hz ohm deg\n\n20 2 0\n  ; note\n20.5 2e0 +60\n21 2 -60"
        rows = m2.parse_zma(text, [20, 20.5, 21])
        self.assertEqual(rows[0], [20, 2, 0])
        for row, sign in zip(rows[1:], (1, -1)):
            self.assertAlmostEqual(row[1], 1)
            self.assertAlmostEqual(row[2], sign * math.sqrt(3))

    def test_gaps(self):
        text = "20 4 0\n21 4 0"
        for grid in ([19, 20, 21], [20, 20.5, 21], [20, 21, 22]):
            with self.assertRaisesRegex(ValueError, "gap|Incomplete"):
                m2.parse_zma(text, grid)
        with self.assertRaisesRegex(ValueError, "Grid gap"):
            m2.parse_zma(text, [20, 21], max_gap_hz=0.5)

    def test_invalid_rows(self):
        for row in ("21 4", "21 4 0 1", "21 4 nan", "21 1e999 0", "21 0 0",
                    "21 -4 0", "20 4 0", "19 4 0", "21 4 0 ; note", "21 4 inf"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                m2.parse_zma("20 4 0\n" + row, [20, 21])

    def test_native_prediction(self):
        driver = dict(m2.fixture()["driver"], kind="nominal", sample_id=None)
        sample = dict(driver, kind="measured", source="synthetic test", sample_id="B",
                      unit="ohm", reference=m2.REFERENCE)
        grid = [20, 20.25, 20.9]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.zma"
            path.write_bytes(b"\xef\xbb\xbf* test\n20 6 0\n20.25 6 10\n20.9 6 -10")
            config = m2.zma_config(driver, sample, path, grid)
            self.assertEqual(config["held_out"]["zma_sha256"], m1.digest(path.read_bytes()))
            rows = m2.solve(config, [])["rows"]
            self.assertEqual([row["hz"] for row in rows], grid)
            self.assertEqual(rows[1]["predicted"], m2.impedance(m2.import_driver(driver)["si"], 20.25))
            self.assertLess(rows[2]["measured"].imag, 0)


class DriverTests(unittest.TestCase):
    def setUp(self):
        self.config = m2.fixture()
        self.driver = self.config["driver"]
        self.parameters = self.driver["parameters"]

    def test_import(self):
        self.parameters["Mms"]["uncertainty"] = 1
        self.parameters["Fs"]["value"] = 65
        del self.parameters["Le"]
        record = m2.import_driver(self.driver)
        self.assertEqual(record["si"]["Mms"], 0.02)
        self.assertEqual(record["uncertainty_si"]["Mms"], 0.001)
        self.assertEqual(record["si"]["drive"], 0.1)
        self.assertIsNone(record["si"]["Le"])
        self.assertIsNone(record["uncertainty_si"]["Le"])
        self.assertTrue(record["warnings"])
        with self.assertRaises(ValueError):
            m2.solve(self.config, [])

    def test_invalid(self):
        for key, value in [("unit", "kg"), ("value", 0), ("value", math.inf),
                           ("uncertainty", -1), ("uncertainty", math.nan)]:
            with self.subTest(key=key, value=value):
                entry = self.parameters["Cms"]
                original = entry[key]
                entry[key] = value
                with self.assertRaises(ValueError):
                    m2.import_driver(self.driver)
                entry[key] = original
        for grid in ([], [30, 30], [40, 30], [20, 121], [20, math.nan]):
            self.config["grid_hz"] = grid
            with self.assertRaises(ValueError):
                m2.solve(self.config, [])

    def test_parallel_circuit(self):
        # Independent electrical equivalent in SI, derived from the fixture constants.
        resistance = 49 / 1.5
        inductance = 49 * 0.0005
        capacitance = 0.02 / 49
        for row in m2.solve(self.config, [])["rows"]:
            s = 1j * math.tau * row["hz"]
            expected = 6 + s * 0.0005 + 1 / (1 / resistance + 1 / (s * inductance) + s * capacitance)
            self.assertLess(abs(row["predicted"] - expected) / abs(expected), 1e-12)

    def test_peak_refinement(self):
        # Remove coil reactance and locate the motional peak by grid search.
        self.parameters["Le"]["value"] = 0
        errors = []
        for subdivisions in (1, 2, 4, 8):
            self.config["grid_hz"] = [20 + i / subdivisions for i in range(100 * subdivisions + 1)]
            rows = m2.solve(self.config, [])["rows"]
            peak = max(rows, key=lambda r: abs(r["predicted"] - 6))
            errors.append(abs(peak["hz"] - 100 / math.tau * math.sqrt(10)))
        self.assertTrue(all(a > b for a, b in zip(errors, errors[1:])))
        self.assertLess(errors[-1], 0.0625)

    def test_comparison_contract(self):
        # Fabricated API inputs exercise the comparison path only.
        self.driver.update(kind="nominal", sample_id=None)
        self.config["grid_hz"] = [20, 30]
        sample = dict(self.driver, kind="measured", source="test-only", sample_id="B",
                      reference=m2.REFERENCE, unit="ohm", trace=[[20, 8, 1], [30, 9, 2]])
        self.config["held_out"] = sample
        result = m2.solve(self.config, [])
        first = result["rows"][0]
        self.assertEqual(first["residual"], first["predicted"] - (8 + 1j))
        self.assertGreater(result["residual_summary"]["rms_ohm"], 0)
        for key, invalid in [("trace", [[20, 8, 1]]), ("trace", [[20, 8, 1], [31, 9, 2]]),
                             ("source", self.driver["source"]), ("reference", "unknown"),
                             ("trace", [[20, 8, 1], [30, 9, math.inf]])]:
            original = sample[key]
            sample[key] = invalid
            with self.assertRaises(ValueError):
                m2.solve(self.config, [])
            sample[key] = original
        self.driver.update(kind="measured", sample_id="B")
        with self.assertRaises(ValueError):
            m2.solve(self.config, [])

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = m1.run(root, self.config, m2)
            manifest = json.loads(path.read_bytes())
            raw = path.with_name("raw.json").read_bytes()
            self.assertEqual(manifest["output_sha256"]["raw.json"], m1.digest(raw))
            self.assertEqual(json.loads(raw)["reference"], m2.REFERENCE)
            self.assertTrue(json.loads(m1.run(root, self.config, m2).read_bytes())["cache_hit"])
            self.parameters["Le"]["value"] = 1
            self.assertFalse(json.loads(m1.run(root, self.config, m2).read_bytes())["cache_hit"])
            self.parameters["Le"]["value"] = -1
            with self.assertRaises(ValueError):
                m1.run(root, self.config, m2)
            self.assertEqual(len(list(root.glob("*.json"))), 2)
