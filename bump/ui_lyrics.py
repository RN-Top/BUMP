"""Song tab, top half: title, style, vocals, lyrics."""
import html

import streamlit as st

from . import keys
from .ai_writer import ask_claude, blueprint


def _add_claude():
    old = st.session_state.get("lyrics", "") or ""
    new = st.session_state.get("claude_out", "")
    st.session_state["lyrics"] = (
        old.rstrip() + "\n\n" + new).strip()


def _plan():
    style = st.session_state.get("style_text", "") or ""
    vocals = st.session_state.get("vocal_text", "") or ""
    if vocals.strip():
        style = (style.strip() + "\nVOCALS: "
                 + vocals.strip()).strip()
    return blueprint(
        st.session_state.get("song_title", ""),
        style,
        st.session_state.get("lyrics", "") or "",
        st.session_state.get("bpm", 120),
        st.session_state.get("bars", 2),
    )


def _claude_help(plan):
    key = keys.get("ANTHROPIC_API_KEY")
    if not key:
        st.caption("Add ANTHROPIC_API_KEY to use this.")
    ask = st.text_area(
        "What should Claude write?", key="claude_ask",
        placeholder="Write a second verse with the same "
        "feel")
    if st.button("Ask Claude",
                 disabled=not (key and ask.strip())):
        with st.spinner("Writing..."):
            try:
                out = ask_claude(key, ask, plan)
                st.session_state["claude_out"] = out
            except Exception as e:
                st.error(str(e))
    out = st.session_state.get("claude_out", "")
    if out:
        # wraps on phones, so lines don't run off screen
        body = html.escape(out).replace("\n", "<br>")
        st.markdown(
            '<div class="bump-sheet" style="font-size:1rem">'
            f"{body}</div>", unsafe_allow_html=True)
        st.button("Add to my lyrics", on_click=_add_claude)


def render():
    st.subheader("Song")
    st.text_input("Song title", key="song_title")
    st.text_area(
        "Style", key="style_text", height=100,
        placeholder="e.g. slow Dirty South 808s, dark and "
        "hypnotic, Celtic tin whistle")
    st.text_area(
        "Vocals: how should the singing sound?",
        key="vocal_text", height=90,
        placeholder="e.g. airy breathy female, soft "
        "whisper on verses, chanted layered hook")
    st.text_area(
        "Lyrics", key="lyrics", height=420,
        placeholder="Paste the whole song here.\n\n"
        "Optional tags split it into parts:\n"
        "[Verse 1]\n...\n[Hook]\n...\n(repeat x4)")
    st.caption("Tags like [Verse 1], **Verse 1** or Chorus: "
               "mark parts. # headings and long (notes) "
               "aren't sung. "
               "(repeat x4) under the hook brings it back "
               "after each verse and the bridge.")

    plan = _plan()
    with st.expander("Write with Claude"):
        _claude_help(plan)
    st.download_button("Download lyrics (.txt)", plan,
                       file_name="bump7s_lyrics.txt",
                       mime="text/plain")
