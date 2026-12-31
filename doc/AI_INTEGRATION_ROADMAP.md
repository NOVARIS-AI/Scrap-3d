# Scrap 3D AI Integration Roadmap

Status: Stage 1 provider foundation implemented; Stage 2 structured scene-plan implementation added, pending automated and Blender runtime verification.
Base: existing `ai-director` branch. The desktop Blender engine and `main` branch are not modified.

## Non-negotiable boundaries

- Keep Blender's existing desktop engine and core source unchanged.
- Develop AI functionality in this feature branch and its add-on/integration layer.
- Preserve the existing AI Director as the starting point; do not create a duplicate AI subsystem.
- Do not run model-generated Python automatically. Prompt text and code comments are not a security boundary.
- Keep provider credentials out of source control, logs, generated scene files, and error messages.
- Integrations must be opt-in and permission-scoped.

## Stage 1 — AI foundation and provider adapters

1. Audit the existing AI Director add-on, provider endpoints, model defaults, error handling, preferences, and registration lifecycle.
2. Refactor provider configuration behind a common adapter interface.
3. Keep provider keys in Blender add-on preferences or environment variables; never commit credentials.
4. Add bounded timeouts, response validation, clear provider errors, and a non-blocking request lifecycle.
5. Add tests for configuration, request construction, malformed responses, missing keys, and provider failures.

Acceptance: provider selection and request handling work through one tested interface, without changing Blender core or blocking the UI.

## Stage 2 — Structured AI creation operations

Implemented in this branch:
- Versioned JSON scene-plan format (`version: 1`).
- Strict allowlist for cube, UV sphere, ico sphere, cylinder, cone, torus and plane creation.
- Validated names, transforms, finite numeric ranges, operation count and basic material properties.
- Complete-plan validation before scene mutation.
- Explicit review in the `ai_director_plan.json` Text datablock followed by the user-triggered **Apply Scene Plan** operator.
- Undo-enabled Blender operator; no model-generated Python is executed.
- Unit tests for valid plans and rejection of unknown fields, operations, invalid ranges and malformed plans.

Current scope intentionally starts with mesh primitives and basic materials. Lights, cameras, mesh editing, animation and broader scene settings remain future additions after this foundation is verified.

Acceptance: a model can propose a scene plan, Scrap 3D validates it, and the user can review and explicitly apply it. No unrestricted `exec` of model output.

## Stage 3 — Scene intelligence and agent connectivity

Implemented foundation in this branch:
- Read-only scene summaries capped at 200 objects, with bounded names/material lists and finite numeric values.
- Selected-object inspection and a Blender panel action writing `ai_director_scene_context.json`.
- AI generation receives current scene context to avoid duplicating existing objects.
- Typed tool descriptions and strict dispatcher for `get_scene_summary`, `get_selected_objects`, and `validate_scene_plan`.
- Exposed tools are read-only; plan validation never applies a plan. Mutation remains behind the explicit **Apply Scene Plan** UI action.
- Unit tests cover bounds, non-finite values, schemas, allowlisting, and serialization.

Not yet implemented: live MCP transport/server, remote authentication/session lifecycle, image understanding, asset import/export, or automatic scene mutation. These require a separate permissioned bridge and Blender runtime validation.

Acceptance: local scene context is bounded and testable; future MCP transport can expose typed allowlisted tools, with mutation requiring user confirmation.

## Stage 4 — Desktop integration and release verification

1. Integrate the AI panel and workflows into the existing desktop interface without replacing existing workspaces or features.
2. Verify add-on enable/disable, preferences, provider failures, cancellation, undo, and save/reopen behaviour.
3. Run automated tests and Blender background-mode smoke tests where available.
4. Test supported Blender versions and document any limitations.
5. Prepare a pull request to the appropriate integration branch; do not merge to `main` until review and regression checks pass.

Acceptance: AI features work in the existing desktop application, existing desktop functionality remains intact, and the pull request includes test evidence.

## External projects to evaluate

These are candidates for technical and licence review, not approved dependencies:

- Blender AI Studio Agent: https://github.com/Thenuka22/Blender-AI-Studio-Agent
- Blender Open MCP: https://github.com/dhakalnirajan/blender-open-mcp
- Blender's extension documentation: https://docs.blender.org/manual/en/latest/advanced/extensions/

For every candidate, check maintenance activity, licence, supported Blender versions, dependency footprint, security model, and whether its useful code can be adapted without importing an entire incompatible application architecture.

## Branch policy

- Work on `feat/ai-four-stage`.
- Keep `main` unchanged.
- Keep the Android and connectivity work in separate branches.
- Do not merge or overwrite the existing desktop engine.


### MCP bridge research decision

Reviewed `dhakalnirajan/blender-open-mcp` as a candidate. It is MIT-licensed and provides a local Blender add-on plus a FastMCP server/client, but its advertised tool set includes arbitrary Python execution, object deletion, asset downloads and rendering; its documented defaults also include network-listening endpoints. Scrap 3D will not import that bridge wholesale. Reuse is limited to studying its protocol/client architecture; any future bridge must bind to loopback by default, authenticate local sessions, expose only Scrap 3D's typed allowlisted tools, and keep mutation behind explicit user confirmation. Reference: https://github.com/dhakalnirajan/blender-open-mcp.
