# S10 Carrier Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bundle the exact S10 read and zero ANE carriers for `iPhone18,4` and verify their hashes in the final IPA.

**Architecture:** Copy the two matching binaries from the supplied OffsetFinder2 archive into the existing `resources/` directory, register them in the Xcode resource build phase, and add a Python audit that checks expected sizes and SHA-256 values in both the workspace and packaged IPA.

**Tech Stack:** Xcode project (`project.pbxproj`), Python 3 standard library, GitHub Actions, IPA/ZIP packaging.

**Spec:** `docs/superpowers/specs/2026-12-26-s10-carrier-integration-design.md`

## Global Constraints

- Use only the two supplied archive files `read_s10_template.hwx` and `zero_s10_template.hwx`.
- Preserve expected SHA-256 values: read `de8938698eaa106637d8082fb6c2e120b5ebad855eec26caf56160d721c0eb7c`; zero `28d98dcf58375515988aa6e2bc721af5a4713a29507e1abfa4ad4bdb532ad2fd`.
- Keep profile values unchanged and do not claim hardware validation.

## Review Focus

- A missing or altered source carrier must fail the audit with the resource path and expected digest.
- A correct workspace file omitted from the Xcode target must fail the IPA audit.
- A same-named but wrong IPA entry must fail by digest, not pass by filename alone.
- IPA archive layout differences must not mask a missing resource; locate entries by exact basename and require one matching resource for each name.
- The audit must be runnable locally without third-party Python packages.

---

### Task 1: Add the exact S10 carrier resources

**Files:**
- Create: `resources/read_s10_template.hwx`
- Create: `resources/zero_s10_template.hwx`
- Modify: `Terminus.xcodeproj/project.pbxproj`

**Interfaces:**
- Consumes: the two files at `OffsetFinder2-main/terminus/resources/` in the supplied archive.
- Produces: bundled resource names `read_s10_template.hwx` and `zero_s10_template.hwx`, matching the profile's resource base names.

- [ ] **Step 1: Copy the supplied binaries without transformation**

Copy the archive entries to the two exact `resources/` paths above.

- [ ] **Step 2: Verify source hashes and sizes**

Run a Python standard-library check against both files. Expected: each is 65,536 bytes; read SHA-256 is `de8938698eaa106637d8082fb6c2e120b5ebad855eec26caf56160d721c0eb7c`; zero SHA-256 is `28d98dcf58375515988aa6e2bc721af5a4713a29507e1abfa4ad4bdb532ad2fd`.

- [ ] **Step 3: Register both resources**

Add unique `PBXFileReference` and `PBXBuildFile` entries, include the references in the `resources` group, and include the build files in the Terminus `PBXResourcesBuildPhase`.

- [ ] **Step 4: Verify project references**

Run the project static audit and inspect the project file to confirm both new resources are referenced exactly once in the resource build phase.

### Task 2: Audit carrier files and packaged IPA

**Files:**
- Create: `tests/audit_s10_carriers.py`
- Create: `tests/test_s10_carrier_audit.py`
- Modify: `.github/workflows/build-ipa-fallback.yml`

**Interfaces:**
- `audit_s10_carriers.py` accepts a required resources directory and an optional IPA path; it exits nonzero on missing, duplicate, size-mismatched, or hash-mismatched resources.
- The workflow invokes the audit on repository resources and on the produced IPA.

- [ ] **Step 1: Add audit tests**

Add standard-library `unittest` cases for valid resources, modified bytes, missing resources, missing IPA entries, and wrong-digest IPA entries. Use temporary directories and ZIP archives.

- [ ] **Step 2: Run tests to confirm the new audit is not yet implemented**

Run: `python -m unittest discover -s tests -p test_s10_carrier_audit.py -v`
Expected: FAIL because the audit module or requested checks are not present yet.

- [ ] **Step 3: Implement the audit**

Implement resource and IPA checks using `hashlib`, `pathlib`, `zipfile`, and `argparse`; pin the exact names, sizes, and hashes listed in Global Constraints.

- [ ] **Step 4: Run audit tests and resource audit**

Run: `python -m unittest discover -s tests -p test_s10_carrier_audit.py -v`
Expected: all tests PASS.

Run: `python tests/audit_s10_carriers.py --resources resources`
Expected: both resources PASS with expected size and digest.

- [ ] **Step 5: Add workflow verification**

Call the resource-only audit before `xcodebuild`. After packaging, call the audit with the IPA path before upload.

- [ ] **Step 6: Run existing static checks**

Run: `python tests/audit_static.py`
Expected: PASS.
