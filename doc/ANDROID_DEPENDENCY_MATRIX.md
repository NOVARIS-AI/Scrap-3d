# Scrap 3D Android Dependency Matrix

Status: Stage 1 research baseline. This is a classification for the ARM64 Android port, not a claim that every dependency has already been cross-compiled or validated on a device.

## Build contract

- Target ABI: `arm64-v8a`.
- Minimum API: 26 (Android 8.0).
- Build system: CMake + Ninja, using the official Android NDK toolchain.
- Desktop build and desktop dependencies remain separate. Never reuse Linux `LIBDIR` binaries for Android.
- Prefer the Blender/Scrap 3D pinned source revisions and existing `extern/` build definitions. Use Android-compatible upstream projects only where the existing source cannot be built cleanly.
- Android host candidate: SDL3 + Vulkan, subject to validation against the exact Scrap 3D revision and the upstream Android work. This does not replace the desktop GHOST/windowing path.

## Tier A — minimum runtime and first viewport

| Component | Repository evidence / role | Android disposition |
|---|---|---|
| C/C++ runtime and toolchain | Android NDK | Required. Use NDK r27c as the initial CI pin; verify exact compatibility before release. |
| CMake / Ninja | Existing Blender CMake build | Required host build tools; not packaged in the app. |
| SDL3 | Candidate Android Activity/window/input host | Required for the proposed first Android host, pending source-revision compatibility and Vulkan surface validation. |
| Vulkan loader / headers | Android platform + NDK | Required for the selected Vulkan path. Link the platform loader; do not bundle a desktop Vulkan loader. |
| volk / Vulkan Memory Allocator | `extern/CMakeLists.txt` when `WITH_VULKAN_BACKEND` | Build for Android ARM64 at pinned revisions; verify Android loader integration and license notices. |
| Python runtime | Blender embedded Python and its extension modules | Required for normal Blender functionality. Must be cross-built/packaged for Android; host Python is not a substitute. |
| Internal small libraries | `curve_fit_nd`, `fast_float`, `json`, `toml11`, `rangetree`, `wcwidth`, `xxhash`, `md4c` in `extern/CMakeLists.txt` | Build as part of the target build where enabled; verify each library's Android compile flags and tests. |
| Core system libraries | libc, libm, libdl, pthread, Android log, etc. | Resolve through the NDK sysroot; do not search host paths. |

## Tier B — common editing and file workflows

| Component | Repository evidence / role | Android disposition |
|---|---|---|
| zlib, PNG, JPEG, TIFF, OpenEXR, Imath | Image I/O and project assets | Cross-build ARM64 variants from the exact pinned sources; keep optional formats disabled until verified. |
| OpenColorIO / OpenImageIO | Color management and image I/O | Optional for first viewport; cross-build later with all transitive dependencies pinned. |
| OpenAL / SDL audio / Audaspace | Audio playback and timeline workflows | Defer audio from the first viewport if needed; build Audaspace only after Android audio backend is selected. |
| Boost / TBB / jemalloc | Used by selected feature and dependency configurations | Audit actual enabled feature graph; avoid bundling unless required by the chosen Android feature set. |
| OpenSubdiv | Subdivision surfaces | Optional; enable only after ARM64 build and runtime validation. |
| Alembic / USD / FBX | Interchange formats | Optional feature tier; FBX's bundled `ufbx` path is present in `extern/CMakeLists.txt` when `WITH_IO_FBX` is enabled. |

## Tier C — desktop-heavy or device-sensitive features

| Component / feature | Repository evidence / role | Android disposition |
|---|---|---|
| Cycles CPU/GPU backends | CUDA, OptiX, HIP, oneAPI and CPU paths | Do not assume desktop GPU backends work on Android. First Android release should use a deliberately selected supported render path; benchmark CPU path before enabling it. |
| Embree / OpenImageDenoise | High-performance ray tracing and denoising | Defer from baseline; architecture, compiler, memory and licensing/runtime integration require separate validation. |
| OpenVDB | Volumetric data | Defer; significant dependency and memory cost. |
| FFmpeg | Video/audio codecs and encoding | Defer or provide a narrowly scoped Android-compatible build after codec/license review. |
| Fluid / Mantaflow | Simulation | Optional; `extern/mantaflow` is conditionally included. Build and memory-test separately. |
| Bullet | Physics | Conditional internal/system dependency; cross-build only if enabled in the mobile feature profile. |
| Quadriflow | Remeshing | Optional; conditional internal dependency. |
| GTest / GMock | Native tests | Host-side tests remain useful; target tests need Android device/emulator execution and must not leak into release packages. |
| X11 / Wayland / desktop window backends | Desktop GHOST and host integrations | Must not be selected for Android. Preserve desktop configuration on its own platform. |

## Build pipeline order

1. Configure the NDK toolchain smoke test and assert ABI/API/sysroot.
2. Produce a machine-readable dependency inventory from the exact CMake options and `extern/` subdirectories for the pinned Scrap 3D revision.
3. Build the Tier A internal libraries and Vulkan support for ARM64.
4. Cross-build the Python runtime and only the extension modules required by the initial app profile.
5. Build the minimal Blender shared library and SDL3 Android host.
6. Add Tier B formats and workflows incrementally, each with ABI, license, install, and runtime checks.
7. Keep Tier C features opt-in until real-device memory, performance, thermal, and stability tests pass.

## Reuse and compatibility rules

- SDL3 Android documentation and the Blender upstream Android proposal are architectural references, not proof that this fork's current source is already compatible.
- Experimental Android Blender forks may be used as patch references only after comparing their Blender base revision, NDK version, SDL version, Vulkan path, dependency patches, and licenses.
- Do not copy a full fork over Scrap 3D. Cherry-pick small, reviewable, compatible changes into the Android feature branch.
- Never execute model-generated Python as part of the AI integration; the AI and Android work remain isolated from the shared engine and desktop baseline.

## Current gaps

- The Stage 1 CI smoke workflow previously failed during Android SDK setup because the setup action attempted to install a non-existent SDK package named `tools`. The workflow has been changed to use the pinned NDK setup action directly; the rerun is pending.
- A successful toolchain smoke configure does not prove the full Blender dependency graph builds.
- No Android APK, Android viewport, or physical-device runtime is claimed by this document.
