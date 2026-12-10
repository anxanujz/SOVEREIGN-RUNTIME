# SOVEREIGN integration: v0.3.0-dev.1

[GitHub prerelease](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.3.0-dev.1) · [ARM64 Bionic devkit](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/sovereign-v0.3.0-arm64-devkit.zip) · [Python module](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/sovereign-python-arm64.zip) · [Local Git module](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/sovereign-local-git-arm64.zip) · [PTY probe](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/sovereign-pty-probe-arm64.zip) · [Source](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/SOURCE.zip) · [Licenses](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/LICENSES.zip) · [Checksums](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/SHA256SUMS) · [Release manifest](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.0-dev.1/manifest.json)

Keep `com.anxanuj.sovereign`, the modern target SDK and Android 14 baseline. Debian remains disabled. This is a set of **APK build inputs**, not a full environment, signed APK, or runtime installer. Do not add a download-and-execute path.

## What passed, and what did not

| Component | Evidence | Outstanding |
| --- | --- | --- |
| v0.2 Lua and Crypto | Antigravity reported a physical Galaxy S23 `SM-S911B` Android 14 / API 34 ARM64 pass: Lua rc=0 in 56 ms, crypto rc=0 in 3 ms; zero reported AndroidRuntime crashes or linkage errors | This result applies only to those previous probes. |
| v0.3 Python | Real Linux host execution with the shared CPython bridge; JNI cross-built ARM64 Bionic, Kotlin compiled against Android API 34; verified CPython 3.14.11 Android runtime assets | Signed SOVEREIGN APK integration and physical S23 execution, memory behavior, APK ZIP/page alignment. |
| Local Git | libgit2 Linux C and JVM JNI tests, Git CLI interoperability; Bionic ARM64 ELF inspection | APK/device execution. Git CLI and remote operations are not provided. |
| PTY | Same-source Linux 32-loop real bidirectional PTY/resize/cleanup test; Bionic ARM64 JNI ELF inspection | Device PTY checks and an actual installed-code shell process; no shell, pipelines or Ctrl+C behavior claimed. |

## Python: Antigravity integration sequence

1. Verify the selected ZIP using the release SHA256SUMS. Use the Python module directly or the `python/` folder in the aggregate devkit, not both. Copy the actual `jniLibs/arm64-v8a/libpython3.14.so` and `libsovereign_python_runtime.so` only into the signed app's build inputs; copy `assets/sovereign-python-3.14.11/` as an asset tree. Retain upstream license notices. Android [official Python guidance](https://docs.python.org/3.14/using/android.html) uses embedded libpython; do not invoke a downloaded Python binary.
2. Add the Kotlin sources under `integration/` to `com.anxanuj.sovereign.runtime`. Merge the `AndroidManifest.xml` service fragment inside the existing `application` and append the included R8 rules. `PythonWorkerService` **must** be non-exported and run in the separate `:python` app process. The Python module has both the host-side build contract and the worker guide.
3. On an I/O dispatcher call `PythonHomeInstaller.ensureStaged(context)` before the first launch. It verifies the signed APK's digest index and stages only the listed stdlib data to `noBackupFilesDir/sovereign/sovereign-python-3.14.11`. The worker re-verifies it. Create the chosen project directory under `filesDir/sovereign/projects/<projectId>` before running.
4. From an explicit UI action on the main thread, call `PythonWorkerClient(context).runTrusted(projectId, source, timeoutMs, onResult)`; keep the same client for its Cancel button. This calls the background JNI runner. It passes an explicit `SOVEREIGN_WORKSPACE` absolute path without making it an import root. `sys.stdout` / `sys.stderr` are captured separately with limits; raw native FD writes are not captured. Cancel/deadline reaches cooperative native execution and worker self-retirement; a hard kill may return no output. These are not a security sandbox or hard per-script memory quota. The worker shares the app UID; run trusted, deliberately approved local scripts only. Never bind untrusted input to an auto-run hook.
5. Device acceptance: test offline on the S23. Confirm real JSON, creation of `result.json` in the chosen project, UTF-8 stdout/stderr, error diagnostics, output truncation, Cancel and deadline on a loop, next run after worker restart, and no main app crash. Test linked native footprint and package alignment separately on a 16 KiB Android environment. Use a known fixture (not a hidden production behavior):
   ```python
   import json, sys
   with open(SOVEREIGN_WORKSPACE + "/result.json", "w", encoding="utf-8") as f:
       json.dump({"answer": 42}, f)
   print("python ok: 42")
   print("stderr ok", file=sys.stderr)
   ```

### Dependencies

The kit includes pinned CPython 3.14.11's official Android interpreter and a verified subset of its pure stdlib. No `lib-dynload` modules, TLS/SQLite extension pairs, pip, or arbitrary native wheels are shipped. Some stdlib modules requiring C extensions will not import. `stage_python_android.py` can validate and stage explicitly reviewed, hash-locked `py3-none-any` / `py314-none-any` wheels before APK signing. No live index, dependency resolution, generated entry points, native modules, automatic startup hooks or `.pth` support. Wheels remain executable Python: review the code and its dependency/license chain before adding. Use a new signed asset version/directory when changing the curated data set rather than overwriting the previous extracted home.

## Native development modules

- **Local Git:** copy `libsovereign_git.so`, `NativeGit.kt` and its keep rules. Use `NativeGit.init(context.filesDir, freshName)`; write a file to the returned managed worktree, then call `NativeGit.status(context.filesDir, freshName, "sample.txt")` off the UI thread. Test `.git/HEAD` and the untracked bit on the S23. No remote Git, authentication, arbitrary existing repositories or Git CLI.
- **PTY:** copy `libsovereign_pty_probe.so`, the Kotlin wrapper and keep rules. Run `NativePtyProbe.nativeSelfTest()` in the background. This creates a real kernel PTY pair and tests raw bytes and window resizing. It intentionally starts **no shell or subprocess**. Do not expose it as a terminal. Real Bash job control, pipelines, stdin streaming and Ctrl+C require a separately permitted installed-code process architecture and physical verification.
- Existing Lua and crypto inputs remain in [v0.2.0-bionic.1](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.2.0-bionic.1). OpenSSL/libcurl library smoke is not a curl CLI or HTTPS network test. The v0.2 reference BusyBox/Bash executables are not app-private shell binaries. GNU Coreutils, archive CLI suite, Wget and the rest of the native CLI bundle are not part of this release.

## Node, tools, and distribution

[Node.js Mobile v18.20.4](https://github.com/nodejs-mobile/nodejs-mobile/releases/tag/v18.20.4) was inspected but not shipped: Node 18 is end-of-life, the ARM64 ELF uses 4 KiB LOAD alignment, and it needs a separately matched `libc++_shared.so`. [Node Core's Android build note](https://github.com/nodejs/node/blob/v24.11.0/BUILDING.md#android) calls Android unsupported. Do not expose that old build as a production local HTTP server. A maintained candidate needs an APK-bundled Node library, device tests for workspace scripts/JSON/loopback networking, and no runtime native addons or executable postinstall hooks. Make/CMake/Clang on the build host are not an on-device toolchain. APK-compiled code diagnostics and generating an ELF as data do not grant permission to execute the generated ELF.

Use the signed base APK or [Play-managed signed feature delivery](https://developer.android.com/guide/playcore/feature-delivery) for future native modules. Interpreter dependencies are a separate audited data/input category. The [status manifest](https://raw.githubusercontent.com/anxanujz/SOVEREIGN-RUNTIME/main/runtime-manifest.json) does not authorize execution and stays without installable app entries; the v0.3 manifest is for developer downloads only. See [Android execution restrictions](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission).

## AntiGem reuse: v0.3.1-antigem-data.1

This is a separate developer-data prerelease. It is not an installer and
does not replace the verified portions of the current app build or the
existing Python, Lua, Crypto, Git and PTY modules. No package ID, target-SDK,
native module, stable manifest or Debian workflow changes are required.

- [Prerelease and audit](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.3.1-antigem-data.1)
- [Branding profile and Kotlin reader](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/sovereign-environment-profile.zip)
- [Reused terminfo data](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/sovereign-terminfo-data.zip)
- [Manifest](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/manifest.json) · [SHA-256](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/SHA256SUMS) · [Sources](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/SOURCE.zip) · [Licenses](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.3.1-antigem-data.1/LICENSES.zip)

**Antigravity:** Verify each selected ZIP against SHA256SUMS before extracting
its named files. Copy the new profile asset and Kotlin UI reader into the
APK build as described in the profile README. Open it from signed APK assets,
not the network or a writable folder; use the returned names and greeting for
display. Preserve the current JNI integration unchanged. Terms like
“SOVEREIGN Terminal” are labels, not evidence that a real shell is available.

The terminfo ZIP contains two byte-for-byte upstream terminal-description data
entries. Keep only the listed entries and the license. These are useful only
to a future APK-bundled client that uses ncurses/terminfo. For that client,
stage the two data files to a dedicated app-private data directory, verify
the hashes in the release manifest, and point that client to the directory
as its private terminfo search root. Do not apply global `LD_LIBRARY_PATH`,
`PREFIX`, or `PATH`; do not create symlinks or restore upstream app paths.
No current module requires this data. Test the UI labels and current JNI
modules offline on the S23 after APK integration. Test terminfo separately
through an actual supported consumer before enabling it in the app.

The original AntiGem archive targets a different app sandbox. Do not download
it in SOVEREIGN, overlay its home or prefix, enable its APT sources, import
its package database or execute its binaries. Build missing native components
as verified APK build inputs, and use corresponding source plus any necessary
patches for the exact distributed versions. See [reuse audit](ANTIGEM_REUSE_AUDIT.md).

## Real Android shell and Linux guest experiments: v0.4.0-terminal-vm.1

[Developer prerelease](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/tag/v0.4.0-terminal-vm.1) · [Backend comparison and integration gates](LINUX_ENVIRONMENT.md). Keep the current application ID, target SDK and existing JNI modules. This adds two independent developer build inputs; neither a new APK nor an app-installable full environment is shipped. Keep the stable install manifest unchanged.

### Platform shell (first device test)

Verify [SHA256SUMS](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.4.0-terminal-vm.1/SHA256SUMS) and unzip [the Android terminal module](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.4.0-terminal-vm.1/sovereign-android-terminal-arm64.zip). Add its `jniLibs/arm64-v8a/` contents and `AndroidTerminalSession.kt` to the signed APK's respective source sets. Keep its JNI keep rules. Create an explicit local-terminal action, and call `AndroidTerminalSession.open(context, rows, columns)` on a worker. Wire its byte-oriented reads and partial writes to the terminal renderer; route keyboard Ctrl+C to byte 0x03, actual viewport size to `resize`, and release the session on close. Preserve UTF-8 across reads. Read the module README for shutdown semantics and acceptance commands. An interactive shell can act under the app UID. Do not auto-run pasted, remote, or downloaded commands, and do not export it to other apps. This is Android's installed `/system/bin/sh`, not Bash/APT or the Linux guest.

### Linux guest engine (debug-only boot experiment)

Use [the RV64 diagnostic module](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.4.0-terminal-vm.1/sovereign-rv64-boot-engine-arm64.zip) only in a dedicated unexported diagnostic process. Use a reviewed internal fixture with verified firmware, kernel and disk hashes; do not receive large files over Binder. The archive includes the Kotlin JNI contract, fixture origin and build/test guide. It includes no guest OS. Keep its ABI packaging separate from any guest architecture decision. TinyEMU booted a small RV64 guest on a Linux host, not Android. Do not expose user images, production data, guest networking or a ready installer with this engine. A separate modern host QEMU reference test does not prove that the Android prototype can run modern Debian.

[Guest profile locks and Linux host test scripts](https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/download/v0.4.0-terminal-vm.1/sovereign-guest-profiles.zip) are package transactions and acceptance fixtures, not runnable app images. The phone test gates are in [LINUX_ENVIRONMENT.md](LINUX_ENVIRONMENT.md).
