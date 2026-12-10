# SOVEREIGN-RUNTIME

Runtime integration for SOVEREIGN (`com.anxanuj.sovereign`, ARM64, Android 14+). **Python-first Android ARM64 developer preview available. No stand-alone Android installer is published.**

- [v0.3.0-dev.1](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.3.0-dev.1): embedded Python, local Git and PTY transport APK build inputs; new modules are not device-verified.
- [Bionic cross-build prerelease](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.2.0-bionic.1): APK development probes, build-only tools, sources and checksums. Not device-verified or installable.
- [Custom-prefix Termux build feasibility](TERMUX_PREFIX_BUILD.md): pinned source and zlib package proof.
- [Linux-only release](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.1.0-linux.1): independently built BusyBox and GNU Bash profiles, checksums, source, and notices. Not an AntiGem mirror or a full development distro.
- [Full AntiGem archive inventory](ANTIGEM_ARCHIVE_INVENTORY.md): checked all entries; copied none into the new toolkit.
- [Runtime status manifest](runtime-manifest.json): informational only; the app must not use upstream reference entries as download or install instructions.
- [Android integration](SOVEREIGN_INTEGRATION.md): signed APK proof, safe data handling, terminal requirements, and Galaxy S23 verification.
- [Pinned AntiGem source and archive audit](docs/ANTIGEM_2.0.8_AUDIT.md): the exact upstream URLs, sizes, SHA-256 values, and provenance.
- [Upstream licensing and mirror review](MIRROR_REVIEW.md): what is blocked and why.
- [Attribution and original tooling license](NOTICE.md).

## Current constraints

Both upstream ARM64 archives were independently re-downloaded and SHA-256 checked. They are reference material, not approved for mirroring or Android installation. The full image includes an Antigravity executable whose redistribution grant was not verified. The minimal bootstrap still needs exact per-package corresponding-source evidence.

Keep the current package ID and modern target SDK. A checksum cannot make a legacy writable-directory native install compatible with the current APK. Start with an APK-bundled ARM64 JNI proof and validate it on a physical Galaxy S23 before claiming any app functionality.

## Debian work (on hold)

The Debian guest builder, documentation and [completed host CI run](https://github.com/anxanujz/SOVEREIGN-RUNTIME/actions/runs/48540948412) are preserved. They are not current integration instructions. The old workflow is disabled, not deleted. Its last pre-migration source is pinned at [60ccd205](https://github.com/anxanujz/SOVEREIGN-RUNTIME/tree/60ccd20599c4875a08d0e415dfeceaa30dee26a6).
