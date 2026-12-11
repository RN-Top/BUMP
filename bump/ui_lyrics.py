"""Lyrics tab: song sections, style, Claude help."""
import streamlit as st

from . import keys
from .ai_writer import ask_claude, blueprint

STYLE_TAGS = [
    "90s freestyle",
    "Dirty South 808s",
    "Midwest rap cadence",
    "Ethereal female vocals",
    "Celtic instrumentation",
    "Boom bap",
    "Trap hi-hats",
    "Lo-fi",
    "R&B hook",
    "Gospel choir",
]

SECTIONS = ["Intro", "Verse 1", "Hook", "Verse 2",
            "Bridge", "Outro"]


def _insert():
    target = f"sec_{st.session_state['claude_target']}"
    old = st.session_state.get(target, "") or ""
    new = st.session_state.get("claude_out", "")
    joined = (old.rstrip() + "\n\n" + new).strip()
    st.session_state[target] = joined


def render():
    st.subheader("Lyrics & Style Blueprint")
    st.text_input("Song title", key="song_title")
    st.pills("Style", STYLE_TAGS, selection_mode="multi",
             key="style_tags")
    st.text_area("Production / style notes",
                 key="style_notes", height=90,
                 placeholder="e.g. slow tape-saturated 808s, "
                 "tin whistle on the hook")

    for name in SECTIONS:
        st.text_area(name, key=f"sec_{name}", height=120)

    plan = blueprint(
        st.session_state.get("song_title", ""),
        st.session_state.get("style_tags") or [],
        st.session_state.get("style_notes", "") or "",
        {n: st.session_state.get(f"sec_{n}", "") or ""
         for n in SECTIONS},
        st.session_state.get("bpm", 120),
        st.session_state.get("bars", 2),
    )
    with st.expander("Song blueprint"):
        st.text(plan)
    st.download_button("Download blueprint (.txt)", plan,
                       file_name="bump7s_blueprint.txt",
                       mime="text/plain")

    st.markdown("**Write with Claude**")
    key = keys.get("ANTHROPIC_API_KEY")
    if not key:
        st.info("Add ANTHROPIC_API_KEY to use this. "
                "Everything else works without it.")
    ask = st.text_area(
        "What should Claude write?", key="claude_ask",
        placeholder="Write a hook about chasing old "
        "knowledge, Midwest fast cadence")
    go = st.button("Ask Claude",
                   disabled=not (key and ask.strip()))
    if go:
        with st.spinner("Writing..."):
            try:
                out = ask_claude(key, ask, plan)
                st.session_state["claude_out"] = out
            except Exception as e:
                st.error(str(e))

    out = st.session_state.get("claude_out", "")
    if out:
        st.text(out)
        st.selectbox("Add it to", SECTIONS,
                     key="claude_target")
        st.button("Add to section", on_click=_insert)
