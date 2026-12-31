cmake_minimum_required(VERSION 3.22.1)
project(scrap3d_android_host LANGUAGES C CXX)

if(NOT ANDROID)
    message(FATAL_ERROR "The Scrap 3D Android host must be built with the Android NDK.")
endif()

if(NOT ANDROID_ABI STREQUAL "arm64-v8a")
    message(FATAL_ERROR "Only arm64-v8a is enabled for the initial Scrap 3D Android host.")
endif()

find_package(SDL3 REQUIRED CONFIG)
find_library(ANDROID_VULKAN_LIBRARY vulkan REQUIRED)

add_library(main SHARED
    main.cpp
)

target_compile_features(main PRIVATE cxx_std_17)
target_link_libraries(main PRIVATE SDL3::SDL3 ${ANDROID_VULKAN_LIBRARY} android log)
