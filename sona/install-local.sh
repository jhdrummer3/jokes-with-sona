#!/usr/bin/env bash
# Install Sona Jokebook for just you on Sona.
# Run: sona/install-local.sh        It appears in the menu under Games.
# To remove it: sona/install-local.sh remove
# Your favorites and settings stay in ~/.local/share/SonaGroop/SonaJokebook.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/sona-jokebook/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/sona-jokebook.desktop"
  echo "Sona Jokebook removed from the menu. Your favorites are kept."
  exit 0
fi
mkdir -p "$SHARE/sona-jokebook" "$SHARE/applications"
echo "Building Sona Jokebook..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/sona-jokebook|" sona/sona-jokebook.desktop > "$SHARE/applications/sona-jokebook.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Sona Jokebook installed. Find it in the menu under Games."
