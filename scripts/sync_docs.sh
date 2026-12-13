#!/usr/bin/env bash
# Sync the authored sources into the GitHub Pages tree (docs/), in 3 languages.
#   lab-src/  -> docs/lab/ (en) · docs/fr/lab/ · docs/zh/lab/   (data-lang injected)
#   shared/   -> docs/shared/ · docs/fr/shared/ · docs/zh/shared/
#   lessons are built by scripts/build_lessons.sh into docs/{,fr/,zh/}lessons/
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for L in en fr zh; do
  D="$ROOT/docs/$([ "$L" = en ] && echo "" || echo "$L/")"
  mkdir -p "$D/lab" "$D/shared"
  cp "$ROOT"/lab-src/lab.css "$ROOT"/lab-src/lab.js "$D/lab/"
  cp "$ROOT"/lab-src/index.html "$D/lab/index.html"
  # inject the language into the html tag: <html lang="en" data-lang="en" ...>
  sed -i -E "s/<html lang=\"en\" data-lang=\"en\"/<html lang=\"$L\" data-lang=\"$L\"/" "$D/lab/index.html"
  cp "$ROOT"/shared/global-routing-core.js "$ROOT"/shared/tiny_gr.json "$D/shared/"
done
echo "synced labs: docs/lab (en), docs/fr/lab (fr), docs/zh/lab (zh); shared engine copied per language"
