# Scrap 3D Android Edition — Four-Stage Roadmap

Status: Stage 1 toolchain foundation implemented; Stage 2 SDL3/Vulkan platform probe implemented; Stage 3 host-side mobile workspace UI, gesture prototype and Android-only GHOST touch translation implemented in slices. Full Blender integration, complete CI validation and device testing remain outstanding.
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

Implemented: Android NDK toolchain wrapper, Android-only platform CMake selection, host/target separation guardrails, dependency research, and CMake smoke test. The platform file now selects the existing Blender SDL3 GHOST backend plus Vulkan, while disabling X11, Wayland, headless and OpenGL for Android. The smoke test asserts those choices.

Exit criteria: clean CI configure, ARM64 target libraries, host-built generators, and unchanged desktop configuration.

## Stage 2 — Android runtime, window, lifecycle, and input

Implemented slices:
- Isolated Gradle app shell and official SDL3 Android Activity/AAR integration.
- SDL Vulkan loader initialization, Android Vulkan instance/surface creation, graphics/present queue selection and swapchain creation.
- Minimal clear/present loop with acquire/submit/present synchronization.
- Pixel-size change handling and swapchain recreation.
- SDL lifecycle event watcher to suspend rendering in the background and recreate the swapchain on foreground return.
- Optional Vulkan device feature declaration in the Android manifest.

Source audit confirmed that `GHOST_WindowSDL` creates an SDL Vulkan window and `GHOST_ContextVK` uses SDL's instance-extension query and `SDL_Vulkan_CreateSurface` on that same window. This is the correct single-owner integration path; the standalone probe must not coexist with it in the final engine runtime.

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
- Android overlay Open and Save As controls use the Storage Access Framework. Open selections are copied to app-private cache and passed to native code as a local path; Save As selections retain a content URI for the future writer adapter.
- Touch-first collapsible mobile workspace guidance panel with 48dp+ touch targets and persisted expanded/collapsed state.
- Reset gesture-demo control wired through JNI to clear native finger tracking and diagnostic gesture state.

Still required:
- Validate the GHOST bridge in a full Android Blender build and real viewport.
- Replace the current host-only guidance panel with real Blender workspace presets, collapsible editor/tool panels and engine-backed touch-sized controls.
- Add selection, transform, context menu and shortcut-modifier flows.
- Connect the SAF cache-path/content-URI hand-off to Blender's actual file reader/writer and add import/export routing.
- Add device-aware quality, texture and memory profiles.
- Prove create/select/transform/save/reopen/export using touch on device.

## Stage 4 — Packaging, device validation, and release

Not started. Requires reproducible debug/release packaging, app metadata/assets, license notices, automated install/launch, physical-device matrix, performance/thermal/memory/crash tests, release notes, checksums and matching GPL source publication.

## Honest release boundary

The current Android target is a Vulkan platform probe, SDL host, Android-only GHOST touch translation patch, and SAF document-picker shell. It is not yet a complete Blender Android port and does not provide a working Blender viewport or scene-editing APK. SAF selection is implemented, but actual .blend loading/saving awaits the engine file reader/writer. Desktop `main` remains untouched.
