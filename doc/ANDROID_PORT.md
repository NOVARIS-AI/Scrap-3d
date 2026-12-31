# Scrap 3D on Android

Status: not started in code. This branch cannot build for Android yet.
The source has no Android platform file and no Android window backend.

Stages, each depending on the one before:

1. Add `build_files/cmake/platform/platform_android.cmake` (Android NDK, arm64).
2. Cross-compile the required libraries, including Python; switch optional ones off.
3. Add an Android window and input backend in `intern/ghost`.
4. Get drawing to work with Vulkan.
5. Package as an APK with the `scripts` and `release/datafiles` assets.
6. Make the interface usable by touch and on small screens.

Needs a Linux computer with the Android SDK and NDK, and an Android phone for testing.
