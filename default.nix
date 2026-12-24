# nix-build: builds Jokes with Sona for Linux from JokesWithSona-Linux.tar.gz in this
# folder if it is here, otherwise from the GitHub release.
{ pkgs ? import <nixpkgs> {} }:
let local = ./JokesWithSona-Linux.tar.gz;
in pkgs.callPackage ./sona/package.nix {
  bundle = if builtins.pathExists local then local else null;
}
