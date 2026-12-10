# SOVEREIGN-RUNTIME

Build and integration work for a standalone development environment for SOVEREIGN (`com.anxanuj.sovereign`, Galaxy S23, ARM64, Android 14+).

**Status: pre-release.** A Debian ARM64 guest candidate and an Android device runtime are different deliverables. A successful guest build or desktop boot does not show that the environment works in SOVEREIGN. No production install URL or device support is claimed here.

## Design

- Keep `com.anxanuj.sovereign`. AntiGem 2.0.8's equal-width prefix relocation is not compatible with it, and changing the ID would not change Android's executable-code rules. See [the AntiGem audit](docs/ANTIGEM_2.0.8_AUDIT.md).
- Prefer a self-contained, APK-bundled Android VM engine if an on-device feasibility test passes. The guest filesystem and kernel are data to the engine, not native executables launched by Android. No host root, SELinux changes, lowered target SDK, remote PC or remote compilation in the installed app.
- A separately evaluated APK-bundled JNI route can cover a smaller fixed toolset. A working embedded interpreter does not establish Bash subprocess or general APT compatibility.
- Keep downloadable guest assets labeled for their actual role. Do not put an AntiGem binary or report an untested host build as a SOVEREIGN Android release.

## In this repository

- [Android integration and verification](SOVEREIGN_INTEGRATION.md)
- [Guest build, verification and release workflow](RUNTIME_BUILD.md)
- [Architecture and release gates](docs/ARCHITECTURE.md)
- [Upstream attribution and distribution checklist](NOTICE.md)

The intended release names are `sovereign-minimal-arm64.zip`, `sovereign-full-arm64.zip`, `manifest.json`, `SHA256SUMS` and `LICENSES.zip`. The release workflow must generate URLs from the actual repository and tag, and check the published bytes before those URLs are offered for integration.

No credentials or API keys are required to build the base runtime from public inputs. Local signing keys for SOVEREIGN are not part of this project. Standard public GitHub-hosted runners are the intended CI resource; do not use larger/paid runners.
