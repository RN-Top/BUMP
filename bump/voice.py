"""ElevenLabs voice cloning + speech-to-speech.

Runs in ElevenLabs' cloud, so no GPU is needed here.
"""
import base64

import requests

from .audio_io import pcm16, resample, SR

BASE = "https://api.elevenlabs.io/v1"
STS_MODEL = "eleven_multilingual_sts_v2"
OUT_FORMAT = "pcm_24000"
OUT_SR = 24000


def _check(r, what):
    if r.status_code != 200:
        msg = r.text[:300]
        raise RuntimeError(f"{what} failed ({r.status_code}): {msg}")


def list_voices(key):
    r = requests.get(f"{BASE}/voices",
                     headers={"xi-api-key": key}, timeout=30)
    _check(r, "Loading voices")
    voices = r.json().get("voices", [])
    return {v["name"]: v["voice_id"] for v in voices}


def clone_voice(key, name, samples):
    """samples: list of (filename, bytes). Returns voice_id."""
    files = [
        ("files", (fn, data, "application/octet-stream"))
        for fn, data in samples
    ]
    r = requests.post(
        f"{BASE}/voices/add",
        headers={"xi-api-key": key},
        data={"name": name},
        files=files,
        timeout=120,
    )
    _check(r, "Voice cloning")
    return r.json()["voice_id"]


def design_previews(key, description, text):
    """Describe a voice, get back a few previews.

    Returns list of (generated_voice_id, mp3 bytes).
    """
    r = requests.post(
        f"{BASE}/text-to-voice/create-previews",
        headers={"xi-api-key": key},
        json={"voice_description": description,
              "text": text},
        timeout=120,
    )
    _check(r, "Voice design")
    out = []
    for p in r.json().get("previews", []):
        audio = base64.b64decode(p["audio_base_64"])
        out.append((p["generated_voice_id"], audio))
    return out


def save_designed(key, name, description, gen_id):
    """Keep a preview as a real voice. Returns voice_id."""
    r = requests.post(
        f"{BASE}/text-to-voice/create-voice-from-preview",
        headers={"xi-api-key": key},
        json={"voice_name": name,
              "voice_description": description,
              "generated_voice_id": gen_id},
        timeout=60,
    )
    _check(r, "Saving voice")
    return r.json()["voice_id"]


def convert(key, voice_id, wav_bytes):
    """Your take in, your cloned voice out (float array)."""
    r = requests.post(
        f"{BASE}/speech-to-speech/{voice_id}",
        headers={"xi-api-key": key},
        params={"output_format": OUT_FORMAT},
        data={"model_id": STS_MODEL},
        files={"audio": ("take.wav", wav_bytes, "audio/wav")},
        timeout=180,
    )
    _check(r, "Voice conversion")
    return resample(pcm16(r.content), OUT_SR, SR)
