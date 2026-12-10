# SOVEREIGN Linux environment

## Execution paths

| Path | What it can deliver | What it cannot deliver here |
| --- | --- | --- |
| APK-bundled Bionic and installed Android executables | Python/Lua/Crypto/library features, and the new real Android PTY shell | An APT-managed native toolchain from app-writable storage. A custom Termux prefix changes paths, not Android's execution policy. |
| Embedded language runtimes | Fast native Python and future curated scripting modules | A Linux process model, general GNU tools or arbitrary native execution. |
| Linux user-mode emulation | Host-side checks for guest tools | It relies on host syscalls and is not a drop-in full Android kernel environment or security boundary. |
| Full-system software emulation | A Linux kernel with its own processes, packages, filesystems and permissions; guest code is data to Android | Production interpreter performance, engine/guest wiring, persistent disk and device acceptance still need work. |
| Android Virtualization Framework | An accelerated Linux guest where the platform explicitly supports it | The Android Linux Terminal is provided on select devices. Third-party availability on stock Galaxy S23/Android 14 is unverified. |

The candidate for package parity is a maintained full-system engine with software emulation and an isolated worker, no hardware dependency, host mounts or host process execution. Keep native modules for fast app-native features and keep the old ARM64 Debian GitHub workflow paused. The RV64 Android proof is an experiment, not a commitment that SOVEREIGN's final guest ABI must be RV64; the host app remains Android ARM64/Bionic. A maintained QEMU system-emulation backend and ARM64 guest remain candidates.

Primary docs: [Android modern-target execution policy](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission), [QEMU system](https://www.qemu.org/docs/master/system/index.html), [QEMU user mode](https://www.qemu.org/docs/master/user/), [AOSP Linux Terminal](https://source.android.com/docs/core/virtualization/usecases), [TinyEMU](https://bellard.org/tinyemu/).

## Profiles: dependency closure, not installation images

The 158 AntiGem package records are the capability reference, not a package count to match. APT resolved the independent Debian trixie RV64 experiment: **87** packages for Minimal (Bash, APT/dpkg, GNU tools, certificate trust); **570** for Full (also Python/venv/pip, Node/npm, Git, Clang/build-essential/Make/CMake, Curl/Wget/OpenSSL, ZIP/Unzip); and **134** for the Custom Python+Git example. Custom selects explicit groups over Minimal. These are authenticated-index dependency closures, not preinstalled images. Lock rows pin the binary path, SHA-256 and corresponding source package/version. Production APT needs fresh authenticated suite/security indexes inside the guest, not an AntiGem package index or stale lock.

End goal (not enabled): **Download → Verify → Extract → Configure → Ready to use**. The APK must accept only a signed/versioned profile manifest plus a verified, size-bounded first-party guest image for a known engine/ABI. Treat the disk as one opaque data file; do not restore guest links to Android, expose host files, or invoke guest binaries as Android executables. Stage the disk atomically and gate readiness on a successful guest boot and acceptance.

## Remaining production gates

- S23 APK: test the native PTY with tty, pipeline, resize, Ctrl+C, EOF and repeated sessions. Android API 34 close_range and real shell launch must work on-device before enabling the UI.
- VM worker: boot a maintained kernel, verify console I/O, guest-only persistent storage, cold restart, cancellation and bounded memory. Preview TinyEMU uses legacy upstream, 128 MiB RAM, a 32 MiB volatile disk limit, and no guest networking. It is not for public guest uploads.
- Validate in the selected phone guest: authenticated package updates/install, Python SSL/SQLite/venv/pip, Node/npm, Git, Clang compile and guest execution, Make/CMake and archive operations. Enable Minimal, then Full/Custom only on success.
- Before hosting Linux guest binaries, pair exact distributed packages, firmware and kernel with source and notices. This release ships engine and source, profile locks and test scripts, not Debian or legacy guest payloads.

**Separate host result:** QEMU full-system RV64 booted Debian Linux, ran Bash/Coreutils and successfully installed and ran BusyBox through offline APT. This does not prove the complete lock or any phone guest. See the profile bundle for exact fixture hashes and smoke scripts.
