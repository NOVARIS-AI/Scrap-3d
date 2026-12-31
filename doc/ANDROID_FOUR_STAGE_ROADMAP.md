# Scrap 3D Android Edition — Four-Stage Roadmap

Status: Stage 1 toolchain foundation implemented; Stage 2 SDL3 host shell and Stage 3 gesture-input prototype implemented as isolated slices. CI and device validation remain pending.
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

Implemented: Android NDK toolchain wrapper, Android-only platform CMake selection, host/target separation guardrails, dependency research, and CMake smoke test. The latest recorded Stage 1 smoke workflow passed previously; the current rerun for the newest commit is pending.

Exit criteria: clean CI configure, ARM64 target libraries, host-built generators, and unchanged desktop configuration.

## Stage 2 — Android runtime, window, lifecycle, and input

Goal: launch Blender as an Android-native process with a reliable graphics surface.

Implemented slice: isolated Gradle app shell, official SDL3 Activity/AAR integration, native SDL window/renderer host, and CI APK build workflow.

Still required for Stage 2 completion:
- Link a real Blender shared library and reach a real Blender viewport.
- Prove Android pause/resume and surface recreation without stale native handles.
- Prove Vulkan instance/device/surface and swapchain creation/recreation.
- Route Android/SDL keyboard, text, touch, multi-touch and stylus events into GHOST.
- Validate on a physical ARM64 device.
- Pass CI APK build and install/launch smoke tests.

## Stage 3 — Mobile workflows and usable editing

Goal: make the editor practical on phones and tablets rather than shrinking the desktop UI.

Implemented slice: renderer-independent touch gesture state controller under `android/app/src/main/cpp/MobileGestureController.h`. One finger produces orbit deltas; two fingers produce pan and pinch-zoom state. The SDL host displays a diagnostic response to those gestures.

Still required:
- Forward gesture deltas into GHOST/Blender viewport navigation.
- Build mobile workspace presets, collapsible panels and touch-sized controls.
- Add selection, transform, context menu and shortcut-modifier flows.
- Integrate Android Storage Access Framework for open/save/import/export.
- Add device-aware quality, texture and memory profiles.
- Prove create/select/transform/save/reopen/export using touch on device.

## Stage 4 — Packaging, device validation, and release

Not started. Requires reproducible debug/release packaging, app metadata/assets, license notices, automated install/launch, physical-device matrix, performance/thermal/memory/crash tests, release notes, checksums and matching GPL source publication.

## Honest release boundary

The current APK target, once CI passes, is a host/gesture diagnostic app, not a complete Blender Android port. No Android Blender viewport or working scene-editing APK is claimed. Desktop `main` remains untouched.
