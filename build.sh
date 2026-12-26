#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$ROOT_DIR/build"
ARCHIVE_PATH="$BUILD_DIR/Terminus.xcarchive"
APP_PATH="$ARCHIVE_PATH/Products/Applications/Terminus.app"
IPA_PATH="$BUILD_DIR/Terminus.ipa"

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "Error: Terminus IPA builds require macOS and Xcode." >&2
    exit 1
fi

command -v xcodebuild >/dev/null 2>&1 || {
    echo "Error: xcodebuild was not found. Install Xcode and its command-line tools." >&2
    exit 1
}

python3 "$ROOT_DIR/tests/audit_s10_carriers.py" --resources "$ROOT_DIR/resources"

rm -rf "$ARCHIVE_PATH"
rm -f "$IPA_PATH"
mkdir -p "$BUILD_DIR"

xcodebuild \
    -project "$ROOT_DIR/Terminus.xcodeproj" \
    -scheme Terminus \
    -configuration Release \
    -sdk iphoneos \
    -destination 'generic/platform=iOS' \
    -archivePath "$ARCHIVE_PATH" \
    CODE_SIGNING_ALLOWED=NO \
    archive

if [[ ! -d "$APP_PATH" ]]; then
    echo "Error: Xcode archive did not contain Terminus.app at $APP_PATH" >&2
    exit 1
fi

STAGING_DIR="$(mktemp -d "$BUILD_DIR/ipa-staging.XXXXXX")"
trap 'rm -rf "$STAGING_DIR"' EXIT
mkdir -p "$STAGING_DIR/Payload"
ditto "$APP_PATH" "$STAGING_DIR/Payload/Terminus.app"
(
    cd "$STAGING_DIR"
    /usr/bin/zip -qry "$IPA_PATH" Payload
)
python3 "$ROOT_DIR/tests/audit_s10_carriers.py" \
    --resources "$ROOT_DIR/resources" \
    --ipa "$IPA_PATH"

echo "Created unsigned IPA: $IPA_PATH"
