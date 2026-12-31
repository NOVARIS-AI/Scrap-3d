# AI Director — Desktop Quick Start

AI Director is an optional add-on layer for Scrap 3D. It does not replace Blender's desktop engine or workspaces.

## Enable and configure

1. Open Scrap 3D's Preferences and enable **AI Director** if it is not already enabled.
2. Open the 3D Viewport sidebar and select **AI Director**.
3. Choose Gemini, Groq or Grok (xAI).
4. Add the matching API key in the add-on preferences, or set the environment variable shown there.
5. Enter a scene description and choose **Generate**.

API keys are kept in local add-on preferences or environment variables. Do not paste keys into scene prompts, scene files, issue reports or screenshots.

## Review before applying

- **Inspect Current Scene** writes a bounded, read-only JSON summary to the Text datablock `ai_director_scene_context.json`.
- **Generate** sends the prompt and bounded scene metadata to the selected provider.
- The validated proposal is written to `ai_director_plan.json`.
- Review the JSON in Blender's Text Editor before pressing **Apply Scene Plan**.
- Applying is an explicit, undo-enabled operation. Use Undo if the result is not wanted.

The current scene-plan format creates allowlisted mesh primitives (cube, UV sphere, ico sphere, cylinder, cone, torus and plane), transforms and basic materials. It does not execute model-generated Python.

## Request lifecycle and privacy

- Network requests run in a background worker so the Blender UI is not blocked.
- Press Escape to abandon a pending request. The network call may finish in the background, but its response is ignored and cannot apply a scene plan.
- Scene summaries are capped at 200 objects and include limited object metadata only. Mesh contents, file paths and credentials are not serialized.
- Scene context and prompts are sent to the provider selected by the user. Do not include confidential project information unless you are comfortable sending it to that provider.

## Troubleshooting

- **No API key:** add it in add-on preferences or set the provider's environment variable.
- **Online access disabled:** enable Blender's online access in Preferences > System.
- **Invalid response:** retry with a simpler request; only the documented JSON plan schema is accepted.
- **Provider timeout or connection error:** check network access, provider availability and the selected model.
- **Nothing appears in the scene:** inspect `ai_director_plan.json`, then explicitly apply the plan.

## Current limitations

This is an early integration. It has not yet been verified in a running Scrap 3D desktop build. Lights, cameras, mesh editing, animation, image understanding, live MCP transport, Android support and external app connectors are not part of this add-on stage.
