import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

import m1
import m3_compare as comparison
import m3_sweep


class ComparisonTests(unittest.TestCase):
    def test_volume_sweep(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            index = json.loads(m3_sweep.run(root).read_bytes())
            self.assertEqual(set(index["runs"]), {"25", "40", "60"})
            for litres, entry in index["runs"].items():
                folder = root / entry["run_id"]
                manifest = json.loads((folder / "manifest.json").read_bytes())
                self.assertEqual(manifest["inputs"]["air_m3"], int(litres)/1000)
                self.assertEqual(manifest["status"], "pass")
                chart = (folder / "comparison.svg").read_bytes()
                self.assertEqual(m1.digest(chart), entry["chart_sha256"])
                curves = ET.fromstring(chart).findall(".//{*}polyline")
                self.assertEqual(len(curves), 25)
                self.assertTrue(all(len(c.get("points").split()) == 401 for c in curves))
                data = json.loads((folder / "raw.json").read_bytes())
                for rows in data["loads"].values():
                    for row in rows:
                        stroke = max(row["cone_peak_m"], row["radiator_peak_m"] or 0)
                        self.assertLessEqual(stroke * row["max_v_rms"]/10, 0.004000000001)
                        self.assertTrue(0 < row["max_v_rms"] <= 10)

    def test_limits_and_reference(self):
        config = comparison.fixture()
        with TemporaryDirectory() as directory:
            path = m1.run(Path(directory), config, comparison)
            manifest = json.loads(path.read_bytes())
            data = json.loads(path.with_name("raw.json").read_bytes())
            comparison.validate_result(config, data)
            self.assertEqual(manifest["reference"], comparison.REFERENCE)
            self.assertEqual(manifest["dependencies"], comparison.dependencies())
            self.assertEqual(len(manifest["convergence"]), 8)
            for name, rows in data["loads"].items():
                for row in rows:
                    scale = row["max_v_rms"] / 10
                    self.assertTrue(0 < scale <= 1)
                    self.assertLessEqual(row["cone_peak_m"] * scale, 0.004000000001)
                    if name == "passive_radiator":
                        self.assertLessEqual(row["radiator_peak_m"] * scale, 0.004000000001)
                    self.assertAlmostEqual(row["common_v_rms"] * abs(complex(*row["pressure_pa"])) / 10,
                                           row["common_pa"])
                    self.assertLessEqual(row["common_v_rms"], row["max_v_rms"] + 1e-10)
            data["loads"]["sealed"].pop()
            with self.assertRaises(ValueError):
                comparison.validate_result(config, data)

    def test_rejections(self):
        config = comparison.fixture()
        for change in (dict(air_m3=0.025), dict(duct_length_m=12), dict(effective_length_m=0.1),
                       dict(outlet_m2=float("nan")), dict(grid_hz=config["grid_hz"][:-1]),
                       dict(sections=[32, 64]), dict(reference="unknown")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                comparison.solve(dict(config, **change), [])
        config["driver"]["parameters"]["Sd"]["unit"] = "mm²"
        with self.assertRaises(ValueError):
            comparison.solve(config, [])

    def test_unconverged(self):
        config = comparison.fixture()
        config.update(line_length_m=8, inlet_m2=0.007, outlet_m2=0.003)
        with self.assertRaisesRegex(ValueError, "Unconverged"):
            comparison.solve(config, [])
