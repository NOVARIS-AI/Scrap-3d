# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Permission-scoped typed tools for a future MCP/agent bridge."""
import json
try:
    from .scene_context import summarize_scene
    from .scene_plan import validate_plan
except ImportError:  # Direct unittest discovery from the add-on directory.
    from scene_context import summarize_scene
    from scene_plan import validate_plan

def tool_descriptions():
    return [
      {"name":"get_scene_summary","description":"Read a bounded scene summary.",
       "input_schema":{"type":"object","properties":{},"additionalProperties":False}},
      {"name":"get_selected_objects","description":"Read selected-object metadata.",
       "input_schema":{"type":"object","properties":{},"additionalProperties":False}},
      {"name":"validate_scene_plan","description":"Validate a plan without applying it.",
       "input_schema":{"type":"object","properties":{"plan":{"type":"object"}},"required":["plan"],"additionalProperties":False}}
    ]

def call_read_tool(name, scene, selected_objects=(), arguments=None):
    arguments=arguments or {}
    if not isinstance(arguments,dict): raise ValueError("Tool arguments must be an object.")
    if name=="get_scene_summary":
        if arguments: raise ValueError("This tool does not accept arguments.")
        return summarize_scene(scene,selected_objects)
    if name=="get_selected_objects":
        if arguments: raise ValueError("This tool does not accept arguments.")
        selected=list(selected_objects or ())
        proxy=type("SelectedScene",(),{"name":getattr(scene,"name","Scene"),"objects":selected})()
        return summarize_scene(proxy,selected)
    if name=="validate_scene_plan":
        if set(arguments)!={"plan"}: raise ValueError("A scene plan is required.")
        plan=validate_plan(arguments["plan"])
        return {"valid":True,"version":plan["version"],"operation_count":len(plan["operations"]),
                "operations":[item["type"] for item in plan["operations"]]}
    raise ValueError("Unknown or unavailable AI tool: %s" % str(name)[:80])

def to_json(value):
    return json.dumps(value,ensure_ascii=True,allow_nan=False,separators=(",",":"))
