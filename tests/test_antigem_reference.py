# SPDX-License-Identifier: MIT
import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_antigem_reference", ROOT / "scripts/verify_antigem_reference.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class AntiGemReferenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "runtime-manifest.json").read_text())
        self.full = self.manifest["archive_references"][0]

    def test_reference_is_valid(self):
        self.assertEqual(len(mod.validate(self.manifest)), 2)

    def test_rejects_unpinned_bytes(self):
        self.full["asset"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            mod.validate(self.manifest)

    def test_rejects_mirror_url(self):
        self.full["mirror"]["download_url"] = self.full["asset"]["upstream_url"]
        with self.assertRaisesRegex(ValueError, "not cleared"):
            mod.validate(self.manifest)

    def test_rejects_false_device_claim(self):
        self.full["install"]["device_verified"] = True
        with self.assertRaisesRegex(ValueError, "Android installer"):
            mod.validate(self.manifest)

    def test_rejects_supported_install(self):
        self.manifest["supported_builds"] = [{"url": self.full["asset"]["upstream_url"]}]
        with self.assertRaisesRegex(ValueError, "No installable"):
            mod.validate(self.manifest)

    def test_rejects_duplicate_identity(self):
        self.manifest["archive_references"][1] = copy.deepcopy(self.full)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            mod.validate(self.manifest)

    def test_checks_fixture_size_and_digest(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "fixture"
            p.write_bytes(b"fixture")
            mod.verify_file(p, 7, hashlib.sha256(b"fixture").hexdigest())
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                mod.verify_file(p, 7, "0" * 64)
            with self.assertRaisesRegex(ValueError, "archive size"):
                mod.verify_file(p, 8, "0" * 64)


if __name__ == "__main__":
    unittest.main()
