# SOVEREIGN integration: Android ARM64 Bionic

## Delivery boundaries

Keep `com.anxanuj.sovereign`, `arm64-v8a`, Android 14+, and the existing modern target SDK. The first Android milestone is an independently built, APK-bundled Bionic JNI probe. It is not an Android-ready full runtime. Debian stays paused. The existing [Linux ARM64 shell toolkit release](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.1.0-linux.1) remains available as [minimal](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/sovereign-minimal-arm64.zip) and [full](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/sovereign-full-arm64.zip) assets, with [checksums](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/SHA256SUMS) and [source](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.1.0-linux.1/SOURCE.zip). They are **Linux-host only**. Do not pass these files or any [AntiGem reference archive](docs/ANTIGEM_2.0.8_AUDIT.md) to Android installation or execution.

## Android cross-build prerelease

[v0.2.0-bionic.1](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.2.0-bionic.1) is a developer preview, not an installable runtime. Download the [ARM64 devkit](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.2.0-bionic.1/sovereign-bionic-arm64-devkit.zip), [matching sources](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.2.0-bionic.1/SOURCE.zip), [licenses](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.2.0-bionic.1/LICENSES.zip), [build manifest](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.2.0-bionic.1/manifest.json), and [SHA-256 checksums](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.2.0-bionic.1/SHA256SUMS).

- **APK inputs:** `libsovereign_runtime_probe.so` with Lua 5.4.8, and `libsovereign_crypto_probe.so` with OpenSSL 3.5.10 and libcurl 8.24.0. Both are Bionic AArch64 shared objects built against Android API 34. Use them at app build time only.
- **Reference executables:** Bash 5.2.37, BusyBox 1.37.0 and curl 8.24.0 are Bionic ELF files with `/system/bin/linker64`. They are developer build outputs, **not** SOVEREIGN shell commands or app download targets. BusyBox applets are not a GNU Coreutils port.
- **Developer libraries:** static OpenSSL/libcurl archives and headers. The zlib 1.4 layout-proof package contains headers, `libz.a`, the shared library and relative link metadata under the SOVEREIGN build prefix. It is not a signed repository or device package. The disabled APT config is a guard, not a feed.
- **Verified:** API 34 tooling, ABI, linker/dependency checks and minimum 16 KiB LOAD alignment for the five probe/CLI ELFs, archive checksums, and zlib package metadata and paths. No signed SOVEREIGN APK build, on-device execution, or system-specific APK ZIP alignment check was performed.

To add the crypto smoke test, package only the matching probe shared object via the existing signed APK build (it contains its linked libraries), and keep its JNI-bound class and signature:
```kotlin
package com.anxanuj.sovereign.runtime
internal object NativeCryptoProbe {
    init { System.loadLibrary("sovereign_crypto_probe") }
    external fun nativeSelfTest(): Int
}
```
Run off the main thread. A zero means the fixed SHA-256 fixture matched and libcurl reports its OpenSSL backend. It makes no network request; a future HTTPS feature needs separate certificate trust and transport tests.

## APK integration

1. Build an independent NDK C/C++ JNI library for `arm64-v8a`, using the app's actual minimum Android API in the CMake/Gradle configuration. Use public NDK APIs only; do not import Android internal system libraries, or Linux glibc/musl artifacts. Pin the toolchain, report actual ELF imports/ABI, and verify all shipped libs and APK packaging for 16 KB pages. [ABI guide](https://developer.android.com/ndk/guides/abis) · [16 KB guide](https://developer.android.com/guide/practices/page-sizes).
2. Package the native library and dependencies as signed app code in the base APK. Official [Play Feature Delivery](https://developer.android.com/guide/playcore/feature-delivery) can deliver a later optional tool module as an Android-managed split. Never copy downloaded executables/libraries to writable storage as a substitute. Workspaces and future verified data packs are app data, not native code.
3. Package the reference probe as `app/src/main/jniLibs/arm64-v8a/libsovereign_runtime_probe.so` (unless Gradle builds it directly, in which case use only the Gradle output). Preserve the JNI class and method names. Load `sovereign_runtime_probe` and call `NativeRuntimeProbe.nativeSelfTest(): Int` once from an I/O dispatcher; 0 means the embedded Lua arithmetic probe passed. It opens no Lua libraries and does not accept user or downloaded source. Report the ABI, page size and build ID separately from app/test metadata unless native methods actually expose them. Gate initialization on Android 14+, a 64-bit process, and `arm64-v8a`. Catch load or probe failures and display named states; do not auto-retry a failed backend via downloads. A valid JNI probe establishes only that the packaged Bionic code loaded and executed.
4. Expose tool capabilities as an explicit allowlist of already bundled, individually verified tools. Route only to typed entry points with bounded inputs/results and cancellation as needed. User project IO uses normal scoped app storage; do not set a mutable working directory on the native library search path. Keep terminal/session experiments separate until shell semantics, permissions and lifecycle are proven.

```kotlin
package com.anxanuj.sovereign.runtime

internal object NativeRuntimeProbe {
    init { System.loadLibrary("sovereign_runtime_probe") }
    external fun nativeSelfTest(): Int
}
```

If release builds minify or obfuscate this class, keep its JNI-resolved native member names and exact class name, or register them explicitly through a verified JNI binding. Use the same class/signature that the compiled library expects. Treat a nonzero check as unavailable and an unexpected load failure as a diagnostic; never silently switch to downloaded code. API 34 and NDK r30 describe this cross-build, not package availability across every Android device.

## Tool support boundaries

[Android's API 29+ execute policy](https://developer.android.com/about/versions/10/behavior-changes-10) does not allow `execve` of native files unpacked under app home. Bionic and matching ARM64 resolve ABI concerns, not execution policy. A package name change, alternate prefix, or archive mode cannot change that. Do not lower the target SDK, use root, apply security bypasses, or auto-execute sourced scripts.

| Requested capabilities | Android implementation and gating |
| --- | --- |
| Coreutils, BusyBox, ZIP/Unzip | Start with independently bundled compatible pieces or small JNI tools. Validate each command and license. Do not equate a feature demo with a full CLI suite. |
| OpenSSL, Curl, Wget, Git | Build for Bionic and package signed native dependencies. Verify invoked feature/version, certificates and transport/client scope; only then advertise the corresponding CLI or library feature. |
| Python 3 and pip; Node.js and npm | Evaluate embedded interpreter APIs, Android build compatibility, and policy/isolated functionality. Do not auto-run dependencies, hooks, or downloaded native extensions. Do not claim general pip/npm install; compiled extension support would require vetted, signed code and an explicitly supported subset. |
| Bash and PTY | A regular interactive shell needs a platform-compliant installed-code backend with real child lifecycle, pipelines, process isolation, job control and PTY/device tests. An embedded parser, successful JNI call or prompt renderer proves none of these. |
| Clang, Make, CMake | Cross-validate Bionic ports, supported sysroot and local compilation. Generating an ELF as data does not grant permission for the app to execute it. Do not promise arbitrary native build-and-run or automated executable compiler probes until a compliant execution architecture exists. |
| APT and package management | A standard Termux-style flow that downloads native binaries into mutable host app storage and then executes them is unsupported. A narrower **app catalog** can list available signed app feature modules and installed status; update modules only through Android-supported signed application delivery. A future authenticated **data-only catalog** is separate and must never install executable payloads, libraries, maintainer scripts, or plugins. Neither is a drop-in APT/dpkg substitute. |

Each port must establish source integrity, corresponding-source/license obligations, APK size impact, runtime failure isolation, and device results before release.

See [custom-prefix Termux build feasibility](TERMUX_PREFIX_BUILD.md) for the zlib package proof, source pins and headroom for remaining tools.

## Status manifest vs test fixtures

The canonical [runtime-manifest.json](https://raw.githubusercontent.com/anxanujz/SOVEREIGN-RUNTIME/main/runtime-manifest.json) is informational and mutable. Its Linux host releases and upstream reference ZIPs are not Android-installable. Preserve `supported_builds: []` while no Android runtime is verified. App installation authority comes from Android's own signed APK/feature delivery and the local probe; no URL or status flag can turn an arbitrary archive into an Android module. Treat missing, malformed, oversized, stale, inconsistent, unknown or offline status data as non-authorizing. Offline manifest failure must not stop a proven locally bundled probe.

Keep positive/synthetic manifests strictly in test-fixture directories, absent from release resources, and never served by the production endpoint. Their fictional entries must not use real deployable download URLs. Test that known Linux/AntiGem entries, unknown schema/type/state, empty lists, spoofed URLs, and unavailable status do not trigger archive downloads, writes, native loads or process launch. Distinguish probe evidence and claimed functionality in release notes and in the app settings screen.

## Verification gates

- **CI:** pin and build NDK arm64 code; parser fail-closed tests; inspect ELF architecture and dependency allowlist, 16 KB ELF and APK alignment, release packaging and fixture exclusion. CI or emulator support is not a phone test.
- **Galaxy S23:** install the release-mode signed APK on stock unrooted Android; record OS/build, target SDK, package, ABI, APK/test version and actual page size. Launch without internet and with no host PC dependency, verify the JNI operation output and a second app relaunch. Confirm old Linux/AntiGem links and offline/malformed manifests cannot initiate installation. ADB can be used to install and collect development output, but repeat the app behavior with USB disconnected.
- **Follow-on:** verify one advertised tool at a time against an offline deterministic fixture; if the interactive backend exists, test simultaneous sessions, UTF-8, resize, Ctrl-C, pipelines, shells closing and children cleaning up. Verify separately on a 16 KB page-size environment even if the S23 uses 4 KB. Publish a matrix separating static inspection, emulator/CI, physical S23 and 16 KB results. Never relabel a probe as Bash, APT or full runtime support.
