# Scrap 3D Android platform port

Scrap 3D is the existing Blender fork. **Android work must preserve the exact existing Blender UI and interaction model wherever the platform permits.** This is an engine/platform port, not a mobile redesign.

## Non-negotiable UI rule

- Keep the existing Blender UI from the fork. Do not replace, restyle, rearrange or simplify it as part of the Android port.
- Do not add a separate Android toolbar, mobile workspace, custom editor panels, navigation shell or alternate app UI.
- The Android Activity is a thin SDL host only: lifecycle, input and native surface integration.
- Any necessary touch adaptation must translate phone input into the existing Blender interaction system. It must not introduce a parallel UI.
- File open/save must ultimately use Blender's existing file-browser and file I/O flows, not separate Android buttons.

## Platform work

- Android application ID: `com.novaris.scrap3d`.
- Initial target: `arm64-v8a`, minimum Android API 26.
- Host framework: official SDL3 Android Activity and native library bridge.
- SDL3 release pinned for the initial integration: 3.4.22.
- Android NDK pinned for this app module: r28c (`28.2.13676358`).
- Android-only GHOST touch translation is intended to map gestures into Blender's existing input events.
- Android CMake selects Blender's existing SDL GHOST backend and Vulkan backend. It disables X11, Wayland, headless and OpenGL for this target.

## Current honest status

The current standalone APK target is still an SDL/Vulkan platform probe. It is not linked to Blender's engine and does not display the real Blender UI or viewport. The earlier host-side toolbar and mobile workspace prototype have been removed because they violated the UI-preservation requirement.

The GHOST touch translation has not yet been validated in a complete Android Blender build or on a physical device. Actual .blend loading/saving, viewport rendering and editing require linking the real Blender engine and routing the existing Blender UI through the Android host.

## Engine integration direction

Source audit found that `GHOST_WindowSDL` creates an SDL Vulkan window and `GHOST_ContextVK` obtains SDL's required instance extensions and calls `SDL_Vulkan_CreateSurface` for that same window. Reuse this existing single-owner Blender GHOST/Vulkan path. Do not run the standalone `VulkanViewportProbe` alongside Blender's GHOST Vulkan context in the integrated runtime; remove the probe from that runtime.

Next engineering work:
1. Build Blender's complete Android ARM64 dependency graph with host generators separated from target libraries.
2. Link and launch the actual Blender engine through the thin SDL Android host.
3. Compile and validate the Android-only GHOST input bridge against the real engine.
4. Verify the existing Blender UI renders unchanged and all its panels/editors/workspaces remain available.
5. Route touch, keyboard and stylus input into Blender's existing event system.
6. Use Blender's existing file browser and file reader/writer for .blend workflows.
7. Validate on physical ARM64 phones, including lifecycle, memory, GPU, thermal and performance behavior.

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

A green APK build validates only the SDL/Vulkan platform probe. It does not certify a Blender Android build.
