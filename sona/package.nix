# Jokes with Sona for Sona and other Linux systems,
# packaged with Nix. Uses the ready-built Linux version
# (JokesWithSona-Linux.tar.gz, made with "nvgt -c -plinux jokes_with_sona.nvgt"), and
# gives it the libraries it needs. Speech goes to the running screen reader:
# Linda answers the Orca speak service the program uses, and so does Orca.
# With no screen reader running, it speaks through speech-dispatcher.
{ lib, stdenv, fetchurl, makeWrapper, bundle ? null
, dbus, libarchive, libx11, libxext, libxcursor, libxi, libxrandr, libxfixes
, libxscrnsaver, libxrender, libxinerama, libxkbcommon, wayland, libGL
, libpulseaudio, alsa-lib, pipewire, speechd-minimal, udev, libdecor }:

let
  version = "1.4.0";
  libs = [ dbus.lib libarchive.lib libx11 libxext libxcursor libxi libxrandr
    libxfixes libxscrnsaver libxrender libxinerama libxkbcommon wayland libGL
    libpulseaudio alsa-lib pipewire speechd-minimal udev.out libdecor ];
in stdenv.mkDerivation {
  pname = "jokes-with-sona";
  inherit version;
  src = if bundle != null then bundle else fetchurl {
    url = "https://github.com/sona-groop/jokes-with-sona/releases/download/v${version}/JokesWithSona-Linux.tar.gz";
    hash = "sha256-/wQXfAmJ8vTA2oyvjGtkHEmjycMRwzit1R8jt5BvozI=";
  };
  sourceRoot = ".";
  nativeBuildInputs = [ makeWrapper ];
  # The program keeps its script at the end of the program file: leave it whole.
  dontStrip = true;
  dontPatchELF = true;
  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/jokes-with-sona $out/bin $out/share/applications
    cp -r JokesWithSona sounds fonts README.txt $out/share/jokes-with-sona/
    chmod +x $out/share/jokes-with-sona/JokesWithSona
    makeWrapper $out/share/jokes-with-sona/JokesWithSona $out/bin/jokes-with-sona \
      --chdir $out/share/jokes-with-sona \
      --prefix LD_LIBRARY_PATH : ${lib.makeLibraryPath libs}
    install -m644 ${./jokes-with-sona.desktop} $out/share/applications/jokes-with-sona.desktop
    runHook postInstall
  '';
  meta = {
    description = "Hundreds of talking jokes, from knock-knock jokes for kids to grown-up humor";
    homepage = "https://github.com/jhdrummer3/jokes-with-sona";
    license = lib.licenses.agpl3Plus;
    platforms = [ "x86_64-linux" ];
    mainProgram = "jokes-with-sona";
  };
}
