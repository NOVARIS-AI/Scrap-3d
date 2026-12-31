# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later

"""AI Director: describe a scene, review its plan, and apply allowlisted operations."""

bl_info = {
    "name": "AI Director",
    "author": "Scrap 3D",
    "version": (0, 2, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport > Sidebar > AI Director",
    "description": "AI-assisted scene creation through configurable providers",
    "category": "3D View",
}

import os
import json
import threading

import bpy

from .providers import PROVIDERS, ask
from .scene_plan import ScenePlanError, validate_plan
from .scene_ops import apply_scene_plan
from .scene_context import summarize_scene

SYSTEM = (
    "You are Scrap 3D's scene planning assistant. Return ONLY one valid JSON "
    "object, with no markdown or commentary. Schema: "
    '{"version":1,"operations":[{"type":"CUBE|UV_SPHERE|ICO_SPHERE|CYLINDER|CONE|TORUS|PLANE",'
    '"name":"short object name","location":[x,y,z],"rotation":[x,y,z],'
    '"scale":[x,y,z],"material":{"base_color":[r,g,b,a],"metallic":0.0,"roughness":0.5}}]}. '
    "The operations array must contain between 1 and 100 objects. Use only the "
    "listed primitive types and fields. Rotation is in degrees. Scale values "
    "must be positive. Material is optional. Colors are RGBA values from 0 to 1. "
    "Do not include Python, scripts, expressions, file paths, URLs, or extra keys. "
    "Preserve the existing scene by adding objects only. Use supplied scene context to avoid duplicates."
)

TEXT_NAME = "ai_director_plan.json"



class AIDirectorPreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    gemini_key: bpy.props.StringProperty(name="Gemini API Key", subtype='PASSWORD')
    groq_key: bpy.props.StringProperty(name="Groq API Key", subtype='PASSWORD')
    grok_key: bpy.props.StringProperty(name="Grok API Key", subtype='PASSWORD')

    def draw(self, _context):
        layout = self.layout
        layout.label(text="Leave empty to use GEMINI_API_KEY, GROQ_API_KEY or XAI_API_KEY")
        layout.prop(self, "gemini_key")
        layout.prop(self, "groq_key")
        layout.prop(self, "grok_key")


class AIDIRECTOR_OT_generate(bpy.types.Operator):
    bl_idname = "ai_director.generate"
    bl_label = "Generate"
    bl_description = "Ask the AI to create a structured scene plan"

    _running = False

    @classmethod
    def poll(cls, context):
        return not cls._running and bool(context.window_manager.ai_director_prompt.strip())

    def execute(self, context):
        if not bpy.app.online_access:
            self.report({'ERROR'}, "Turn on Preferences > System > Network > Allow Online Access")
            return {'CANCELLED'}

        wm = context.window_manager
        _label, base_url, env, default_model = PROVIDERS[wm.ai_director_provider]
        prefs = context.preferences.addons[__name__].preferences
        key = getattr(prefs, wm.ai_director_provider.lower() + "_key") or os.environ.get(env, "")
        if not key:
            self.report({'ERROR'}, "No API key. Add it in the add-on preferences or set " + env)
            return {'CANCELLED'}

        model = wm.ai_director_model.strip() or default_model
        scene_context = summarize_scene(context.scene, context.selected_objects)
        prompt = wm.ai_director_prompt + "\n\nCURRENT SCENE CONTEXT (read-only JSON):\n" + json.dumps(scene_context, ensure_ascii=True)
        self._result = self._error = None
        self._abandoned = False
        self._timer = None

        def work():
            try:
                self._result = ask(base_url, key, model, prompt, SYSTEM)
                self._result = validate_plan(self._result)
            except Exception as ex:
                self._error = str(ex)
            finally:
                if self._abandoned:
                    type(self)._running = False

        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()
        type(self)._running = True
        self._timer = wm.event_timer_add(0.2, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        # Escape abandons the UI request. The daemon worker may finish its
        # network call, but it never touches Blender data or applies a plan.
        if event.type == 'ESC':
            self._abandoned = True
            self._cleanup(context)
            self.report({'INFO'}, "AI request cancelled. Any in-flight network response will be ignored.")
            return {'CANCELLED'}
        if event.type != 'TIMER' or self._thread.is_alive():
            return {'PASS_THROUGH'}

        self._cleanup(context)
        if self._abandoned:
            return {'CANCELLED'}
        if self._error:
            self.report({'ERROR'}, self._error)
            return {'CANCELLED'}
        text = bpy.data.texts.get(TEXT_NAME) or bpy.data.texts.new(TEXT_NAME)
        text.clear()
        text.write(json.dumps(self._result, indent=2))
        self.report({'INFO'}, "Scene plan ready. Review it in the Text Editor, then press Apply")
        return {'FINISHED'}

    def _cleanup(self, context):
        timer = getattr(self, "_timer", None)
        if timer is not None:
            try:
                context.window_manager.event_timer_remove(timer)
            except (ReferenceError, RuntimeError, ValueError):
                pass
            self._timer = None
        thread = getattr(self, "_thread", None)
        if thread is None or not thread.is_alive() or not self._abandoned:
            type(self)._running = False

    def cancel(self, context):
        self._abandoned = True
        self._cleanup(context)


class AIDIRECTOR_OT_run(bpy.types.Operator):
    bl_idname = "ai_director.run"
    bl_label = "Apply Scene Plan"
    bl_description = "Validate and apply the reviewed declarative scene plan"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, _context):
        return TEXT_NAME in bpy.data.texts

    def execute(self, _context):
        try:
            plan_text = bpy.data.texts[TEXT_NAME].as_string()
            created = apply_scene_plan(plan_text)
        except (ScenePlanError, ValueError, TypeError) as ex:
            self.report({'ERROR'}, "Scene plan rejected: %s" % ex)
            return {'CANCELLED'}
        except Exception as ex:
            self.report({'ERROR'}, "Could not apply scene plan: %s" % ex)
            return {'CANCELLED'}
        self.report({'INFO'}, "Created %d scene objects" % len(created))
        return {'FINISHED'}


class AIDIRECTOR_OT_inspect_scene(bpy.types.Operator):
    bl_idname = "ai_director.inspect_scene"
    bl_label = "Inspect Current Scene"

    def execute(self, context):
        summary = summarize_scene(context.scene, context.selected_objects)
        text = bpy.data.texts.get("ai_director_scene_context.json")
        if text is None:
            text = bpy.data.texts.new("ai_director_scene_context.json")
        text.clear()
        text.write(json.dumps(summary, indent=2))
        self.report({'INFO'}, "Read-only scene summary written to ai_director_scene_context.json")
        return {'FINISHED'}


class AIDIRECTOR_PT_panel(bpy.types.Panel):
    bl_label = "AI Director"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "AI Director"

    def draw(self, context):
        wm = context.window_manager
        layout = self.layout
        layout.prop(wm, "ai_director_provider")
        layout.prop(wm, "ai_director_model")
        layout.prop(wm, "ai_director_prompt", text="")
        busy = AIDIRECTOR_OT_generate._running
        layout.operator("ai_director.generate", text="Thinking..." if busy else "Generate")
        layout.operator("ai_director.inspect_scene", text="Inspect Current Scene")
        layout.operator("ai_director.run", text="Apply Scene Plan")


classes = (AIDirectorPreferences, AIDIRECTOR_OT_generate, AIDIRECTOR_OT_inspect_scene, AIDIRECTOR_OT_run, AIDIRECTOR_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    wm = bpy.types.WindowManager
    wm.ai_director_provider = bpy.props.EnumProperty(
        name="AI", items=[(k, v[0], "") for k, v in PROVIDERS.items()])
    wm.ai_director_model = bpy.props.StringProperty(
        name="Model", description="Leave empty for the default model")
    wm.ai_director_prompt = bpy.props.StringProperty(name="Prompt", description="What to create")


def unregister():
    wm = bpy.types.WindowManager
    del wm.ai_director_prompt
    del wm.ai_director_model
    del wm.ai_director_provider
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
