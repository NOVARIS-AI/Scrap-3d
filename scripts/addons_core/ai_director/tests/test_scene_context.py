"""Tests for bounded scene metadata and permission-scoped tools."""
import os,sys,unittest
from types import SimpleNamespace
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from scene_context import summarize_scene
from agent_tools import call_read_tool,tool_descriptions,to_json

def obj(name,kind="MESH"):
    return SimpleNamespace(name=name,type=kind,location=(1,2,3),rotation_euler=(0,0,0),
      scale=(1,1,1),dimensions=(2,2,2),material_slots=[])

class SceneContextTests(unittest.TestCase):
    def test_summary_and_selection(self):
        a,b=obj("Cube"),obj("Camera","CAMERA")
        r=summarize_scene(SimpleNamespace(name="Scene",objects=[a,b]),[a])
        self.assertEqual(r["object_count"],2); self.assertEqual(r["selected_object_names"],["Cube"])
        self.assertEqual(r["objects"][0]["location"],[1.0,2.0,3.0]); self.assertTrue(r["read_only"])
    def test_caps_and_truncates(self):
        r=summarize_scene(SimpleNamespace(objects=[obj("x"*120) for _ in range(4)]),max_objects=2)
        self.assertEqual(r["objects_returned"],2); self.assertTrue(r["truncated"])
        self.assertEqual(len(r["objects"][0]["name"]),80)
    def test_non_finite_is_sanitized(self):
        bad=SimpleNamespace(name="Bad",location=(float("nan"),0,0))
        self.assertEqual(summarize_scene(SimpleNamespace(objects=[bad]))["objects"][0]["location"],[0.0,0.0,0.0])
    def test_tools_are_non_mutating(self):
        scene=SimpleNamespace(name="Scene",objects=[obj("Cube")])
        self.assertEqual(call_read_tool("get_scene_summary",scene)["object_count"],1)
        self.assertEqual(call_read_tool("get_selected_objects",scene,[scene.objects[0]])["objects_returned"],1)
        r=call_read_tool("validate_scene_plan",scene,arguments={"plan":{"version":1,"operations":[{"type":"CUBE"}]}})
        self.assertTrue(r["valid"]); self.assertEqual(r["operation_count"],1)
    def test_unknown_tool_and_extra_args_rejected(self):
        scene=SimpleNamespace(objects=[])
        with self.assertRaises(ValueError): call_read_tool("delete_all",scene)
        with self.assertRaises(ValueError): call_read_tool("get_scene_summary",scene,arguments={"path":"/"})
    def test_descriptions_and_json(self):
        self.assertEqual([x["name"] for x in tool_descriptions()],["get_scene_summary","get_selected_objects","validate_scene_plan"])
        self.assertIn('"read_only":true',to_json({"read_only":True}))

if __name__=="__main__": unittest.main()
