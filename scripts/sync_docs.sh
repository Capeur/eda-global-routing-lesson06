#!/usr/bin/env bash
# Sync the authored sources into the GitHub Pages tree (docs/).
#   lab-src/  -> docs/lab/     (interactive lab pages)
#   shared/   -> docs/shared/  (canonical engine, imported by the lab as ../shared/)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/docs/lab" "$ROOT/docs/shared"
cp "$ROOT"/lab-src/* "$ROOT/docs/lab/"
cp "$ROOT"/shared/global-routing-core.js "$ROOT/shared/tiny_gr.json" "$ROOT/docs/shared/"
echo "synced: docs/lab/ <- lab-src/ ; docs/shared/ <- shared/"
