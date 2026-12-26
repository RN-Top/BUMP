"""The playable 80s keyboard (HTML + Web Audio).

It runs in the browser, so you hear notes the instant
you tap. 'Send to beat' hands the notes back here.
"""
import base64
import os

import numpy as np
import streamlit as st
import streamlit.components.v1 as components

from .audio_io import SR, resample, to_wav

_DIR = os.path.join(os.path.dirname(__file__), "keyboard")
_kb = components.declare_component("bump_keyboard", path=_DIR)

PREVIEW_SR = 22050


@st.cache_data(max_entries=8, show_spinner=False)
def _bar_b64(x):
    wav = to_wav(resample(x, SR, PREVIEW_SR), PREVIEW_SR)
    return base64.b64encode(wav).decode("ascii")


def _one_bar_b64(beat, bpm):
    """One bar of the beat, small, for looping in the
    browser while you play. (Only that bar is hashed,
    so long uploaded beats stay fast.)"""
    bar = int(round(16 * (60.0 / bpm / 4.0) * SR))
    return _bar_b64(np.asarray(beat[:bar], dtype=np.float64))


def keyboard(notes, sound, bpm, rev=0, octave=3, key="kb"):
    """Shows the keyboard. Returns the last sent value
    ({"notes": [[midi, step], ...], "nonce": n}) or
    None."""
    beat = st.session_state.get("beat")
    b64 = ""
    if beat is not None and len(beat):
        b64 = _one_bar_b64(beat, bpm)
    return _kb(notes=notes, sound=sound, bpm=bpm, rev=rev,
               octave=octave, beat=b64, key=key,
               default=None)
