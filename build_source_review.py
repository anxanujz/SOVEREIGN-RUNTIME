#!/usr/bin/env python3
"""Reproducible reviewed source export. No builds or executable assets."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

BASE = "bcc202cbfc27783c9ced19b54a29bf082420aa82"
POLICY = {
    ".github/": "do not ship upstream repository workflows or publication metadata",
    "docs/upstream-workflows/": "do not ship inactive copies of upstream workflow recipes",
    "docs/readme/": "upstream brand assets and screenshots",
    "docs/resources/": "screenshots and other presentation assets not cleared for this fork",
    "app/src/abi/": "upstream prebuilt ABI assets not cleared for redistribution",
    "scripts/x86_64-glibc/": "architecture-specific compatibility layer outside this review scope",
}
FILES = {
    "app/src/main/assets/eruda/eruda.js": "minified prebuilt bundle; retain MIT notice and source link",
    "gradle/wrapper/gradle-wrapper.jar": "prebuilt object; upstream Gradle distribution pin is retained",
    "agy_ide_bridge/pkg/security/security.go": "contains proprietary AGY binary modification implementation",
    "agy_ide_bridge/pkg/security/patch_test.go": "implements/tests excluded binary modification",
    "agy_ide_bridge/pkg/security/mmap_other.go": "helper used by excluded binary modification",
    "agy_ide_bridge/pkg/security/mmap_unix.go": "helper used by excluded binary modification",
}
BIN_SUFFIXES = {".png", ".webp", ".jpg", ".jpeg", ".gif", ".ico", ".apk", ".aab", ".jar", ".so", ".o",
                ".a", ".xz", ".gz", ".zip", ".7z", ".dex", ".wasm", ".woff", ".woff2", ".ttf", ".otf"}
PRIVATE = re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
PLACEHOLDER_FILES = {
    "app/src/main/java/ai/antigem/ui/settings/ServersSettingsScreen.kt",
    "docs/remote-server.md",
    "user_docs/12-server-mode-and-remote-access.md",
}
KEY_BLOCK = re.compile(rb"(?m)^\s*-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----\s*$")
ALLOWED_CAS = {
    "app/src/main/res/raw/isrg_root_x1.pem",
    "app/src/main/res/raw/isrg_root_x2.pem",
}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def zip_put(z, path, contents):
    p = PurePosixPath(path)
    if p.is_absolute() or p.as_posix() != path or ".." in p.parts:
        raise ValueError(f"Unsafe archive path: {path}")
    item = ZipInfo(path, (2026, 12, 10, 0, 0, 0))
    item.create_system = 3
    item.external_attr = 0o100644 << 16
    z.writestr(item, contents, compress_type=ZIP_DEFLATED, compresslevel=9)


def export(repo, ref, output):
    ref = git(repo, "rev-parse", "--verify", ref + "^{commit}").decode().strip()
    subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", BASE, ref], check=True)
    tree = git(repo, "rev-parse", ref + "^{tree}").decode().strip()
    root = git(repo, "ls-tree", "-r", "-z", ref)
    submodules = {}
    for raw in filter(None, root.split(b"\0")):
        prefix, name = raw.split(b"\t", 1)
        mode, _, object_id = prefix.decode().split()
        if mode == "160000":
            submodules[name.decode()] = object_id
    stored, omitted = {}, dict.fromkeys(submodules, "upstream submodule: pinned but not vendored")
    with tarfile.open(fileobj=io.BytesIO(git(repo, "archive", "--format=tar", ref))) as src:
        for item in src:
            if item.isdir():
                continue
            name = item.name
            reason = FILES.get(name) or next((v for k, v in POLICY.items() if name.startswith(k)), None)
            suffix = PurePosixPath(name).suffix.lower()
            if not reason and (not item.isfile() or suffix in BIN_SUFFIXES):
                reason = "non-source or prebuilt/graphical payload"
            if reason:
                omitted[name] = reason
                continue
            data = src.extractfile(item).read()
            if b"\0" in data or KEY_BLOCK.search(data) or (PRIVATE.search(data) and name not in PLACEHOLDER_FILES):
                raise ValueError(f"Unexpected binary or private-key marker: {name}")
            data.decode("utf-8", errors="strict")
            if suffix == ".pem" and (name not in ALLOWED_CAS or b"-----BEGIN CERTIFICATE-----" not in data):
                raise ValueError(f"Unexpected PEM: {name}")
            stored[name] = data
    assert "LICENSE" in stored and "settings.gradle.kts" in stored
    assert b"source-only. Android builds and packaging are disabled." in stored["settings.gradle.kts"]
    assert not set(stored).intersection(FILES) and not any(x.startswith(".github/workflows/") for x in stored)
    assert stored["LICENSE"] == git(repo, "show", BASE + ":LICENSE")
    metadata = {"kind":"reviewed-source-export-not-an-app-build", "upstream_commit":BASE,
                "fork_git_tree":tree,"files":len(stored),"submodules":submodules,
                "omissions":dict(sorted(omitted.items())),
                "sha256":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(stored.items())}}
    with ZipFile(output, "w") as zip:
        for path, data in sorted(stored.items()):
            zip_put(zip, path, data)
        zip_put(zip, "SOVEREIGN-SOURCE-REVIEW.json", (json.dumps(metadata, indent=2) + "\n").encode())
    with ZipFile(output) as zip:
        assert zip.testzip() is None
        assert all(hashlib.sha256(zip.read(k)).hexdigest() == value for k,value in metadata["sha256"].items())
    print(f"{len(stored)} source/text files exported; {len(omitted)} explicit omissions; head {ref}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_git_checkout", type=Path)
    parser.add_argument("commit_or_ref")
    parser.add_argument("output_zip", type=Path)
    args = parser.parse_args()
    export(args.source_git_checkout, args.commit_or_ref, args.output_zip)
