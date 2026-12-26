# S10 Carrier Integration Design

## Intent
Bundle the exact S10 read and zero ANE carriers for the existing `iPhone18,4` profile so the built IPA contains the files that profile requests.

## Goals and constraints
- Use only `read_s10_template.hwx` and `zero_s10_template.hwx` from the supplied OffsetFinder2 archive.
- Preserve the profile's expected SHA-256 values; do not generate or substitute carrier binaries.
- Add both files to the Xcode app resources and make the IPA workflow verify their presence and hashes.
- Keep the requested scope to carrier integration and packaging verification.

## Approaches
- **Chosen:** Copy the supplied prebuilt carriers, verify hashes against the profile, register them in the Xcode project, and check the packaged IPA. The archive's hashes already match the profile exactly.
- **Alternative:** Regenerate carriers from seed models with Apple's ANECompiler. This is unnecessary for these exact matching files and cannot run in the current Windows workspace.

## Design calls
Use the existing profile names `read_s10_template` and `zero_s10_template` and the existing app resource bundle path. Validate both the workspace files and the final IPA resource entries against the profile hashes.

## Non-goals
Do not alter profile values, claim the carriers are hardware-validated, or add a new carrier-generation pipeline.
