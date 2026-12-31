"""Unit tests for the Blender-independent AI scene-plan validator."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from scene_plan import ScenePlanError, validate_plan


class ScenePlanTests(unittest.TestCase):
    def test_accepts_minimal_primitive(self):
        result = validate_plan({
            "version": 1,
            "operations": [{"type": "CUBE"}],
        })
        self.assertEqual(result["operations"][0]["type"], "CUBE")
        self.assertEqual(result["operations"][0]["location"], (0.0, 0.0, 0.0))
        self.assertEqual(result["operations"][0]["scale"], (1.0, 1.0, 1.0))

    def test_accepts_material_and_normalizes_values(self):
        result = validate_plan({
            "version": 1,
            "operations": [{
                "type": "UV_SPHERE",
                "material": {
                    "base_color": [0.2, 0.4, 0.6, 1],
                    "metallic": 0.5,
                    "roughness": 0.25,
                },
            }],
        })
        self.assertEqual(result["operations"][0]["material"]["base_color"],
                         (0.2, 0.4, 0.6, 1.0))

    def test_accepts_json_text(self):
        result = validate_plan('{"version":1,"operations":[{"type":"PLANE"}]}')
        self.assertEqual(len(result["operations"]), 1)

    def test_rejects_python_or_unknown_fields(self):
        with self.assertRaisesRegex(ScenePlanError, "unsupported fields"):
            validate_plan({
                "version": 1,
                "operations": [{"type": "CUBE", "script": "__import__('os')"}],
            })

    def test_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ScenePlanError, "unsupported primitive"):
            validate_plan({"version": 1, "operations": [{"type": "DELETE_ALL"}]})

    def test_rejects_empty_and_oversized_plans(self):
        with self.assertRaises(ScenePlanError):
            validate_plan({"version": 1, "operations": []})
        with self.assertRaisesRegex(ScenePlanError, "100"):
            validate_plan({"version": 1, "operations": [{"type": "CUBE"}] * 101})

    def test_rejects_non_finite_and_out_of_range_vectors(self):
        with self.assertRaises(ScenePlanError):
            validate_plan({"version": 1, "operations": [
                {"type": "CUBE", "location": [float("nan"), 0, 0]}
            ]})
        with self.assertRaises(ScenePlanError):
            validate_plan({"version": 1, "operations": [
                {"type": "CUBE", "scale": [0, 1, 1]}
            ]})

    def test_rejects_invalid_color(self):
        with self.assertRaises(ScenePlanError):
            validate_plan({"version": 1, "operations": [
                {"type": "CUBE", "material": {"base_color": [2, 0, 0, 1]}}
            ]})

    def test_rejects_extra_top_level_fields_and_wrong_version(self):
        with self.assertRaises(ScenePlanError):
            validate_plan({"version": 1, "operations": [{"type": "CUBE"}], "code": "x"})
        with self.assertRaisesRegex(ScenePlanError, "version"):
            validate_plan({"version": 2, "operations": [{"type": "CUBE"}]})


if __name__ == "__main__":
    unittest.main()
