import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import m1
import m3


class LoadingTests(unittest.TestCase):
    def test_references(self):
        result = m3.solve(m3.fixture(), [])
        self.assertEqual(result["line_reference_hz"], [42.875, 128.625, 214.375])
        self.assertAlmostEqual(result["convergence"][1]["vent_hz"], 17.25142, places=5)
        self.assertEqual([level["sections"] for level in result["line"]], [1, 2, 4, 8])
        self.assertLess(result["convergence"][-3]["split_error"], 1e-10)

    def test_invalid(self):
        for changes in (dict(area_m2=0), dict(volume_m3=float("nan")),
                        dict(c_m_s=float("inf")), dict(effective_length_mm=200),
                        dict(grid_hz=[1, 3]), dict(reference="unknown"),
                        dict(effective_length_m=1), dict(volume_m3=0.001),
                        dict(line_length_m=1), dict(complex_limit=1e-18)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                m3.solve(dict(m3.fixture(), **changes), [])

    def test_manifest_and_cache(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            config = m3.fixture()
            with self.assertRaisesRegex(ValueError, "Unconverged"):
                m1.run(root, dict(config, iterations=1), m3)
            failure = json.loads(next(root.glob("*/manifest.json")).read_bytes())
            self.assertEqual(failure["status"], "failed")
            self.assertFalse(list(root.glob("*.json")))
            path = m1.run(root, config, m3)
            manifest = json.loads(path.read_bytes())
            raw = path.with_name("raw.json").read_bytes()
            self.assertEqual(manifest["output_sha256"]["raw.json"], m1.digest(raw))
            result = json.loads(raw)
            self.assertEqual(result["line"][0]["rows"][0]["pressure_pa"][0], 0)
            self.assertTrue(json.loads(m1.run(root, config, m3).read_bytes())["cache_hit"])
            result["line"][1]["rows"].pop()
            with self.assertRaises(ValueError):
                m3.validate_result(config, result)
