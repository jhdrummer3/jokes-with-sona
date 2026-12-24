#!/usr/bin/env bash
# Install Jokes with Sona for just you on Sona.
# Run: sona/install-local.sh        It appears in the menu under Games.
# To remove it: sona/install-local.sh remove
# Your favorites and settings stay in ~/.local/share/SonaGroop/JokesWithSona.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/jokes-with-sona/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/jokes-with-sona.desktop"
  echo "Jokes with Sona removed from the menu. Your favorites are kept."
  exit 0
fi
mkdir -p "$SHARE/jokes-with-sona" "$SHARE/applications"
echo "Building Jokes with Sona..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/jokes-with-sona|" sona/jokes-with-sona.desktop > "$SHARE/applications/jokes-with-sona.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Jokes with Sona installed. Find it in the menu under Games."
