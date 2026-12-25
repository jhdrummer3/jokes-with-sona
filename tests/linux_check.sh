#!/usr/bin/env bash
# Uses Jokes with Sona in a private test setup: its own runtime folder, home,
# D-Bus session, hidden display (Xvfb :89), silent sound server and a
# stand-in for Linda. Nothing reaches your screen, speakers or the screen
# reader you are using.
# It hears random jokes with punchlines, adds a favorite, hears the joke of
# the day, a knock-knock joke, turns on grown-up jokes, types in a joke of
# its own in My jokes, searches, and quits.
# Pictures go to tests/shots/.
# Run: nix-shell -p 'python3.withPackages(p:[p.pygobject3])' dbus xvfb pulseaudio xdotool imagemagick --run tests/linux_check.sh
# It tests result/bin/jokes-with-sona, so run nix-build first.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
APP=${APP:-$HERE/result/bin/jokes-with-sona}
if [ -z "${JB_PRIVATE:-}" ]; then
  T=$(mktemp -d /tmp/jwstest.XXXX); mkdir -p "$T/run" "$T/home"; chmod 700 "$T/run"
  unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  JB_PRIVATE=1 XDG_RUNTIME_DIR="$T/run" HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_DATA_HOME="$T/home/.local/share" \
    APP="$APP" T="$T" HERE="$HERE" dbus-run-session -- "$0"; rc=$?
  rm -rf "$T"; exit $rc
fi
case "$XDG_RUNTIME_DIR" in /tmp/jwstest.*) ;; *) echo "Not in the private setup, stopping."; exit 1;; esac
SHOTS=$HERE/tests/shots; mkdir -p "$SHOTS"
LOG=$T/spoken.txt; : > "$LOG"
printf 'pcm.!default { type null }\n' > "$T/asound.conf"; export ALSA_CONFIG_PATH=$T/asound.conf
G=""; FL=""; SPD=""; XVFB=""; PA=""
# Stops only the process numbers this test started, even if it ends early.
cleanup() { kill $G $FL $SPD $XVFB $PA 2>/dev/null; sleep 1; kill -9 $G 2>/dev/null; }
trap cleanup EXIT
pulseaudio -n --daemonize=no --exit-idle-time=-1 -L module-null-sink -L module-native-protocol-unix >/dev/null 2>&1 & PA=$!
python3 "$HERE/tests/fake_linda.py" "$LOG" & FL=$!
Xvfb :89 -screen 0 1280x1000x24 -nolisten tcp >/dev/null 2>&1 & XVFB=$!
mkdir -p "$T/bin"
for b in speech-dispatcher spd-say; do printf '#!/bin/sh\nexit 0\n' > "$T/bin/$b"; chmod +x "$T/bin/$b"; done
python3 "$HERE/tests/fake_speechd.py" "$T/run/speechd.sock" "$LOG" & SPD=$!
export PATH="$T/bin:$PATH" SPEECHD_ADDRESS="unix_socket:$T/run/speechd.sock"
[ "$(command -v speech-dispatcher)" = "$T/bin/speech-dispatcher" ] || { echo "Stand-in not found first, stopping."; exit 1; }
sleep 2
export DISPLAY=:89
k() { for key in "$@"; do xdotool keydown "$key"; sleep 0.06; xdotool keyup "$key"; sleep 0.6; done; }
"$APP" >"$T/app.log" 2>&1 & G=$!
sleep 5
import -window root "$SHOTS/0-main.png"
k Return; sleep 3                                    # Tell me a joke
import -window root "$SHOTS/1-joke.png"
k Return; sleep 2.5                                  # the punchline (or the next joke)
import -window root "$SHOTS/2-punchline.png"
k Right; sleep 2; k Return; sleep 2                  # next joke, its punchline
k f; sleep 1.5                                       # favorite
k p; sleep 1.5                                       # which joke
k Escape; sleep 1.5                                  # back to the main menu
k Down Return; sleep 4                               # Joke of the day
k Return; sleep 2
import -window root "$SHOTS/3-today.png"
k Escape; sleep 1.5
k Down Return; sleep 2                               # Jokes for kids
k Down Return; sleep 3                               # Knock-Knock Jokes
import -window root "$SHOTS/4-knock.png"
k Return; sleep 2; k Return; sleep 2.5               # Who's there, then the punchline
import -window root "$SHOTS/5-knock-punch.png"
k Escape; sleep 1.5; k Escape; sleep 1.5             # categories, main menu
k Down Down Return; sleep 2                          # Grown-up jokes (off)
k Down Return; sleep 3                               # Yes, I am 18 or older
k Down Return; sleep 3                               # the first grown-up category
k Return; sleep 2
import -window root "$SHOTS/6-grownup.png"
k Escape; sleep 1.5; k Escape; sleep 1.5
k Down Return; sleep 2                               # My favorites
k Escape; sleep 1.5
k Down Return; sleep 2                               # My jokes
k Down Return; sleep 3                               # Add a joke
xdotool type --delay 90 "Why did the robot cross the road"; sleep 0.5; k Return; sleep 2
xdotool type --delay 90 "To get a byte"; sleep 0.5; k Return; sleep 2
k Return; sleep 2.5                                  # for everyone
import -window root "$SHOTS/8-my-joke-saved.png"
k Up Return; sleep 3                                 # Hear my jokes
k Return; sleep 2.5                                  # its punchline
import -window root "$SHOTS/9-my-joke.png"
k Escape; sleep 1.5; k Escape; sleep 1.5
k Down Return; sleep 2                               # Search
xdotool type --delay 90 "pizza"; sleep 0.5; k Return; sleep 3
import -window root "$SHOTS/7-search.png"
k Escape; sleep 1.5
k Escape; sleep 1.5; k Down Return; sleep 4          # Quit? Yes
fail=0
cp "$LOG" "$SHOTS/spoken.txt"
echo "--- spoken (last 30)"; tail -n 30 "$LOG"
echo "--- app log"; tail -5 "$T/app.log"
D=$XDG_DATA_HOME/SonaGroop/JokesWithSona
grep -q "because everyone needs a laugh" "$LOG" || { echo "MISSING: welcome motto"; fail=1; }
grep -q "1196 jokes" "$LOG" || { echo "MISSING: welcome"; fail=1; }
grep -q "Random jokes" "$LOG" || { echo "MISSING: random jokes"; fail=1; }
grep -q "Added to your favorites" "$LOG" || { echo "MISSING: favorite"; fail=1; }
grep -q "Joke [0-9]* of [0-9]*" "$LOG" || { echo "MISSING: which joke"; fail=1; }
grep -q "Joke of the day for" "$LOG" || { echo "MISSING: joke of the day"; fail=1; }
grep -q "Knock knock!" "$LOG" || { echo "MISSING: knock knock"; fail=1; }
grep -q "Who's there?" "$LOG" || { echo "MISSING: who's there"; fail=1; }
grep -q " who? " "$LOG" || { echo "MISSING: knock-knock punchline"; fail=1; }
grep -q "Grown-up jokes are on" "$LOG" || { echo "MISSING: grown-up jokes turned on"; fail=1; }
grep -q "Jokes with pizza" "$LOG" || { echo "MISSING: search"; fail=1; }
grep -q "Thanks for laughing" "$LOG" || { echo "MISSING: goodbye"; fail=1; }
grep -q "Saved in My jokes" "$LOG" || { echo "MISSING: my joke saved"; fail=1; }
grep -q "To get a byte" "$LOG" || { echo "MISSING: my joke told"; fail=1; }
grep -q "^0 | Why did the robot cross the road | To get a byte$" "$D/my_jokes.txt" 2>/dev/null || { echo "MISSING: my_jokes.txt"; fail=1; }
[ -s "$D/favorites.txt" ] || { echo "MISSING: saved favorite"; fail=1; }
[ -s "$D/heard.txt" ] || { echo "MISSING: saved heard jokes"; fail=1; }
grep -q "grownups=1" "$D/settings.cfg" 2>/dev/null || { echo "MISSING: saved grown-up setting"; fail=1; }
[ $fail = 0 ] && echo "LINUX CHECK PASSED" || echo "LINUX CHECK FAILED"
exit $fail
