#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
awk '/^## Kotlin: verify and extract/{section=1} section && /^\x60\x60\x60kotlin$/{capture=1;next} capture && /^\x60\x60\x60$/{exit} capture' \
    SOVEREIGN_INTEGRATION.md > "$tmp/DataZip.kt"
[[ -s "$tmp/DataZip.kt" ]]
"${KOTLINC:-kotlinc}" "$tmp/DataZip.kt" tests/DataZipTest.kt -include-runtime -d "$tmp/test.jar"
java -jar "$tmp/test.jar"
