# SOVEREIGN integration: Linux host release and Android boundary

**Status: integration contract, not a working S23 runtime.** Keep `com.anxanuj.sovereign`, `arm64-v8a`, Android 14+ and the existing modern target SDK. Do not rename the app, lower target SDK, root the phone, bypass Android execution policy, or add a PC/server dependency. Debian guest work is on hold.

## Download the Linux ARM64 shell toolkit

[`v0.1.0-linux.1`](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.1.0-linux.1) is an independent, source-built **Linux AArch64 user-space prerelease**, not an AntiGem mirror and not an Android runtime. It needs an existing Linux kernel and user space; there is no VM or bootable image.

- [Minimal ZIP](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/sovereign-minimal-arm64.zip): static BusyBox 1.37.0 and the relative `sh` link.
- [Full-profile ZIP](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/sovereign-full-arm64.zip): the same BusyBox plus utility aliases and GNU Bash 5.2.37. “Full” refers to this shell toolkit, not AntiGem parity; no APT, compiler, Node.js or Python.
- [Release manifest](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/manifest.json) · [SHA256SUMS](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/SHA256SUMS) · [Matching source](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/SOURCE.zip) · [License notices](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/LICENSES.zip).

On an AArch64 Linux host, compare the downloaded ZIP's size and SHA-256 with the versioned manifest, then inspect the member list before extracting unprivileged into a fresh private directory. Reject unexpected or duplicate names, absolute or traversal paths, special files and excessive expanded size. The declared links only point to the sibling `busybox` executable; do not restore other links or write through existing symlinks. Keep executable bits only for the expected binaries, and start with `bin/busybox sh` or the full profile’s `bin/bash --noprofile --norc`. See [the archive audit](ANTIGEM_ARCHIVE_INVENTORY.md) for exclusions. Corresponding source, configuration, notices and build recipes accompany the release. Bit-for-bit rebuild identity was not verified.

Static ELF structure, archive links, BusyBox shell/copy/checksum and Bash execution were checked under Linux QEMU user-mode emulation. Native Linux hardware and physical Android handset execution are separate tests and were not run.

## What the Android app may fetch

Stable informational endpoint:
`https://raw.githubusercontent.com/anxanujz/SOVEREIGN-RUNTIME/main/runtime-manifest.json`

The endpoint may be wired into a status/about screen. Its Linux-only release entries are display metadata, never Android install destinations. It is a mutable status document, not authority to install anything. Fetch on an I/O dispatcher over HTTPS with a small response cap and timeouts, accept only the agreed schema version and recognized states, and ignore unknown fields unrelated to state. Show `Bundled runtime unavailable` or `Bundled runtime not yet verified` on missing/invalid data, unknown state, offline failure, or absent packaged runtime probe. Do not launch third-party links automatically. A positively worded manifest cannot override the signed APK's own compatibility and probe results.

Upstream AntiGem URLs, sizes and verified archive SHA-256 values are documented in [the pinned-version audit](docs/ANTIGEM_2.0.8_AUDIT.md). Those entries are **reference only**, not downloadable or installable runtime options for this app. A production loader must never fetch these ZIPs, restore their symlinks, run their programs, use them as fallback, or follow production URLs that are absent, untrusted or unverified. There are no SOVEREIGN Android installation archive URLs yet. Do not expose a working setup/install button based on a source URL or a matching upstream checksum.

## Why copy-and-fetch does not work

AntiGem v2.0.8 targets API 28. Its full ZIP contains an installed Termux-derived environment with `usr/` and `home/`; its exact minimal bootstrap is prefix-relative and carries link metadata separately. AntiGem's relocator replaces the ten ASCII bytes `com.termux` with the ten bytes `ai.antigem`, including paths in some binaries and symlink targets. SOVEREIGN's package ID has 21 bytes. Renaming to another ten-byte ID can only address that specific byte-length assumption and does not resolve Android native execution restrictions. AntiGem also relies on its Termux JNI PTY, not just the ZIP.

[Android's API 29+ behavior](https://developer.android.com/about/versions/10/behavior-changes-10) blocks direct execution from writable app home. A custom build-time prefix may address hard-coded paths, but neither it nor changing permissions makes `ProcessBuilder(filesDir/.../bin/bash)` valid here. A checksum verifies bytes, not Android compatibility or redistribution rights. Do not copy the full upstream image without per-component license, attribution and applicable corresponding-source evidence.

## Smallest compliant proof to build

1. In the Android app, create an independent C/C++ NDK module. Build only `arm64-v8a` first and package its Bionic JNI library in the signed app APK; official [Play Feature Delivery](https://developer.android.com/guide/playcore/feature-delivery) is an optional later delivery route, not an arbitrary downloaded ZIP. Verify all native dependencies and [16 KB page-size compatibility](https://developer.android.com/guide/practices/page-sizes).
2. Add `System.loadLibrary("sovereign_runtime")` and a JNI self-test reporting expected build ID, native ABI, page size and one deterministic operation (for example, a bounded in-memory text transformation). Package a probe before representing Bash, APT, subprocesses or PTY as available. Loading JNI only proves that one signed library loads and runs.
3. Use Android-provided paths for private runtime data, workspace/home, and temporary files. Keep credentials out of the runtime and logs. Do not point a library loader or executable search path at mutable app storage. For future data packs, require an APK-pinned digest or independently signed, typed manifest, bounded download/extraction, permitted regular-file inventory, per-entry digests, and atomic staged activation. Reject absolute/traversal paths, duplicates, symlinks, executable payloads, declared-size mismatches and version rollback. AntiGem ZIPs are explicitly excluded from any data-pack format.
4. Treat interactive Bash and PTY as a separate implementation, including pipelines, process lifecycle, resize, UTF-8 and Ctrl-C. In-process native probes do not prove POSIX process/job control. Do not allow APT, pip or npm to install executable native code into mutable host app storage. Publish only tools that individually pass compatibility, licensing and device validation.

```kotlin
internal object SignedRuntime {
    init { System.loadLibrary("sovereign_runtime") }
    external fun selfTest(): String // Implement in the signed NDK module.
}
```

Gate the probe on Android 14+, a 64-bit process and support for `arm64-v8a`; map missing split, `UnsatisfiedLinkError`, native probe failure, and unavailable manifest to explicit UI states. Do not infer success from GitHub status. Run the probe off the main thread. Keep the initial app action informational until actual packaged functionality exists.

## Verify before enabling any runtime feature

- CI: test malformed/oversized/unavailable/unknown manifests; assert reference entries never initiate downloads, writes or process launch; check APK ABI, native dependencies, page alignment and code provenance. CI is not phone verification.
- Physical Galaxy S23: record actual build, OS and target SDK; install a release-mode signed APK; run the packaged self-test with network disabled and no PC dependency; verify an absent/offline manifest fails closed and the library is not replaced. Keep an explicit unavailable state for shell, compiler and package manager until each named capability passes a device test. If a shell is eventually implemented, test two sessions, resize, Ctrl-C, pipelines and child cleanup on that S23; test 16 KB separately.

Do not call this a working standalone runtime until the claimed on-device features pass.
