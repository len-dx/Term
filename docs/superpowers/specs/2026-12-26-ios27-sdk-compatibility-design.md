# iOS 27 SDK Compatibility Design

## Intent
Make both the automatic `Build Terminus` workflow and the fallback IPA workflow compile the existing iOS 27 VM-statistics buffer checks without workflow-specific source rewriting.

## Root cause
The primary workflow uses Xcode 16.4 headers whose `vm_statistics64_data_t` is 416 bytes and whose `HOST_VM_INFO64_COUNT` differs from the iOS 27 kernel ABI expected by the existing static assertions. The fallback build succeeds after temporarily substituting an opaque 104-word buffer type when compiling against an SDK older than iOS 27.

## Goals and constraints
- Move the already-tested compatibility shim into `sources/krw/krw.m`.
- Apply it only when `__IPHONE_OS_VERSION_MAX_ALLOWED` is defined and less than `270000`.
- Preserve the existing `0x1a0` byte and `0x68` word assertions.
- Remove the fallback workflow's temporary source mutation so both workflows compile the same source.
- Do not change runtime behavior, profile data, carrier files, or capability checks.

## Approaches
- **Chosen:** Add a preprocessor-guarded compatibility typedef and count override in `krw.m`. This addresses the root cause once and lets older and newer SDK builds select the appropriate definition.
- **Alternative:** Make the primary workflow reuse the fallback build path. This avoids touching source but adds reusable-workflow wiring and artifact-name considerations.

## Verification
Run the local Python tests and static audits, then run both GitHub Actions paths: the push-triggered primary workflow and the fallback workflow. Confirm both archive successfully and the fallback IPA audit still passes.

## Non-goals
Do not change the VM-statistics logic or claim the source shim establishes device-level ABI correctness beyond the existing iOS 27 target contract.
