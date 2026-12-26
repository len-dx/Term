#!/usr/bin/env python3
"""Tests for auditing S10 carrier resources and packaged IPA contents."""

import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import audit_s10_carriers


class S10CarrierAuditTests(unittest.TestCase):
    def test_accepts_the_exact_workspace_carriers(self):
        self.assertEqual(audit_s10_carriers.audit_resources(ROOT / "resources"), [])

    def test_rejects_a_modified_workspace_carrier(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            resources = Path(temp_dir)
            shutil.copy(ROOT / "resources" / "read_s10_template.hwx", resources)
            shutil.copy(ROOT / "resources" / "zero_s10_template.hwx", resources)
            path = resources / "read_s10_template.hwx"
            data = bytearray(path.read_bytes())
            data[0] ^= 0xFF
            path.write_bytes(data)

            issues = audit_s10_carriers.audit_resources(resources)
            self.assertTrue(any("read_s10_template.hwx" in issue for issue in issues))

    def test_rejects_a_missing_workspace_carrier(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            resources = Path(temp_dir)
            shutil.copy(ROOT / "resources" / "read_s10_template.hwx", resources)

            issues = audit_s10_carriers.audit_resources(resources)
            self.assertTrue(any("zero_s10_template.hwx" in issue for issue in issues))

    def test_accepts_carriers_in_the_ipa(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ipa_path = Path(temp_dir) / "app.ipa"
            with zipfile.ZipFile(ipa_path, "w") as archive:
                for name in (
                    "read_s10_template.hwx",
                    "zero_s10_template.hwx",
                ):
                    archive.write(ROOT / "resources" / name, f"Payload/Terminus.app/{name}")

            self.assertEqual(audit_s10_carriers.audit_ipa(ipa_path), [])

    def test_rejects_a_wrong_or_missing_ipa_carrier(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ipa_path = Path(temp_dir) / "app.ipa"
            bad_read = bytearray((ROOT / "resources" / "read_s10_template.hwx").read_bytes())
            bad_read[0] ^= 0xFF
            with zipfile.ZipFile(ipa_path, "w") as archive:
                archive.writestr("Payload/Terminus.app/read_s10_template.hwx", bad_read)

            issues = audit_s10_carriers.audit_ipa(ipa_path)
            self.assertTrue(any("read_s10_template.hwx" in issue for issue in issues))
            self.assertTrue(any("zero_s10_template.hwx" in issue for issue in issues))

    def test_rejects_duplicate_ipa_carrier_entries(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ipa_path = Path(temp_dir) / "app.ipa"
            carrier = ROOT / "resources" / "read_s10_template.hwx"
            with zipfile.ZipFile(ipa_path, "w") as archive:
                archive.write(carrier, "Payload/Terminus.app/read_s10_template.hwx")
                archive.write(carrier, "Payload/Other.app/read_s10_template.hwx")
                archive.write(
                    ROOT / "resources" / "zero_s10_template.hwx",
                    "Payload/Terminus.app/zero_s10_template.hwx",
                )

            issues = audit_s10_carriers.audit_ipa(ipa_path)
            self.assertTrue(any("duplicate" in issue.lower() for issue in issues))

    def test_rejects_a_valid_carrier_outside_the_app_bundle(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ipa_path = Path(temp_dir) / "app.ipa"
            with zipfile.ZipFile(ipa_path, "w") as archive:
                archive.write(
                    ROOT / "resources" / "read_s10_template.hwx",
                    "Payload/Other/read_s10_template.hwx",
                )
                archive.write(
                    ROOT / "resources" / "zero_s10_template.hwx",
                    "Payload/Terminus.app/zero_s10_template.hwx",
                )

            issues = audit_s10_carriers.audit_ipa(ipa_path)
            self.assertTrue(any("read_s10_template.hwx" in issue for issue in issues))
            self.assertTrue(any("app bundle" in issue.lower() for issue in issues))


if __name__ == "__main__":
    unittest.main()
