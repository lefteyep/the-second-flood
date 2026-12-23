#!/bin/sh
# Lädt die CC0-Orchester-Aufnahmen (VSCO 2 CE / VCSL) aus der npm-Registry nach tools/audio/.cache (nicht im Repo).
set -e; cd "$(dirname "$0")/.cache"
get() { mkdir -p "$2"; curl -s "$1" | tar xz -C "$2"; }
get https://registry.npmjs.org/@minicut/music-samples-1/-/music-samples-1-1.0.0.tgz m1
get https://registry.npmjs.org/@minicut/music-samples-2/-/music-samples-2-1.0.0.tgz m2
get https://registry.npmjs.org/tiny-orchestra/-/tiny-orchestra-0.2.0.tgz to
