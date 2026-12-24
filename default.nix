# nix-build: builds Sona Jokebook for Linux from SonaJokebook-Linux.tar.gz in this
# folder if it is here, otherwise from the GitHub release.
{ pkgs ? import <nixpkgs> {} }:
let local = ./SonaJokebook-Linux.tar.gz;
in pkgs.callPackage ./sona/package.nix {
  bundle = if builtins.pathExists local then local else null;
}
