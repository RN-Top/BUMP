"""Beat tab: 16-step grid, BPM, bars, mixer."""
import streamlit as st

from . import sequencer as seq
from . import ui_synth, ui_upload
from .audio_io import to_wav
from .presets import PRESETS

STEPS = list(range(1, 17))
DEFAULT_LEVELS = {
    "808": 0.9, "Kick": 1.0, "Snare": 0.8,
    "Clap": 0.7, "Hat": 0.5, "Open Hat": 0.5,
}
DEFAULTS = {"bars": 2, "note": "F1",
            "swing": 0.0, "decay": 1.2}


def _load(name):
    p = PRESETS[name]
    for t in seq.TRACKS:
        st.session_state[f"grid_{t}"] = list(
            p["steps"].get(t, [])
        )
    st.session_state["bpm"] = p["bpm"]
    ui_synth.load_preset(p)


def _load_selected():
    _load(st.session_state["preset"])


def _init():
    ui_synth.init()
    if "grid_ready" not in st.session_state:
        _load("Dirty South")
        st.session_state["grid_ready"] = True
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)
    for t, v in DEFAULT_LEVELS.items():
        st.session_state.setdefault(f"lvl_{t}", v)
    for t in seq.TRACKS:
        st.session_state.setdefault(f"grid_{t}", [])
    st.session_state.setdefault("bpm", 120)


@st.cache_data(max_entries=24, show_spinner=False)
def _build(pattern, bpm, bars, swing, levels, note, decay,
           keys=None):
    beat = seq.render(pattern, bpm, bars, swing,
                      levels, note, decay, keys)
    return beat, to_wav(beat)


def render():
    _init()
    st.subheader("Beat")
    uploaded = ui_upload.render()

    st.selectbox("Preset", list(PRESETS), key="preset")
    st.button("Load preset", on_click=_load_selected)

    st.slider("BPM", 60, 180, key="bpm")
    a, b = st.columns(2)
    a.selectbox("Bars", [1, 2, 4, 8], key="bars")
    b.selectbox("808 note", list(seq.NOTES), key="note")
    st.slider("Swing", 0.0, 0.5, step=0.05, key="swing")
    st.slider("808 length (sec)", 0.3, 2.0, step=0.1,
              key="decay")

    st.caption("Tap steps to turn them on. "
               "Steps 1, 5, 9, 13 land on the beat.")
    for t in seq.TRACKS:
        st.pills(t, STEPS, selection_mode="multi",
                 key=f"grid_{t}")

    ui_synth.render()

    with st.expander("Mixer"):
        for t in seq.TRACKS:
            st.slider(t, 0.0, 1.5, step=0.05, key=f"lvl_{t}")

    pattern = {
        t: [s - 1 for s in (st.session_state.get(
            f"grid_{t}") or [])]
        for t in seq.TRACKS
    }
    levels = {t: st.session_state[f"lvl_{t}"]
              for t in seq.TRACKS}
    args = (
        pattern,
        st.session_state["bpm"],
        st.session_state["bars"],
        st.session_state["swing"],
        levels,
        st.session_state["note"],
        st.session_state["decay"],
        ui_synth.part(),
    )
    beat, wav = _build(*args)
    st.session_state["beat_args"] = args
    st.session_state["beat"] = beat
    st.session_state["beat_wav"] = wav
    st.session_state["beat_is_upload"] = False
    if uploaded is not None:
        st.caption("Playing your uploaded beat.")
        wav = ui_upload.apply(uploaded, args)

    st.audio(wav, format="audio/wav", loop=True)
    st.download_button("Download beat (WAV)", wav,
                       file_name="bump7s_beat.wav",
                       mime="audio/wav")
