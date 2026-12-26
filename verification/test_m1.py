import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import m1


class Fixtures(unittest.TestCase):
    def test_box(self):
        self.assertEqual(m1.volume(30, "L"), 0.03)
        self.assertEqual(m1.volume(0.01, "m³"), 0.01)
        result = m1.solve(m1.inputs())
        self.assertAlmostEqual(result["fc_hz"], 60)
        self.assertAlmostEqual(result["qtc"], 0.70)
        errors = [level["relative_error"] for level in result["convergence"]]
        self.assertGreater(errors[0], errors[1])
        self.assertGreater(errors[1], errors[2])

    def test_invalid_inputs(self):
        for value, unit in [(10, "mL"), (10, "cm²"), (0, "L"), (-1, "L"),
                            (math.nan, "L"), (math.inf, "m³")]:
            with self.subTest(value=value, unit=unit), self.assertRaises(ValueError):
                m1.volume(value, unit)
        for field in ("vas_m3", "vb_m3", "fs_hz", "qts"):
            box = m1.inputs()["box"]
            box[field] = 0
            with self.assertRaises(ValueError):
                m1.sealed(**box)
        for grid in ([], [1000, 1000], [1000, 500], [math.nan], [48001]):
            with self.assertRaises(ValueError):
                m1.sum_pressures(grid, 96000, [[1, 1, 0], [1, 1, 48]])

    def test_pressure(self):
        result = m1.solve(m1.inputs())
        self.assertAlmostEqual(result["gain_db"], 6.0206, places=5)
        rows = result["pressures"]
        for row in rows["reversed"]:
            self.assertEqual(row["total"], 0j)
        for row, expected in zip(rows["delayed"], [1-1j, 0j, 2+0j], strict=True):
            self.assertAlmostEqual(row["total"], expected)
        self.assertLessEqual(result["cancellation"], 1e-6)

    def test_invalidation(self):
        original = m1.cache_key(m1.inputs())
        for field, value in [("rate_hz", 48000), ("grid_hz", [1000]),
                             ("refinements", [8, 16, 64]), ("boundary", "different")]:
            config = m1.inputs()
            config[field] = value
            self.assertNotEqual(original, m1.cache_key(config))
        for section, field, value in [("box", "vb_m3", 0.02),
                                      ("cases", "delayed", [[1, 1, 0], [1, 1, 47]])]:
            config = m1.inputs()
            config[section][field] = value
            self.assertNotEqual(original, m1.cache_key(config))
        with patch.object(m1, "__file__", __file__):
            self.assertNotEqual(original, m1.cache_key(m1.inputs()))
        with patch.object(m1.platform, "machine", return_value="other"):
            self.assertNotEqual(original, m1.cache_key(m1.inputs()))

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_id = None
            for hit in (False, True):
                path = m1.run(root, m1.inputs())
                manifest = json.loads(path.read_bytes())
                self.assertEqual(manifest["cache_hit"], hit)
                self.assertEqual(manifest["cache_source_run_id"], source_id)
                self.assertGreater(manifest["peak_process_resident_bytes"], 0)
                self.assertEqual(manifest["environment_lock"], m1.environment_lock())
                source_id = manifest["run_id"]
                self.assertEqual(manifest["inputs"], m1.inputs())
                raw = path.with_name("raw.json").read_bytes()
                self.assertEqual(manifest["output_sha256"]["raw.json"], m1.digest(raw))
                self.assertEqual(json.loads(raw)["pressures"]["delayed"][0]["total"][1], -1)
            source = root / manifest["cache_source_run_id"]
            entry = json.loads((source / "raw.json").read_bytes())
            entry["fc_hz"] = 0
            (source / "raw.json").write_bytes(m1.encode(entry))
            with self.assertRaisesRegex(ValueError, "Invalid cache"):
                m1.run(root, m1.inputs())

    def test_failed_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = m1.inputs()
            config["refinements"] = [2, 4, 8]
            with self.assertRaisesRegex(ValueError, "converge"):
                m1.run(root, config)
            failed = json.loads(next(root.glob("*/manifest.json")).read_bytes())
            self.assertEqual(len(failed["convergence"]), 3)
            config = m1.inputs()
            config["box"]["vb_m3"] = math.nan
            with self.assertRaises(ValueError):
                m1.run(root, config)
            with patch.object(m1, "sum_pressures", return_value=[]):
                with self.assertRaisesRegex(ValueError, "Incomplete"):
                    m1.run(root, m1.inputs())
            self.assertFalse(list(root.glob("*.json")))
            manifests = list(root.glob("*/manifest.json"))
            self.assertEqual(len(manifests), 3)
            for path in manifests:
                self.assertEqual(json.loads(path.read_bytes())["status"], "failed")

    def test_failed_source_rejected_even_with_updated_index(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = m1.run(root, m1.inputs())
            manifest = json.loads(path.read_bytes())
            manifest["status"] = "failed"
            path.write_bytes(m1.encode(manifest))
            index = root / (manifest["cache_key"] + ".json")
            index.write_bytes(m1.encode(dict(run_id=manifest["run_id"],
                                             manifest_sha256=m1.digest(path.read_bytes()))))
            with self.assertRaisesRegex(ValueError, "Invalid cache"):
                m1.run(root, m1.inputs())
