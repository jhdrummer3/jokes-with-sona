#!/usr/bin/env python3
"""Make every Jokes with Sona sound: 24-bit, 48,000 Hz, stereo, uncompressed WAV.

This began as Holiday Season Fun's sound maker, then Words with Cristy &
Marshall's; Jokes with Sona uses the sounds in JOKEBOOK below, with its own
rimshot, door knock, drum roll and giggle chime.

Every sound is made here from scratch (no recordings), so they are all free
to share. Sounds that the games place left or right are written the same on
both sides, so NVGT can pan them.

Run:        nix-shell -p 'python3.withPackages(p: [p.numpy])' --run 'python3 tools/generate_sounds.py'
Only some:  ... python3 tools/generate_sounds.py pop.wav gift_catch.wav
"""

import os
import sys
import wave

import numpy as np

RATE = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds")
rng = np.random.default_rng(2026)


def t_axis(sec):
    return np.arange(int(RATE * sec)) / RATE


def env(n, attack=0.005, release=0.05):
    e = np.ones(n)
    a = max(1, int(RATE * attack))
    r = max(1, int(RATE * release))
    a = min(a, n)
    r = min(r, n)
    e[:a] = np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def decay(n, rate):
    return np.exp(-np.arange(n) / RATE * rate)


def tone(freq, sec, kind="sine", vol=0.5, attack=0.005, release=0.05):
    t = t_axis(sec)
    if np.isscalar(freq):
        ph = 2 * np.pi * freq * t
    else:
        ph = 2 * np.pi * np.cumsum(freq) / RATE
    if kind == "sine":
        w = np.sin(ph)
    elif kind == "square":
        w = np.sign(np.sin(ph)) * 0.6
    elif kind == "tri":
        w = 2 / np.pi * np.arcsin(np.sin(ph))
    elif kind == "saw":
        w = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
        w *= 0.6
    else:
        w = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
        w /= 1.45
    return w * vol * env(len(t), attack, release)


def bell(freq, sec, vol=0.45, rate=5.0):
    t = t_axis(sec)
    w = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.76 * t) * decay(len(t), rate * 2)
         + 0.3 * np.sin(2 * np.pi * freq * 5.4 * t) * decay(len(t), rate * 3))
    return w / 1.8 * vol * decay(len(t), rate) * env(len(t), 0.002, 0.02)


def noise(sec, vol=0.4, color="white"):
    n = int(RATE * sec)
    w = rng.standard_normal(n)
    if color == "pink":
        w = np.cumsum(w)
        w -= np.convolve(w, np.ones(400) / 400, mode="same")
        w /= np.max(np.abs(w)) + 1e-9
    elif color == "low":
        w = np.convolve(w, np.ones(60) / 60, mode="same")
        w /= np.max(np.abs(w)) + 1e-9
    else:
        w /= 3.0
    return w * vol


def lowpass(w, k):
    return np.convolve(w, np.ones(k) / k, mode="same")


def sweep(f0, f1, sec, kind="sine", vol=0.5, curve="lin"):
    n = int(RATE * sec)
    if curve == "exp":
        f = f0 * (f1 / f0) ** (np.arange(n) / n)
    else:
        f = np.linspace(f0, f1, n)
    return tone(f, sec, kind, vol)


def seq(parts, gap=0.0):
    out = []
    for p in parts:
        out.append(p)
        if gap > 0:
            out.append(np.zeros(int(RATE * gap)))
    return np.concatenate(out)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def at(sec, w, total=None):
    pad = np.zeros(int(RATE * sec))
    return np.concatenate([pad, w])


def note(name):
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    base = names[name[0]]
    rest = name[1:]
    if rest.startswith("#"):
        base += 1
        rest = rest[1:]
    elif rest.startswith("b"):
        base -= 1
        rest = rest[1:]
    octave = int(rest)
    return 440.0 * 2 ** ((base + (octave - 4) * 12) / 12)


def melody(notes, step, kind="bell", vol=0.4, hold=1.6):
    parts = []
    for i, n in enumerate(notes):
        if n is None:
            continue
        f = note(n)
        w = bell(f, step * hold, vol) if kind == "bell" else tone(f, step * hold, kind, vol, 0.005, step * 0.5)
        parts.append(at(i * step, w))
    return mix(*parts)


def to24(x):
    x = np.clip(x, -0.98, 0.98)
    v = np.round(x * 8388607).astype("<i4")
    b = v.view(np.uint8).reshape(-1, 4)[:, :3]
    return b


def write(name, left, right=None):
    if right is None:
        right = left
    n = min(len(left), len(right))
    l24 = to24(left[:n])
    r24 = to24(right[:n])
    frames = np.concatenate([l24, r24], axis=1).tobytes()
    with wave.open(os.path.join(OUT, name), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(3)
        f.setframerate(RATE)
        f.writeframes(frames)


def loopable(w, fade=0.02):
    """Cross-fade the end into the start, so a loop has no click."""
    k = int(RATE * fade)
    w = w.copy()
    head = w[:k].copy()
    w[:k] = head * np.linspace(0, 1, k) + w[-k:] * np.linspace(1, 0, k)
    return w[:-k]


SOUNDS = {}


def sound(name):
    def deco(fn):
        SOUNDS[name] = fn
        return fn
    return deco


# ---- Menus and the calendar ----

@sound("menu_move.wav")
def _():
    return tone(1320, 0.05, "tri", 0.25, 0.002, 0.03)


@sound("menu_select.wav")
def _():
    return seq([tone(990, 0.05, "tri", 0.3), tone(1480, 0.09, "tri", 0.3)])


@sound("menu_edge.wav")
def _():
    return tone(300, 0.08, "square", 0.2)


@sound("menu_open.wav")
def _():
    return melody(["G5", "C6", "E6"], 0.05, "bell", 0.3)


@sound("menu_close.wav")
def _():
    return melody(["E6", "C6", "G5"], 0.05, "bell", 0.25)


@sound("day_move.wav")
def _():
    return bell(1760, 0.12, 0.22, 25)


@sound("week_move.wav")
def _():
    return seq([bell(1175, 0.08, 0.22, 25), bell(1568, 0.12, 0.22, 25)])


@sound("month_move.wav")
def _():
    return mix(sweep(600, 1400, 0.18, "tri", 0.18), at(0.12, bell(2093, 0.3, 0.2, 10)))


@sound("holiday_day.wav")
def _():
    return melody(["C6", "E6", "G6", "C7"], 0.06, "bell", 0.28, 3)


@sound("reminder_day.wav")
def _():
    return seq([bell(880, 0.12, 0.3, 14), bell(880, 0.2, 0.3, 14)], 0.03)


@sound("reminder.wav")
def _():
    m = melody(["E5", "G5", "C6", None, "E5", "G5", "C6", None, "G6"], 0.14, "bell", 0.45, 2.5)
    return m


@sound("saved.wav")
def _():
    return melody(["C6", "G6"], 0.08, "bell", 0.35, 3)


@sound("deleted.wav")
def _():
    return sweep(700, 200, 0.25, "tri", 0.25)


# ---- Shared game sounds ----

@sound("game_start.wav")
def _():
    return seq([bell(880, 0.2, 0.35, 8), bell(880, 0.2, 0.35, 8), bell(1760, 0.5, 0.4, 5)], 0.25)


@sound("game_win.wav")
def _():
    return melody(["C5", "E5", "G5", "C6", None, "G5", "C6"], 0.11, "tone", 0.32, 1.5)


@sound("game_over.wav")
def _():
    return melody(["G5", "E5", "C5", "G4"], 0.16, "tone", 0.3, 1.4)


@sound("new_best.wav")
def _():
    return mix(melody(["C6", "E6", "G6", "C7", "E7"], 0.07, "bell", 0.33, 3), at(0.35, noise(0.6, 0.12) * decay(int(RATE * 0.6), 6)))


@sound("tick.wav")
def _():
    return tone(2000, 0.02, "square", 0.15, 0.001, 0.01)


@sound("point.wav")
def _():
    return bell(1568, 0.25, 0.35, 12)


@sound("wrong.wav")
def _():
    return mix(tone(180, 0.3, "square", 0.22), tone(190, 0.3, "square", 0.18))


@sound("pause.wav")
def _():
    return seq([tone(660, 0.07, "tri", 0.25), tone(440, 0.12, "tri", 0.25)])


# ---- Christmas: Gift Catch ----

@sound("gift_fall.wav")
def _():
    # A soft whistle that falls, with sleigh-bell shimmer.
    w = sweep(1800, 500, 1.6, "sine", 0.28, "exp")
    shimmer = noise(1.6, 0.05) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t_axis(1.6)))
    return w + shimmer * env(len(w), 0.05, 0.2)


@sound("coal_fall.wav")
def _():
    w = sweep(400, 120, 1.6, "saw", 0.22, "exp")
    return w + noise(1.6, 0.08, "low")


@sound("gift_catch.wav")
def _():
    jingle = mix(*[at(i * 0.05, bell(2400 + 300 * (i % 3), 0.25, 0.25, 18)) for i in range(6)])
    return mix(jingle, melody(["E6", "G6"], 0.08, "bell", 0.3, 3))


@sound("coal_hit.wav")
def _():
    return mix(noise(0.3, 0.4, "low") * decay(int(RATE * 0.3), 18), tone(90, 0.3, "sine", 0.4, 0.002, 0.2))


@sound("gift_miss.wav")
def _():
    return mix(noise(0.25, 0.3, "low") * decay(int(RATE * 0.25), 20), tone(140, 0.2, "sine", 0.3))


@sound("sleigh_step.wav")
def _():
    return mix(*[at(i * 0.03, bell(3000 + 400 * i, 0.12, 0.18, 30)) for i in range(3)])


# ---- New Year's: Resolution Keeper ----

@sound("ny_good.wav")
def _():
    return melody(["C6", "E6", "G6"], 0.07, "bell", 0.33, 2.5)


@sound("ny_temptation.wav")
def _():
    t = t_axis(0.8)
    f = 400 + 60 * np.sin(2 * np.pi * 6 * t)
    return tone(f, 0.8, "saw", 0.22) * env(len(t), 0.05, 0.2)


@sound("ny_kept.wav")
def _():
    return mix(melody(["G5", "C6", "E6", "G6"], 0.06, "tone", 0.28, 1.5), at(0.2, noise(0.4, 0.08) * decay(int(RATE * 0.4), 8)))


@sound("ny_broken.wav")
def _():
    return seq([sweep(500, 150, 0.4, "saw", 0.25)])


@sound("ny_midnight.wav")
def _():
    bells = mix(*[at(i * 0.45, bell(523, 1.2, 0.35, 3)) for i in range(4)])
    return bells


@sound("firework_burst.wav")
def _():
    n = int(RATE * 1.4)
    crack = noise(1.4, 0.6) * decay(n, 6)
    boom = tone(70, 1.4, "sine", 0.5, 0.002, 0.8) * decay(n, 4)
    crackles = np.zeros(n)
    for i in range(30):
        p = int(rng.uniform(0.2, 1.2) * RATE)
        k = int(RATE * 0.015)
        if p + k < n:
            crackles[p:p + k] += rng.standard_normal(k) * 0.25 * decay(k, 200)
    return mix(crack, boom, crackles)


# ---- Valentine's Day: Heart Catcher ----

@sound("heart_float.wav")
def _():
    # A gentle two-note heartbeat chime that loops while a heart floats by.
    beat = mix(bell(880, 0.25, 0.3, 10), at(0.18, bell(1108, 0.3, 0.3, 10)))
    w = np.zeros(int(RATE * 0.6))
    w[:len(beat)] += beat[:len(w)]
    return w


@sound("heart_gold.wav")
def _():
    beat = mix(bell(1320, 0.2, 0.3, 10), at(0.1, bell(1760, 0.2, 0.3, 10)), at(0.2, bell(2217, 0.25, 0.3, 10)))
    w = np.zeros(int(RATE * 0.6))
    w[:len(beat)] += beat[:len(w)]
    return w


@sound("heart_broken.wav")
def _():
    beat = mix(tone(220, 0.25, "saw", 0.25), at(0.2, tone(207, 0.3, "saw", 0.25)))
    w = np.zeros(int(RATE * 0.6))
    w[:len(beat)] += beat[:len(w)]
    return w


@sound("heart_catch.wav")
def _():
    return melody(["A5", "C#6", "E6", "A6"], 0.05, "bell", 0.33, 3)


@sound("heart_oops.wav")
def _():
    return seq([tone(330, 0.12, "tri", 0.3), tone(247, 0.25, "tri", 0.3)])


# ---- St. Patrick's Day: Rainbow Road ----

for _i, _n in enumerate(["C5", "D5", "E5", "F5", "G5", "A5", "B5"]):
    def _make(n=_n):
        return mix(bell(note(n), 0.6, 0.35, 5), bell(note(n) * 2, 0.4, 0.15, 8))
    SOUNDS["rainbow_%d.wav" % (_i + 1)] = _make


@sound("shamrock.wav")
def _():
    # A bright little jig that shows the safe way.
    return melody(["D6", "F#6", "A6", "F#6", "D6", "A6"], 0.07, "tone", 0.25, 1.2)


@sound("bog.wav")
def _():
    n = int(RATE * 0.9)
    blub = np.zeros(n)
    for i in range(4):
        b = sweep(180 + i * 30, 420 + i * 40, 0.12, "sine", 0.35)
        blub += np.concatenate([np.zeros(int(RATE * 0.18 * i)), b, np.zeros(n)])[:n]
    return blub + noise(0.9, 0.06, "low")


@sound("pot_of_gold.wav")
def _():
    coins = mix(*[at(i * 0.06, bell(2600 + rng.uniform(-300, 300), 0.3, 0.22, 14)) for i in range(14)])
    return mix(coins, at(0.3, melody(["G5", "C6", "E6", "G6", "C7"], 0.1, "tone", 0.26, 1.5)))


@sound("step.wav")
def _():
    return noise(0.08, 0.3, "low") * decay(int(RATE * 0.08), 40)


# ---- Easter: Egg Hunt ----

@sound("egg_chirp.wav")
def _():
    w = np.zeros(int(RATE * 0.9))
    c = seq([sweep(2600, 3400, 0.06, "sine", 0.3), sweep(2600, 3600, 0.08, "sine", 0.3)], 0.04)
    w[:len(c)] += c
    return w


@sound("golden_egg_chirp.wav")
def _():
    w = np.zeros(int(RATE * 0.9))
    c = melody(["E7", "G7", "B7"], 0.05, "bell", 0.28, 2)
    w[:len(c)] += c[:len(w)]
    return w


@sound("dig.wav")
def _():
    n = int(RATE * 0.25)
    return lowpass(noise(0.25, 0.5), 8) * decay(n, 12)


@sound("egg_found.wav")
def _():
    return mix(melody(["C6", "D6", "E6", "G6", "C7"], 0.06, "bell", 0.33, 2.5), at(0.1, noise(0.2, 0.06)))


@sound("bump.wav")
def _():
    return tone(110, 0.15, "sine", 0.45, 0.002, 0.1)


@sound("grass_step.wav")
def _():
    n = int(RATE * 0.12)
    return (noise(0.12, 0.25) - lowpass(noise(0.12, 0.25), 20)) * decay(n, 25)


# ---- Mother's Day: Breakfast in Bed ----

@sound("bk_toast.wav")
def _():
    # Toaster pop.
    return mix(tone(1200, 0.05, "square", 0.25), at(0.03, bell(660, 0.4, 0.35, 8)))


@sound("bk_eggs.wav")
def _():
    n = int(RATE * 0.5)
    sizzle = noise(0.5, 0.25) * (0.6 + 0.4 * rng.random(n))
    return mix(sizzle * env(n, 0.02, 0.2), bell(523, 0.5, 0.3, 6))


@sound("bk_juice.wav")
def _():
    glug = seq([sweep(300, 600, 0.09, "sine", 0.35) for _ in range(3)], 0.03)
    return mix(glug, bell(784, 0.5, 0.25, 6))


@sound("bk_flowers.wav")
def _():
    return mix(bell(1046, 0.5, 0.3, 5), at(0.08, bell(1318, 0.5, 0.25, 5)), noise(0.3, 0.04) * env(int(RATE * 0.3), 0.1, 0.15))


@sound("bk_serve.wav")
def _():
    return melody(["C6", "E6", "G6", "E6", "C7"], 0.09, "bell", 0.33, 2)


# ---- Father's Day: Grill Master ----

@sound("sizzle.wav")
def _():
    n = int(RATE * 2.0)
    w = noise(2.0, 0.22) - lowpass(noise(2.0, 0.22), 6)
    pops = np.zeros(n)
    for i in range(40):
        p = int(rng.uniform(0, 1.95) * RATE)
        k = int(RATE * 0.01)
        pops[p:p + k] += rng.standard_normal(k) * 0.2 * decay(k, 300)
    return loopable(w * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * t_axis(2.0))) + pops)


@sound("flip.wav")
def _():
    return mix(sweep(400, 1200, 0.12, "tri", 0.25), at(0.15, noise(0.25, 0.35) * decay(int(RATE * 0.25), 10)))


@sound("grill_ready.wav")
def _():
    return seq([bell(1760, 0.15, 0.3, 15), bell(1760, 0.2, 0.3, 15)], 0.05)


@sound("burnt.wav")
def _():
    return mix(sweep(600, 150, 0.5, "saw", 0.2), noise(0.5, 0.15, "low"))


@sound("plate.wav")
def _():
    return mix(bell(2100, 0.4, 0.3, 12), bell(3150, 0.3, 0.15, 15))


# ---- Fourth of July: Fireworks Finale ----

@sound("rocket.wav")
def _():
    # About 1.6 seconds: rises in pitch, then a hush at the top.
    w = sweep(500, 2400, 1.6, "sine", 0.22, "exp")
    hiss = noise(1.6, 0.12) * np.linspace(0.4, 1.0, int(RATE * 1.6))
    return (w + hiss) * env(int(RATE * 1.6), 0.05, 0.05)


@sound("fizzle.wav")
def _():
    n = int(RATE * 0.6)
    return noise(0.6, 0.25) * decay(n, 6)


@sound("big_burst.wav")
def _():
    n = int(RATE * 2.2)
    crack = noise(2.2, 0.7) * decay(n, 4)
    boom = tone(55, 2.2, "sine", 0.6, 0.002, 1.2) * decay(n, 2.5)
    sparkle = np.zeros(n)
    for i in range(60):
        p = int(rng.uniform(0.3, 2.0) * RATE)
        b = bell(rng.uniform(2500, 5000), 0.1, 0.08, 40)
        k = min(len(b), n - p)
        sparkle[p:p + k] += b[:k]
    return mix(crack, boom, sparkle)


@sound("crowd_cheer.wav")
def _():
    n = int(RATE * 1.8)
    w = lowpass(noise(1.8, 0.5), 3) * env(n, 0.2, 0.8)
    whistle = sweep(1800, 2600, 0.5, "sine", 0.12)
    return mix(w, at(0.4, whistle))


# ---- Halloween: Trick or Treat Street ----

@sound("knock.wav")
def _():
    k = noise(0.06, 0.5, "low") * decay(int(RATE * 0.06), 60) + tone(160, 0.06, "sine", 0.4)
    return seq([k, k, k], 0.12)


@sound("house_friendly.wav")
def _():
    # A music box tune: a friendly house with treats.
    return melody(["C6", "E6", "G6", "E6", "F6", "A6"], 0.15, "bell", 0.28, 2)


@sound("house_haunted.wav")
def _():
    t = t_axis(1.2)
    f = 200 + 80 * np.sin(2 * np.pi * 0.8 * t) + 15 * np.sin(2 * np.pi * 11 * t)
    creak = tone(f, 1.2, "saw", 0.18) * env(len(t), 0.2, 0.3)
    return mix(creak, noise(1.2, 0.05, "low"))


@sound("candy.wav")
def _():
    wrap = (noise(0.3, 0.3) - lowpass(noise(0.3, 0.3), 4)) * (rng.random(int(RATE * 0.3)) > 0.6)
    return mix(wrap, at(0.2, melody(["G6", "C7"], 0.07, "bell", 0.3, 3)))


@sound("ghost.wav")
def _():
    t = t_axis(1.5)
    f = 300 + 120 * np.sin(2 * np.pi * 0.7 * t) + 8 * np.sin(2 * np.pi * 6 * t)
    return tone(f, 1.5, "sine", 0.35) * env(len(t), 0.3, 0.5)


@sound("boo.wav")
def _():
    return mix(sweep(250, 90, 0.6, "saw", 0.3), noise(0.6, 0.15, "low"))


@sound("hide.wav")
def _():
    return lowpass(noise(0.35, 0.4), 12) * env(int(RATE * 0.35), 0.05, 0.2)


@sound("footsteps.wav")
def _():
    s = noise(0.07, 0.4, "low") * decay(int(RATE * 0.07), 35)
    return seq([s, s, s], 0.18)


# ---- Thanksgiving: Pass the Dishes ----

@sound("dish_ask.wav")
def _():
    return bell(1320, 0.35, 0.3, 9)


@sound("dish_pass.wav")
def _():
    return mix(lowpass(noise(0.3, 0.3), 5) * env(int(RATE * 0.3), 0.08, 0.15), at(0.25, bell(2400, 0.3, 0.25, 15)))


@sound("gobble.wav")
def _():
    t = t_axis(0.6)
    f = 500 + 250 * np.sign(np.sin(2 * np.pi * 14 * t))
    return lowpass(tone(f, 0.6, "saw", 0.3), 4) * env(len(t), 0.02, 0.1)


# ---- Holiday Party: Balloon Party ----

@sound("pump.wav")
def _():
    n = int(RATE * 0.22)
    return lowpass(noise(0.22, 0.4), 6) * env(n, 0.03, 0.1)


@sound("balloon_squeak.wav")
def _():
    t = t_axis(0.25)
    f = 900 + 200 * np.sin(2 * np.pi * 20 * t)
    return tone(f, 0.25, "tri", 0.18)


@sound("pop.wav")
def _():
    n = int(RATE * 0.35)
    return mix(noise(0.35, 0.8) * decay(n, 30), tone(120, 0.2, "sine", 0.4, 0.001, 0.15))


@sound("tie.wav")
def _():
    return mix(melody(["C6", "E6", "G6"], 0.05, "bell", 0.3, 2), at(0.15, sweep(1800, 2600, 0.2, "sine", 0.1)))


@sound("party_horn.wav")
def _():
    t = t_axis(0.7)
    f = np.linspace(380, 460, len(t))
    return tone(f, 0.7, "saw", 0.25) * env(len(t), 0.03, 0.15)


# ---- Memory Match ----

@sound("card_flip.wav")
def _():
    n = int(RATE * 0.12)
    return lowpass(noise(0.12, 0.45), 3) * decay(n, 35)


@sound("card_note.wav")
def _():
    # One soft bell; each card plays it at its own pitch.
    return bell(660, 0.5, 0.35, 6)


@sound("match.wav")
def _():
    return melody(["E6", "G#6", "B6", "E7"], 0.06, "bell", 0.33, 2.5)


@sound("no_match.wav")
def _():
    return seq([tone(392, 0.1, "tri", 0.25), tone(330, 0.18, "tri", 0.25)])


# ---- Sign in ----

@sound("sign_in.wav")
def _():
    return melody(["C6", "E6", "G6", "B6", "C7"], 0.07, "bell", 0.3, 3)


# ---- Spring: Puddle Jump ----

@sound("rain.wav")
def _():
    n = int(RATE * 3.0)
    w = noise(3.0, 0.18) - lowpass(noise(3.0, 0.18), 4)
    drops = np.zeros(n)
    for i in range(160):
        p = int(rng.uniform(0, 2.95) * RATE)
        b = bell(rng.uniform(1800, 4200), 0.04, 0.12, 80)
        k = min(len(b), n - p)
        drops[p:p + k] += b[:k]
    return loopable(w + drops)


@sound("puddle.wav")
def _():
    w = np.zeros(int(RATE * 0.5))
    for i in range(3):
        b = sweep(900 + 200 * i, 1600 + 300 * i, 0.07, "sine", 0.3)
        p = int(RATE * 0.15 * i)
        w[p:p + len(b)] += b
    return w


@sound("branch.wav")
def _():
    n = int(RATE * 0.5)
    rust = (noise(0.5, 0.35) - lowpass(noise(0.5, 0.35), 10)) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t_axis(0.5)))
    return rust * env(n, 0.05, 0.1)


@sound("jump.wav")
def _():
    return sweep(300, 900, 0.25, "tri", 0.3)


@sound("duck.wav")
def _():
    return sweep(700, 250, 0.22, "tri", 0.3)


@sound("splash.wav")
def _():
    n = int(RATE * 0.6)
    return mix(noise(0.6, 0.6) * decay(n, 8), sweep(400, 120, 0.3, "sine", 0.3))


# ---- Summer: Fishing Trip ----

@sound("cast.wav")
def _():
    whizz = sweep(2500, 800, 0.5, "sine", 0.15) + noise(0.5, 0.08) * np.linspace(1, 0, int(RATE * 0.5))
    plop = sweep(500, 200, 0.12, "sine", 0.4)
    return np.concatenate([whizz, plop])


@sound("nibble.wav")
def _():
    return sweep(600, 900, 0.06, "sine", 0.25)


@sound("bite.wav")
def _():
    n = int(RATE * 0.5)
    return mix(noise(0.5, 0.5) * decay(n, 10), sweep(300, 90, 0.4, "sine", 0.4), at(0.05, tone(1800, 0.3, "square", 0.08)))


@sound("reel.wav")
def _():
    clicks = mix(*[at(i * 0.035, tone(2600, 0.008, "square", 0.25, 0.001, 0.004)) for i in range(30)])
    return clicks


@sound("fish_caught.wav")
def _():
    return mix(noise(0.3, 0.3) * decay(int(RATE * 0.3), 12), at(0.2, melody(["C6", "E6", "G6", "C7"], 0.07, "bell", 0.3, 2)))


@sound("fish_away.wav")
def _():
    return mix(sweep(800, 300, 0.4, "sine", 0.2), noise(0.3, 0.15) * decay(int(RATE * 0.3), 10))


@sound("waves.wav")
def _():
    t = t_axis(4.0)
    w = lowpass(noise(4.0, 0.5), 20) * (0.35 + 0.3 * np.sin(2 * np.pi * 0.25 * t) ** 2)
    return loopable(w)


# ---- Fall: Leaf Rake ----

@sound("leaves.wav")
def _():
    n = int(RATE * 1.2)
    w = (noise(1.2, 0.3) - lowpass(noise(1.2, 0.3), 6)) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 2.3 * t_axis(1.2))))
    return loopable(w * env(n, 0.05, 0.05))


@sound("rake.wav")
def _():
    one = (noise(0.18, 0.4) - lowpass(noise(0.18, 0.4), 8)) * env(int(RATE * 0.18), 0.02, 0.08)
    return seq([one, one], 0.05)


@sound("wind.wav")
def _():
    t = t_axis(1.2)
    w = lowpass(noise(1.2, 0.6), 30) * env(len(t), 0.3, 0.6)
    return w + tone(300 + 100 * np.sin(2 * np.pi * 0.8 * t), 1.2, "sine", 0.05)


# ---- Winter: Sled Run ----

@sound("sled.wav")
def _():
    w = lowpass(noise(2.0, 0.25), 3) * 0.6
    return loopable(w)


@sound("tree.wav")
def _():
    n = int(RATE * 0.8)
    return loopable(lowpass(noise(0.8, 0.4), 15) + tone(140, 0.8, "sine", 0.12))


@sound("flag.wav")
def _():
    w = np.zeros(int(RATE * 0.5))
    b = bell(2093, 0.3, 0.3, 12)
    w[:len(b)] += b
    return w


@sound("crash.wav")
def _():
    n = int(RATE * 0.7)
    return mix(noise(0.7, 0.7) * decay(n, 7), tone(80, 0.5, "sine", 0.5, 0.002, 0.3))


@sound("swoosh.wav")
def _():
    return sweep(1200, 400, 0.25, "sine", 0.05) + lowpass(noise(0.25, 0.4), 5) * env(int(RATE * 0.25), 0.05, 0.15)


# ---- Words with Cristy & Marshall: Cristy, Marshall and the word games ----

@sound("cristy.wav")
def _():
    # Cristy: a bright, quick, rising robot chirp.
    return seq([sweep(1400, 2100, 0.06, "sine", 0.3), sweep(1800, 2600, 0.07, "sine", 0.28)], 0.015)


@sound("marshall.wav")
def _():
    # Marshall: a low, friendly double boop.
    return seq([sweep(260, 220, 0.09, "tri", 0.45), sweep(330, 300, 0.11, "tri", 0.42)], 0.02)


@sound("right.wav")
def _():
    return melody(["C6", "E6", "G6"], 0.07, "bell", 0.35, 1.2)


@sound("clue.wav")
def _():
    return mix(bell(1568, 0.5, 0.35, 6), at(0.08, bell(2093, 0.4, 0.25, 7)))


@sound("slip.wav")
def _():
    n = int(RATE * 0.45)
    creak = sweep(420, 180, 0.45, "saw", 0.12) * env(n, 0.01, 0.1)
    return mix(creak, lowpass(noise(0.45, 0.25), 8) * decay(n, 5))


@sound("whoosh.wav")
def _():
    n = int(RATE * 0.35)
    return sweep(500, 1500, 0.35, "sine", 0.04) + lowpass(noise(0.35, 0.45), 4) * env(n, 0.12, 0.2)


@sound("catch.wav")
def _():
    return mix(tone(660, 0.05, "square", 0.15), at(0.03, bell(1760, 0.35, 0.35, 8)))


@sound("miss.wav")
def _():
    return sweep(500, 300, 0.18, "tri", 0.2)


@sound("time_up.wav")
def _():
    return melody(["G5", "E5", "C5"], 0.12, "bell", 0.35, 1.4)


WORD_FUN = ["menu_move.wav", "menu_select.wav", "menu_edge.wav", "menu_open.wav", "menu_close.wav",
            "saved.wav", "deleted.wav", "game_start.wav", "game_over.wav", "new_best.wav", "tick.wav",
            "wrong.wav", "pause.wav", "bump.wav", "card_flip.wav", "card_note.wav", "match.wav",
            "no_match.wav", "sign_in.wav", "splash.wav", "cristy.wav", "marshall.wav", "right.wav",
            "clue.wav", "slip.wav", "whoosh.wav", "catch.wav", "miss.wav", "time_up.wav", "crash.wav", "footsteps.wav"]


# ---- Jokes with Sona ----

def drum(freq, sec, vol=0.6, rate=14.0):
    """A tom or kick: a falling sine with a click."""
    n = int(RATE * sec)
    f = freq * (1 + 0.8 * np.exp(-np.arange(n) / RATE * 40))
    ph = 2 * np.pi * np.cumsum(f) / RATE
    body = np.sin(ph) * decay(n, rate) * vol
    click = noise(0.004, vol * 0.5)
    body[:len(click)] += click
    return body


def snare(sec=0.25, vol=0.5):
    n = int(RATE * sec)
    rattle = noise(sec, vol, "white") * decay(n, 18)
    return mix(rattle, drum(190, sec, vol * 0.5, 22))


def cymbal(sec=1.4, vol=0.35):
    n = int(RATE * sec)
    w = noise(sec, vol, "white")
    w = w - lowpass(w, 6)          # keep the bright part
    return w * decay(n, 3.2)


@sound("rimshot.wav")
def _():
    # Ba-dum-tss: two toms, then the snare and a crash together.
    return mix(drum(170, 0.3, 0.55), at(0.16, drum(120, 0.35, 0.6)),
               at(0.36, snare(0.3, 0.45)), at(0.36, cymbal(1.5, 0.3)))


@sound("knock.wav")
def _():
    # Three knocks on a wooden door.
    def knock():
        n = int(RATE * 0.12)
        thud = drum(95, 0.12, 0.7, 35)
        wood = lowpass(noise(0.12, 0.35), 3) * decay(n, 45)
        return mix(thud, wood)
    return mix(knock(), at(0.22, knock()), at(0.44, knock()))


@sound("drumroll.wav")
def _():
    # A short snare roll that gets louder.
    hits = [at(i * 0.045, snare(0.12, 0.12 + 0.012 * i)) for i in range(28)]
    return mix(*hits)


@sound("giggle.wav")
def _():
    # A little rising run of bells, for joke of the day and a new favorite.
    return melody(["C6", "E6", "G6", "C7"], 0.07, "bell", 0.3, 0.9)


JOKEBOOK = ["rimshot.wav", "knock.wav", "drumroll.wav", "giggle.wav"]


def main():
    os.makedirs(OUT, exist_ok=True)
    wanted = sys.argv[1:] or JOKEBOOK
    for name in wanted:
        w = SOUNDS[name]()
        peak = np.max(np.abs(w)) + 1e-9
        if peak > 0.95:
            w = w * (0.95 / peak)
        write(name, w)
        print("made", name, "%.2f s" % (len(w) / RATE))


if __name__ == "__main__":
    main()
