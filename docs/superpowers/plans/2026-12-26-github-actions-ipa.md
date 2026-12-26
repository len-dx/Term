# GitHub Actions IPA Build Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and upload an unsigned Terminus IPA from GitHub Actions on manual runs and `gh-actions` pushes.

**Architecture:** A checked-in `build.sh` archives the existing Xcode app with signing disabled and packages its `.app` into `build/Terminus.ipa`. A GitHub Actions workflow runs the script and uploads the IPA.

**Tech Stack:** Xcode command-line tools, Bash, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-26-github-actions-ipa-design.md`

## Global Constraints
- Output path: `build/Terminus.ipa`.
- Workflow name: `Build Terminus`.
- Artifact name: `IPA Download`.
- Triggers: `workflow_dispatch` and pushes to `gh-actions`.
- Build unsigned; no Apple signing secrets.
- Use a currently supported macOS runner label.

## Review Focus
- Xcode archive fails: the build script must fail immediately and not produce a misleading IPA.
- App bundle path changes: packaging must use the archive’s application product.
- Existing `build/` contents: output creation must avoid packaging stale app contents.
- Missing macOS/Xcode environment: the script should report its platform prerequisite rather than emit a partial artifact.
- Workflow artifact path mismatch: validate the artifact path is exactly `build/Terminus.ipa`.

---

### Task 1: Add the unsigned IPA build script and workflow

**Files:**
- Create: `build.sh`
- Create: `.github/workflows/build.yml`

**Interfaces:**
- `build.sh` consumes the existing `Terminus.xcodeproj` and app scheme.
- `build.sh` produces `build/Terminus.ipa`.
- The workflow invokes `./build.sh` and uploads `build/Terminus.ipa` as `IPA Download`.

- [ ] Inspect available schemes from the Xcode project and confirm the app target/scheme name is `Terminus`.
- [ ] Add `build.sh`: fail on command errors, build/archive for iOS with code signing disabled, then package the archived `.app` under `Payload/` as `build/Terminus.ipa`.
- [ ] Add `.github/workflows/build.yml` with the exact workflow name, triggers, a current macOS runner, checkout, `./build.sh`, and artifact upload.
- [ ] Validate shell syntax and workflow structure; confirm the uploaded artifact path matches the script output.

### Task 2: Connect and push the source branch

**Files:**
- Repository metadata and the two build files from Task 1.

**Interfaces:**
- Push branch: `gh-actions`.
- Remote: `https://github.com/len-dx/Term`.

- [ ] Check remote repository refs and current contents before adding a remote or initializing history.
- [ ] Preserve the existing source tree and any destination history; do not force-push or overwrite a non-empty remote.
- [ ] Commit only the requested source and build changes, then push `gh-actions` if GitHub authentication and repository access are available.
- [ ] Report the push outcome and the Actions run location/status without claiming a remote build succeeded unless GitHub confirms it.
