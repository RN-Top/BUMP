"""Pack a whole song into one .zip file and back.

Streamlit Cloud forgets files when it restarts, so
songs are saved as a download you keep on your phone.
"""
import io
import json
import zipfile

from .sequencer import TRACKS

VERSION = 2
SETTINGS = ["bpm", "bars", "swing", "note", "decay"]
AUDIO = {"take_wav": "take.wav", "mix_wav": "mix.wav",
         "song_mp3": "song.mp3", "voiced_wav": "voiced.wav"}

# Section boxes from version 1 song files
OLD_SECTIONS = ["Intro", "Verse 1", "Hook", "Verse 2",
                "Bridge", "Outro"]


def state_keys():
    keys = ["song_title", "style_text", "vocal_text",
            "lyrics"]
    keys += SETTINGS
    keys += [f"grid_{t}" for t in TRACKS]
    keys += [f"lvl_{t}" for t in TRACKS]
    keys += ["synth_sound", "synth_root", "synth_scale",
             "synth_oct", "synth_len", "lvl_Synth"]
    keys += [f"synth_row_{i}" for i in range(8)]
    keys += ["kb_notes"]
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


def _upgrade(data):
    """Turns a version 1 file into one style box and
    one lyrics box."""
    if "lyrics" not in data:
        parts = []
        for name in OLD_SECTIONS:
            text = (data.get(f"sec_{name}") or "").strip()
            if text:
                parts.append(f"[{name}]\n{text}")
        data["lyrics"] = "\n\n".join(parts)
    if "style_text" not in data:
        tags = ", ".join(data.get("style_tags") or [])
        notes = (data.get("style_notes") or "").strip()
        data["style_text"] = ". ".join(
            p for p in (tags, notes) if p)
    return data


def unpack(blob):
    """Returns (settings dict, audio dict)."""
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        data = json.loads(z.read("song.json"))
        names = set(z.namelist())
        audio = {k: z.read(fn) for k, fn in AUDIO.items()
                 if fn in names}
    data = _upgrade(data)
    allowed = set(state_keys())
    settings = {k: v for k, v in data.items()
                if k in allowed and v is not None}
    return settings, audio


def file_name(title):
    clean = "".join(c for c in (title or "song")
                    if c.isalnum() or c in " _-")
    clean = clean.strip().replace(" ", "_") or "song"
    return f"{clean}.bump7s.zip"
