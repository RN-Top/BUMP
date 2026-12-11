"""Puts your vocal on top of the beat."""
import numpy as np

from .audio_io import SR, db_gain


def gate(x, threshold_db=-30.0, sr=SR):
    """Quiets the gaps between your lines, where only
    beat bleed from the phone speaker is left."""
    x = np.asarray(x, dtype=np.float64)
    win = max(1, int(sr * 0.02))
    n = len(x) // win
    if n == 0:
        return x
    frames = x[: n * win].reshape(n, win)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    peak = float(np.max(rms))
    level = 20 * np.log10(rms / peak)
    gain = np.where(level > threshold_db, 1.0, 0.08)
    # open fast, close slow, so words aren't clipped
    smooth = np.copy(gain)
    for i in range(1, n):
        if smooth[i] < smooth[i - 1]:
            smooth[i] = smooth[i - 1] * 0.85 + gain[i] * 0.15
    curve = np.repeat(smooth, win)
    out = x.copy()
    out[: n * win] *= curve
    return out


def mix(beat, vocal, vocal_db=2.0, beat_db=-4.0,
        offset=0.0, sr=SR):
    """offset > 0 moves the vocal later, < 0 earlier.

    The beat loops until the vocal is done.
    """
    v = np.asarray(vocal, dtype=np.float64)
    v = (v - np.mean(v)) * db_gain(vocal_db) if len(v) else v
    b = np.asarray(beat, dtype=np.float64) * db_gain(beat_db)

    shift = int(round(offset * sr))
    if shift > 0:
        v = np.concatenate([np.zeros(shift), v])
    elif shift < 0:
        v = v[-shift:]

    n = max(len(v), len(b))
    if len(b) and len(b) < n:
        reps = int(np.ceil(n / len(b)))
        b = np.tile(b, reps)
    b = b[:n]
    if len(b) < n:
        b = np.concatenate([b, np.zeros(n - len(b))])
    if len(v) < n:
        v = np.concatenate([v, np.zeros(n - len(v))])

    out = b + v
    peak = float(np.max(np.abs(out))) if n else 0.0
    if peak > 0.98:
        out = out * (0.98 / peak)
    return out
