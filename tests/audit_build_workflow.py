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

    def test_fallback_workflow_has_intel_build_and_unsigned_artifact(self):
        workflow = (
            ROOT / ".github" / "workflows" / "build-ipa-fallback.yml"
        ).read_text()

        self.assertIn("name: Build Terminus IPA fallback", workflow)
        self.assertIn("runs-on: macos-26-intel", workflow)
        self.assertIn('branches: [main]', workflow)
        self.assertIn("Use verified iOS 27 VM statistics buffer size with Xcode 26", workflow)
        self.assertIn("name: Terminus-unsigned-IPA-fallback", workflow)
        self.assertIn("path: Terminus-unsigned.ipa", workflow)

    def test_target_profile_registry_has_closed_entries_and_lookup_definitions(self):
        source = (ROOT / "sources" / "krw" / "target_profile.m").read_text()

        self.assertNotIn('"iphone18,4-24A446"', source)
        self.assertIn("const KRWTargetProfile *KRWTargetProfileFind(", source)
        self.assertIn("NSString *KRWTargetProfileName(", source)


if __name__ == "__main__":
    unittest.main()
