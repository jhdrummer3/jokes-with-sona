# Sona Jokebook for Sona and other Linux systems,
# packaged with Nix. Uses the ready-built Linux version
# (SonaJokebook-Linux.tar.gz, made with "nvgt -c -plinux sona_jokebook.nvgt"), and
# gives it the libraries it needs. Speech goes to the running screen reader:
# Linda answers the Orca speak service the program uses, and so does Orca.
# With no screen reader running, it speaks through speech-dispatcher.
{ lib, stdenv, fetchurl, makeWrapper, bundle ? null
, dbus, libarchive, libx11, libxext, libxcursor, libxi, libxrandr, libxfixes
, libxscrnsaver, libxrender, libxinerama, libxkbcommon, wayland, libGL
, libpulseaudio, alsa-lib, pipewire, speechd-minimal, udev, libdecor }:

let
  version = "1.0.0";
  libs = [ dbus.lib libarchive.lib libx11 libxext libxcursor libxi libxrandr
    libxfixes libxscrnsaver libxrender libxinerama libxkbcommon wayland libGL
    libpulseaudio alsa-lib pipewire speechd-minimal udev.out libdecor ];
in stdenv.mkDerivation {
  pname = "sona-jokebook";
  inherit version;
  src = if bundle != null then bundle else fetchurl {
    url = "https://github.com/sona-groop/sona-jokebook/releases/download/v${version}/SonaJokebook-Linux.tar.gz";
    hash = "sha256-SsI8V1WRkhCVnepAq5v6BrWl+WQxmPB67Tq7hmm1kiE=";
  };
  sourceRoot = ".";
  nativeBuildInputs = [ makeWrapper ];
  # The program keeps its script at the end of the program file: leave it whole.
  dontStrip = true;
  dontPatchELF = true;
  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/sona-jokebook $out/bin $out/share/applications
    cp -r SonaJokebook sounds fonts README.txt $out/share/sona-jokebook/
    chmod +x $out/share/sona-jokebook/SonaJokebook
    makeWrapper $out/share/sona-jokebook/SonaJokebook $out/bin/sona-jokebook \
      --chdir $out/share/sona-jokebook \
      --prefix LD_LIBRARY_PATH : ${lib.makeLibraryPath libs}
    install -m644 ${./sona-jokebook.desktop} $out/share/applications/sona-jokebook.desktop
    runHook postInstall
  '';
  meta = {
    description = "Hundreds of talking jokes, from knock-knock jokes for kids to grown-up humor";
    homepage = "https://github.com/jhdrummer3/sona-jokebook";
    license = lib.licenses.agpl3Plus;
    platforms = [ "x86_64-linux" ];
    mainProgram = "sona-jokebook";
  };
}
