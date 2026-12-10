# Upstream attribution and distribution

SOVEREIGN-RUNTIME is a separate project. AntiGem and Termux are research references; their branding, installers and binaries are not part of the original build tooling. See the audit for source URLs and upstream licenses.

Original build tooling and documentation are offered under the included MIT license. That license does not cover third-party guest packages, kernel, firmware, native libraries, VM engines, CLI tools, Debian trademarks, or material shipped by another project. Each retains upstream notices and license terms.

Before publishing any third-party payload:

1. Freeze the binary package inventory, versions, architecture, digests and corresponding source package IDs.
2. Review each package's distribution terms, including non-code assets, linking, bundled dependencies, modified files and notices.
3. Supply corresponding source where required, including tracked changes and the build/install scripts that upstream licenses require. Record a durable, release-coupled delivery mechanism. An SPDX tag, copyright files, checksum, or link to a mutable mirror is not by itself compliance.
4. Keep the exact package list and final license/source evidence with the release. Do not distribute a candidate for which source or redistribution rights are unresolved.
5. Exclude vendor AI CLIs until actual ARM64 guest compatibility and redistribution terms are verified. No auth tokens, user data or private repository contents.
