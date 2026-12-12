"""Booth: vocal effects panel."""
import streamlit as st

from . import vocal_fx as fx
from .audio_io import to_wav

SLIDERS = [
    ("reverb", "Reverb (space)", 0.0, 1.0, 0.05),
    ("echo", "Echo", 0.0, 1.0, 0.05),
    ("doubles", "Doubles (thicker)", 0.0, 1.0, 0.05),
    ("octave_up", "Octave-up layer", 0.0, 1.0, 0.05),
    ("fifth_up", "Harmony layer (5th up)", 0.0, 1.0, 0.05),
    ("pitch", "Pitch (semitones)", -12, 12, 1),
    ("crush", "Glitch / crush", 0.0, 1.0, 0.05),
]
TOGGLES = [("air", "Breathy air"), ("lofi", "Lo-fi phone"),
           ("stutter", "Stutter")]


def _key(name):
    return f"fx_{name}"


def _load_preset():
    p = fx.PRESETS[st.session_state["fx_preset"]]
    for name, *_ in SLIDERS:
        zero = 0 if name == "pitch" else 0.0
        st.session_state[_key(name)] = p.get(name, zero)
    for name, _ in TOGGLES:
        st.session_state[_key(name)] = bool(p.get(name))


def _init():
    st.session_state.setdefault("fx_preset", "Clean")
    for name, *_ in SLIDERS:
        st.session_state.setdefault(
            _key(name), 0 if name == "pitch" else 0.0)
    for name, _ in TOGGLES:
        st.session_state.setdefault(_key(name), False)


def settings():
    _init()
    s = {}
    for name, *_ in SLIDERS:
        v = st.session_state[_key(name)]
        if v:
            s[name] = v
    for name, _ in TOGGLES:
        if st.session_state[_key(name)]:
            s[name] = True
    return s


def render(vocal):
    """vocal: float array of your take, or None."""
    _init()
    with st.expander("Vocal effects"):
        st.selectbox("Preset", list(fx.PRESETS),
                     key="fx_preset", on_change=_load_preset)
        for name, label, lo, hi, step in SLIDERS:
            st.slider(label, lo, hi, step=step,
                      key=_key(name))
        cols = st.columns(len(TOGGLES))
        for col, (name, label) in zip(cols, TOGGLES):
            col.checkbox(label, key=_key(name))
        if vocal is None:
            st.caption("Record a take to hear the effects.")
            return
        if st.button("Hear my take with effects"):
            with st.spinner("Adding effects..."):
                out = fx.apply(vocal, settings())
                st.session_state["fx_preview"] = to_wav(out)
        prev = st.session_state.get("fx_preview")
        if prev:
            st.audio(prev, format="audio/wav")
        st.caption("Effects are also used when you tap "
                   "Mix it.")
