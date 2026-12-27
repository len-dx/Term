#!/usr/bin/env python3
"""Static checks for the GitHub Actions IPA build."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BuildWorkflowAudit(unittest.TestCase):
    def test_build_workflow_has_expected_triggers_and_artifact(self):
        workflow = (ROOT / ".github" / "workflows" / "build.yml").read_text()

        self.assertIn("name: Build Terminus", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn('branches: [ "gh-actions" ]', workflow)
        self.assertIn("runs-on: macos-15-intel", workflow)
        self.assertIn("run: ./build.sh", workflow)
        self.assertIn("name: IPA Download", workflow)
        self.assertIn("path: build/Terminus.ipa", workflow)

    def test_build_script_packages_an_unsigned_terminus_ipa(self):
        script = (ROOT / "build.sh").read_text()

        self.assertIn("CODE_SIGNING_ALLOWED=NO", script)
        self.assertIn("Terminus.xcodeproj", script)
        self.assertIn('IPA_PATH="$BUILD_DIR/Terminus.ipa"', script)
        self.assertIn("Payload", script)
        self.assertIn(
            'python3 "$ROOT_DIR/tests/audit_s10_carriers.py" --resources "$ROOT_DIR/resources"',
            script,
        )
        self.assertIn('--ipa "$IPA_PATH"', script)

    def test_fallback_workflow_has_intel_build_and_unsigned_artifact(self):
        workflow = (
            ROOT / ".github" / "workflows" / "build-ipa-fallback.yml"
        ).read_text()

        self.assertIn("name: Build Terminus IPA fallback", workflow)
        self.assertIn("runs-on: macos-26-intel", workflow)
        self.assertIn('branches: [main]', workflow)
        self.assertIn("name: Terminus-unsigned-IPA-fallback", workflow)
        self.assertIn("path: Terminus-unsigned.ipa", workflow)
        self.assertIn("python3 tests/audit_s10_carriers.py --resources resources", workflow)
        self.assertIn("python3 tests/audit_s10_carriers.py \\", workflow)
        self.assertIn('--ipa "$GITHUB_WORKSPACE/Terminus-unsigned.ipa"', workflow)
        self.assertNotIn(
            "Use verified iOS 27 VM statistics buffer size with Xcode 26",
            workflow,
        )
        self.assertNotIn("source.write_text(s)", workflow)

    def test_iphone_air_24a446_profile_is_present_and_closed(self):
        source = (ROOT / "sources" / "krw" / "target_profile.m").read_text()

        self.assertIn('.identifier = "iphone18,4-24A446"', source)
        self.assertIn('.machine = "iPhone18,4"', source)
        self.assertIn('.build = "24A446"', source)
        self.assertIn(".hwxCPUSubtype = 10", source)
        self.assertIn('.readTemplate = "read_template"', source)
        self.assertIn('.zeroTemplate = "zero_h18_template"', source)
        self.assertIn(
            '"40105d616b233d7cc629b5ab58f213d419ae00c2840d3d5771ce337b08cb1e24"',
            source,
        )
        self.assertIn(
            '"c12e9328a4a7a0c16a402ad9a9706ba77c3a480853ebaab8f4db116c8747b83d"',
            source,
        )
        self.assertIn("const KRWTargetProfile *KRWTargetProfileFind(", source)
        self.assertIn("NSString *KRWTargetProfileName(", source)


if __name__ == "__main__":
    unittest.main()
