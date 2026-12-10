# AntiGem runtime references and mirror policy

The [reference manifest](../runtime-manifest.json) labels exact upstream assets previously hashed in the [AntiGem audit](ANTIGEM_2.0.8_AUDIT.md). It is not the install catalog. The upstream URLs are evidence links, not Android update or download settings. No mirrored archives or installable SOVEREIGN builds are approved.

```bash
python3 scripts/verify_antigem_reference.py
python3 scripts/verify_antigem_reference.py --local-asset antigem-v2.0.8-full-arm64 /path/to/bootrapz_2026-11-19.zip
python3 -B -m unittest discover -s tests -p 'test_antigem_reference.py' -v
```

Local verification checks compressed size and complete SHA-256 without ZIP extraction, binary relocation, or execution. Byte identity proves neither redistribution rights nor Android compatibility.

## Before any future mirror

A mirror would be a separately reviewed, unmodified copy of the exact pinned bytes. Its classification and destinations must not be confused with an installable SOVEREIGN build. Before enabling a new publication job, require a versioned maintainer review binding the exact filename, size and digest to all of the following:

1. An archive inventory covering packages, native files, scripts, optional CLIs and all other redistributable contents.
2. Distribution basis for every included item, third-party notices and license exceptions. Upstream hosting, a GPL-v3 repository or an available package index is not an archive-wide license grant.
3. Exact matching Corresponding Source and required build/install scripts for copyleft components, with a durable, documented publication mechanism for the source. An upstream commit or package publisher URL alone is not evidence of corresponding source for every shipped byte.
4. Written rights for items without an applicable redistributable license; otherwise do not mirror this exact archive. Repacking to remove anything creates a new artifact that needs new evidence and digests.
5. Human approval of the target repository, permitted license/notice presentation and recorded evidence, enforced through a protected release environment. No pull-request publication, mutable redirects, or overwrite of existing releases.

Until that review is done and the project has separately authorized implementation of an exact-artifact policy, this validator requires `mirror.status=blocked` and `mirror.download_url=null` even if someone adds URLs or claims to have permission. CI should run it read-only, with no upload or release step. Do not substitute the metadata asset as an installer fallback.

## Before any future Android install catalog

A compatible build is not established by copying an archive, changing its package namespace or placing it in a different repository. Keep `com.anxanuj.sovereign` and a normal modern Android target. A separate app integration, Android-compliant execution architecture, manifest authenticity checks, and positive/negative tests on a physical ARM64 Galaxy S23 are needed. The runtime must remain within the app's authorized storage and execution model. Only after an exact build and device evidence have passed, and rights review for that build has passed, add an installable entry in a separately maintained, authenticated update catalog.
