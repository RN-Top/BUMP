"""WAV helpers using only the standard library and NumPy."""
import io
import wave

import numpy as np

SR = 44100


def to_wav(x, sr=SR):
    """Float array (-1..1) to 16-bit mono WAV bytes."""
    x = np.clip(np.asarray(x, dtype=np.float64), -1.0, 1.0)
    pcm = (x * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


def _int24(raw):
    b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
    b = b.astype(np.int32)
    v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
    v = np.where(v >= 1 << 23, v - (1 << 24), v)
    return v / 8388608.0


def read_wav(data):
    """WAV bytes to (mono float array, sample rate)."""
    with wave.open(io.BytesIO(data), "rb") as w:
        ch = w.getnchannels()
        width = w.getsampwidth()
        sr = w.getframerate()
        raw = w.readframes(w.getnframes())
    if width == 2:
        x = np.frombuffer(raw, dtype="<i2") / 32768.0
    elif width == 3:
        x = _int24(raw)
    elif width == 4:
        x = np.frombuffer(raw, dtype="<i4") / 2147483648.0
    elif width == 1:
        u = np.frombuffer(raw, dtype=np.uint8)
        x = (u.astype(np.float64) - 128.0) / 128.0
    else:
        raise ValueError(f"Unsupported WAV width: {width}")
    if ch > 1:
        x = x[: len(x) // ch * ch].reshape(-1, ch).mean(axis=1)
    return np.asarray(x, dtype=np.float64), sr


def pcm16(raw):
    """Raw 16-bit little-endian PCM bytes to floats."""
    raw = raw[: len(raw) // 2 * 2]
    return np.frombuffer(raw, dtype="<i2") / 32768.0


def resample(x, sr_in, sr_out=SR):
    if sr_in == sr_out or len(x) == 0:
        return np.asarray(x, dtype=np.float64)
    n_out = int(round(len(x) * sr_out / sr_in))
    old = np.linspace(0.0, 1.0, len(x))
    new = np.linspace(0.0, 1.0, n_out)
    return np.interp(new, old, x)


def normalize(x, peak=0.9):
    m = float(np.max(np.abs(x))) if len(x) else 0.0
    if m < 1e-9:
        return x
    return x * (peak / m)


def db_gain(db):
    return 10.0 ** (db / 20.0)
