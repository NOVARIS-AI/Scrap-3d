# SPDX-FileCopyrightText: 2026 Novaris AI Labs
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Android-specific platform configuration.
# Keep platform plumbing isolated from the desktop build paths.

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

# Use the existing GHOST SDL backend on Android. This is not a new windowing
# implementation: GHOST_WindowSDL already creates SDL_WINDOW_VULKAN windows,
# and GHOST_ContextVK already obtains SDL's Android surface extensions and
# creates the VkSurfaceKHR from that same SDL_Window.
set(WITH_GHOST_SDL ON CACHE BOOL "Use SDL3 for Android GHOST window/input" FORCE)
set(WITH_GHOST_X11 OFF CACHE BOOL "X11 is unavailable on Android" FORCE)
set(WITH_GHOST_WAYLAND OFF CACHE BOOL "Wayland is unavailable on Android" FORCE)
set(WITH_HEADLESS OFF CACHE BOOL "Android uses an SDL window, not headless GHOST" FORCE)
set(WITH_OPENGL_BACKEND OFF CACHE BOOL "Use Vulkan on the initial Android target" FORCE)
set(WITH_VULKAN_BACKEND ON CACHE BOOL "Use Blender's Vulkan GHOST context on Android" FORCE)

# Android builds are position independent and use the NDK-provided C++ runtime.
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Vulkan is supplied by the Android platform/NDK. The Blender Vulkan backend
# still needs its normal headers, volk, VMA and shader-tool dependencies built
# for the target/host as appropriate before the full engine can link.
find_library(SCRAP_ANDROID_VULKAN_LIBRARY vulkan)
if(NOT SCRAP_ANDROID_VULKAN_LIBRARY)
  message(FATAL_ERROR "Android Vulkan loader library was not found in the NDK sysroot.")
endif()

message(STATUS "Scrap 3D Android target: ${CMAKE_ANDROID_ARCH_ABI}, API ${CMAKE_ANDROID_API}")
message(STATUS "Scrap 3D Android GHOST backend: SDL3 + Blender GHOST_ContextVK")
message(STATUS "Android dependency cross-compilation is still required before linking the full engine.")
