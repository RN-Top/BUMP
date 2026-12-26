"""Beat tab: upload your own beat instead of (or on
top of) the grid."""
import hashlib

import numpy as np
import streamlit as st

from . import decode
from . import sequencer as seq
from .audio_io import SR, normalize, to_wav

TYPES = ["wav", "mp3", "m4a", "aac", "ogg", "flac"]


@st.cache_data(max_entries=4, show_spinner=False)
def _decode(data):
    return decode.load(data)


def _with_keys(beat, args, keys_level):
    """Lays your keyboard notes over the uploaded beat,
    looped at the BPM you set."""
    pattern, bpm, bars, swing, levels, note, decay, keys = args
    if not keys:
        return beat
    synth = seq.render({}, bpm, bars, swing, levels,
                       note, decay, keys)
    reps = int(np.ceil(len(beat) / max(1, len(synth))))
    synth = np.tile(synth, reps)[: len(beat)]
    return normalize(beat + synth * keys_level, 0.9)


def render():
    """Shows the uploader. Returns the uploaded beat
    (floats) if it should be used, else None."""
    with st.expander("⬆️ Upload your own beat",
                     expanded=bool(
                         st.session_state.get("up_beat"))):
        f = st.file_uploader("Beat file (WAV, MP3, M4A...)",
                             type=TYPES, key="up_file")
        if f is None:
            st.session_state.pop("up_beat", None)
            st.caption("Upload a beat and it replaces the "
                       "grid beat everywhere: Booth, mixing "
                       "and Build it around my beat.")
            return None
        data = f.getvalue()
        tag = hashlib.md5(data).hexdigest()
        if st.session_state.get("up_tag") != tag:
            st.session_state["up_tag"] = tag
            st.session_state["use_upload"] = True
        try:
            with st.spinner("Reading your beat..."):
                beat = _decode(data)
        except Exception as e:
            st.error(str(e))
            return None
        secs = len(beat) / SR
        st.caption(f"{f.name}: {int(secs // 60)}:"
                   f"{int(secs % 60):02d} long.")
        st.session_state["up_beat"] = True
        use = st.checkbox("Use my uploaded beat",
                          key="use_upload")
        st.checkbox("Play my keyboard notes over it",
                    key="up_keys", value=True)
        st.caption("Set BPM above to your beat's tempo so "
                   "keyboard notes and Record live line up.")
        return beat if use else None


def apply(beat, args):
    """Puts the uploaded beat where the grid beat was.
    Done once per change, then reused, so long songs
    don't slow the app down."""
    keys_on = st.session_state.get("up_keys", True)
    memo = (st.session_state.get("up_tag"),
            repr(args[1:]) if keys_on else None)
    if st.session_state.get("up_memo") != memo:
        out = _with_keys(beat, args, 0.5) if keys_on else beat
        st.session_state["up_memo"] = memo
        st.session_state["up_mixed"] = out
        st.session_state["up_wav"] = to_wav(out)
    st.session_state["beat"] = st.session_state["up_mixed"]
    st.session_state["beat_wav"] = st.session_state["up_wav"]
    st.session_state["beat_is_upload"] = True
    return st.session_state["beat_wav"]
