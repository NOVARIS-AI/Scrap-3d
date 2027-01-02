# Android toolchain smoke test

This tiny CMake project validates that the pinned NDK toolchain resolves an
Android ARM64 target and the expected minimum API. It deliberately does not
configure the full Blender tree: the Android dependency set has not yet been
cross-compiled, so a full application configure would fail for known missing
libraries and would give a misleading signal.

Run from the repository root:

```sh
export ANDROID_NDK_HOME=/path/to/android-ndk
cmake -S build_files/cmake/tests/android-toolchain \
  -B build/android-toolchain-smoke \
  -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$PWD/build_files/cmake/toolchains/android-arm64.cmake"
```

Expected target: `arm64-v8a`, Android API 26 or newer.
