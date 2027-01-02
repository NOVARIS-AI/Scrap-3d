# Scrap 3D Android — Stage 4 Preview Packaging Checklist

## What CI now produces

The Stage 4 workflow builds two ARM64 APKs from the isolated Android host module:

- Debug APK: application ID `com.novaris.scrap3d.debug`.
- Release-variant APK: application ID `com.novaris.scrap3d`; intentionally unsigned.

The workflow verifies ZIP integrity, application ID, minimum SDK metadata, and presence of the `arm64-v8a/libmain.so` native host library. It writes SHA-256 checksums and build metadata alongside the APKs. Artifacts are retained by GitHub Actions for 14 days.

## Important boundary

These APKs contain the SDL3/Vulkan Android host probe and host UI. They do **not** contain or launch the Blender engine, do not provide a Blender viewport, and do not implement actual .blend file loading/saving. A successful package check is not a device compatibility or editor-functionality certification.

## Before any public release

- [ ] Link and initialize the real Blender engine and GHOST Android surface path.
- [ ] Build the complete Blender dependency graph for Android ARM64.
- [ ] Test install, launch, pause/resume, surface recreation and uninstall on physical Android devices.
- [ ] Test touch, keyboard, stylus, storage access and actual .blend create/open/save/export workflows.
- [ ] Run memory, thermal, GPU, performance and crash checks on representative devices.
- [ ] Review Blender GPL obligations and all third-party notices/licenses for the exact shipped binaries.
- [ ] Configure a protected release-signing key outside the repository and CI logs; never commit keystores or passwords.
- [ ] Sign and verify the release APK/AAB, record checksums, publish matching source and release notes.
- [ ] Keep desktop regression checks green and keep Android changes isolated.

## Signing

The release variant is intentionally unsigned. No signing key or secret is created by this project workflow. A maintainer must configure protected signing credentials only after the engine build and device validation gates are satisfied.
