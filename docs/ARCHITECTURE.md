# Architecture decision: preserve the SOVEREIGN application ID

## What the two prefix approaches solve

| Approach | Prefix result | Android execution result |
| --- | --- | --- |
| Build Termux packages for `com.anxanuj.sovereign` | An actual source rebuild can target the longer custom prefix; every dependency, package index, path and update must follow it. Not an in-place byte replacement. | A native download-and-extract workflow still cannot execute from writable app home with Android targetSdk 29+. |
| Rename to `anx.sovere` | Ten ASCII bytes, so it meets AntiGem's fixed-width requirement. It would also become a different Android application ID, with a separate sandbox and app-update identity. | Still no direct execution from writable app home with a modern targetSdk. |
| Run a Linux guest behind an APK-bundled engine | Guest package paths are Linux guest paths and do not depend on the Android application ID. | Guest instructions are interpreted on-device by the installed APK code. Android does not execute ZIP-supplied ELF directly. This design is unproven on the S23. |

Keep the existing ID. The constraint is the host execution model, not the number of characters in the name. [Android documentation](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission).

## Milestone gates

1. **Guest construction:** snapshot-based signed package inputs; exact package and source records; reproducible archives; reject wrong ELF class and unsafe archives. Verify missing dependencies and the minimal/full boundary. Linux guest ABI is AArch64/glibc, not Android's arm64-v8a/Bionic ABI.
2. **Guest boot:** test the exact runner-built guest kernel/rootfs on a Linux host without hardware acceleration. Confirm Bash, package index and tools execute; verify links, persistence, and APT entirely inside the guest. Do not label this Android validation.
3. **Device feasibility:** package an original or separately licensed interpreter/VM engine as NDK arm64-v8a code inside the signed SOVEREIGN APK. Prototype an engine that interprets instructions and does not depend on host JIT, KVM, native dynamic code downloads or external server. QEMU's TCI is an example for evaluation, not a selected Android dependency. QEMU warns that TCI is slow and does not list Android as a supported build platform. [QEMU build-platform documentation](https://www.qemu.org/docs/master/about/build-platforms.html). Before shipping, verify engine license obligations, host-side API support and a 16 KB page-size configuration. [Android page-size guide](https://developer.android.com/guide/practices/page-sizes).
4. **Device acceptance:** on a physical Galaxy S23 on stock Android, record the APK build/targetSdk, Android build, artifact digests and logs. Measure boot-to-prompt, memory, temperature and sustained tool performance. Verify PTY resize, Ctrl-C, pipelines, one C/Clang build and local Git; run Python and Node workloads that reflect real use. Test offline boot/compile, APT in guest, restart and storage isolation. A guest pass that is too slow for practical development is not a successful product release.
5. **Publication:** source and binary provenance, redistribution review and corresponding-source delivery; verify release assets and checksums from the final public URLs. Never publish a candidate under a device-ready label.

## Boundary for Antigravity

The guest should default to no host mounts and no network. Start with a read-only base and private bounded overlay. Allow only explicit workspace file exchange, with Android permission checks. Take network requests from deliberate user actions; do not assume a guest CLI license or vendor service works on Android. A CLI can be installed experimentally by the user in a suitable guest without being bundled or endorsed by this project.

If the guest is not practical, build an APK-bundled subset and document omissions. Don't promise arbitrary ELF, a live host APT repository or a package-name workaround.
