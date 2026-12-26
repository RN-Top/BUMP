"""Turns an uploaded beat (WAV, MP3, M4A, ...) into
audio the app can mix.

WAV works with no extras. Other formats use ffmpeg,
which Streamlit Cloud installs from packages.txt.
"""
import shutil
import subprocess

import numpy as np

from .audio_io import SR, read_wav, resample

MAX_SECONDS = 6 * 60


def has_ffmpeg():
    return shutil.which("ffmpeg") is not None


def _ffmpeg(data):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error",
           "-i", "pipe:0", "-t", str(MAX_SECONDS),
           "-f", "s16le", "-ac", "1", "-ar", str(SR),
           "pipe:1"]
    p = subprocess.run(cmd, input=data, capture_output=True,
                       timeout=120)
    if p.returncode != 0 or not p.stdout:
        raise RuntimeError("Couldn't read that file. Try "
                           "a WAV or MP3.")
    raw = p.stdout[: len(p.stdout) // 2 * 2]
    return np.frombuffer(raw, dtype="<i2") / 32768.0


def load(data):
    """Bytes of any audio file -> mono floats at SR."""
    if data[:4] == b"RIFF":
        try:
            x, sr = read_wav(data)
            return resample(x, sr, SR)[: MAX_SECONDS * SR]
        except Exception:
            pass  # odd WAV types: let ffmpeg try
    if not has_ffmpeg():
        raise RuntimeError("This file type needs ffmpeg. "
                           "Upload a WAV, or add packages.txt "
                           "with the line: ffmpeg")
    return _ffmpeg(data)
