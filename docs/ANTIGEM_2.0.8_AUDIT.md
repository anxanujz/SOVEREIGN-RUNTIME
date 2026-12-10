# AntiGem v2.0.8 source and runtime audit

Reference: [AntiGem v2.0.8, commit bcc202cb](https://github.com/antigem/antigem/commit/bcc202cbfc27783c9ced19b54a29bf082420aa82). On 10 December 2026, both ARM64 ZIPs were downloaded and their complete SHA-256 values matched release metadata. No upstream program was run on Android.

| Artifact | Exact direct download | Compressed bytes | SHA-256 |
| --- | --- | ---: | --- |
| Full ARM64 | [bootrapz_2026-11-19.zip](https://github.com/antigem/antigem/releases/download/rootfs-v2/bootrapz_2026-11-19.zip) | 400,054,861 | `1fbf9c908375184a8c33c1ea6defbe9f74291488efee74f2760a08604a6f354b` |
| Minimal ARM64 as resolved on 10 December 2026 | [bootstrap-aarch64.zip](https://github.com/termux/termux-packages/releases/download/bootstrap-2026.12.06-r1%2Bapt.android-7/bootstrap-aarch64.zip) | 33,106,174 | `ec8a753279a52b2499a60eaf9845aba34c1e079726ebd5eab0ce6287312b94ba` |

Full also has a configured [Hugging Face mirror](https://huggingface.co/datasets/santoshkurmi/rootfs-v2/resolve/main/bootrapz_2026-11-19.zip); only the GitHub asset was independently hashed. Minimal uses the [Termux latest-release API](https://api.github.com/repos/termux/termux-packages/releases/latest), falls back to a recent-releases lookup, then hardcoded fallback release tags. Its exact URL can change. [Full source URL and checksum](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/LocalEnvironmentManager.kt#L73-L102) · [Minimal resolver](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/LocalEnvironmentManager.kt#L755-L838)

## Archive contents and APT

- Full: 26,152 central-directory entries; roots `usr/` and `home/`; 1,827 Unix symlink entries; 1,232,121,434 expanded bytes. Its embedded APT list uses `https://mirrors.aliyun.com/termux/termux-main stable main`. Package database records include Bash 5.3.20, APT 2.8.4, Coreutils 9.12, Clang 21.1.8-3, Git 2.56.1, Make 4.4.1-1, Node.js 26.13.1, Python 3.14.10 and pip 26.3-1. These are archive metadata, not Android execution evidence.
- Minimal: 3,783 prefix-relative entries including `bin/`, `etc/`, `lib/`, `libexec/`, `share/` and `var/`. No Unix-mode ZIP symlinks; `SYMLINKS.txt` stores `target←./link` records. The enabled APT URL is `https://packages-cf.termux.dev/apt/termux-main/ stable main`, with `packages.termux.dev` as a commented fallback. This is a bootstrap, not a full development kit.

## Install, native execution and terminal

The [installer source](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/LocalEnvironmentManager.kt) maps archive entries to app-private `files/usr` and `files/home`, bounds canonical destinations, applies archive modes, restores links from Unix attributes or `SYMLINKS.txt`, relocates package paths, configures package hooks and shell setup, and verifies a shell. This is observed AntiGem behavior, not an installation recommendation for SOVEREIGN.

The [relocator](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/TermuxRelocation.kt) replaces `com.termux` with an exactly equal-length application ID in binary/text files and symlink destinations, skips checksum-sensitive containers, and handles later package installs through APT/dpkg hooks. `com.termux`, `ai.antigem`, and `anx.sovere` each have ten ASCII bytes; `com.anxanuj.sovereign` has twenty-one. A custom [Termux source build configuration](https://github.com/termux/termux-packages/blob/master/scripts/properties.sh) can change the build-time prefix; that source setting alone does not establish a working compatibility matrix.

[AntiGem 2.0.8 declares min SDK 24, target SDK 28](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/build.gradle.kts#L157-L174). Android [blocks apps targeting API 29+ from directly executing files in app home](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission). ABI equality, relocated paths, file mode changes or a renamed app do not remove that policy.

[Local terminal source](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/LocalTerminalManager.kt#L214-L309) constructs Termux `TerminalSession` using its JNI PTY implementation and configures `HOME`, `PREFIX`, `PATH`, `TMPDIR`, `TERM=xterm-256color`, Android paths, locale and Termux metadata. The [terminal build wrapper](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/termux-terminal-emulator-build/README.md) uses the pinned Termux v0.118.1-era submodule commit `43317b78c920a48254f8846f5e14b5f873faa271`. Do not infer ported PTY support from the archive alone.

## Build provenance and licenses

The [pinned release workflow](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/.github/workflows/release.yml) builds APK variants, not the November full ARM64 image. [The backup script](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/scripts/backup_bootstrap.sh) archives an existing installation, preserves permissions and symlinks, and tests the resulting ZIP; it does not establish a clean-room package lock or corresponding-source inventory for the published full archive.

[AntiGem's repository license](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/LICENSE) is GPLv3. Its terminal components include upstream Android Terminal Emulator Apache-2.0 material; exact copied files, license notices and exceptions still require a component review. Neither repository license grants blanket redistribution rights to package payloads or vendor CLIs. Do not rebrand or mirror AntiGem's full archive as a SOVEREIGN artifact.
