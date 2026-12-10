# Debian guest runtime build

**Status: build candidate, not an Android runtime release.** This repository builds a Debian Bookworm AArch64 Linux guest root filesystem. It does not patch Termux or AntiGem binaries, alter the Android application ID, or execute downloaded binaries in the Android host.

## Inputs and outputs

- Package resolver: [mmdebstrap](https://manpages.debian.org/bookworm/mmdebstrap/mmdebstrap.1.en.html), using signed Debian main and Debian security snapshots pinned in [runtime/lock.env](runtime/lock.env). APT keeps signature and hash validation. Snapshot freshness expiration is disabled for the intentional historical lock only; review and rotate the snapshot for security updates.
- Minimal profile: APT, Bash, GNU core utilities, BusyBox, CA certificates and their resolved dependencies.
- Full profile: minimal plus Python, pip, venv, Node.js, npm, Git, Curl, Wget, OpenSSL, Clang and linker/development dependencies, Make, CMake, ZIP and Unzip. Optional Java/Android and vendor coding CLIs are not included; their guest availability, licensing, practicality, and any external account requirements need separate verification.
- Format: the two release ZIPs each carry `PROFILE.json` and `guest-rootfs.tar.gz`. The tar preserves Unix modes, guest ownership, hardlinks and symlinks. It is not an Android app prefix. An app should stage the authenticated tar as data for a future guest-image importer, never unpack it into the Android host or execute an entry as host code.
- `manifest.json` records actual installed package/source versions, archive sizes and SHA-256. In build-only state, download URLs and the compatible Android package are deliberately null.
- `LICENSES.zip` collects package copyright notices, a list of missing notices, and Debian common license texts. It is **not Corresponding Source**. Do not redistribute it as a substitute for reviewing each package's requirements. Exact source-package/version records support reconstructing the source from the signed source indexes.

## Run and verify

The packaging tests run on repository changes. Start **ARM64 guest runtime → Run workflow** in a public repository to do the native build on GitHub's [free standard ARM runner](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job). Keep **publish** off. No binary ZIPs are exposed by default; the job reports their digests after its tests.

Local equivalent (disposable native Linux ARM64 CI machine, not Android):

```sh
sudo apt-get install mmdebstrap debian-archive-keyring
sudo bash scripts/build-guest.sh v0.1.0-dev.1 dist
(cd dist && sha256sum -c SHA256SUMS)
```

The workflow smoke-tests actual ARM64 tools from inside the guest directory on the Linux runner, not on Android. The full smoke test compiles, links and runs a C program inside the guest directory. The archive verifier checks package presence, ZIP structure, hashes and the ELF architecture of guest Bash. Pinned source snapshot, deterministic traversal and archive timestamps support reproducibility; claiming byte-for-byte reproducibility requires matching independent digests on the selected builder. No Android functionality is inferred from these tests.

## Publication gate

1. A maintainer must review notices and source obligations for the exact installed versions and arrange the verified HTTPS corresponding source distribution. Official Debian package source references alone are not an automatic redistribution decision. Also account for the future VM and kernel in their own distributions.
2. Validate the same image hashes on a physical Galaxy S23 through the APK with current Android target SDK and application ID `com.anxanuj.sovereign`. Record Android OS/API, build ID, app version, image hashes, shell startup, safety negative checks, storage rights, performance and offline behavior without personal identifiers.
3. On the default branch, add `runtime/reviews/<version>.json`. Required fields: `version`; `artifacts_sha256` keyed by both archive names and `LICENSES.zip`; `redistribution_confirmed`; `corresponding_source_url`; `redistribution_evidence_url`; `physical_device_passed`; `device_evidence_url`; `application_package`; `min_android_api`. A reviewed file is a maintainer declaration, not independent technical proof; never fabricate one. Configure the production GitHub environment `runtime-release` with the repository's appropriate protections before publishing.
4. Run the same version with **publish** enabled. The job rebuilds, requires byte-identical reviewed hashes, rejects missing approvals, and only then offers transfer to the Release job. That job creates a new draft, attaches verified payloads, then publishes. It does not append to or overwrite an existing release.

The guest rootfs has no bundled VM, guest kernel, Android bridge, on-device testing or app-ready binary download.
