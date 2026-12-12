"""80s keyboard for the beat: a real playable keyboard,
plus a note grid for fine-tuning."""
import streamlit as st

from . import synthkeys as sk
from .keyboard_component import keyboard

STEPS = list(range(1, 17))
ROW_KEYS = [f"synth_row_{i}" for i in range(sk.ROWS)]
DEFAULTS = {
    "synth_sound": "80s Saw Lead",
    "synth_root": "A",
    "synth_scale": "Minor",
    "synth_oct": 3,
    "synth_len": 2,
    "lvl_Synth": 0.6,
    "kb_notes": [],
    "kb_rev": 0,
    "kb_nonce": None,
}


def init():
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)
    for k in ROW_KEYS:
        st.session_state.setdefault(k, [])


def _reset_keyboard(notes=None):
    st.session_state["kb_notes"] = list(notes or [])
    st.session_state["kb_rev"] += 1


def load_preset(p):
    """Called when a beat preset loads."""
    init()
    syn = p.get("synth")
    for i, k in enumerate(ROW_KEYS):
        rows = syn["rows"] if syn else {}
        st.session_state[k] = list(rows.get(i, []))
    if syn:
        for k in ("sound", "root", "scale", "oct", "len"):
            if k in syn:
                st.session_state[f"synth_{k}"] = syn[k]
    _reset_keyboard()


def _clear():
    for k in ROW_KEYS:
        st.session_state[k] = []
    _reset_keyboard()


def part():
    """The synth part for the sequencer, or None.
    Keyboard notes + grid notes together."""
    hits = {}
    grid = sk.scale_notes(st.session_state["synth_root"],
                          st.session_state["synth_scale"],
                          st.session_state["synth_oct"])
    for i, midi in enumerate(grid):
        for s in st.session_state.get(ROW_KEYS[i]) or []:
            hits.setdefault(midi, set()).add(s - 1)
    for midi, step in st.session_state.get("kb_notes") or []:
        hits.setdefault(int(midi), set()).add(int(step) % 16)
    if not hits:
        return None
    notes = tuple((m, tuple(sorted(s)))
                  for m, s in sorted(hits.items()))
    return (st.session_state["synth_sound"], notes,
            st.session_state["synth_len"],
            st.session_state["lvl_Synth"])


def _keyboard():
    val = keyboard(st.session_state["kb_notes"],
                   st.session_state["synth_sound"],
                   st.session_state.get("bpm", 120),
                   rev=st.session_state["kb_rev"])
    if val and val.get("nonce") != st.session_state["kb_nonce"]:
        st.session_state["kb_nonce"] = val.get("nonce")
        st.session_state["kb_notes"] = [
            [int(m), int(s)] for m, s in val.get("notes", [])]


def _grid():
    with st.expander("Note grid (fine-tune)"):
        a, b, c = st.columns(3)
        a.selectbox("Key", sk.NAMES, key="synth_root")
        b.selectbox("Scale", list(sk.SCALES),
                    key="synth_scale")
        c.selectbox("Octave", [2, 3, 4, 5], key="synth_oct")
        notes = sk.scale_notes(st.session_state["synth_root"],
                               st.session_state["synth_scale"],
                               st.session_state["synth_oct"])
        st.caption("Each row is a note, highest on top. Tap "
                   "steps to play it.")
        for i in reversed(range(sk.ROWS)):
            st.pills(sk.note_name(notes[i]), STEPS,
                     selection_mode="multi", key=ROW_KEYS[i])


def render():
    init()
    st.markdown("### 🎹 80s Keyboard")
    st.caption("Jam: just play. Record live: play over the "
               "looping beat. Step: one key per step, like "
               "an old Casio. Then tap Send to beat.")
    a, b = st.columns(2)
    a.selectbox("Sound", sk.SOUNDS, key="synth_sound")
    b.selectbox("Note length (steps)", [1, 2, 3, 4, 6, 8],
                key="synth_len")
    _keyboard()
    st.slider("Keyboard level in the beat", 0.0, 1.5,
              step=0.05, key="lvl_Synth")
    _grid()
    st.button("Clear all keyboard notes", on_click=_clear)
