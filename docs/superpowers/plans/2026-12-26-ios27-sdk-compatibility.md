# iOS 27 SDK Compatibility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make both GitHub Actions IPA workflows compile the existing iOS 27 VM-statistics assertions without modifying source during a workflow run.

**Architecture:** Add the compatibility typedef and count override directly in `sources/krw/krw.m`, guarded for SDKs older than iOS 27. Remove the fallback workflow's temporary source rewrite so both paths compile the same source.

**Tech Stack:** Objective-C preprocessor, Python standard-library audits, GitHub Actions, Xcode.

**Spec:** `docs/superpowers/specs/2026-12-26-ios27-sdk-compatibility-design.md`

## Global Constraints

- Apply the shim only when `__IPHONE_OS_VERSION_MAX_ALLOWED` is defined and less than `270000`.
- Preserve the existing `0x1a0` byte and `0x68` word assertions.
- Do not change runtime behavior, profile data, carrier files, or capability checks.

## Review Focus

- Old SDKs must use a 104-word (`0x68`) opaque result buffer of `0x1a0` bytes; assert both values in the source audit.
- iOS 27-or-newer SDKs must not receive the old-SDK type override; pin the preprocessor guard in the source audit.
- The fallback workflow must no longer mutate `krw.m`; assert the temporary-rewrite step is absent.
- `HOST_EXTMOD_INFO64_COUNT` must remain unchanged; keep the existing assertion and static audit.
- Both primary and fallback workflows must still run carrier verification and archive successfully; confirm in GitHub Actions.

---

### Task 1: Share the guarded SDK compatibility shim

**Files:**
- Modify: `sources/krw/krw.m`
- Modify: `.github/workflows/build-ipa-fallback.yml`
- Modify: `tests/audit_static.py`
- Modify: `tests/audit_build_workflow.py`

**Interfaces:**
- Consumes: the currently failing `vm_statistics64_data_t` and `HOST_VM_INFO64_COUNT` static assertions.
- Produces: a guarded `TerminusVMStats27` type with 104 `uint32_t` words, used only when the compile-time SDK maximum is less than `270000`.

- [ ] **Step 1: Add failing static regression checks**

Assert that `krw.m` has the `< 270000` guard, the 104-word typedef, the `HOST_VM_INFO64_COUNT` override, and the original size/count assertions. Assert that the fallback workflow no longer contains the temporary Python source rewrite.

- [ ] **Step 2: Run the static checks to verify they fail**

Run: `python tests/audit_static.py`
Expected: FAIL because the guarded source shim is not yet in `krw.m`.

Run: `python tests/audit_build_workflow.py`
Expected: FAIL because the fallback workflow still contains the source rewrite.

- [ ] **Step 3: Move the compatibility shim into `krw.m`**

Add the tested compatibility block before the existing assertions. Preserve the existing assertion messages and `HOST_EXTMOD_INFO64_COUNT` assertion.

- [ ] **Step 4: Remove fallback workflow source mutation**

Delete the `Use verified iOS 27 VM statistics buffer size with Xcode 26` step; keep the Xcode build, packaging, and carrier audit steps unchanged.

- [ ] **Step 5: Run local verification**

Run: `python -m unittest discover -s tests -p 'test_*.py' -v`
Expected: all tests PASS.

Run: `python tests/audit_static.py`
Expected: `PASS`.

Run: `python tests/audit_build_workflow.py`
Expected: all workflow tests PASS.

- [ ] **Step 6: Commit and push, then verify both workflows**

Push the focused compatibility change to `gh-actions`. Confirm the primary `Build Terminus` workflow and a manual `Build Terminus IPA fallback` run succeed; verify the fallback IPA carrier audit passes.
