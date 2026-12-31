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

1. Add read-only scene context summaries with user-controlled scope.
2. Add selected-object inspection and safe, structured edit suggestions.
3. Investigate and adapt a maintained Blender MCP bridge for tool discovery and external agent connectivity.
4. Add reference-image and asset workflows only where the selected project and licence permit.
5. Apply explicit permissions to file access, imports, exports, rendering, and scene mutation.

Acceptance: an external agent can request approved Scrap 3D operations and receive bounded scene information, with permissions enforced.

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
