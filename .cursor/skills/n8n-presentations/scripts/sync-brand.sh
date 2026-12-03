#!/usr/bin/env bash
# Refresh n8ndesign.md and the official logo SVGs from the n8n brand portal.
#   bash scripts/sync-brand.sh          download and overwrite
#   bash scripts/sync-brand.sh --check  exit 1 if the published n8ndesign.md differs from the local copy
set -euo pipefail

BASE="https://guidelines.n8n.design/downloads"
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGO_DIR="$SKILL_DIR/template/assets/logo"
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

curl -fsSL "$BASE/n8ndesign.md" -o "$TMP"

if [[ "${1:-}" == "--check" ]]; then
  if cmp -s "$TMP" "$SKILL_DIR/n8ndesign.md"; then
    echo "n8ndesign.md is up to date."
  else
    echo "A newer n8ndesign.md is published. Run: bash scripts/sync-brand.sh"
    exit 1
  fi
  exit 0
fi

cp "$TMP" "$SKILL_DIR/n8ndesign.md"
echo "Updated n8ndesign.md"

mkdir -p "$LOGO_DIR"
for path in \
  lockup/n8n-logo-black-accent lockup/n8n-logo-white-accent lockup/n8n-logo-black lockup/n8n-logo-white \
  symbol/n8n-symbol-accent symbol/n8n-symbol-black symbol/n8n-symbol-white; do
  curl -fsSL "$BASE/logo/$path.svg" -o "$LOGO_DIR/$(basename "$path").svg"
done
echo "Updated logos in template/assets/logo"
