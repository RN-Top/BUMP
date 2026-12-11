"""Drum sounds made with NumPy. No torch, no GPU."""
import numpy as np

SR = 44100


def _t(sec):
    return np.arange(int(SR * sec)) / SR


def _noise(n, seed):
    rng = np.random.default_rng(seed)
    return rng.uniform(-1.0, 1.0, n)


def _highpass(x):
    """Very simple high-pass: keep the fast changes."""
    return np.diff(x, prepend=0.0)


def fade(x, n=64):
    """Short fade-out so cut sounds don't click."""
    x = np.array(x, dtype=np.float64)
    n = min(n, len(x))
    if n > 0:
        x[-n:] *= np.linspace(1.0, 0.0, n)
    return x


def eight08(freq=43.65, decay=1.2):
    t = _t(decay)
    f = freq * (1.0 + 0.6 * np.exp(-t * 40.0))
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t * (3.0 / decay))
    x = np.sin(phase) * env
    return fade(np.tanh(x * 2.2) * 0.8)


def kick():
    t = _t(0.45)
    f = 50.0 + 110.0 * np.exp(-t * 30.0)
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t * 9.0)
    click = np.exp(-t * 300.0) * 0.3
    return fade(body + click)


def snare():
    t = _t(0.25)
    tone = np.sin(2 * np.pi * 185.0 * t)
    tone *= np.exp(-t * 25.0) * 0.5
    noise = _highpass(_noise(len(t), 11))
    noise *= np.exp(-t * 18.0) * 0.9
    return fade(tone + noise)


def clap():
    t = _t(0.3)
    noise = _highpass(_noise(len(t), 23))
    env = np.exp(-t * 14.0) * 0.6
    for d in (0.0, 0.011, 0.022):
        on = t >= d
        env[on] += np.exp(-(t[on] - d) * 120.0)
    return fade(noise * env * 0.35)


def hat(open_hat=False):
    sec = 0.35 if open_hat else 0.06
    t = _t(sec)
    noise = _highpass(_highpass(_noise(len(t), 37)))
    rate = 9.0 if open_hat else 70.0
    return fade(noise * np.exp(-t * rate) * 0.3)
