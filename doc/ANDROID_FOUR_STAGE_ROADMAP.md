# Scrap 3D Android Edition — Four-Stage Roadmap

Status: Stage 1 foundation and Stage 2 SDL3 host shell scaffolding implemented; CI verification pending.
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

Deliverables:
- Audit the Scrap 3D source revision, CMake platform selection, GHOST backends, Vulkan context paths, Python embedding, generated host tools, and third-party dependencies.
- Compare the existing Android branch with desktop `main`; record inherited changes and avoid mixing unrelated AI work into the Android port.
- Evaluate the current Blender Android upstream work and community ports for compatible implementation patterns.
- Choose a pinned Android NDK/SDK, CMake, Ninja, JDK, Gradle, and minimum Android API level after checking source compatibility.
- Separate native host code-generation tools from ARM64 Android target libraries.
- Create an Android dependency matrix: required, optional, unsupported, and deferred modules.
- Add an Android-only CMake toolchain/platform configuration and a CI configure/build smoke path only after the audit identifies the correct integration points.
- Define build artifacts, reproducibility notes, license notices, and a desktop regression gate.

Exit criteria:
- A clean CI runner can configure the Android target with a pinned toolchain.
- Host tools execute on the build host; target libraries are ARM64 Android binaries.
- Desktop configuration remains unchanged and passes its baseline checks.
- Unsupported dependencies are explicitly documented rather than silently substituted.

## Stage 2 — Android runtime, window, lifecycle, and input

Goal: launch the existing Blender application as an Android-native process with a reliable graphics surface.

Deliverables:
- A thin Android Activity/JNI application shell.
- An isolated SDL3-based Android host as the first integration candidate, with Vulkan surface support; assess a native GHOST Android backend only where SDL3 proves insufficient.
- Android lifecycle handling: pause/resume, surface recreation, orientation changes, memory pressure, and clean shutdown.
- Keyboard, text input, mouse emulation, touch, multi-touch, and stylus event translation.
- Vulkan capability checks and clear unsupported-device errors.
- No desktop window backend changes except strictly guarded shared fixes proven necessary.

Exit criteria:
- The app launches to a real Blender viewport on a supported ARM64 device.
- Surface loss/recreation and pause/resume do not crash.
- Touch and keyboard events reach Blender correctly.
- Desktop builds and window backends remain unaffected.

## Stage 3 — Mobile workflows and usable editing

Goal: make the Blender editor practical on phones and tablets, not merely a desktop window squeezed onto a screen.

Deliverables:
- Mobile workspace presets, collapsible panels, touch-sized controls, and viewport-first navigation.
- Gesture mapping for orbit, pan, zoom, selection, transform, and context menus.
- Reliable on-screen keyboard and shortcut modifier support.
- File open/save/import/export flows using Android's Storage Access Framework where appropriate.
- Device-aware quality settings, texture limits, memory budgets, and optional feature profiles.
- Preserve native Blender scene data and editing capabilities; defer expensive optional modules when device constraints require it.
- Accessibility and landscape/portrait behavior documented and tested.

Exit criteria:
- A user can create, select, transform, save, reopen, and export a simple scene using touch.
- UI remains usable at phone and tablet resolutions.
- Memory pressure and unsupported graphics features fail gracefully.

## Stage 4 — Packaging, device validation, and release

Goal: produce reproducible APKs and prove compatibility before release.

Deliverables:
- Gradle packaging, app metadata, icons, permissions, bundled scripts/datafiles/Python runtime, and license notices.
- CI artifact generation for debug builds; signed release builds handled separately and securely.
- Automated static checks plus installation/launch smoke tests where runners support them.
- Physical-device validation across a documented matrix of Android versions, ARM64 GPUs, Vulkan capabilities, RAM tiers, phones, and tablets.
- Performance, thermal, memory, crash, and project-file compatibility checks.
- Release notes, known limitations, checksums, matching source publication, and rollback procedure.

Exit criteria:
- Reproducible APK builds and installation tests pass.
- Core create/edit/save/reopen workflows pass on the supported device matrix.
- Desktop regression checks pass.
- GPL source and notices accompany distributed binaries.

## Stage 1 implementation delivered

- Added `build_files/cmake/toolchains/android-arm64.cmake`, a thin wrapper around the official Android NDK CMake toolchain. It targets `arm64-v8a`, Android API 26, and `c++_shared`.
- Added `build_files/cmake/platform/platform_android.cmake` with Android-only guardrails, ABI/API checks, position-independent code, and an explicit refusal to reuse Linux precompiled libraries.
- Updated the top-level CMake platform dispatch to select the Android platform file before the generic Unix path. Existing Linux, Windows, and Apple selection remains in place.
- Added a small CMake toolchain smoke project under `build_files/cmake/tests/android-toolchain`.
- Added `.github/workflows/android-stage1-toolchain.yml` to install NDK r27c and configure the smoke project on GitHub Actions.
- This is a build-foundation slice, not a complete Blender Android configure/build. The full dependency matrix, Android builds of Python and other third-party libraries, GHOST/runtime integration, and Vulkan rendering still require implementation.

## Current audit findings

- The existing `android` branch contains `doc/ANDROID_PORT.md`, which explicitly states that Android support has not started in code and that the branch cannot yet build for Android.
- That document identifies missing Android CMake platform configuration and missing Android window/input backend.
- `build_files/cmake/platform` currently has Apple, Unix, and Win32 platform files; no Android platform file was found in the branch directory listing.
- `.gitmodules` contains Linux, macOS, and Windows precompiled-library submodules; no Android precompiled-library submodule is configured.
- The existing `android` branch is three commits ahead of `main`, with no commits behind it. Its diff includes the Android port status document and an AI Director add-on file. Keep Android work on this dedicated feature branch and do not merge unrelated changes to desktop `main`.

## Current status and honest limitations

- Stage 1: Android ARM64 toolchain wrapper, isolated platform CMake file, platform dispatch, smoke project, and CI workflow implemented. CI result pending; full Blender dependency cross-build is not complete.
- Stage 2: initial SDL3 Android Activity/JNI host shell and debug APK workflow added. This is a host lifecycle smoke app, not yet linked to Blender/GHOST and not yet device-validated.
- Stage 3: not started.
- Stage 4: not started.
- The Stage 2 workflow is intended to publish a debug APK artifact after CI succeeds; no successful APK build or physical-device launch is claimed yet.
- A full Blender Android port requires a Linux/Windows build environment with Android SDK/NDK and substantial dependency cross-compilation. Physical-device validation is mandatory.


## Stage 2 implementation delivered (host shell slice)

- Added an isolated Gradle Android application under `android/`, targeting `arm64-v8a`, API 26+, compile/target SDK 35, JDK 17, Gradle 8.11.1, and NDK r28c.
- Reused the official SDL3 3.4.22 Android development package. The app subclasses SDL's maintained `SDLActivity`; SDL's Java lifecycle/input bridge is not copied or forked.
- Added a native SDL3 shared-library entry point that creates a simple window/renderer and consumes SDL quit/key events. This proves only the SDL host shell once CI passes; it is not the Blender viewport.
- Added `.github/workflows/android-stage2-host.yml` to download the pinned official SDL3 Android archive, build a debug APK, and upload the APK artifact.
- Added `android/README.md` documenting the host boundary and local build process.
- The next implementation slice is Android surface/Vulkan lifecycle validation and a minimal GHOST integration design. Do not link the host to Blender until the Android lifecycle and Vulkan surface path are proven.
