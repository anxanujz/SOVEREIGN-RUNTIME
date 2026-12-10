#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build and verify deterministic, guest-only SOVEREIGN release payloads."""
import argparse
import contextlib
import hashlib
import json
import re
import shutil
import stat
import tarfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from zipfile import ZipFile, ZipInfo, ZIP_STORED, ZIP_DEFLATED

APP = "com.anxanuj.sovereign"
PROFILES = ("minimal", "full")
STAMP = (1980, 1, 1, 0, 0, 0)
VERSION = re.compile(r"v\d+\.\d+\.\d+(?:-[0-9A-Za-z]+(?:[.\-][0-9A-Za-z]+)*)?")
SNAPSHOT = re.compile(r"\d{8}T\d{6}Z")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")
PKG = re.compile(r"[a-z0-9][a-z0-9+.-]*")
TAR = "guest-rootfs.tar.gz"
NAMES = tuple(f"sovereign-{p}-arm64.zip" for p in PROFILES) + ("LICENSES.zip",)
REQUIRED = {"minimal": ("bash", "apt", "coreutils", "busybox"),
            "full": ("bash", "apt", "coreutils", "busybox", "python3", "python3-pip",
                     "nodejs", "npm", "git", "curl", "wget", "openssl", "clang", "make",
                     "cmake", "zip", "unzip", "gcc", "libc6-dev", "binutils")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def doc(data):
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode()


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1 << 20), b""):
        h.update(block)
    return h.hexdigest()


def file_digest(path):
    with path.open("rb") as handle:
        return digest(handle)


def entry(name, compress=ZIP_STORED):
    zi = ZipInfo(name, STAMP)
    zi.create_system = 3
    zi.external_attr = (stat.S_IFREG | 0o644) << 16
    zi.compress_type = compress
    return zi


def package_rows(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        status, name, version, arch, source, source_version = line.split("\t")
        if status.strip() != "ii":
            continue
        require(PKG.fullmatch(name) and PKG.fullmatch(source) and version and source_version,
                f"Unexpected package metadata: {name}")
        require(arch in ("arm64", "all"), f"Unexpected package architecture: {name}: {arch}")
        rows.append(dict(name=name, version=version, architecture=arch,
                         source_package=source, source_version=source_version))
    return sorted(rows, key=lambda x: (x["name"], x["architecture"]))


def copyright_files(archive, profile, root, rows):
    missing = []
    for pkg in rows:
        name = pkg["name"]
        p = (root / "usr/share/doc" / name / "copyright").resolve()
        if p.is_relative_to(root) and p.is_file():
            archive.writestr(entry(f"{profile}/copyright/{name}.txt", ZIP_DEFLATED), p.read_bytes())
        else:
            missing.append(name)
    common = root / "usr/share/common-licenses"
    for p in sorted(common.glob("*")):
        resolved = p.resolve()
        if resolved.is_relative_to(root) and resolved.is_file():
            archive.writestr(entry(f"{profile}/common/{p.name}", ZIP_DEFLATED), resolved.read_bytes())
    return missing


def write_sums(out):
    names = NAMES + ("manifest.json",)
    data = "".join(f"{file_digest(out / name)}  {name}\n" for name in names)
    (out / "SHA256SUMS").write_text(data, encoding="ascii")


def build(version, snapshot, work, out):
    require(VERSION.fullmatch(version) and SNAPSHOT.fullmatch(snapshot), "Bad version or snapshot")
    out.mkdir(parents=True, exist_ok=False)
    manifest = dict(schema_version=1, runtime_version=version, architecture="aarch64",
                    proposed_application_package=APP, compatible_application_package=None,
                    android_compatibility={"status": "not_device_verified", "minimum_api": None},
                    candidate_format="debian-arm64-guest-rootfs", publication_status="build_only",
                    source_archive_snapshot=snapshot,
                    installation_requirements=["APK-bundled compatible ARM64 guest VM and guest kernel",
                                               "Authenticated integrator and device validation",
                                               "Never extract or execute guest files as Android app code"],
                    artifacts={})
    with ZipFile(out / "LICENSES.zip", "x", allowZip64=True) as licenses:
        lic_index = {}
        for profile in PROFILES:
            rows = package_rows(work / f"{profile}.tsv")
            require(set(REQUIRED[profile]) <= {x["name"] for x in rows}, f"Missing required packages: {profile}")
            lic_index[profile] = dict(packages=rows, missing_copyright_notices=copyright_files(
                licenses, profile, (work / profile).resolve(), rows))
            archive_name = f"sovereign-{profile}-arm64.zip"
            path = out / archive_name
            with ZipFile(path, "x", allowZip64=True) as z:
                z.writestr(entry("PROFILE.json"), doc({"profile": profile, "architecture": "aarch64",
                                                     "format": "debian-arm64-guest-rootfs"}))
                with (work / f"{profile}-rootfs.tar.gz").open("rb") as src, \
                        z.open(entry(TAR), "w", force_zip64=True) as dest:
                    shutil.copyfileobj(src, dest, length=1 << 20)
            manifest["artifacts"][archive_name] = dict(size_bytes=path.stat().st_size, sha256=file_digest(path),
                                                       download_url=None, included_packages=rows)
        licenses.writestr(entry("PACKAGE-NOTICES.json"), doc(lic_index))
        licenses.writestr(entry("NOTICE.txt"),
                          b"Debian package copyright notices only. Not corresponding source. "
                          b"Redistribution requires a separately reviewed compliance assessment.\n")
    licenses_path = out / "LICENSES.zip"
    manifest["artifacts"]["LICENSES.zip"] = dict(size_bytes=licenses_path.stat().st_size,
                                                sha256=file_digest(licenses_path), download_url=None)
    (out / "manifest.json").write_bytes(doc(manifest))
    write_sums(out)


def verify_tar(stream):
    names = set()
    bash = False
    with tarfile.open(fileobj=stream, mode="r|gz") as tar:
        for member in tar:
            p = PurePosixPath(member.name)
            require(not p.is_absolute() and ".." not in p.parts and "\\" not in member.name,
                    f"Unsafe guest member name: {member.name}")
            require(p not in names, f"Duplicate guest member name: {p}")
            names.add(p)
            if member.islnk():
                q = PurePosixPath(member.linkname)
                require(not q.is_absolute() and ".." not in q.parts and "\\" not in member.linkname,
                        f"Unsafe hardlink: {member.linkname}")
            require(member.isfile() or member.isdir() or member.issym() or member.islnk(),
                    f"Unallowed tar member type: {member.name}")
            if str(p) == "usr/bin/bash" and member.isfile():
                with contextlib.closing(tar.extractfile(member)) as handle:
                    e = handle.read(20)
                bash = (len(e) == 20 and e[:6] == b"\x7fELF\x02\x01" and int.from_bytes(e[18:20], "little") == 183)
        require(bash, "Guest /usr/bin/bash is not little-endian ELF64 AArch64")


def verify(out, audit_guest=True):
    manifest = json.loads((out / "manifest.json").read_bytes())
    require(manifest["architecture"] == "aarch64" and VERSION.fullmatch(manifest["runtime_version"]),
            "Invalid manifest identity")
    require(manifest["proposed_application_package"] == APP, "Unexpected app identity")
    require(set(manifest["artifacts"]) == set(NAMES), "Unexpected artifacts")
    expected_sums = "".join(f"{file_digest(out / name)}  {name}\n"
                            for name in NAMES + ("manifest.json",))
    require((out / "SHA256SUMS").read_text(encoding="ascii") == expected_sums, "SHA256SUMS mismatch")
    for name, data in manifest["artifacts"].items():
        path = out / name
        require(data["sha256"] == file_digest(path) and data["size_bytes"] == path.stat().st_size,
                f"Manifest size/digest mismatch for {name}")
        with ZipFile(path) as z:
            if name != "LICENSES.zip":
                require(z.namelist() == ["PROFILE.json", TAR], f"Unexpected zip entries in {name}")
                profile = "minimal" if name == NAMES[0] else "full"
                require(json.loads(z.read("PROFILE.json")) == {"profile": profile, "architecture": "aarch64",
                    "format": "debian-arm64-guest-rootfs"}, "Zip profile and filename disagree")
                require(set(REQUIRED[profile]) <= {p["name"] for p in data["included_packages"]},
                        f"Missing required packages in manifest: {profile}")
                if audit_guest:
                    with z.open(TAR) as stream:
                        verify_tar(stream)
            else:
                idx = json.loads(z.read("PACKAGE-NOTICES.json"))
                for profile in PROFILES:
                    records = manifest["artifacts"][f"sovereign-{profile}-arm64.zip"]["included_packages"]
                    require(idx[profile]["packages"] == records, f"Incorrect notice inventory: {profile}")
                require(z.testzip() is None, "License ZIP failed CRC")
    return manifest


def secure_url(link):
    u = urlsplit(link)
    return u.scheme == "https" and u.hostname and not u.username and not u.password


def authorize(out, review_path, repository, version):
    manifest = verify(out)
    review = json.loads(review_path.read_bytes())
    require(REPO.fullmatch(repository) and VERSION.fullmatch(version) and
            version == manifest["runtime_version"] and version == review["version"], "Release target mismatch")
    require(manifest["publication_status"] == "build_only", "Expected a build-only candidate")
    require(review["artifacts_sha256"] == {k: v["sha256"] for k, v in manifest["artifacts"].items()},
            "Review does not cover these exact artifacts")
    require(review["redistribution_confirmed"] is True and secure_url(review["corresponding_source_url"])
            and secure_url(review["redistribution_evidence_url"]), "Corresponding source / license review missing")
    require(review["physical_device_passed"] is True and secure_url(review["device_evidence_url"])
            and review["application_package"] == APP and review["min_android_api"] >= 34,
            "Physical-device and app compatibility review missing")
    manifest["compatible_application_package"] = APP
    manifest["android_compatibility"] = {"status": "device_verified",
                                            "minimum_api": review["min_android_api"],
                                            "test_evidence_url": review["device_evidence_url"]}
    manifest["publication_status"] = "release_ready"
    manifest["corresponding_source_url"] = review["corresponding_source_url"]
    manifest["redistribution_evidence_url"] = review["redistribution_evidence_url"]
    prefix = f"https://github.com/{repository}/releases/download/{version}/"
    for name, data in manifest["artifacts"].items():
        data["download_url"] = prefix + name
    (out / "manifest.json").write_bytes(doc(manifest))
    write_sums(out)
    verify(out, audit_guest=False)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="action", required=True)
    b = sub.add_parser("build")
    b.add_argument("version")
    b.add_argument("snapshot")
    b.add_argument("work", type=Path)
    b.add_argument("out", type=Path)
    v = sub.add_parser("verify")
    v.add_argument("out", type=Path)
    a = sub.add_parser("authorize-release")
    a.add_argument("out", type=Path)
    a.add_argument("review", type=Path)
    a.add_argument("repository")
    a.add_argument("version")
    args = p.parse_args()
    if args.action == "build":
        build(args.version, args.snapshot, args.work, args.out)
    elif args.action == "authorize-release":
        authorize(args.out, args.review, args.repository, args.version)
    else:
        verify(args.out)


if __name__ == "__main__":
    main()
