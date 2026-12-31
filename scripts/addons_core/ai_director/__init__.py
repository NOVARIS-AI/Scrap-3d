# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later

"""AI Director: describe something, review the generated Python, then run it."""

bl_info = {
    "name": "AI Director",
    "author": "Scrap 3D",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport > Sidebar > AI Director",
    "description": "Create scenes from a text description",
    "category": "3D View",
}

import json
import os
import threading
import traceback
import urllib.error
import urllib.request

import bpy

# provider: (label, base URL, environment variable, default model)
PROVIDERS = {
    "GEMINI": ("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai",
               "GEMINI_API_KEY", "gemini-flash-latest"),
    "GROQ": ("Groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY", "openai/gpt-oss-120b"),
    "GROK": ("Grok", "https://api.grok.com/v1", "XAI_API_KEY", "grok-4.7"),
}

SYSTEM = (
    "You write Python for Blender's bpy API that builds what the user describes "
    "in the current scene. Reply with code only, no markdown. Add to the scene; "
    "do not delete existing objects unless asked. Use only bpy, bmesh, mathutils, "
    "math and random. Do not touch files, the network or other programs. "
    "Split the work into small stages, each starting with a line '# STEP: name' "
    "at column 0. Stages run one after another and share variables."
)

TEXT_NAME = "ai_director.py"


def strip_fences(reply):
    lines = reply.strip().splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines) + "\n"


def split_steps(code):
    """Cut the code before each top level '# STEP' line."""
    steps = [[]]
    for line in code.splitlines(keepends=True):
        if line.startswith("# STEP") and steps[-1]:
            steps.append([])
        steps[-1].append(line)
    return ["".join(step) for step in steps if step]


def ask(base_url, key, model, prompt):
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
        }).encode(),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            # Some providers reject the default urllib user agent.
            "User-Agent": "Scrap3D-AI-Director/0.1",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.load(response)
    except urllib.error.HTTPError as ex:
        raise RuntimeError("HTTP %d: %s" % (ex.code, ex.read().decode(errors="replace")[:300])) from ex
    return strip_fences(data["choices"][0]["message"]["content"])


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
    bl_description = "Ask the AI to write the code for your description"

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
        prompt = wm.ai_director_prompt
        self._result = self._error = None

        def work():
            try:
                self._result = ask(base_url, key, model, prompt)
            except Exception as ex:
                self._error = str(ex)

        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()
        type(self)._running = True
        self._timer = wm.event_timer_add(0.2, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type != 'TIMER' or self._thread.is_alive():
            return {'PASS_THROUGH'}
        self.cancel(context)
        if self._error:
            self.report({'ERROR'}, self._error)
            return {'CANCELLED'}
        text = bpy.data.texts.get(TEXT_NAME) or bpy.data.texts.new(TEXT_NAME)
        text.clear()
        text.write(self._result)
        self.report({'INFO'}, "Code ready. Read it in the Text Editor, then press Run")
        return {'FINISHED'}

    def cancel(self, context):
        context.window_manager.event_timer_remove(self._timer)
        type(self)._running = False


class AIDIRECTOR_OT_run(bpy.types.Operator):
    bl_idname = "ai_director.run"
    bl_label = "Run"
    bl_description = "Run the code in ai_director.py. Read it first"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, _context):
        return TEXT_NAME in bpy.data.texts

    def _prepare(self):
        self._steps = split_steps(bpy.data.texts[TEXT_NAME].as_string())
        self._space = {"__name__": "__main__", "bpy": bpy}
        self._done = 0

    def _run_next(self):
        # Keep line numbers in errors matching the text editor.
        before = "".join(self._steps[:self._done]).count("\n")
        try:
            exec(compile("\n" * before + self._steps[self._done], TEXT_NAME, "exec"), self._space)
        except Exception as ex:
            traceback.print_exc()
            self.report({'ERROR'}, "Code failed: %s" % ex)
            return False
        self._done += 1
        return True

    def execute(self, _context):
        """Run everything at once (used by scripts and background mode)."""
        self._prepare()
        while self._done < len(self._steps) and self._run_next():
            pass
        # Finished even on error, so that partial changes can be undone.
        return {'FINISHED'}

    def invoke(self, context, _event):
        """Run one step at a time so the viewport shows the build."""
        self._prepare()
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.6, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type == 'ESC':
            self.cancel(context)
            return {'FINISHED'}
        if event.type != 'TIMER':
            # Block editing while building, so nothing changes under the script.
            return {'RUNNING_MODAL'}
        if self._done < len(self._steps) and self._run_next():
            context.workspace.status_text_set(
                "AI Director: step %d of %d (Esc to stop)" % (self._done, len(self._steps)))
            return {'RUNNING_MODAL'}
        self.cancel(context)
        return {'FINISHED'}

    def cancel(self, context):
        context.window_manager.event_timer_remove(self._timer)
        context.workspace.status_text_set(None)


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
        layout.operator("ai_director.run")


classes = (AIDirectorPreferences, AIDIRECTOR_OT_generate, AIDIRECTOR_OT_run, AIDIRECTOR_PT_panel)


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
