"""Pack a whole song into one .zip file and back.

Streamlit Cloud forgets files when it restarts, so
songs are saved as a download you keep on your phone.
"""
import io
import json
import zipfile

from .sequencer import TRACKS
from .ui_lyrics import SECTIONS

VERSION = 1
SETTINGS = ["bpm", "bars", "swing", "note", "decay"]
AUDIO = {"take_wav": "take.wav", "mix_wav": "mix.wav"}


def state_keys():
    keys = ["song_title", "style_tags", "style_notes"]
    keys += SETTINGS
    keys += [f"sec_{s}" for s in SECTIONS]
    keys += [f"grid_{t}" for t in TRACKS]
    keys += [f"lvl_{t}" for t in TRACKS]
    return keys


def pack(state):
    data = {k: state.get(k) for k in state_keys()}
    data["bump7s_version"] = VERSION
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w",
                         zipfile.ZIP_DEFLATED) as z:
        z.writestr("song.json", json.dumps(data, indent=2))
        if state.get("beat_wav"):
            z.writestr("beat.wav", state["beat_wav"])
        for k, fn in AUDIO.items():
            if state.get(k):
                z.writestr(fn, state[k])
    return buf.getvalue()


def unpack(blob):
    """Returns (settings dict, audio dict)."""
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        data = json.loads(z.read("song.json"))
        names = set(z.namelist())
        audio = {k: z.read(fn) for k, fn in AUDIO.items()
                 if fn in names}
    allowed = set(state_keys())
    settings = {k: v for k, v in data.items()
                if k in allowed and v is not None}
    return settings, audio


def file_name(title):
    clean = "".join(c for c in (title or "song")
                    if c.isalnum() or c in " _-")
    clean = clean.strip().replace(" ", "_") or "song"
    return f"{clean}.bump7s.zip"
