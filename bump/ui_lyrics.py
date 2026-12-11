"""Lyrics tab: title, style, lyrics, Claude help."""
import streamlit as st

from . import keys
from .ai_writer import ask_claude, blueprint


def _add_claude():
    old = st.session_state.get("lyrics", "") or ""
    new = st.session_state.get("claude_out", "")
    st.session_state["lyrics"] = (
        old.rstrip() + "\n\n" + new).strip()


def render():
    st.subheader("Song")
    st.text_input("Song title", key="song_title")
    st.text_area(
        "Style", key="style_text", height=110,
        placeholder="e.g. slow Dirty South 808s, ethereal "
        "female vocals, Celtic tin whistle on the hook")
    st.text_area(
        "Lyrics", key="lyrics", height=420,
        placeholder="Paste the whole song here.\n\n"
        "Optional tags split it into sections:\n"
        "[Verse 1]\n...\n[Hook]\n...")
    st.caption("Tags like [Verse 1], [Hook] or [Bridge] "
               "let the Booth show one section at a time.")

    plan = blueprint(
        st.session_state.get("song_title", ""),
        st.session_state.get("style_text", "") or "",
        st.session_state.get("lyrics", "") or "",
        st.session_state.get("bpm", 120),
        st.session_state.get("bars", 2),
    )
    st.download_button("Download lyrics (.txt)", plan,
                       file_name="bump7s_lyrics.txt",
                       mime="text/plain")

    st.markdown("**Write with Claude**")
    key = keys.get("ANTHROPIC_API_KEY")
    if not key:
        st.info("Add ANTHROPIC_API_KEY to use this. "
                "Everything else works without it.")
    ask = st.text_area(
        "What should Claude write?", key="claude_ask",
        placeholder="Write a second verse with the same "
        "feel")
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
        st.button("Add to my lyrics", on_click=_add_claude)
