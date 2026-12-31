# Scrap 3D Android Edition — Four-Stage Roadmap

Status: Stage 1 toolchain foundation implemented; Stage 2 SDL3/Vulkan platform probe implemented; Stage 3 Android-only GHOST touch translation and gesture prototype implemented. Full Blender integration, complete CI validation and device testing remain outstanding.
Working branch: `feat/android-four-stage` (based on the existing `android` branch).
Desktop protection: `main` is out of scope and must not be modified by Android work.

## Non-negotiable architecture rules

- Preserve the existing desktop application and its build paths.
- Keep Android-specific build, packaging, lifecycle, input, and UI work isolated behind Android-only files, targets, and compile-time conditions.
- Do not replace or rewrite Blender's shared geometry, scene, animation, modifier, rendering, or Python systems.
- Any unavoidable shared-source portability fix must be minimal, justified by an Android build failure, guarded by platform conditions, and covered by desktop regression checks.
- Reuse compatible upstream Blender Android work and external libraries instead of reimplementing platform plumbing.
- Do not copy large patches or vendor dependencies until their source revision, license, ABI, and maintenance status have been checked.
- Never mark a stage complete based only on documentation or a successful configure step. Require build and runtime evidence.

## Stage 1 — Portability audit and build foundation

Goal: establish a reproducible ARM64 Android cross-compilation path without disturbing desktop builds.

Implemented: Android NDK toolchain wrapper, Android-only platform CMake selection, host/target separation guardrails, dependency research, and CMake smoke test. Stage 1 smoke test previously passed; a fresh run is queued for the latest head.

Exit criteria: clean CI configure, ARM64 target libraries, host-built generators, and unchanged desktop configuration.

## Stage 2 — Android runtime, window, lifecycle, and input

Implemented slices:
- Isolated Gradle app shell and official SDL3 Android Activity/AAR integration.
- SDL Vulkan loader initialization, Android Vulkan instance/surface creation, graphics/present queue selection and swapchain creation.
- Minimal clear/present loop with acquire/submit/present synchronization.
- Pixel-size change handling and swapchain recreation.
- SDL lifecycle event watcher to suspend rendering in the background and recreate the swapchain on foreground return.
- Optional Vulkan device feature declaration in the Android manifest.

Still required for Stage 2 completion:
- Link a real Blender shared library and launch a real Blender viewport.
- Transfer Vulkan instance/surface/device ownership into the Blender GHOST/Vulkan context with one unambiguous owner.
- Compile the Android-only GHOST changes in the full Android engine build.
- Prove Android pause/resume and surface recreation on physical ARM64 hardware.
- Verify keyboard, text, stylus and multi-touch end-to-end.
- Pass CI APK build and install/launch smoke tests.

## Stage 3 — Mobile workflows and usable editing

Implemented slices:
- Renderer-independent gesture state controller: one-finger orbit deltas; two-finger pan and pinch-zoom state.
- Android-only GHOST SDL event bridge: one finger maps to middle-mouse orbit; two fingers map to Shift+middle-mouse pan; pinch distance changes map to wheel zoom.
- Standalone Android host diagnostic tint responds to touch state.

Still required:
- Validate the GHOST bridge in a full Android Blender build and real viewport.
- Build mobile workspace presets, collapsible panels and touch-sized controls.
- Add selection, transform, context menu and shortcut-modifier flows.
- Integrate Android Storage Access Framework for open/save/import/export.
- Add device-aware quality, texture and memory profiles.
- Prove create/select/transform/save/reopen/export using touch on device.

## Stage 4 — Packaging, device validation, and release

Not started. Requires reproducible debug/release packaging, app metadata/assets, license notices, automated install/launch, physical-device matrix, performance/thermal/memory/crash tests, release notes, checksums and matching GPL source publication.

## Honest release boundary

The current Android target is a Vulkan platform probe and SDL host with an Android-only GHOST touch translation patch. It is not yet a complete Blender Android port and does not provide a working Blender viewport or scene-editing APK. Desktop `main` remains untouched.
