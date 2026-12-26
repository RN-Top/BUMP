"""Booth tab: play the beat, record, mix."""
import hashlib

import streamlit as st

from . import lyric_sheet, ui_vocal_fx, vocal_fx
from . import sequencer as seq
from .audio_io import SR, db_gain, read_wav
from .audio_io import resample, to_wav
from .mixer import gate, mix

SPEAKER = "Phone speaker"
PHONES = "Headphones"


def _take_to_array(data):
    x, sr = read_wav(data)
    return resample(x, sr, SR)


@st.cache_data(max_entries=8, show_spinner=False)
def _guide(pattern, bpm, bars, swing, levels, note, decay,
           keys=None):
    """Quiet guide beat: no 808 or open hat, so less
    low end leaks from the speaker into the mic."""
    lv = dict(levels)
    lv["808"] = 0.0
    lv["Open Hat"] = 0.0
    beat = seq.render(pattern, bpm, bars, swing,
                      lv, note, decay, keys)
    return to_wav(beat * db_gain(-10.0))


def _beat_player(mode):
    if mode == SPEAKER and st.session_state.get(
            "beat_is_upload"):
        st.caption("Your uploaded beat. Keep the phone "
                   "volume low.")
        st.audio(st.session_state["beat_wav"],
                 format="audio/wav", loop=True)
        return
    if mode == SPEAKER:
        args = st.session_state.get("beat_args")
        if args:
            st.caption("Guide beat (quiet, no 808). Keep "
                       "the phone volume low.")
            st.audio(_guide(*args), format="audio/wav",
                     loop=True)
        return
    beat_wav = st.session_state.get("beat_wav")
    if beat_wav:
        st.audio(beat_wav, format="audio/wav", loop=True)


def _record():
    rec = st.audio_input("Record your take", key="take")
    if rec is not None:
        data = rec.getvalue()
        tag = hashlib.md5(data).hexdigest()
        if st.session_state.get("take_tag") != tag:
            st.session_state["take_tag"] = tag
            st.session_state.pop("converted", None)
            st.session_state.pop("mix_wav", None)
            st.session_state.pop("fx_preview", None)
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


def _mix_panel(mode):
    st.markdown("**Mix**")
    st.caption("The mix always uses the full, clean beat.")
    sources = ["My take"]
    if st.session_state.get("converted") is not None:
        sources.append("My cloned voice")
    src = st.radio("Vocal", sources, horizontal=True)
    use_gate = st.checkbox("Cut beat bleed between lines",
                           value=(mode == SPEAKER),
                           key=f"gate_{mode}")
    st.slider("Vocal level (dB)", -12.0, 12.0, 2.0, 0.5,
              key="vocal_db")
    st.slider("Beat level (dB)", -24.0, 6.0, -4.0, 0.5,
              key="beat_db")
    st.slider("Offset (sec)", -2.0, 2.0, 0.0, 0.01,
              key="offset")

    take = st.session_state.get("take_wav")
    beat = st.session_state.get("beat")
    vocal = None
    try:
        if src == "My cloned voice":
            vocal = st.session_state["converted"]
        elif take is not None:
            vocal = _take_to_array(take)
    except Exception as e:
        st.error(f"Could not read the take: {e}")
    if vocal is not None and use_gate:
        vocal = gate(vocal)
    ui_vocal_fx.render(vocal)

    ready = vocal is not None and beat is not None
    if st.button("Mix it", disabled=not ready):
        try:
            vocal = vocal_fx.apply(vocal,
                                   ui_vocal_fx.settings())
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


def render():
    st.subheader("Vocal Booth")
    mode = st.radio("Listening with", [SPEAKER, PHONES],
                    horizontal=True, key="listen_mode")
    if mode == SPEAKER:
        st.info("Heads up: without headphones the beat "
                "leaks into your mic, so the take will "
                "sound muddier. Headphones = cleanest.")
        st.caption("To help: hold the phone close, speaker "
                   "low. You hear a light guide beat; the "
                   "real beat goes in when you mix.")
    else:
        st.caption("Headphones give the cleanest take. "
                   "You hear the full beat while you record.")
    st.caption("Press play, tap the mic, then read the "
               "lyrics right below it. They scroll in "
               "their own box. If your take drifts, line "
               "it up with Offset in the mix.")
    _beat_player(mode)
    _record()
    lyric_sheet.render()
    _mix_panel(mode)
