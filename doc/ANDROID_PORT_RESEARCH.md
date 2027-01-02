# Scrap 3D Android — Reuse and Technical Research

Research snapshot: 2026-12-31.
This is an implementation research note, not a claim that any external code has been integrated.

## Primary upstream reference

### Blender Android platform-support work
- Development proposal: https://projects.blender.org/blender/blender/pulls/164188
- The proposal describes ARM64 Android platform support, cross-compilation, a `libblender.so` shared library, SDL3-based application hosting, and Vulkan support.
- It notes that SDL3 is useful for initial integration and touch abstractions, while a dedicated GHOST Android backend may eventually be desirable for deeper OS integration.
- Treat the proposal as an evolving upstream reference. Re-check its current status and source revision before adopting code.

Why it matters:
- This is the closest architectural match to the actual Blender codebase.
- Prefer upstream-compatible platform structure over inventing a parallel engine.
- Do not transplant the patch blindly: Scrap 3D may be based on a different Blender revision, and CMake/GHOST APIs can differ.

## Community implementation references

### system32ovo/BlenderForAndroid
- Repository: https://github.com/system32ovo/BlenderForAndroid
- Describes ARM64 Android cross-compilation using the NDK and vcpkg.
- Separates host-built code-generation tools (`datatoc`, `makesdna`, `makesrna`, `shader_tool`) from ARM64 Android target libraries.
- Documents an SDL/EGL windowing approach and an isolated `platform_android.cmake` plus GHOST context adapter.
- Useful for build-system patterns, host/target separation, and CI workflow design.
- Audit its exact pinned Blender commit, patches, licenses, and current maintenance before reuse.

### retcon26/blender-mobile
- Repository: https://github.com/retcon26/blender-mobile
- Describes an experimental Blender 5.2 Android/iOS port with an Android Gradle host, SDL3, Vulkan, and touch mapped to mouse.
- Useful as a reference for APK packaging, app shell, asset bundling, and mobile install workflow.
- It is explicitly unofficial and experimental; its README says the phone UI maps touch as mouse rather than providing a complete touch-first editor.
- Do not copy its whole Blender source tree into Scrap 3D. Reuse only independently verified, compatible components.

### Wanderson-Magalhaes/blender_for_android
- Repository: https://github.com/Wanderson-Magalhaes/blender_for_android
- Documents an ARM64/Vulkan Android build and a native on-screen keyboard that sends keyboard events.
- Its author describes it as a study project without ongoing maintenance/support.
- Useful for studying keyboard and touch adaptations; not a dependency to adopt wholesale.

## Platform library reference

### SDL3 Android
- Documentation: https://wiki.libsdl.org/SDL3/README-android
- SDL3 provides an Android Activity/JNI host model and supports packaging native C/C++ application code as an APK.
- It is the leading candidate for the first runtime integration because upstream Blender Android work also uses SDL3.
- Pin an SDL3 release compatible with the Scrap 3D source and Vulkan backend; do not simply take the latest release without checking API compatibility.

## Proposed reuse strategy

1. First compare the Scrap 3D base revision against the upstream Android proposal's base revision.
2. Extract the smallest compatible pieces: platform CMake selection, Android app shell, host-tool separation, dependency build recipes, and narrowly scoped GHOST/SDL/Vulkan adapters.
3. Keep third-party port patches in a documented patch series or isolated Android-only files so they can be rebased and reviewed.
4. Keep generated host tools native to the build runner; cross-compile only the application and target dependencies for `arm64-v8a`.
5. Maintain a dependency allowlist and explicitly disable optional libraries that are not yet cross-compiled.
6. Preserve copyright notices and comply with GPL-3.0 and each dependency's own license. Any distributed Blender-derived APK must be accompanied by the corresponding source and notices.
7. Build and test on a CI runner first, then validate on real Android devices. An emulator alone is not sufficient for Vulkan driver and thermal validation.

## Risks to resolve in Stage 1

- Scrap 3D's exact Blender base revision and compatibility with current upstream Android patches.
- Whether the target device supports the required Vulkan feature set and has sufficient RAM/storage.
- Python interpreter and extension-module cross-compilation.
- Third-party library coverage for ARM64 Android, especially graphics, image, audio, video, and simulation dependencies.
- Host tools that must run on x86_64 Linux while emitting code/data for ARM64 Android.
- Android storage permissions and scoped-storage behavior.
- GPL and third-party license obligations for copied code, dependencies, and APK distribution.

## Decision

Start with Blender's existing SDL3 GHOST backend plus its existing Vulkan context behind Android-only build configuration. Source inspection confirms the SDL window and GHOST Vulkan context already share the same SDL_Window surface path, so avoid a second Android-only Vulkan context implementation. Keep a dedicated GHOST Android backend as a later option only if SDL3 blocks required OS integration. Do not rewrite Blender's shared engine or copy a complete external fork into Scrap 3D.
