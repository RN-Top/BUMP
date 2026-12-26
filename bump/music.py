"""ElevenLabs Music: full songs, beat upload, stems.

Needs a paid ElevenLabs plan.
"""
import io
import zipfile

import requests

from .audio_io import pcm16, read_wav

BASE = "https://api.elevenlabs.io/v1"
MODEL = "music_v2_5"
STEM_FORMAT = "pcm_24000"
STEM_SR = 24000


def _check(r, what):
    if r.status_code != 200:
        msg = r.text[:400]
        raise RuntimeError(f"{what} failed ({r.status_code}): {msg}")


def compose(key, plan):
    """plan: {"chunks": [...]}. Returns mp3 bytes."""
    r = requests.post(
        f"{BASE}/music",
        headers={"xi-api-key": key},
        params={"output_format": "mp3_44100_128"},
        json={"composition_plan": plan, "model_id": MODEL},
        timeout=600,
    )
    _check(r, "Song generation")
    return r.content


def upload(key, data, name="beat.wav", mime="audio/wav"):
    """Uploads your beat so songs can follow it.
    Returns song_id."""
    r = requests.post(
        f"{BASE}/music/upload",
        headers={"xi-api-key": key},
        files={"file": (name, data, mime)},
        timeout=300,
    )
    _check(r, "Beat upload")
    return r.json()["song_id"]


def _to_array(name, data):
    if data[:4] == b"RIFF":
        x, sr = read_wav(data)
        return x, sr
    return pcm16(data), STEM_SR


def stems(key, mp3_bytes):
    """Splits a song into parts.
    Returns {name: (float array, sample rate)}."""
    r = requests.post(
        f"{BASE}/music/stem-separation",
        headers={"xi-api-key": key},
        params={"output_format": STEM_FORMAT},
        files={"file": ("song.mp3", mp3_bytes, "audio/mpeg")},
        timeout=600,
    )
    _check(r, "Stem separation")
    out = {}
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        for name in z.namelist():
            if name.endswith("/"):
                continue
            out[name] = _to_array(name, z.read(name))
    return out
