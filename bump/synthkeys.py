"""80s-style synth keys made with NumPy."""
from functools import lru_cache

import numpy as np

from .audio_io import SR

SOUNDS = ["80s Saw Lead", "Square Lead", "Brass Stab",
          "Soft Pad", "Synth Bass", "Bell Keys"]

NAMES = ["C", "C#", "D", "D#", "E", "F",
         "F#", "G", "G#", "A", "A#", "B"]
SCALES = {
    "Minor": [0, 2, 3, 5, 7, 8, 10],
    "Major": [0, 2, 4, 5, 7, 9, 11],
    "Minor Pentatonic": [0, 3, 5, 7, 10],
    "Major Pentatonic": [0, 2, 4, 7, 9],
}
ROWS = 8


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12.0)


def note_name(midi):
    return f"{NAMES[midi % 12]}{midi // 12 - 1}"


def scale_notes(root, scale, octave):
    """8 MIDI notes, low to high, for the piano roll."""
    base = 12 * (octave + 1) + NAMES.index(root)
    steps = SCALES[scale]
    out = []
    i = 0
    while len(out) < ROWS:
        out.append(base + steps[i % len(steps)]
                   + 12 * (i // len(steps)))
        i += 1
    return out


def _saw(f, t):
    return 2.0 * ((f * t) % 1.0) - 1.0


def _square(f, t):
    return np.sign(np.sin(2 * np.pi * f * t))


def _lowpass(x, amount):
    """Smoothing filter: amount near 1 = darker."""
    k = 1 + int(amount * 24)
    if k <= 1:
        return x
    kernel = np.ones(k) / k
    return np.convolve(x, kernel, mode="same")


def _env(n, attack, release, sustain=1.0):
    e = np.full(n, sustain)
    a = min(n, int(attack * SR))
    r = min(n - a, int(release * SR))
    if a:
        e[:a] = np.linspace(0.0, sustain, a)
    if r > 0:
        e[n - r:] *= np.linspace(1.0, 0.0, r)
    return e


@lru_cache(maxsize=256)
def tone(midi, seconds, sound):
    """One note. Cached, so repeats are instant.
    Don't change the array you get back."""
    f = freq(midi)
    n = max(64, int(seconds * SR))
    t = np.arange(n) / SR
    if sound == "80s Saw Lead":
        x = (_saw(f, t) + _saw(f * 1.006, t)
             + _saw(f * 0.994, t)) / 3
        x = _lowpass(x, 0.55) * _env(n, 0.005, 0.08)
    elif sound == "Square Lead":
        x = _square(f, t) * 0.6
        x = _lowpass(x, 0.6) * _env(n, 0.003, 0.05)
    elif sound == "Brass Stab":
        x = (_saw(f, t) + _saw(f * 1.01, t)) / 2
        bright = np.exp(-t * 6.0)
        x = (_lowpass(x, 0.85) * (1 - bright)
             + _lowpass(x, 0.4) * bright)
        x *= _env(n, 0.02, 0.1)
    elif sound == "Soft Pad":
        x = (_saw(f, t) + _saw(f * 1.004, t)
             + _saw(f * 0.996, t) + _saw(f * 2.003, t) * 0.4)
        x = _lowpass(x / 3.4, 0.9) * _env(n, 0.25, 0.4)
    elif sound == "Synth Bass":
        f = f / 2
        x = (_saw(f, t) + _square(f, t) * 0.5) / 1.5
        x = _lowpass(x, 0.8) * _env(n, 0.003, 0.06)
    else:  # Bell Keys
        x = (np.sin(2 * np.pi * f * t)
             + 0.5 * np.sin(2 * np.pi * f * 2.76 * t)
             * np.exp(-t * 8))
        x *= np.exp(-t * 3.0) * _env(n, 0.002, 0.05)
    return x * 0.45
