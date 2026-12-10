# SOVEREIGN Android integration

**Status:** implementation contract; not CI- or device-verified. Target package: `com.anxanuj.sovereign`; ABI: `arm64-v8a` (AArch64); minimum device OS: Android 14 (API 34). Keep a modern target SDK. No root, target SDK downgrade, SELinux changes, or downloaded-native-code workaround.

## Delivery and trust

No SOVEREIGN GitHub Release or production download URLs are available until repository publication, successful CI, and release verification. Consumers must not use a guessed URL, a Termux/AntiGem archive as fallback, or a mutable latest-release URL. The release should list direct HTTPS URLs for the two ZIPs, `manifest.json`, `SHA256SUMS`, and `LICENSES.zip`, pinned to a release tag. The first supported release must clearly identify each archive's intended use, including whether it is a host/CI build input or an Android-installable data payload. A host build input is not an Android data payload.

Pin a manifest digest in the signed Android APK, or verify a signature with a public key embedded in that APK. A SHA-256 in an unsigned manifest served alongside the archive does not independently authenticate the archive. Update authorization, rollback protection, and manifest-key rotation need explicit design before enabling unattended updates. Verify expected release version, schema, application ID, ABI, minimum OS, artifact purpose, compressed size and archive digest before parsing ZIP content. Use a fixed approved origin and allowlisted redirect hosts if redirects are enabled; reject non-HTTPS URLs or unexpected destinations. Enforce a download limit while streaming and verify actual length before extracting.

## What Android can execute

Android's app sandbox distinguishes installed APK code from writable app data. Apps targeting Android 10/API 29 or later cannot directly execute files extracted under their writable app home. Changing the application ID, file mode, ELF interpreter, or relocating the prefix does not grant execution there. A full Bionic/ARM64 development rootfs and a source-verifiable installer remain useful build artifacts, not proof that an Android app can execute their downloaded binaries. Do not make `ProcessBuilder(filesDir/.../bin/bash)` an Android production fallback.

Preferred staged approach:

1. Build Android NDK Bionic native libraries with the production ABI and API level. Package them in the signed APK or an official Android feature module. Use standard JNI loading for initial probes. [Add native C/C++ code](https://developer.android.com/studio/projects/add-native-code) and [Android ABI guidance](https://developer.android.com/ndk/guides/abis).
2. First build a minimal JNI process/session bridge and prove one bundled tool works on the S23. Running full Bash with independent POSIX process, pipelines, interactive job control and PTY semantics still requires a tested installed-code design. An embedded interpreter alone is not a drop-in Bash or fork/exec utility suite. Do not expose a Bash terminal label until its shell and subprocess behavior are demonstrated.
3. Add each tool only when its dependency closure, Android ABI/API compatibility, process model, redistribution obligations, and diagnostics pass. ELF binaries must be AArch64 Bionic builds and use supported public NDK APIs; a generic ARM64 GNU/Linux glibc binary is not sufficient. Audit `DT_NEEDED` dependencies and any hardcoded path, ELF interpreter, interpreter shebang, and `RUNPATH`. Test 4 KB and 16 KB page-size configurations, including all bundled native dependencies. [16 KB page-size support](https://developer.android.com/guide/practices/page-sizes).
4. Package native tool revisions in signed app updates or official feature delivery; do not silently install executable updates into `filesDir`. Runtime data ZIPs may carry reviewed non-code assets such as documentation and terminfo but not downloaded ELF files, DEX, libraries, installers, or plugins. User-authored script interpretation, if added, is a separate user-initiated feature with explicit trust boundaries; never treat remote data archives as a source of auto-executed scripts.

[Android 10 behavior changes: execute permission](https://developer.android.com/about/versions/10/behavior-changes-10) and [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices). See also [Android's dynamic code loading guidance](https://developer.android.com/privacy-and-security/risks/dynamic-code-loading) and [Play Feature Delivery](https://developer.android.com/guide/playcore/feature-delivery).

## Separate candidate: interpreted Linux guest

A Debian ARM64 guest root filesystem is a **guest build input**, not the data-only auxiliary ZIP accepted by the Kotlin installer below, nor a set of Android-native binaries. Debian guest executables expect Linux guest kernel facilities and typically glibc. Keep the guest's internal filesystem layout and package paths; it does not need Android package-name relocation.

A possible design is an emulator/interpreter compiled into the signed Android APK as Bionic code. Guest kernel and binaries are inputs to the engine and guest instructions are interpreted, without JIT, executable memory for downloaded code, root, hardware virtualization assumptions, or passing guest executables to Android's host loader or `execve()`. A full-system guest model must supply a supported guest kernel, compatible virtual devices, and guest boot logic; a root filesystem alone does not boot. A separate APK-owned guest integration should verify authenticated artifacts, distinguish host and guest storage, and begin with an isolated, read-only base image and private bounded writable overlay. Avoid automatic host filesystem mounts, facilities exposing Android credentials or services, and forwarding guest networking by default; design any workspace import/export or network access explicitly and require user intent.

APT can manage **guest** packages only after the guest works and with guest network access deliberately enabled. Guest APT and build outputs never install Android host executables. This is a candidate, not a functioning engine: guest boot, S23 performance, storage/battery overhead, Android distribution policy, terminal responsiveness and lifecycle all need verification. Do not advertise direct ZIP boot, an APK-integrated guest, working offline APT, or a complete compiler/test loop before passing those gates. The guest format needs its own installer and manifest purpose; the data-only Kotlin extractor below does not handle a Debian filesystem with native executables and symlinks.

## On-device directories

Derive absolute paths from Android APIs, never hardcode a multi-user app data path:

| Purpose | Location |
| --- | --- |
| Native code | APK or official feature split; standard JNI loading |
| Verified runtime data | `context.noBackupFilesDir/sovereign/runtime-data/<version>` |
| User workspace/home | `context.filesDir/sovereign/home` |
| Temporary terminal files | `context.cacheDir/sovereign/tmp` |
| Download/staging | Private app storage, same filesystem as final data path for atomic promotion |

Treat home, working directory, cache and imported projects as untrusted inputs from the point of view of the runtime. Never export tokens in `PATH`, terminal logs, or a crash report. Keep credentials out of the shell environment by default. Use the Storage Access Framework for user-authorized shared files and transfer selected content as data; do not run executables from shared storage.

## Kotlin: verify and extract a data-only archive

The extraction example passed local JVM tests; it is not an Android-tested app component. Run it on an IO dispatcher, only after an authenticated manifest and a bounded download have been verified. Here the trusted manifest enumerates the complete **data-file** set, exact sizes, and SHA-256 values. Do not populate this index from ZIP names or from an unauthenticated GitHub response. The release build must separately enforce the data-only content policy; an extension check is not a security boundary.

```kotlin
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardOpenOption
import java.security.MessageDigest
import java.util.zip.ZipInputStream

data class DataEntry(val size: Long, val sha256: String)

private val lowerHex256 = Regex("[0-9a-f]{64}")
private val component = Regex("[A-Za-z0-9._+@-]{1,128}")
private fun ByteArray.hex() = joinToString("") { "%02x".format(it.toInt() and 0xff) }
private fun validRelative(name: String): Boolean =
    name.length in 1..512 && name.split('/').all {
        it != "." && it != ".." && component.matches(it)
    }

fun verifyArchive(file: File, expectedSize: Long, expectedSha256: String) {
    require(expectedSize > 0 && file.length() == expectedSize && lowerHex256.matches(expectedSha256))
    val md = MessageDigest.getInstance("SHA-256")
    file.inputStream().buffered().use { input ->
        val buffer = ByteArray(32 * 1024)
        while (true) {
            val n = input.read(buffer)
            if (n < 0) break
            md.update(buffer, 0, n)
        }
    }
    require(md.digest().hex() == expectedSha256) { "Archive SHA-256 mismatch" }
}

fun extractDataZip(
    zip: File, privateParent: File, index: Map<String, DataEntry>, maxBytes: Long
): File {
    require(index.isNotEmpty() && index.size <= 10_000 && maxBytes >= 0)
    require(index.all { (name, entry) ->
        validRelative(name) && entry.size in 0..maxBytes && lowerHex256.matches(entry.sha256)
    })
    val staging = Files.createTempDirectory(privateParent.toPath(), ".incoming-")
    val seen = HashSet<String>()
    var total = 0L
    try {
        ZipInputStream(zip.inputStream().buffered()).use { zis ->
            val buffer = ByteArray(32 * 1024)
            while (true) {
                val member = zis.nextEntry ?: break
                val name = member.name
                // The data ZIP format intentionally lists files only.
                require(!member.isDirectory && validRelative(name) && seen.add(name))
                val expected = requireNotNull(index[name]) { "Unlisted ZIP member" }
                val output = staging.resolve(name).normalize()
                require(output.startsWith(staging))
                Files.createDirectories(output.parent)
                val md = MessageDigest.getInstance("SHA-256")
                var count = 0L
                // ZipInputStream member attributes are never applied; every entry becomes
                // a new plain file. No symlink, mode, or special file is materialized here.
                Files.newOutputStream(output, StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE).use { out ->
                    while (true) {
                        val n = zis.read(buffer)
                        if (n < 0) break
                        require(n.toLong() <= expected.size - count && n.toLong() <= maxBytes - total)
                        count += n
                        total += n
                        md.update(buffer, 0, n)
                        out.write(buffer, 0, n)
                    }
                }
                require(count == expected.size && md.digest().hex() == expected.sha256)
                zis.closeEntry()
            }
        }
        require(seen == index.keys) { "Incomplete ZIP" }
        return staging.toFile()
    } catch (failure: Throwable) {
        staging.toFile().deleteRecursively() // Stage is private and has no links.
        throw failure
    }
}
```

Hold an interprocess install lock across verify/extract/activate, keep staging private to the installer, check free space before download, and atomically rename the validated stage to a new absent version directory using `Files.move(..., ATOMIC_MOVE)` within the same filesystem. If atomic move is unavailable, fail without changing the active version. Switch the active pointer atomically only after the directory is complete. Never overwrite a live install. On failure, keep the prior verified version. Garbage-collect orphaned stages only after locking; preserve user workspaces.

### Symbolic links

The Android data ZIP format has no symlinks. Materialize needed data aliases as ordinary indexed files at package time. Do not restore native tool links into app-writable data or treat their presence as permission to execute. When a separate host/CI toolchain format needs symlinks, validate the complete link graph before any creation: reject or explicitly normalize absolute targets, reject paths escaping the intended prefix, reject loops, duplicates, and descendants of link entries, and generate links only after validating all regular files. Android's data installer never consumes that host format.

### Kotlin: run a packaged-code verification probe

```kotlin
object BundledRuntime {
    init { System.loadLibrary("sovereign_runtime") } // Built and signed as app code.
    external fun selfTest(): String // Implement through the NDK JNI bridge.
}

fun runtimeProbe(context: android.content.Context): String {
    check(context.packageName == "com.anxanuj.sovereign")
    check(android.os.Build.VERSION.SDK_INT >= 34)
    check(android.os.Process.is64Bit() &&
          android.os.Build.SUPPORTED_64_BIT_ABIS.contains("arm64-v8a"))
    return BundledRuntime.selfTest()
}
```

The JNI method should report native ABI, build version, library load, underlying page size, and a known tool operation. Surface load errors without fallback to downloaded code. For a validated Bash backend, call the vetted installed-code session interface with arguments equivalent to `bash --noprofile --norc -c 'printf "%s\\n" "$BASH_VERSION"'` for the first isolated probe; pass input as arguments rather than constructing commands from untrusted filenames. An interactive session should not be claimed verified solely from a probe.

## Shell environment and terminal

Initialize a per-session environment. Set `HOME`, `TMPDIR`, `TERM=xterm-256color` only if terminfo/UI support it, and a trusted default locale that actually exists. Use a narrow trusted executable path (or an explicit command registry), not writable working, cache or project directories. JNI library dependencies must resolve via supported loader behavior; don't add an extracted library path. Treat proxy tokens, API keys and working-directory boot scripts as security-sensitive. Do not automatically run workspace startup files. Terminal process execution does not grant any extra Android capabilities.

A terminal renderer parses and displays streams; a PTY backend handles terminal semantics. Validate PTY allocation in the app sandbox, child lifecycle, nonblocking reads, UTF-8 boundary handling, window resize (native winsize ioctl), signals and Ctrl-C, process cleanup on app lifecycle transitions, and output backpressure. Independent Bash sessions and job control need their own verified process/PTY design. Consider disabling untrusted OSC features such as clipboard access by default. No terminal session should depend on an ADB shell, server, or PC. ADB is acceptable solely for development validation on the physical S23.

## Package manager and developer tooling

For host/CI build inputs, record the exact APT repositories, date/pin, package revisions and signer keys. Fetch signed indices, pin versions, verify package digests, and collect required corresponding sources, build scripts, licenses and notices before publication. A package index, data library, or ZIP file in writable Android storage is not an installable native app module. Production APT must not install downloaded executables or execute package maintainer scripts. Don't expose APT as a working Android command unless it has a separately validated, platform-compliant installation model. Apply the same rule to native extensions fetched by npm or pip. A compiler can generate binaries as data, but locally executing arbitrary generated native binaries on a modern target has the same platform constraint; don't promise a complete native build-and-run loop.

## Verification and troubleshooting

**CI only:** source pin and manifests; deterministic package inputs; artifact structure, checksums and licensing/static ELF checks; duplicate/traversal/bomb rejection and malformed manifest tests; APK packaging and 16 KB alignment checks. CI is not Samsung device verification.

**S23 release-mode gate:** install the production-target package; check reported ABI, runtime version, and page size; test verified data extraction, tampered and malformed ZIP rejection, rollback, then disable network and open a new session. Verify bundled tool launch and, if available, `bash --version`, `printf '%s\\n' test | wc -l`, `pwd`, Git status of a fixture repository, and each delivered package's version. Test resize, Ctrl-C, background and return, and no leaked child after close. Record OS/build/ABI/package and output, not secrets. Add 16 KB device coverage separately; an S23 pass alone does not imply 16 KB compatibility.

| Symptom | Check |
| --- | --- |
| `Permission denied` executing `filesDir/.../bin/bash` | Expected for app-writable native binaries on this target. Do not chmod/retry or lower target SDK; use packaged code only. |
| `Exec format error` | Wrong architecture, wrong file type, or invalid ELF; inspect with the NDK tools. |
| File exists but reports `No such file or directory` | For an authorized installed-code probe, inspect interpreter/shebang and ABI/dependency paths before changing anything. |
| `UnsatisfiedLinkError` | Verify APK/split ABI, required libraries, API symbols, packaging and linker error text. |
| Sits at blank terminal | Check whether the verified backend started, readiness handshake, I/O, PTY resize and error propagation. |
| ZIP digest or file entry fails | Reject and retain prior verified install; compare manifest, tag, size and digest. Never skip verification. |

**Guest-specific S23 gate, if pursued:** boot offline from authenticated guest firmware/kernel + disk; verify Debian AArch64 and package versions from inside the VM; verify Bash, PTY/console resize, job control, Clang compile-and-run inside the guest, first APT invocation in the intended network mode, and host/guest filesystem isolation. Measure startup latency, interactive CPU usage, compile times, memory, storage, and long-session thermal behavior on the S23. No device evidence yet.

**Release criterion:** record CI and Android-device results independently. An archive may be distributed as a clearly labeled build input, but do not publish Android-ready download claims until a signed on-device build passes its applicable gates.
