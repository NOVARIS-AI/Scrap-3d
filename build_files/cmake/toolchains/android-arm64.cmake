# SPDX-FileCopyrightText: 2026 Novaris AI Labs
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Minimal Android ARM64 toolchain entry point for Scrap 3D.
# Use the CMake toolchain shipped with the Android NDK; do not duplicate it.

if(NOT DEFINED ENV{ANDROID_NDK_HOME} AND NOT DEFINED ENV{ANDROID_NDK_ROOT})
  message(FATAL_ERROR
    "Set ANDROID_NDK_HOME or ANDROID_NDK_ROOT to an installed Android NDK."
  )
endif()

if(DEFINED ENV{ANDROID_NDK_HOME})
  set(_SCRAP_ANDROID_NDK "$ENV{ANDROID_NDK_HOME}")
else()
  set(_SCRAP_ANDROID_NDK "$ENV{ANDROID_NDK_ROOT}")
endif()

if(NOT EXISTS "${_SCRAP_ANDROID_NDK}/build/cmake/android.toolchain.cmake")
  message(FATAL_ERROR
    "Android NDK CMake toolchain not found under: ${_SCRAP_ANDROID_NDK}"
  )
endif()

set(CMAKE_TOOLCHAIN_FILE
  "${_SCRAP_ANDROID_NDK}/build/cmake/android.toolchain.cmake"
  CACHE FILEPATH "Android NDK toolchain" FORCE
)

# Scrap 3D's first supported Android target is 64-bit ARM.
set(CMAKE_SYSTEM_NAME Android)
set(CMAKE_ANDROID_NDK "${_SCRAP_ANDROID_NDK}" CACHE PATH "Android NDK" FORCE)
set(CMAKE_ANDROID_ARCH_ABI arm64-v8a CACHE STRING "Android ABI" FORCE)
set(CMAKE_ANDROID_API 26 CACHE STRING "Minimum Android API level" FORCE)
set(CMAKE_ANDROID_STL_TYPE c++_shared CACHE STRING "Android C++ runtime" FORCE)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

unset(_SCRAP_ANDROID_NDK)
