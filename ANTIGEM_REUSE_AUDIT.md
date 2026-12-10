# AntiGem 2.0.8 full ARM64 runtime audit

**Recommendation: Do not rename and rehost this rootfs as SOVEREIGN.** Branding strings are mixed with Android package identities, paths, shell configuration and symlink destinations. A blanket replace can break the runtime and can alter other projects' own attribution. Keep the current SOVEREIGN app ID; brand only files created for SOVEREIGN. This is a static audit, not an installation or S23 execution test.

## Scope and byte verification

- [Pinned installer source](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/LocalEnvironmentManager.kt#L73-L102)
- [Release and original archive](https://github.com/antigem/antigem/releases/tag/rootfs-v2). The rootfs is separately released, not created by the pinned AntiGem APK build.
- ARM64 filename: `bootrapz_2026-11-19.zip`, 400,054,861 compressed bytes; GitHub and in-memory byte scan match SHA-256 `1fbf9c908375184a8c33c1ea6defbe9f74291488efee74f2760a08604a6f354b`.
- Read every non-directory member in memory and checked ZIP CRC implicitly by full reads. Never extracted or ran any upstream payload. Classified all 26,152 entries; no duplicate pathnames or traversal-style entry paths were observed. That is not enough to approve extraction: link-following and platform-specific rules require independent validation.
- Machine inventory: `inventory.safe.jsonl.gz`, SHA-256 `1f6940c6ba90fd4cb8bdc316880f544f146b534cca0ce186b1004d46e422b743`. Contents are one array per archive member: tree, opaque SHA-256 pathname ID, Unix mode, entry type, uncompressed size, compressed size, ZIP CRC, content SHA-256 or null, dpkg ownership list, payload marker names, pathname marker names. No raw archive paths, file contents, symlink targets or secret values in this inventory. Treat it as internal.
- Inventory fingerprint (canonical pre-marker records): `cc228edd5d85d759dfa998ed1b6043e0734c7245feeb769f3558b86dd2634250`.

## Layout and ownership

| Tree | Directories | Regular files | Symlinks | Regular files without package owner |
|---|---:|---:|---:|---:|
| usr | 1,730 | 21,618 | 1,813 | 1,422 |
| home | 117 | 860 | 14 | 860 |

158 package records are present; 157 package owners appear in dpkg lists, which identify 20,196 regular files and 1,776 symlinks under usr. None of the 991 home entries is package-owned. All 55 absolute usr links target AntiGem's private prefix; 11 home links point to external storage. No symlink in the report is reproduced. Ownership and 146 package-named license/notice matches do not prove corresponding source, rights or pristine vendor bytes.

## Branding, hard-coded paths and credential-shaped indicators

Count is number of archive entries containing each case-insensitive literal once per location class. An environment name is a pattern hit, not proof that the setting is active. File-content markers can be in previews, test vectors, pseudokey fixtures or actual secrets; no values inspected or reported. A zero proves only that the specific literal was not found in this scan. UTF-16, encrypted, or nested compressed/payload formats were not recursively scanned. Never republish home or any positively flagged/unknown content.

| Marker | usr names | usr contents | usr link targets | home names | home contents | home link targets |
|---|---:|---:|---:|---:|---:|---:|
| android_id_antigem | 0 | 2576 | 55 | 0 | 329 | 4 |
| android_id_termux | 0 | 7 | 0 | 0 | 29 | 0 |
| antigem_download_storage | 0 | 3 | 0 | 0 | 0 | 0 |
| app_service_component | 0 | 4 | 0 | 0 | 0 | 0 |
| binary_prefix_antigem | 0 | 2418 | 55 | 0 | 5 | 1 |
| binary_prefix_termux | 0 | 1 | 0 | 0 | 28 | 0 |
| brand_antigem | 3 | 2577 | 55 | 7 | 329 | 4 |
| brand_gemini | 0 | 15 | 0 | 113 | 28 | 0 |
| ec_private_key_header | 0 | 1 | 0 | 0 | 0 | 0 |
| home_env_assignment | 0 | 25 | 0 | 0 | 5 | 0 |
| legacy_dsa_private_key_header | 0 | 1 | 0 | 0 | 0 | 0 |
| loader_path_env | 0 | 47 | 0 | 0 | 1 | 0 |
| path_env_assignment | 0 | 324 | 0 | 0 | 8 | 0 |
| pem_encrypted_key_header | 0 | 2 | 0 | 0 | 0 | 0 |
| pem_private_key_header | 0 | 5 | 0 | 0 | 1 | 0 |
| pem_rsa_private_key_header | 0 | 1 | 0 | 0 | 0 | 0 |
| prefix_env_assignment | 0 | 363 | 0 | 0 | 8 | 0 |
| ssh_private_key_header | 0 | 13 | 0 | 0 | 0 | 0 |
| termux_main_package_env | 0 | 0 | 0 | 0 | 1 | 0 |
| tmpdir_env_assignment | 0 | 14 | 0 | 0 | 4 | 0 |
| userdata_prefix_antigem | 0 | 1 | 0 | 0 | 327 | 1 |

## Compatibility and redistribution decision

1. **Cosmetic branding:** Replace project-owned prompts, UI labels, directory names, README text and manifest labels in freshly authored files; preserve upstream copyright, license and source attribution.
2. **Do not replace Android identities in binaries.** AntiGem's [byte relocator](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/TermuxRelocation.kt) assumes equal ASCII length (10 bytes); the SOVEREIGN package is 21 bytes. Java/intent components, shebangs, ELF paths and package hook scripts are not interchangeable branding. A custom source prefix does not permit running a downloaded ELF from app-private storage on modern-target Android. Keep the package ID and target SDK intact: [Android execute-permission behavior](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission).
3. **Rights/secret boundary.** Official release describes bundled agy; this scan independently identifies Claude and Netcap at top-level binary paths, and bundled glibc. Do not infer a redistribution grant for bundled vendor components, corresponding source for GPL/LGPL binaries, or appropriate privacy clearance from AntiGem's app license. Leave the ZIP and all derived executable bytes unpublished. A clean source rebuild uses verified package recipes, URL/byte pins, complete upstream notices and corresponding sources, and APK-packaged native libraries tested in the real app instead of archive executables.
4. **Package data** in summary.json comes from the embedded dpkg database. Installed versions are evidence of what the archive recorded, not a source/ownership/license clearance or proof of Android operation. Sample observed versions: apt 2.8.4, Bash 5.3.20, Coreutils 9.12, Python 3.14.10, Node.js 26.13.1, clang 21.1.8-3. The archive's APT source is an Aliyun mirror; the separate minimal Termux bootstrap uses the official Cloudflare-backed Termux repository. Neither is a SOVEREIGN package origin.

## SOVEREIGN migration disposition

The only accepted AntiGem payload bytes in this prerelease are the two
independently matched ncurses terminal description files (see the release
provenance and license). These are not native executable files or shell startup
code. The profile is newly authored and distinct from AntiGem. No upstream home
member, application settings, credentials, package hooks, trust store, APT
repository settings, executable or symlink is in the shipped data ZIPs.

| Archive metadata | Decision |
| --- | --- |
| Bash 5.3.20, Coreutils 9.12, Make 4.4.1-1, Clang 21.1.8-3 | No binary reuse in this release. Establish matching recipes/inputs and integrate supported installed-code or library forms. |
| APT 2.8.4 and dpkg metadata | Audit input only. No archive package manager, repository keys or download-and-execute behavior. |
| Python 3.14.10 and python-pip 26.3-1 | No archive reuse; keep independent CPython 3.14.11 APK module and reviewed pure dependencies. |
| Node.js 26.13.1 | Not shipped. Needs separately validated APK-bundled runtime. |
| Git 2.56.1 | No CLI reuse; preserve current independent libgit2 integration. |
| Curl 8.23.0, Wget 1.25.0-1, OpenSSL 3.6.5 | No archive commands or CA store; preserve current independent Crypto/libcurl module. |
| Vendor executables, unowned files and archive home | Excluded without a verified grant, source and independent privacy/compatibility clearance. |

The pinned ZIP was downloaded again. Its regular files were also streamed
into a private non-executable review directory with exclusive writes; archival
symlink targets were audited as data and never installed as live links.
No upstream program was executed. Neither a full nor a minimal SOVEREIGN
root filesystem is published by this migration.
