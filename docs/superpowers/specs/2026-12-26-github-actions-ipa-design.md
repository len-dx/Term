# GitHub Actions IPA Build Design

## Intent
Build Terminus in GitHub Actions and make an IPA artifact available from manual runs and pushes to `gh-actions`.

## Goals and constraints
- Add `build.sh` and `.github/workflows/build.yml`.
- Produce the unsigned IPA at `build/Terminus.ipa`.
- Name the workflow `Build Terminus` and artifact `IPA Download`.
- Use `workflow_dispatch` and pushes to `gh-actions`.
- Use a currently supported macOS runner instead of the requested legacy `macos-12` label.
- No signing credentials are available; the output is unsigned.
- Keep all unrelated project files unchanged.

## Approaches
- **Chosen:** Have `build.sh` archive the existing Xcode project with signing disabled, then package the `.app` into an IPA. The workflow invokes the script and uploads that file. This retains the requested simple workflow shape and keeps build logic locally runnable.
- **Alternative:** Put all `xcodebuild` and packaging commands directly in YAML. This duplicates the build logic outside the repository and does not provide the requested `./build.sh` entry point.
- **Alternative:** Sign and export through Xcode. This requires Apple certificates/profiles and secrets not currently supplied.

## Design calls
Use the existing `Terminus.xcodeproj` and app scheme. Package the archived app under `Payload/` and create `build/Terminus.ipa`. Trigger only on manual dispatch and pushes to `gh-actions`. Before push, initialize/connect the source folder to the requested GitHub repository and preserve any existing remote content by checking it first.

## Non-goals
No signing setup, release publishing, app changes, or changes to supported device/build behavior.
