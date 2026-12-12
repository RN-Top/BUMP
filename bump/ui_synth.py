"""80s synth keys: a little piano roll for the beat."""
import streamlit as st

from . import synthkeys as sk

STEPS = list(range(1, 17))
ROW_KEYS = [f"synth_row_{i}" for i in range(sk.ROWS)]
DEFAULTS = {
    "synth_sound": "80s Saw Lead",
    "synth_root": "A",
    "synth_scale": "Minor",
    "synth_oct": 3,
    "synth_len": 2,
    "lvl_Synth": 0.6,
}


def init():
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)
    for k in ROW_KEYS:
        st.session_state.setdefault(k, [])


def load_preset(p):
    """Called when a beat preset loads."""
    syn = p.get("synth")
    for i, k in enumerate(ROW_KEYS):
        rows = syn["rows"] if syn else {}
        st.session_state[k] = list(rows.get(i, []))
    if syn:
        for k in ("sound", "root", "scale", "oct", "len"):
            if k in syn:
                st.session_state[f"synth_{k}"] = syn[k]


def _clear():
    for k in ROW_KEYS:
        st.session_state[k] = []


def part():
    """The synth part for the sequencer, or None."""
    notes = sk.scale_notes(st.session_state["synth_root"],
                           st.session_state["synth_scale"],
                           st.session_state["synth_oct"])
    hits = []
    for i, midi in enumerate(notes):
        steps = st.session_state.get(ROW_KEYS[i]) or []
        if steps:
            hits.append((midi, tuple(s - 1 for s in steps)))
    if not hits:
        return None
    return (st.session_state["synth_sound"], tuple(hits),
            st.session_state["synth_len"],
            st.session_state["lvl_Synth"])


def render():
    init()
    with st.expander("80s Synth keys", expanded=False):
        st.selectbox("Sound", sk.SOUNDS, key="synth_sound")
        a, b = st.columns(2)
        a.selectbox("Key", sk.NAMES, key="synth_root")
        b.selectbox("Scale", list(sk.SCALES),
                    key="synth_scale")
        c, d = st.columns(2)
        c.selectbox("Octave", [2, 3, 4, 5], key="synth_oct")
        d.selectbox("Note length (steps)", [1, 2, 3, 4, 6, 8],
                    key="synth_len")
        st.slider("Synth level", 0.0, 1.5, step=0.05,
                  key="lvl_Synth")
        notes = sk.scale_notes(st.session_state["synth_root"],
                               st.session_state["synth_scale"],
                               st.session_state["synth_oct"])
        st.caption("Each row is a note, highest on top. Tap "
                   "steps to play it. Tap two rows on the "
                   "same step for a chord.")
        for i in reversed(range(sk.ROWS)):
            st.pills(sk.note_name(notes[i]), STEPS,
                     selection_mode="multi", key=ROW_KEYS[i])
        st.button("Clear synth", on_click=_clear)
