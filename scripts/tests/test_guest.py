# SPDX-License-Identifier: MIT
import importlib.util
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("package_guest", Path(__file__).parents[1] / "package_guest.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class GuestPackaging(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.work = self.dir / "staging"
        self.work.mkdir()
        for profile in mod.PROFILES:
            packages = mod.REQUIRED[profile]
            (self.work / f"{profile}.tsv").write_text(
                "".join(f"ii \t{name}\t1\tarm64\t{name}\t1\n" for name in packages))
            notices = self.work / profile / "usr/share/doc/bash"
            notices.mkdir(parents=True)
            (notices / "copyright").write_text("Fixture only")
            fake_elf = bytearray(b"\x7fELF\x02\x01" + b"\0" * 14)
            fake_elf[18] = 183  # Header only. Fixture, not an executable or a build artifact.
            with tarfile.open(self.work / f"{profile}-rootfs.tar.gz", "w:gz") as tar:
                info = tarfile.TarInfo("./usr/bin/bash")
                info.size = len(fake_elf)
                tar.addfile(info, io.BytesIO(fake_elf))

    def candidate(self, name="a"):
        out = self.dir / name
        mod.build("v0.1.0-dev.1", "20261208T000000Z", self.work, out)
        return out

    def test_deterministic_build_only(self):
        a, b = self.candidate(), self.candidate("b")
        self.assertEqual((a / "SHA256SUMS").read_bytes(), (b / "SHA256SUMS").read_bytes())
        m = mod.verify(a)
        self.assertIsNone(m["compatible_application_package"])
        self.assertIsNone(m["artifacts"][mod.NAMES[0]]["download_url"])

    def test_tampering_detected(self):
        out = self.candidate()
        p = out / mod.NAMES[0]
        with p.open("ab") as stream:
            stream.write(b"tampered")
        with self.assertRaisesRegex(ValueError, "SHA256SUMS mismatch"):
            mod.verify(out)

    def test_wrong_guest_elf_rejected(self):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode="w:gz") as tar:
            fake = b"\x7fELF\x02\x01" + b"\0" * 12 + b">\x00"
            info = tarfile.TarInfo("usr/bin/bash")
            info.size = len(fake)
            tar.addfile(info, io.BytesIO(fake))
        out.seek(0)
        with self.assertRaisesRegex(ValueError, "not little-endian ELF64 AArch64"):
            mod.verify_tar(out)

    def test_unsafe_guest_tar_rejected(self):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode="w:gz") as tar:
            tar.addfile(tarfile.TarInfo("../escape"))
        out.seek(0)
        with self.assertRaisesRegex(ValueError, "Unsafe guest member"):
            mod.verify_tar(out)

    def test_release_requires_exact_review(self):
        out = self.candidate()
        review = self.dir / "review.json"
        review.write_text(json.dumps({"version": "v0.1.0-dev.1", "artifacts_sha256": {}}))
        with self.assertRaisesRegex(ValueError, "exact artifacts"):
            mod.authorize(out, review, "org/sovereign", "v0.1.0-dev.1")

    def test_release_still_blocks_without_physical_device(self):
        out = self.candidate()
        review = self.dir / "review.json"
        m = mod.verify(out)
        review.write_text(json.dumps({"version": m["runtime_version"],
            "artifacts_sha256": {k: v["sha256"] for k, v in m["artifacts"].items()},
            "redistribution_confirmed": True, "corresponding_source_url": "https://example.test/src",
            "redistribution_evidence_url": "https://example.test/legal",
            "physical_device_passed": False}))
        with self.assertRaisesRegex(ValueError, "Physical-device"):
            mod.authorize(out, review, "org/sovereign", m["runtime_version"])
