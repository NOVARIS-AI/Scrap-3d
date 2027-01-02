#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <apk-path> <expected-application-id>" >&2
  exit 2
fi

APK="$1"
EXPECTED_ID="$2"
BUILD_TOOLS_VERSION="${ANDROID_BUILD_TOOLS_VERSION:-35.0.0}"
SDK_ROOT="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/usr/local/lib/android/sdk}}"
AAPT="$SDK_ROOT/build-tools/$BUILD_TOOLS_VERSION/aapt"

test -s "$APK"
test -x "$AAPT"

echo "Checking APK archive integrity..."
unzip -t "$APK" >/dev/null

echo "Checking application ID..."
BADGING="$("$AAPT" dump badging "$APK")"
printf '%s\n' "$BADGING" | grep -F "package: name='$EXPECTED_ID'" >/dev/null

echo "Checking ARM64 native host library..."
unzip -Z1 "$APK" | grep -Fx 'lib/arm64-v8a/libmain.so' >/dev/null

echo "Checking minimum SDK metadata..."
printf '%s\n' "$BADGING" | grep -E "^sdkVersion:'26'$" >/dev/null

echo "APK verification passed: $APK"
sha256sum "$APK"
