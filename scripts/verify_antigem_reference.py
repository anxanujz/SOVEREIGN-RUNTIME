#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check reference metadata and optionally verify upstream byte identity; never publishes."""
import argparse
import hashlib
import json
from pathlib import Path
import re

# A separate, reviewed code change is needed to enable a publication or supported install.
IDENTITIES = {
    "antigem-v2.0.8-full-arm64": ("AntiGem", "bcc202cbfc27783c9ced19b54a29bf082420aa82",
        "9c68f15e0aa931c5f45413f2a8a8a2fdb4d4bc3d",
        "https://github.com/antigem/antigem/releases/download/rootfs-v2/bootrapz_2026-11-19.zip",
        400054861, "1fbf9c908375184a8c33c1ea6defbe9f74291488efee74f2760a08604a6f354b"),
    "termux-bootstrap-2026.12.06-r1-arm64": ("Termux", "3713573421c06236cf8f538867183ecc6bd70ba5",
        "3713573421c06236cf8f538867183ecc6bd70ba5",
        "https://github.com/termux/termux-packages/releases/download/bootstrap-2026.12.06-r1%2Bapt.android-7/bootstrap-aarch64.zip",
        33106174, "ec8a753279a52b2499a60eaf9845aba34c1e079726ebd5eab0ce6287312b94ba"),
}


def require(yes, message):
    if not yes:
        raise ValueError(message)


def validate_host_releases(releases):
    require(type(releases) is list, "Invalid Linux-only release list")
    names = {"sovereign-minimal-arm64.zip", "sovereign-full-arm64.zip",
             "SOURCE.zip", "LICENSES.zip", "SHA256SUMS", "manifest.json"}
    root = "https://github.com/anxanujz/SOVEREIGN-RUNTIME/releases/"
    tags = set()
    for release in releases:
        require(type(release) is dict and set(release) ==
                {"tag", "kind", "architecture", "android_compatible", "url", "assets"},
                "Unexpected Linux-only release fields")
        tag = release["tag"]
        require(type(tag) is str and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+-linux\.[0-9]+", tag)
                and tag not in tags, "Invalid Linux-only release tag")
        tags.add(tag)
        require(release["kind"] == "independent-linux-userspace" and release["architecture"] == "aarch64"
                and release["android_compatible"] is False and release["url"] == root + "tag/" + tag,
                "Linux host release must not claim Android install compatibility")
        require(type(release["assets"]) is dict and set(release["assets"]) == names,
                "Linux host release is missing an audited asset")
        for name, asset in release["assets"].items():
            require(type(asset) is dict and set(asset) == {"url", "size_bytes", "sha256"}
                    and asset["url"] == root + "download/" + tag + "/" + name
                    and type(asset["size_bytes"]) is int and asset["size_bytes"] > 0
                    and type(asset["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", asset["sha256"]),
                    "Invalid Linux-only release asset")


def validate(manifest):
    base_keys = {"schema_version", "proposed_application_package", "archive_references", "supported_builds"}
    require(type(manifest) is dict and set(manifest) in (base_keys, base_keys | {"linux_host_releases"}),
            "Unexpected manifest fields")
    validate_host_releases(manifest.get("linux_host_releases", []))
    require(type(manifest["schema_version"]) is int and manifest["schema_version"] == 1 and
            manifest["proposed_application_package"] == "com.anxanuj.sovereign",
            "Unexpected schema or package")
    require(manifest["supported_builds"] == [], "No installable SOVEREIGN build is approved")
    refs = manifest["archive_references"]
    require(type(refs) is list and len(refs) == len(IDENTITIES), "Missing or extra archive reference")
    seen = set()
    for ref in refs:
        require(type(ref) is dict and set(ref) == {"id", "publisher", "reference_source_commit", "archive_release_tag_commit", "corresponding_source_complete", "asset", "mirror", "install"},
                "Unexpected reference fields")
        identity = ref["id"]
        require(type(identity) is str and identity in IDENTITIES and identity not in seen,
                "Unknown or duplicate archive")
        seen.add(identity)
        publisher, source_commit, tag_commit, url, size, sha = IDENTITIES[identity]
        require(ref["publisher"] == publisher and ref["reference_source_commit"] == source_commit
                and ref["archive_release_tag_commit"] == tag_commit
                and ref["corresponding_source_complete"] is False, "Reference provenance mismatch")
        asset = ref["asset"]
        require(type(asset) is dict and set(asset) == {"file_name", "upstream_url", "size_bytes", "sha256"},
                "Unexpected asset fields")
        require(type(asset["size_bytes"]) is int and asset ==
                {"file_name": url.rsplit("/", 1)[-1], "upstream_url": url, "size_bytes": size, "sha256": sha},
                "Pinned upstream asset identity mismatch")
        require(ref["mirror"] == {"status": "blocked", "download_url": None},
                "Unmodified mirror not cleared for redistribution")
        install = ref["install"]
        require(type(install) is dict and install == {"status": "unsupported", "download_url": None, "device_verified": False}
                and install["device_verified"] is False, "Reference archives cannot be served to the Android installer")
    return refs


def verify_file(path, size, sha):
    with path.open("rb") as f:
        require(path.stat().st_size == size, "Wrong compressed archive size")
        require(hashlib.file_digest(f, "sha256").hexdigest() == sha, "Archive digest mismatch")


def main():
    base = Path(__file__).resolve().parent.parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, default=base / "runtime-manifest.json")
    p.add_argument("--local-asset", nargs=2, metavar=("REFERENCE_ID", "ZIP"),
                   help="Verify an already downloaded archive without extracting or executing it")
    args = p.parse_args()
    try:
        refs = validate(json.loads(args.manifest.read_text(encoding="utf-8")))
        if args.local_asset:
            identity, file = args.local_asset
            asset = next((r["asset"] for r in refs if r["id"] == identity), None)
            require(asset is not None, "Unknown reference ID")
            verify_file(Path(file), asset["size_bytes"], asset["sha256"])
            print(f"Verified upstream bytes: {identity} (not install compatibility)")
        else:
            print("Validated two pinned upstream references; mirror and Android install both blocked")
    except (OSError, ValueError, TypeError, KeyError) as error:
        p.exit(1, f"Runtime reference check failed: {error}\n")


if __name__ == "__main__":
    main()
