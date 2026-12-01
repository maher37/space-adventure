"""Synthesizes the PLACEHOLDER music and sound effects (chiptune style).

Run:  python3 tools/make_placeholder_audio.py      (needs numpy and ffmpeg)
Writes .ogg files to game/audio/. Replace any of them with real audio of the same name later.
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

RATE = 22050
OUT = os.path.join(os.path.dirname(__file__), "..", "game", "audio")
rng = np.random.default_rng(3)

NOTES = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def freq(note: str) -> float:
    """'A4' -> 440.0. Accepts sharps like 'C#5'."""
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NOTES[name] + 12 * (octave - 4) - 9) / 12)


def t(seconds: float) -> np.ndarray:
    return np.arange(int(RATE * seconds)) / RATE


def square(f, seconds, duty=0.25):
    return np.where((t(seconds) * f) % 1.0 < duty, 1.0, -1.0)


def triangle(f, seconds):
    x = (t(seconds) * f) % 1.0
    return 4 * np.abs(x - 0.5) - 1


def noise(seconds):
    return rng.uniform(-1, 1, len(t(seconds)))


def env(sig, attack=0.005, release=0.05, sustain=1.0):
    n = len(sig)
    e = np.full(n, sustain)
    a, r = int(RATE * attack), int(RATE * release)
    if a:
        e[:a] = np.linspace(0, sustain, a)
    if r and r < n:
        e[-r:] = np.linspace(sustain, 0, r)
    return sig * e


def decay(sig, rate):
    return sig * np.exp(-t(len(sig) / RATE) * rate)


def slide(f0, f1, seconds, kind="square"):
    """A pitch sweep from f0 to f1."""
    tt = t(seconds)
    f = np.linspace(f0, f1, len(tt))
    phase = np.cumsum(f) / RATE
    if kind == "sine":
        return np.sin(2 * np.pi * phase)
    if kind == "triangle":
        return 4 * np.abs(phase % 1.0 - 0.5) - 1
    return np.where(phase % 1.0 < 0.5, 1.0, -1.0)


def mix_at(track, sig, start_s):
    i = int(start_s * RATE)
    end = min(len(track), i + len(sig))
    track[i:end] += sig[: end - i]


def write_ogg(name, sig, loop=False):
    os.makedirs(OUT, exist_ok=True)
    sig = sig / max(1e-9, np.max(np.abs(sig))) * 0.85
    pcm = (sig * 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        with wave.open(tmp.name, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        path = os.path.join(OUT, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-c:a", "libvorbis",
                        "-q:a", "4", path], check=True)
    os.remove(tmp.name)
    print("wrote", os.path.relpath(path, os.path.join(OUT, "..", "..")), f"{len(sig) / RATE:.1f}s")


# ---- Music: "Galley Muzak", a jaunty space-lounge loop. A minor: Am F C G. ----------------------
def galley_music():
    bpm = 112
    beat = 60 / bpm
    bars = 16
    track = np.zeros(int(RATE * beat * 4 * bars))
    chords = [["A2", "C3", "E3"], ["F2", "A2", "C3"], ["C3", "E3", "G3"], ["G2", "B2", "D3"]]
    # Melody in eighth notes, one string per bar; "-" holds, "." rests.
    melody = [
        "E5 . A4 C5 E5 - D5 C5", "C5 . F4 A4 C5 - A4 .", "G4 . C5 E5 G5 - E5 D5", "D5 - B4 G4 D5 - . .",
        "E5 . A4 C5 E5 - G5 E5", "F5 - E5 D5 C5 - A4 .", "G4 C5 E5 G5 E5 - C5 .", "D5 - - B4 G4 - . .",
        "A5 . G5 E5 C5 - E5 .", "F5 . E5 C5 A4 - C5 .", "E5 . D5 C5 G4 - C5 .", "D5 . B4 D5 G5 - - .",
        "E5 . A4 C5 E5 - D5 C5", "C5 . F4 A4 C5 - A4 .", "G4 C5 E5 G5 B4 - D5 .", "A4 - - - . . . .",
    ]
    eighth = beat / 2
    for bar in range(bars):
        bar_start = bar * beat * 4
        chord = chords[bar % 4]
        # Bass: root on 1 and 3, fifth on 2 and 4 (triangle wave).
        root, fifth = chord[0], chord[2]
        for b, note in enumerate([root, fifth, root, fifth]):
            mix_at(track, env(triangle(freq(note), beat * 0.9), release=0.08) * 0.55, bar_start + b * beat)
        # Soft off-beat chord stabs.
        for b in range(4):
            stab = sum(square(freq(n) * 2, eighth * 0.6, duty=0.5) for n in chord) / 3
            mix_at(track, decay(env(stab, release=0.03), 18) * 0.12, bar_start + b * beat + eighth)
        # Drums: kick on 1 and 3, snare on 2 and 4, hats on eighths.
        for b in range(4):
            if b % 2 == 0:
                mix_at(track, decay(slide(140, 45, 0.18, "sine"), 14) * 0.7, bar_start + b * beat)
            else:
                mix_at(track, decay(noise(0.15), 28) * 0.28, bar_start + b * beat)
        for e in range(8):
            mix_at(track, decay(noise(0.04), 90) * 0.09, bar_start + e * eighth)
        # Lead melody.
        steps = melody[bar].split()
        for i, step in enumerate(steps):
            if step in ("-", "."):
                continue
            hold = 1
            while i + hold < len(steps) and steps[i + hold] == "-":
                hold += 1
            length = eighth * hold * 0.92
            tone = square(freq(step), length, duty=0.25) * 0.8 + triangle(freq(step) * 2, length) * 0.2
            # A little vibrato-free echo for that lounge feel.
            note = env(tone, release=0.04) * 0.32
            mix_at(track, note, bar_start + i * eighth)
            mix_at(track, note * 0.25, bar_start + i * eighth + eighth * 1.5)
    write_ogg("music_galley", track, loop=True)


# ---- Sound effects -------------------------------------------------------------------------------
def sfx():
    write_ogg("sfx_coin", np.concatenate([env(square(freq("B5"), 0.07), release=0.01),
                                          decay(env(square(freq("E6"), 0.35)), 9)]) * 0.6)
    write_ogg("sfx_pickup", np.concatenate([env(square(freq(n), 0.05), release=0.01)
                                            for n in ["C5", "E5", "G5", "C6"]]) * 0.5)
    write_ogg("sfx_clunk", decay(slide(160, 60, 0.25, "triangle") + noise(0.25) * 0.4, 16))
    write_ogg("sfx_beep_ok", np.concatenate([env(square(freq("E5"), 0.09, 0.5)), np.zeros(800),
                                             env(square(freq("A5"), 0.16, 0.5))]) * 0.5)
    write_ogg("sfx_buzz_no", env(square(110, 0.35, 0.5) * 0.6 + square(117, 0.35, 0.5) * 0.4, release=0.05))
    alarm = np.concatenate([slide(600, 900, 0.25) for _ in range(4)])
    write_ogg("sfx_alarm", env(alarm, release=0.1) * 0.5)
    whoosh = noise(1.2) * np.linspace(0.2, 1.0, len(t(1.2))) ** 2
    write_ogg("sfx_whoosh", env(np.convolve(whoosh, np.ones(12) / 12, mode="same"), release=0.3))
    write_ogg("sfx_fall", env(slide(900, 80, 1.1, "square") * 0.5, release=0.2))
    write_ogg("sfx_door", decay(noise(0.5) * 0.5 + slide(90, 140, 0.5, "triangle"), 4))
    write_ogg("sfx_click", decay(square(1200, 0.03, 0.5), 80) * 0.4)
    # Death jingle: a sad descending "wah wah wah wahhh".
    jingle = np.concatenate([env(slide(freq(a), freq(b), dur, "square"), release=0.05)
                             for a, b, dur in [("G4", "F#4", 0.35), ("F#4", "F4", 0.35),
                                               ("F4", "E4", 0.35), ("E4", "D#4", 1.0)]])
    write_ogg("sfx_death", jingle * 0.6)


if __name__ == "__main__":
    galley_music()
    sfx()
