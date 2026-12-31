# Scrap 3D Android host and mobile interaction prototype

This directory contains an isolated Android application shell for the Scrap 3D fork. It does not replace the desktop application and does not yet link the Blender engine.

## Current scope

- Android application ID: `com.novaris.scrap3d`.
- Initial target: `arm64-v8a`, minimum Android API 26.
- Host framework: official SDL3 Android Activity and native library bridge.
- SDL3 release pinned for the initial integration: 3.4.22.
- Android NDK pinned for this app module: r28c (`28.2.13676358`).
- Java host delegates lifecycle, surface ownership and input delivery to SDL's maintained `SDLActivity`.
- Native host creates an SDL window and renderer.
- Stage 3 gesture prototype: one-finger orbit deltas; two-finger pan and pinch-zoom state, clamped to a safe range.

The rendered marker and bars are input diagnostics only. They are not a Blender viewport, and the gesture state is not yet forwarded to GHOST or Blender operators.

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

Do not add Android conditionals to shared Blender engine code just to make this shell compile. The existing `intern/ghost` SDL backend is a desktop SDL host implementation; it is not evidence of a complete Android GHOST backend. The next integration task is to validate Android surface lifecycle and Vulkan presentation, then design the narrowest GHOST adapter needed by this exact fork revision.

Before linking Blender, Stage 2 must establish:

- Android activity pause/resume and surface recreation without stale native handles.
- Touch, stylus, multi-touch, hardware keyboard and text input behavior.
- Vulkan instance/device/surface creation and swapchain recreation on the Android native window.
- A documented mapping from Android/SDL lifecycle events into the GHOST event loop.
- A device test on physical ARM64 hardware.

## Stage 3 status

The touch gesture controller is a first interaction prototype. Remaining Stage 3 work includes a GHOST input bridge, Blender workspace/panel adaptation, Storage Access Framework integration for open/save, accessible touch-sized controls, and device-aware quality/memory profiles. The app cannot yet create/edit/save Blender scenes.

## CI

Workflow: `.github/workflows/android-stage2-host.yml`.

It downloads the official SDL3 3.4.22 Android package, builds a debug APK with the Android NDK, and uploads the APK artifact. A green APK build validates only this SDL host and gesture prototype; it does not certify a Blender Android build.
