# SOVEREIGN direct fork: source handoff and release gates

**Do not merge this into the existing SOVEREIGN app.** The source foundation is
[AntiGem 2.0.8, bcc202cb](https://github.com/antigem/antigem/commit/bcc202cbfc27783c9ced19b54a29bf082420aa82),
with the accepted launcher patch and a separate app-facing branding follow-up.
Keep the terminal, installer, environment choices, protocol names and agent
interfaces in their existing upstream architecture. No companion app, VM,
new chatbot or credential flow was substituted.

## Reproduce the reviewed work

First verify the files with `sha256sum -c FORK_PREP_SHA256SUMS`.
Use a new checkout, not the user's current Android worktree.

```sh
git clone --no-recurse-submodules https://github.com/antigem/antigem.git SOVEREIGN-AntiGem-review
cd SOVEREIGN-AntiGem-review
git switch -c sovereign/antigem-2.0.8 bcc202cbfc27783c9ced19b54a29bf082420aa82
git am /absolute/path/0001-sovereign-direct-rebrand.patch /absolute/path/0002-sovereign-visible-branding.patch
python3 /absolute/path/build_source_review.py . HEAD /absolute/path/sovereign-antigem-2.0.8-source-review.zip
```

`git am` can change the commit ID if your committer identity/date differs. The
export pins the Git tree rather than the applying commit ID, and normalizes
file order, ZIP timestamps and modes. With the same Python/zlib environment,
the two patches reproduce the published review ZIP byte for byte. The
source export retains the GPL text and third-party notices, pins the two build
submodules, and records every excluded file and every included SHA-256 in
`SOVEREIGN-SOURCE-REVIEW.json`. It excludes release workflows, unreviewed
prebuilt assets and original promotional images, including the committed
Gradle wrapper JAR and bundled glibc tarballs. It excludes the inherited
proprietary-agent binary patch implementation and its helpers. The original
GPL code remains available from the pinned upstream checkout. The source
review ZIP is **not** complete corresponding source for any future APK.
Nothing in these steps builds, installs or signs an APK.

### Upstream build inputs (declared, not a runnable recipe)

JDK **21**; Gradle **9.6.1** (distribution SHA-256
`9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14`);
AGP **9.5.1**; Kotlin **2.3.20**; Android compile SDK **37.1**; NDK
**27.1.12297006**; Go **1.26.5**; TermuxAm source
`fdc83ef1f3c70b04a19c04e5acd159609a7e5a1d`; terminal emulator source
`43317b78c920a48254f8846f5e14b5f873faa271`. These are from upstream build
files, not evidence that all artifacts are redistributable or resolved.
Eruda's prebuilt bundle is excluded; its MIT notice is retained, with
[upstream source](https://github.com/liriliri/eruda/releases/tag/v3.4.3).
The Gradle settings build gate is deliberately still in place. Do not work
around it or package a legacy runtime.

## Environment and execution contract

Retain the upstream **Full / Minimal / Custom** selection and state model.
Do not mark a profile installable until both origin and execution qualify:

| Choice | Existing semantic | What can ship now |
| --- | --- | --- |
| Full | Rootfs contains separate app-private `usr/` and `home/` | No executable rootfs. Do not import historical home contents. |
| Minimal | Prefix-only Termux bootstrap with separate symbolic-link metadata | No executable bootstrap for this build. The upstream package prefix and Android launch policy are independent. |
| Custom | User-selected backup/rootfs | Do not expose native launch or untrusted archive extraction in a review build. |
| Terminal capability data | Non-executable terminal definitions with no app prefix | Separate SHA-verified terminfo ZIP; not an installation option or shell. |

Do not change the stable runtime manifest or fabricate new runtime URLs. Keep
existing release history. User-visible welcome text is separate from
Termux paths, symlinks, distribution keys, installer checksums and agent
binary names; branding changes must never rewrite those identities.

## Official Antigravity CLI: native boundary

Google's [official installer](https://antigravity.google/cli/install.sh)
selects an Android ARM64 build in its supported Termux setting. The previously
verified v1.5.28 vendor archive contains an AArch64 Bionic PIE using
`/system/bin/linker64`, not an importable JNI module. Its vendor-supplied
identity and digest establish format/provenance, **not** rights to bundle it,
not that this app can launch it, and not S23 verification.

[Android API 29+ target behavior](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission)
prevents an app from directly executing the downloaded CLI and Linux package
executables from writable app home. APK-installed native libraries are a
supported mechanism for appropriately licensed JNI modules; that does not
turn a vendor command-line executable into a JNI library. A standalone
supported route needs vendor-approved delivery and an explicitly supported
launch path first. Do not rename a PIE to a shared library, change target
SDK for execution, load a download, use root, or modify AGY to preserve a
private service. No alternative architecture has been enabled.

Google supports account sign-in through the [unmodified runtime's documented
interfaces](https://antigravity.google/docs/cli/acp/) under [its terms](https://antigravity.google/terms/).
No API key, copied credentials or patched binary should be substituted. Once
there is a permitted standalone launch mechanism, verify first on a signed
unchanged-target physical S23 build: bootstrap integrity, executable origin,
PTY shell and cleanup, real Google browser sign-in, in-app chat, a disposable
workspace edit and explicit permission handling. Keep package identity
unchanged until expressly chosen; changing to `anx.sovere` would create a
different installed app and only address the old relocator's length check.

The terminal data ZIP contains 28 official Termux ncurses descriptions,
including 26 more than the earlier data-only prerelease. All match the
reference AntiGem bytes and the independently authenticated package. Host
ncurses loaded every entry, and recompiling the pinned ncurses source gave
matching terminal capabilities. The adjacent audit/source ZIP contains the
upstream terminfo source and notices. There are no executable files or links.
