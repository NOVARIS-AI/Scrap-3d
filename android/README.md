# Scrap 3D Android host and mobile interaction prototype

This directory contains an isolated Android application shell for the Scrap 3D fork. It does not replace the desktop application and does not yet link the Blender engine.

## Current scope

- Android application ID: `com.novaris.scrap3d`.
- Initial target: `arm64-v8a`, minimum Android API 26.
- Host framework: official SDL3 Android Activity and native library bridge.
- SDL3 release pinned for the initial integration: 3.4.22.
- Android NDK pinned for this app module: r28c (`28.2.13676358`).
- Preview package metadata: versionCode 4, versionName `0.1.0-stage4-preview`.
- Java host delegates lifecycle, surface ownership and input delivery to SDL's maintained `SDLActivity`.
- Native host creates an SDL Vulkan window, Vulkan instance/surface, present-capable queue and swapchain.
- A minimal Vulkan clear/present loop exercises acquire, command submission, present, resize recreation and Android background/foreground suspension.
- Stage 3 gesture prototype: one-finger orbit deltas; two-finger pan and pinch-zoom state.
- Android-only GHOST SDL event translation maps one-finger movement to middle-mouse orbit, two-finger movement to Shift+middle-mouse pan, and pinch-distance changes to wheel zoom.
- A touch-first mobile workspace panel provides collapsible gesture guidance, 48dp+ touch controls, a persisted collapsed/expanded state, and a native gesture-demo reset action. It is host UI only; it does not claim to expose Blender editing tools.
- A small Android overlay exposes Open and Save As document pickers through the Storage Access Framework. Opened documents are copied to app-private cache and their local path is handed to native code; Save As retains the selected content URI for the future writer adapter.

## Important limitations

The Vulkan clear/present loop is a platform probe, not Blender's renderer. The SDL Android host is still not linked to Blender's shared library and does not show a Blender viewport.

The Android-only GHOST touch translation has been added to the existing SDL backend, but it has not yet been compiled as part of a complete Android Blender build or validated on a physical device. The desktop event path is unchanged by the `__ANDROID__` guard.

The mobile workspace panel is functional host chrome, but it is not a Blender workspace or editor. The app still cannot create, select, transform, save or reopen Blender scenes. The Open/Save As controls currently select documents and hand off a cache path or content URI; they do not load or write a Blender project until the Blender file reader/writer is linked. The diagnostic gesture controller in the standalone host is not a substitute for a GHOST-backed Blender viewport.

## Build locally

Requirements: JDK 17, Android SDK platform 35, Android build-tools 35.0.0, CMake 3.22.1, Android NDK r28c, Gradle 8.11.1.

1. Download the official SDL3 3.4.22 Android development archive from the SDL GitHub release page:
   `https://github.com/libsdl-org/SDL/releases/tag/release-3.4.22`
2. Extract the archive and copy its Android AAR into `android/app/libs/SDL3.aar`.
3. From this directory, run:

   ```sh
   gradle --no-daemon :app:assembleDebug
   ```

4. The debug APK is generated under `app/build/outputs/apk/debug/`.

The AAR is intentionally not committed to this repository. CI downloads the pinned official release asset and supplies it to Gradle during the build.

## Engine integration boundary

The Android platform CMake configuration now selects Blender's existing SDL GHOST backend and Vulkan backend (`WITH_GHOST_SDL=ON`, `WITH_VULKAN_BACKEND=ON`; X11, Wayland, headless and OpenGL are disabled for this target). This is grounded in the current source: `GHOST_WindowSDL` creates `SDL_WINDOW_VULKAN`, and `GHOST_ContextVK` obtains SDL's required instance extensions and calls `SDL_Vulkan_CreateSurface` for that same `SDL_Window`. This is the intended single-owner route for the real Blender viewport.

The standalone Android app still uses `VulkanViewportProbe` because Blender's engine library is not yet linked. Do not run the probe and Blender's GHOST Vulkan context concurrently in the integrated app. The next step is to build the real Blender dependency graph and engine, then remove the probe from the integrated runtime and let GHOST own the window surface and Vulkan context.

The Android CMake smoke test now also asserts the SDL3 + Vulkan GHOST backend selection and verifies desktop-only backends are disabled for Android.

Before calling Stage 2 complete, the project must:
- Link a real Blender shared library and launch its actual viewport.
- Integrate the Android surface with Blender's GHOST/Vulkan context (no duplicate surface/device ownership).
- Compile the Android-only GHOST changes in the full engine build.
- Prove pause/resume and surface recreation on physical ARM64 hardware.
- Verify keyboard, text input, touch, stylus and multi-touch behavior.

Stage 3 host-UI slice now implemented:
- Collapsible touch-first workspace guidance panel with 48dp+ controls and persisted visibility.
- Native gesture-demo reset callback clears both gesture tracking and diagnostic state.

Before calling Stage 3 complete, the project must:
- Route touch events into Blender and verify orbit, pan, zoom, selection and transforms in the real viewport.
- Build mobile workspace presets, collapsible panels and touch-sized controls.
- Connect the existing SAF selection hand-off to Blender's file reader/writer and add import/export routing.
- Add device-aware quality, texture and memory profiles.
- Prove create/select/transform/save/reopen/export using touch on device.

## CI

Workflow: `.github/workflows/android-stage2-host.yml`.

It downloads the official SDL3 3.4.22 Android package, builds a debug APK with the Android NDK, and uploads the APK artifact. A green APK build validates only this SDL/Vulkan platform probe; it does not compile the full Blender engine or certify an Android Blender build.
