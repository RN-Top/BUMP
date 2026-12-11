"""Booth tab: play the beat, record, mix."""
import hashlib

import streamlit as st

from .audio_io import SR, read_wav, resample, to_wav
from .mixer import mix


def _take_to_array(data):
    x, sr = read_wav(data)
    return resample(x, sr, SR)


def render():
    st.subheader("Vocal Booth")
    st.warning("Wear headphones while you record, so the "
               "beat doesn't bleed into your mic.")
    st.caption(
        "Press play on the beat, then tap the mic. "
        "iPhone Safari may pause or quiet the beat while "
        "the mic is on. If your take drifts, line it up "
        "with Offset below."
    )

    beat_wav = st.session_state.get("beat_wav")
    if beat_wav:
        st.audio(beat_wav, format="audio/wav", loop=True)

    rec = st.audio_input("Record your take", key="take")
    if rec is not None:
        data = rec.getvalue()
        tag = hashlib.md5(data).hexdigest()
        if st.session_state.get("take_tag") != tag:
            st.session_state["take_tag"] = tag
            st.session_state.pop("converted", None)
            st.session_state.pop("mix_wav", None)
            st.session_state["take_wav"] = data
            st.session_state["take_from"] = "mic"
    elif st.session_state.get("take_from") == "mic":
        st.session_state.pop("take_wav", None)
        st.session_state.pop("take_tag", None)

    if st.session_state.get("take_from") == "song":
        if st.session_state.get("take_wav"):
            st.caption("Take from your saved song:")
            st.audio(st.session_state["take_wav"],
                     format="audio/wav")

    st.markdown("**Mix**")
    sources = ["My take"]
    if st.session_state.get("converted") is not None:
        sources.append("My cloned voice")
    src = st.radio("Vocal", sources, horizontal=True)
    st.slider("Vocal level (dB)", -12.0, 12.0, 2.0, 0.5,
              key="vocal_db")
    st.slider("Beat level (dB)", -24.0, 6.0, -4.0, 0.5,
              key="beat_db")
    st.slider("Offset (sec)", -2.0, 2.0, 0.0, 0.01,
              key="offset")

    take = st.session_state.get("take_wav")
    beat = st.session_state.get("beat")
    ready = take is not None and beat is not None
    if st.button("Mix it", disabled=not ready):
        try:
            if src == "My cloned voice":
                vocal = st.session_state["converted"]
            else:
                vocal = _take_to_array(take)
            out = mix(beat, vocal,
                      st.session_state["vocal_db"],
                      st.session_state["beat_db"],
                      st.session_state["offset"])
            st.session_state["mix_wav"] = to_wav(out)
        except Exception as e:
            st.error(f"Could not mix: {e}")

    mixed = st.session_state.get("mix_wav")
    if mixed:
        st.audio(mixed, format="audio/wav")
        st.download_button("Download mix (WAV)", mixed,
                           file_name="bump7s_mix.wav",
                           mime="audio/wav")
