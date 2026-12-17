#!/bin/sh
# Install desktop launchers and matching icons into a prefix or package root.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
destination="${DESTDIR:-}${PREFIX:-/usr/local}"
install -Dm644 "$root/data/icons/org.example.bildquiz.svg" "$destination/share/icons/hicolor/scalable/apps/org.example.bildquiz.svg"
install -Dm644 "$root/data/org.example.bildquiz.desktop" "$destination/share/applications/org.example.bildquiz.desktop"
