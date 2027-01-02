# Scrap 3D Android Edition — Four-Stage Engine Port Roadmap

Status: Android ARM64 toolchain foundation, SDL/Vulkan host probe and preliminary GHOST touch translation exist in isolated work. The real Blender engine integration and device validation remain outstanding.
Working branch: `feat/android-four-stage` (based on the existing `android` branch).
Desktop protection: `main` is out of scope and must not be modified by Android work.

## Non-negotiable architecture and UI rules

- Preserve the existing Blender application UI from the fork. No redesign, replacement, simplification, restyling or rearrangement for Android.
- Do not add an Android-specific toolbar, mobile workspace, alternate editor panels or a second application shell.
- The Android Activity is a thin SDL host for lifecycle, input and native surface integration only.
- Adapt the engine/platform so the existing Blender UI and editors run on phone hardware.
- Touch adaptation must feed the existing Blender event and interaction system, not create a parallel UI.
- Use Blender's existing file browser and file I/O for project workflows.
- Preserve the existing desktop application and build paths.
- Do not replace or rewrite Blender's shared geometry, scene, animation, modifier, rendering or Python systems.
- Any unavoidable shared-source portability fix must be minimal, justified by an Android build failure, guarded by platform conditions and covered by desktop regression checks.
- Reuse compatible upstream Blender Android work and external libraries after checking revision, license, ABI and maintenance.
- Never mark a stage complete based only on documentation or a configure step. Require build and runtime evidence.

## Stage 1 — Portability audit and build foundation

Implemented slices: Android NDK toolchain wrapper, Android-only platform CMake selection, host/target separation guardrails, dependency research and CMake smoke test. The platform file selects Blender's existing SDL GHOST backend plus Vulkan and disables X11, Wayland, headless and OpenGL for Android.

Still required: full ARM64 dependency cross-build, host-built generators, clean CI and unchanged desktop configuration.

## Stage 2 — Android runtime, window, lifecycle and input

Implemented slices: isolated SDL3 Android host and Vulkan platform probe; Android-only GHOST touch translation has been prototyped.

Still required:
- Build and link the real Blender engine.
- Reuse Blender's existing GHOST SDL/Vulkan context as the sole owner of the Android window surface and graphics context.
- Remove the standalone Vulkan probe from the integrated runtime.
- Compile the GHOST changes in the complete Android engine build.
- Validate lifecycle, surface recreation, keyboard, text input, stylus and multi-touch on physical ARM64 hardware.

## Stage 3 — Existing Blender UI and editing on phones

The goal is to run the **same Blender UI already present in the fork**, not to build a new mobile UI.

Still required:
- Render the actual existing Blender UI and viewport unchanged.
- Make existing panels, editors, workspaces, menus and tools usable with phone touch input while preserving their design and organization.
- Map touch gestures and keyboard/stylus input into Blender's existing event system.
- Use Blender's existing file browser, .blend reader and writer.
- Add device-aware rendering, texture and memory profiles only as engine/platform configuration; do not alter the UI.
- Prove create/select/transform/save/reopen/export in the existing Blender interface on device.

## Stage 4 — Packaging, device validation and release

Still required: reproducible debug/release packaging, app metadata and license notices, automated install/launch, physical-device matrix, performance/thermal/memory/crash tests, release notes, checksums and matching GPL source publication.

## Honest release boundary

The current Android target is an SDL/Vulkan platform probe plus preliminary Android-only GHOST touch translation. It is not yet a complete Blender Android port and does not provide a working Blender viewport or the existing Blender UI. The previous custom Android toolbar and mobile workspace prototype have been removed to enforce the UI-preservation rule. Desktop `main` remains untouched.
