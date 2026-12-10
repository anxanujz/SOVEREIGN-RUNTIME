# SOVEREIGN direct AntiGem 2.0.8 source fork

This branch holds a reproducible **source fork handoff**, not an Android
package, complete runtime distribution, or replacement app. The rebrand is
applied to commit [bcc202cbfc27783c9ced19b54a29bf082420aa82](https://github.com/antigem/antigem/commit/bcc202cbfc27783c9ced19b54a29bf082420aa82)
of AntiGem 2.0.8, with original history as its parent. The existing SOVEREIGN
app and SOVEREIGN-RUNTIME main branch are not modified.

## Materialize the source fork

Run in a new directory. Do not apply the patch to the SOVEREIGN app repository.
Clone from the named upstream to obtain the unchanged source under its original
license and to avoid rehosting unrelated assets as part of this handoff.

```sh
git clone --no-recurse-submodules https://github.com/antigem/antigem.git SOVEREIGN-AntiGem-fork
cd SOVEREIGN-AntiGem-fork
git switch -c sovereign/antigem-2.0.8 bcc202cbfc27783c9ced19b54a29bf082420aa82
git am /absolute/path/to/0001-sovereign-direct-rebrand.patch
```

The source carries the original copyright, license and attribution. See the
upstream [license notice](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/README.md#L239-L249)
and the adjacent GPL license text. No proprietary executable, original rootfs,
jar, vendor tarball, marketing screenshot or signing credential is attached.

## Do not ship or enable the original runtime on this branch

- **Android platform:** the pinned upstream [targets Android API 28](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/build.gradle.kts#L157-L174)
  and executes its separately populated native environment from writable
  app-private storage. [Android's modern target policy](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission)
  blocks that route. The patch does not change the app ID or target, does not
  work around Android, and keeps the project explicitly source-only.
- **Package identity:** `ai.antigem` and `com.termux` are each ten ASCII bytes.
  The [upstream binary relocator](https://github.com/antigem/antigem/blob/bcc202cbfc27783c9ced19b54a29bf082420aa82/app/src/main/java/ai/antigem/data/local/TermuxRelocation.kt#L25-L60)
  requires equal length; `com.anxanuj.sovereign` is 21. `anx.sovere` fits the
  length check but is a new install identity, not an update to the existing
  app. Neither option grants native execution. Internal source namespace and
  identifiers are deliberately not mass-rewritten.
- **Archive licensing:** the pinned app's GPL license is not a blanket grant
  for the full runtime backup, package binaries, bundled user-home data or
  third-party executables. Verify matching source and corresponding build
  inputs/notices for each distributed package. Upstream source references
  can remain as attribution; they are not new SOVEREIGN update URLs.
- **Proprietary agents:** [Google's terms](https://antigravity.google/terms/)
  authorize unmodified Antigravity via supported interfaces such as
  [ACP](https://antigravity.google/docs/cli/acp/), including ordinary Google
  sign-in. The historical AntiGem bridge's optional binary modification
  is not part of any approved SOVEREIGN release. No new chatbot architecture,
  manual API key, Termux companion, VM or unapproved agent route was introduced.

No APK, physical S23 validation, native runtime or Full/Minimal/Custom release
is claimed. The release manifest remains unchanged.

## Verified source state

- Rebrand commit on the local direct fork: `c0e32b7c90996d2031a09091c0fe4d717d48470d`.
- Expected resulting Git tree (independent of the applying committer): `988900688f13b8203b49b77118bfb7e2630d4361`.
- GitHub handoff branch stores the patch and source verification, not a second
  copy of the complete upstream tree. Apply from the original source as above.
