"""Turns the 16-step grid into one loopable beat."""
import numpy as np

from . import synth, synthkeys
from .audio_io import SR, normalize

TRACKS = ["808", "Kick", "Snare", "Clap", "Hat", "Open Hat"]

# These cut themselves off when they hit again
CHOKE = {"808", "Open Hat"}

NOTES = {
    "C1": 32.70,
    "D1": 36.71,
    "E1": 41.20,
    "F1": 43.65,
    "G1": 49.00,
    "A1": 55.00,
    "B1": 61.74,
}


def step_len(bpm):
    """Seconds per 16th-note step."""
    return 60.0 / bpm / 4.0


def kit(note="F1", decay=1.2):
    return {
        "808": synth.eight08(NOTES[note], decay),
        "Kick": synth.kick(),
        "Snare": synth.snare(),
        "Clap": synth.clap(),
        "Hat": synth.hat(False),
        "Open Hat": synth.hat(True),
    }


def _hits(steps, bars, sl, swing):
    out = []
    for bar in range(bars):
        for s in steps:
            t = (bar * 16 + s) * sl
            if s % 2 == 1:
                t += swing * sl
            out.append(int(round(t * SR)))
    return sorted(out)


def _add_keys(out, keys, bars, sl, swing):
    """keys: (sound, ((midi, steps), ...), length, level)."""
    sound, notes, length, level = keys
    if not notes or level <= 0:
        return
    secs = round(length * sl, 4)
    for midi, steps in notes:
        snd = synthkeys.tone(midi, secs, sound) * level
        for pos in _hits(sorted(steps), bars, sl, swing):
            out[pos: pos + len(snd)] += snd[: len(out) - pos]


def render(pattern, bpm=140, bars=2, swing=0.0,
           levels=None, note="F1", decay=1.2, keys=None):
    """pattern: {track: [0-based steps]}. Returns floats.

    keys: optional 80s synth part (see _add_keys).
    The sound that rings past the end is folded back
    onto the start, so the beat loops with no gap.
    """
    levels = levels or {}
    sounds = kit(note, decay)
    sl = step_len(bpm)
    total = int(round(16 * bars * sl * SR))
    extra = max(len(s) for s in sounds.values()) + 1
    if keys:
        extra = max(extra, int(keys[2] * sl * SR) + 2)
    out = np.zeros(total + extra)
    if keys:
        _add_keys(out, keys, bars, sl, swing)

    for name in TRACKS:
        steps = sorted(set(pattern.get(name, [])))
        if not steps:
            continue
        hits = _hits(steps, bars, sl, swing)
        snd = sounds[name] * levels.get(name, 1.0)
        for i, pos in enumerate(hits):
            seg = snd
            if name in CHOKE:
                if i + 1 < len(hits):
                    nxt = hits[i + 1]
                else:
                    nxt = hits[0] + total
                seg = synth.fade(snd[: max(1, nxt - pos)])
            out[pos: pos + len(seg)] += seg

    body = out[:total].copy()
    tail = out[total:]
    for start in range(0, len(tail), total):
        chunk = tail[start: start + total]
        body[: len(chunk)] += chunk
    return normalize(body, 0.9)
