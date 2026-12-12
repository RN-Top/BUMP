"""Vocal effects: reverb, echo, pitch, harmonies,
glitch and lo-fi. NumPy only."""
import numpy as np

from .audio_io import SR

PRESETS = {
    "Clean": {},
    "Ethereal": {"reverb": 0.55, "octave_up": 0.35,
                 "air": True},
    "Dreamy doubles": {"reverb": 0.35, "doubles": 0.6,
                       "echo": 0.2},
    "Angel choir": {"reverb": 0.6, "octave_up": 0.3,
                    "fifth_up": 0.3, "doubles": 0.4},
    "Echo chamber": {"reverb": 0.3, "echo": 0.55},
    "Chipmunk": {"pitch": 5},
    "Demon": {"pitch": -5, "reverb": 0.25},
    "Glitch robot": {"crush": 0.6, "stutter": True,
                     "echo": 0.2},
    "Lo-fi phone": {"lofi": True},
}


def _pad(x, n):
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


N_FFT = 2048
HOP = 512


def _stft(x):
    win = np.hanning(N_FFT)
    xp = np.concatenate([np.zeros(N_FFT // 2), x,
                         np.zeros(N_FFT)])
    n = 1 + (len(xp) - N_FFT) // HOP
    idx = (np.arange(N_FFT)[None, :]
           + HOP * np.arange(n)[:, None])
    return np.fft.rfft(xp[idx] * win, axis=1)


def _istft(spec, length):
    win = np.hanning(N_FFT)
    frames = np.fft.irfft(spec, N_FFT, axis=1) * win
    n = len(frames)
    out = np.zeros(N_FFT + HOP * (n - 1))
    norm = np.zeros_like(out)
    for i in range(n):
        a = i * HOP
        out[a: a + N_FFT] += frames[i]
        norm[a: a + N_FFT] += win ** 2
    norm[norm < 1e-6] = 1.0
    out = out / norm
    start = N_FFT // 2
    return out[start: start + length]


def _stretch(x, factor):
    """Phase vocoder: makes x `factor` times longer,
    same pitch."""
    spec = _stft(x)
    n_bins = spec.shape[1]
    steps = np.arange(0, len(spec) - 1, 1.0 / factor)
    omega = 2 * np.pi * HOP * np.arange(n_bins) / N_FFT
    phase = np.angle(spec[0])
    out = np.empty((len(steps), n_bins), dtype=complex)
    for i, t in enumerate(steps):
        k = int(t)
        frac = t - k
        a, b = spec[k], spec[k + 1]
        mag = (1 - frac) * np.abs(a) + frac * np.abs(b)
        out[i] = mag * np.exp(1j * phase)
        d = np.angle(b) - np.angle(a) - omega
        d -= 2 * np.pi * np.round(d / (2 * np.pi))
        phase = phase + omega + d
    return _istft(out, int(round(len(x) * factor)))


def pitch_shift(x, semitones):
    """Changes pitch, keeps the timing."""
    if abs(semitones) < 0.01 or len(x) < N_FFT:
        return np.array(x, dtype=np.float64)
    r = 2 ** (semitones / 12.0)
    longer = _stretch(np.asarray(x, dtype=np.float64), r)
    pos = np.linspace(0, len(longer) - 1, len(x))
    return np.interp(pos, np.arange(len(longer)), longer)


def reverb(x, amount, seconds=2.2):
    if amount <= 0:
        return x
    n = int(seconds * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(5)
    ir = rng.standard_normal(n) * np.exp(-t * 3.2)
    ir[0] = 0.0
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, size)
                       * np.fft.rfft(ir, size), size)
    wet = wet[: len(x) + n]
    dry = _pad(x, len(wet))
    return dry * (1 - amount * 0.5) + wet * amount * 0.6


def echo(x, amount, delay=0.33, taps=5):
    if amount <= 0:
        return x
    d = int(delay * SR)
    out = _pad(x, len(x) + d * taps)
    for i in range(1, taps + 1):
        g = amount * (0.55 ** (i - 1)) * 0.7
        out[i * d: i * d + len(x)] += x * g
    return out


def doubles(x, amount):
    """Two slightly detuned, offset copies = thick."""
    if amount <= 0:
        return x
    a = pitch_shift(x, 0.12)
    b = pitch_shift(x, -0.12)
    da, db = int(0.018 * SR), int(0.027 * SR)
    out = x.copy()
    out[da:] += a[:-da] * amount * 0.6
    out[db:] += b[:-db] * amount * 0.6
    return out


def crush(x, amount):
    if amount <= 0:
        return x
    bits = 16 - amount * 12
    q = 2 ** (bits - 1)
    hold = 1 + int(amount * 12)
    y = np.round(x * q) / q
    y = np.repeat(y[::hold], hold)[: len(x)]
    return y


def stutter(x, sr=SR):
    """Repeats a short slice now and then."""
    out = x.copy()
    block = int(0.5 * sr)
    piece = int(0.06 * sr)
    for i, start in enumerate(range(0, len(x) - block,
                                    block)):
        if i % 4 == 3:
            s = x[start: start + piece]
            for k in range(4):
                a = start + k * piece
                out[a: a + piece] = s
    return out


def lofi(x):
    """Thin, boxy, like an old phone."""
    k = 9
    low = np.convolve(x, np.ones(k) / k, mode="same")
    k2 = 160
    rumble = np.convolve(low, np.ones(k2) / k2, mode="same")
    y = low - rumble
    return np.tanh(y * 3.0) * 0.5


def air(x):
    """Adds breathy top end."""
    k = 6
    smooth = np.convolve(x, np.ones(k) / k, mode="same")
    return x + (x - smooth) * 0.8


def apply(x, s):
    """s: settings dict (see PRESETS)."""
    x = np.asarray(x, dtype=np.float64)
    if s.get("pitch"):
        x = pitch_shift(x, s["pitch"])
    layers = x.copy()
    if s.get("octave_up"):
        layers += pitch_shift(x, 12) * s["octave_up"]
    if s.get("fifth_up"):
        layers += pitch_shift(x, 7) * s["fifth_up"]
    x = layers
    if s.get("doubles"):
        x = doubles(x, s["doubles"])
    if s.get("air"):
        x = air(x)
    if s.get("lofi"):
        x = lofi(x)
    if s.get("crush"):
        x = crush(x, s["crush"])
    if s.get("stutter"):
        x = stutter(x)
    if s.get("echo"):
        x = echo(x, s["echo"])
    if s.get("reverb"):
        x = reverb(x, s["reverb"])
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    if peak > 0.98:
        x = x * (0.98 / peak)
    return x
