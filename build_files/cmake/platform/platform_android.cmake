# SPDX-FileCopyrightText: 2026 Novaris AI Labs
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Android-specific platform configuration.
# This file intentionally does not pretend that Blender's desktop dependency
# set is available for Android. Stage 1 establishes platform selection and
# conservative defaults; dependency cross-compilation is tracked separately.

if(NOT ANDROID OR NOT CMAKE_SYSTEM_NAME STREQUAL "Android")
  message(FATAL_ERROR "platform_android.cmake must only be included for Android builds.")
endif()

if(NOT CMAKE_ANDROID_ARCH_ABI STREQUAL "arm64-v8a")
  message(FATAL_ERROR
    "Scrap 3D Android currently supports arm64-v8a only; got '${CMAKE_ANDROID_ARCH_ABI}'."
  )
endif()

if(CMAKE_ANDROID_API LESS 26)
  message(FATAL_ERROR
    "Scrap 3D Android requires Android API 26 (Android 8.0) or newer."
  )
endif()

# Android libraries must be built for the target ABI. Never reuse Linux
# precompiled libraries merely because both targets use ARM64.
set(WITH_LIBS_PRECOMPILED OFF CACHE BOOL
  "Use Android-ABI dependencies built by the Android dependency pipeline" FORCE
)
set(LIBDIR "" CACHE PATH "Android target libraries (populated by dependency builds)" FORCE)

# Android builds are position independent and use the NDK-provided C++ runtime.
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Vulkan is supplied by the Android platform/NDK. Shader compiler and all
# optional libraries still need explicit Android builds before enabling the
# complete Blender feature set. Do not silently route through Linux pkg-config.
if(WITH_VULKAN_BACKEND)
  find_library(SCRAP_ANDROID_VULKAN_LIBRARY vulkan)
  if(NOT SCRAP_ANDROID_VULKAN_LIBRARY)
    message(FATAL_ERROR
      "Android Vulkan loader library was not found in the NDK sysroot."
    )
  endif()
  list(APPEND PLATFORM_LINKLIBS "${SCRAP_ANDROID_VULKAN_LIBRARY}")
endif()

message(STATUS "Scrap 3D Android target: ${CMAKE_ANDROID_ARCH_ABI}, API ${CMAKE_ANDROID_API}")
message(STATUS "Android dependency cross-compilation is a Stage 1/2 prerequisite; Linux LIBDIR is disabled.")
